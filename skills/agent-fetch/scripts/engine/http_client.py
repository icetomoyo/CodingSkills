# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Stdlib HTTP client with SSRF guard, gzip/deflate decoding, charset detection, and curl fallback."""

from __future__ import annotations

import gzip
import http.client
import ipaddress
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zlib
from typing import Any, Dict, Optional, Tuple

from .core import BAD_INPUT, NOT_FOUND, PLATFORM_BLOCKED, RATE_LIMITED, TIMEOUT, UPSTREAM_BROKEN, FetchError

DESKTOP_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/134.0.0.0 Safari/537.36"
)
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/18.2 Mobile/15E148 Safari/604.1"
)

MAX_RESPONSE_BYTES = 8 * 1024 * 1024
_META_CHARSET_RE = re.compile(
    rb'<meta[^>]+charset=["\']?\s*([a-zA-Z0-9._-]+)', re.IGNORECASE
)
_BLOCKED_HOSTS = frozenset({
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "metadata.google.internal",
    "metadata.goog",
})


def host_matches(url: str, *domains: str) -> bool:
    """Return True if URL's hostname equals or is a subdomain of any domain in `domains`."""
    try:
        candidate = url if "://" in url else f"https://{url}"
        host = (urllib.parse.urlsplit(candidate).hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    if not host:
        return False
    for d in domains:
        target = d.lower().strip().lstrip(".").rstrip(".")
        if host == target or host.endswith("." + target):
            return True
    return False


def _is_private_ip(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        return False
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def normalize_public_http_url(url: str, *, resolve_dns: bool = False) -> str:
    """Validate and normalize a public http(s) URL, rejecting SSRF targets."""
    raw = str(url or "").strip()
    if not raw:
        raise ValueError("URL cannot be empty")
    if "://" not in raw and re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/|$)", raw):
        raw = "https://" + raw
    parsed = urllib.parse.urlsplit(raw)
    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError("Only http and https URLs are allowed")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials in URL are not allowed")
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        raise ValueError("URL must include a hostname")
    if host in _BLOCKED_HOSTS or host.endswith(".local") or host.endswith(".internal"):
        raise ValueError(f"Blocked internal hostname: {host}")
    if _is_private_ip(host):
        raise ValueError(f"Blocked non-public IP address: {host}")
    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
            for info in infos:
                addr = info[4][0]
                if _is_private_ip(addr):
                    raise ValueError(f"Hostname resolves to non-public IP: {host}")
        except socket.gaierror:
            pass
    return urllib.parse.urlunsplit((
        parsed.scheme.lower(),
        parsed.netloc,
        parsed.path or "/",
        parsed.query,
        "",  # strip fragment
    ))


def _decompress(data: bytes, encoding: str) -> bytes:
    enc = (encoding or "").lower().strip()
    if enc == "gzip" or (not enc and data[:2] == b"\x1f\x8b"):
        try:
            return gzip.decompress(data)
        except OSError:
            return data
    if enc == "deflate":
        try:
            return zlib.decompress(data)
        except zlib.error:
            try:
                return zlib.decompress(data, -zlib.MAX_WBITS)
            except zlib.error:
                return data
    return data


def decode_bytes(data: bytes, content_type: str = "") -> str:
    """Decode HTTP response bytes using header charset, HTML meta charset, then UTF-8/GB18030."""
    m = re.search(r"charset=([a-zA-Z0-9._-]+)", content_type or "", re.IGNORECASE)
    candidates = []
    if m:
        candidates.append(m.group(1))
    meta = _META_CHARSET_RE.search(data[:4096])
    if meta:
        try:
            candidates.append(meta.group(1).decode("ascii"))
        except UnicodeDecodeError:
            pass
    candidates.extend(["utf-8", "gb18030", "latin-1"])
    seen = set()
    for enc in candidates:
        norm = enc.lower().strip()
        if norm in ("gb2312", "gbk"):
            norm = "gb18030"
        if norm in seen:
            continue
        seen.add(norm)
        try:
            return data.decode(norm)
        except (LookupError, UnicodeDecodeError):
            continue
    return data.decode("utf-8", errors="replace")


def _build_opener() -> urllib.request.OpenerDirector:
    from .state import get_config

    handlers = []
    proxy = get_config("proxy", "AGENT_FETCH_PROXY")
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener(*handlers)


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        normalize_public_http_url(target)
        return super().redirect_request(req, fp, code, msg, headers, target)


def _is_retryable_tls_error(err: BaseException) -> bool:
    pending = [err]
    seen = set()
    while pending:
        cur = pending.pop()
        if id(cur) in seen:
            continue
        seen.add(id(cur))
        if isinstance(cur, ssl.SSLError) and not isinstance(cur, ssl.SSLCertVerificationError):
            text = str(cur).lower()
            if "unexpected_eof" in text or "eof occurred" in text:
                return True
        for nxt in (getattr(cur, "reason", None), cur.__cause__, cur.__context__):
            if isinstance(nxt, BaseException):
                pending.append(nxt)
    return False


def _curl_fetch(url: str, headers: Dict[str, str], timeout: float) -> Tuple[int, str, str, bytes]:
    curl = shutil.which("curl")
    if not curl:
        raise FetchError(UPSTREAM_BROKEN, "TLS fallback failed: curl not available")
    cmd = [
        curl,
        "--location",
        "--silent",
        "--show-error",
        "--compressed",
        "--proto", "=http,https",
        "--connect-timeout", str(min(10, max(3, int(timeout / 2)))),
        "--max-time", str(max(5, int(timeout))),
        "--max-filesize", str(MAX_RESPONSE_BYTES),
    ]
    for k, v in headers.items():
        cmd.extend(["-H", f"{k}: {v}"])
    cmd.extend(["--url", url])
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout + 3)
    except subprocess.TimeoutExpired:
        raise FetchError(TIMEOUT, f"curl timed out after {timeout:.0f}s") from None
    except OSError as exc:
        raise FetchError(UPSTREAM_BROKEN, f"curl failed: {exc}") from None
    if proc.returncode != 0:
        err_msg = proc.stderr.decode("utf-8", errors="replace").strip()
        raise FetchError(UPSTREAM_BROKEN, f"curl error ({proc.returncode}): {err_msg[:300]}")
    return 200, url, "", proc.stdout


def http_get_bytes(
    url: str,
    *,
    timeout: float = 20.0,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[bytes] = None,
    mobile: bool = False,
    allow_curl_fallback: bool = True,
) -> Tuple[int, str, Dict[str, str], bytes]:
    """Perform an HTTP GET/POST and return (status, final_url, headers_lower, raw_bytes)."""
    try:
        clean_url = normalize_public_http_url(url)
    except ValueError as exc:
        raise FetchError(BAD_INPUT, str(exc)) from None

    req_headers = {
        "User-Agent": MOBILE_UA if mobile else DESKTOP_UA,
        "Accept": "text/html,application/xhtml+xml,application/json,text/plain;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
    }
    if headers:
        req_headers.update(headers)

    opener = _build_opener()
    opener.add_handler(_SafeRedirectHandler())
    req = urllib.request.Request(clean_url, data=data, headers=req_headers)
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise FetchError(UPSTREAM_BROKEN, f"Response exceeded {MAX_RESPONSE_BYTES} bytes")
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            body = _decompress(raw, resp_headers.get("content-encoding", ""))
            return resp.status, resp.geturl(), resp_headers, body
    except urllib.error.HTTPError as exc:
        code = exc.code
        if code in (404, 410):
            raise FetchError(NOT_FOUND, f"HTTP {code} for {clean_url}") from None
        if code == 429:
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            ra = int(retry_after) if retry_after and retry_after.isdigit() else None
            raise FetchError(RATE_LIMITED, f"HTTP 429 Too Many Requests for {clean_url}", retry_after_seconds=ra) from None
        if code in (401,):
            raise FetchError(PLATFORM_BLOCKED, f"HTTP 401 Unauthorized for {clean_url}") from None
        if code == 403:
            raise FetchError(PLATFORM_BLOCKED, f"HTTP 403 Forbidden for {clean_url}") from None
        raise FetchError(UPSTREAM_BROKEN, f"HTTP {code}: {exc.reason}") from None
    except (http.client.IncompleteRead, ssl.SSLError, urllib.error.URLError) as exc:
        if allow_curl_fallback and data is None and (
            isinstance(exc, http.client.IncompleteRead) or _is_retryable_tls_error(exc)
        ):
            status, final_url, ct, body = _curl_fetch(clean_url, req_headers, timeout)
            return status, final_url, {"content-type": ct}, body
        if isinstance(exc, urllib.error.URLError) and isinstance(exc.reason, TimeoutError):
            raise FetchError(TIMEOUT, f"Connection timed out for {clean_url}") from None
        raise FetchError(UPSTREAM_BROKEN, f"Network error: {exc}") from None
    except TimeoutError:
        raise FetchError(TIMEOUT, f"Request timed out after {timeout:.0f}s") from None


def http_get_text(
    url: str,
    *,
    timeout: float = 20.0,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[bytes] = None,
    mobile: bool = False,
) -> Tuple[str, str]:
    """Return (decoded_text, final_url)."""
    _, final_url, resp_headers, raw = http_get_bytes(
        url, timeout=timeout, headers=headers, data=data, mobile=mobile
    )
    return decode_bytes(raw, resp_headers.get("content-type", "")), final_url


def http_get_json(
    url: str,
    *,
    timeout: float = 20.0,
    headers: Optional[Dict[str, str]] = None,
    data: Optional[bytes] = None,
    mobile: bool = False,
) -> Any:
    """Fetch URL and parse JSON body."""
    req_headers = {"Accept": "application/json, text/plain, */*"}
    if headers:
        req_headers.update(headers)
    text, _ = http_get_text(url, timeout=timeout, headers=req_headers, data=data, mobile=mobile)
    try:
        return json.loads(text)
    except ValueError:
        raise FetchError(UPSTREAM_BROKEN, f"Endpoint did not return valid JSON ({url[:80]})") from None


def windows_hidden_kwargs() -> Dict[str, Any]:
    """Prevent console window popups when spawning subprocesses on Windows."""
    if os.name != "nt":
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    return {"startupinfo": si, "creationflags": subprocess.CREATE_NO_WINDOW}
