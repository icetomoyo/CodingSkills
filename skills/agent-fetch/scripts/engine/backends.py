# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Shared backends: external CLI runner, OpenCLI bridge, Jina Reader, Exa free MCP, and public search."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    COMPLETENESS_SUMMARY,
    NEED_LOGIN,
    NEED_SETUP,
    NOT_FOUND,
    PLATFORM_BLOCKED,
    RATE_LIMITED,
    TIMEOUT,
    UPSTREAM_BROKEN,
    FetchError,
    make_item,
    unix_to_iso,
)
from .html_extract import detect_block_or_wall, extract_article
from .http_client import (
    http_get_bytes,
    http_get_text,
    normalize_public_http_url,
    windows_hidden_kwargs,
)

EXA_MCP_URL = "https://mcp.exa.ai/mcp"
_EXA_HEADER_RE = re.compile(r"^(Title|URL|Published|Author):\s*(.*)$")
_EXA_LIMIT_RE = re.compile(
    r"\b429\b|rate[ _-]?limit|too many requests|\bquota\b|exhausted.*credits?",
    re.IGNORECASE,
)
_JINA_STATUS_RE = re.compile(r"^Warning: Target URL returned error (\d{3})\b", re.M)


# ── External Tool Discovery ──

def find_tool(command: str) -> Optional[str]:
    """Locate an optional CLI tool on PATH or in ~/.agent-fetch/tools / ~/.agent-reach/tools."""
    found = shutil.which(command)
    if found:
        return found
    is_win = os.name == "nt"
    names = [command + ".exe", command + ".cmd", command] if is_win else [command]
    roots = [
        Path.home() / ".agent-fetch" / "tools",
        Path.home() / ".agent-reach" / "tools",
    ]
    for root in roots:
        if not root.is_dir():
            continue
        for sub in ("npm-global", "npm-global/bin", "bin"):
            for name in names:
                cand = root / sub / name
                if cand.is_file():
                    return str(cand)
        for tool_dir in root.iterdir():
            if not tool_dir.is_dir():
                continue
            for rel in ("venv/Scripts", "venv/bin", "node_modules/.bin", "bin"):
                for name in names:
                    cand = tool_dir / rel / name
                    if cand.is_file():
                        return str(cand)
    return None


def run_cli(
    argv: Sequence[str],
    *,
    timeout: float = 30.0,
    env: Optional[Dict[str, str]] = None,
    cwd: Optional[str] = None,
) -> Tuple[int, str, str]:
    """Run an external CLI command with UTF-8 encoding and timeout."""
    exe = find_tool(argv[0]) if not os.path.isabs(argv[0]) else argv[0]
    if not exe:
        raise FetchError(
            NEED_SETUP,
            f"Optional tool '{argv[0]}' is not installed",
            hint=f"Install '{argv[0]}' or use a public/direct backend.",
        )
    run_env = dict(os.environ)
    run_env.setdefault("PYTHONUTF8", "1")
    run_env.setdefault("PYTHONIOENCODING", "utf-8")
    if env:
        run_env.update(env)
    try:
        proc = subprocess.run(
            [exe, *argv[1:]],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=run_env,
            cwd=cwd,
            **windows_hidden_kwargs(),
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except subprocess.TimeoutExpired:
        raise FetchError(TIMEOUT, f"Command '{argv[0]}' timed out after {timeout:.0f}s") from None
    except OSError as exc:
        raise FetchError(UPSTREAM_BROKEN, f"Failed to execute '{argv[0]}': {exc}") from None


# ── OpenCLI Bridge Backend (for login-gated / heavy JS platforms) ──

def _classify_opencli_error(text: str, site: str) -> FetchError:
    low = (text or "").lower()
    msg = (text or f"opencli {site} failed").strip()[:500]
    if any(w in low for w in ("环境异常", "captcha", "验证码", "安全验证", "account_risk", "风控")):
        return FetchError(
            PLATFORM_BLOCKED,
            msg,
            hint=f"Platform requested verification on {site}. Ask the user to verify in their browser; do not retry in a loop.",
        )
    if any(w in low for w in ("429", "rate_limit", "too many requests", "访问过于频繁")):
        return FetchError(RATE_LIMITED, msg, hint=f"{site} rate-limited requests. Wait before retrying.")
    if any(w in low for w in ("login", "log in", "sign in", "unauthorized", "http 401", "登录", "auth")):
        return FetchError(
            NEED_LOGIN,
            msg,
            hint=f"{site} requires a logged-in browser session via OpenCLI. Ask the user to log in on {site} in their browser (never ask for passwords).",
        )
    return FetchError(UPSTREAM_BROKEN, msg)


def opencli_call(site: str, args: Sequence[str], *, timeout: float = 45.0) -> Any:
    """Invoke `opencli <site> ... -f json` if OpenCLI is installed."""
    if not find_tool("opencli"):
        raise FetchError(
            NEED_SETUP,
            f"OpenCLI is required for browser-session actions on '{site}'",
            hint="Install OpenCLI (`npm install -g @jackwener/opencli`) and connect its Chrome extension, or use public-web/direct results.",
        )
    code, out, err = run_cli(["opencli", site, *args, "-f", "json"], timeout=timeout)
    combined = out.strip() or err.strip()
    if code != 0:
        raise _classify_opencli_error(combined, site)
    try:
        data = json.loads(out)
    except ValueError:
        # Handle leading Node warnings before JSON
        idx = out.find("{")
        idx_arr = out.find("[")
        starts = [i for i in (idx, idx_arr) if i >= 0]
        if starts:
            try:
                data = json.loads(out[min(starts):])
            except ValueError:
                raise _classify_opencli_error(combined, site) from None
        else:
            raise _classify_opencli_error(combined, site) from None
    if isinstance(data, dict) and data.get("ok") is False:
        raise _classify_opencli_error(json.dumps(data, ensure_ascii=False), site)
    return data


def opencli_to_items(payload: Any, *, completeness: str = COMPLETENESS_FULL) -> List[Dict[str, Any]]:
    """Map OpenCLI JSON rows into unified items."""
    rows = payload
    if isinstance(rows, dict):
        for k in ("items", "data", "results"):
            if isinstance(rows.get(k), list):
                rows = rows[k]
                break
        else:
            rows = [rows]
    if not isinstance(rows, list):
        return []
    # Handle [{field, value}, ...] key-value tables returned by some OpenCLI detail commands
    if rows and all(isinstance(r, dict) and "field" in r and "value" in r for r in rows):
        rows = [{str(r["field"]): r["value"] for r in rows}]

    items: List[Dict[str, Any]] = []
    for r in rows:
        if not isinstance(r, dict):
            continue

        def pick(*keys: str) -> Optional[str]:
            for k in keys:
                v = r.get(k)
                if isinstance(v, dict):
                    v = v.get("nickname") or v.get("name") or v.get("username")
                if v not in (None, ""):
                    return str(v)
            return None

        ts = r.get("created_utc") or r.get("created_at") or r.get("published_at") or r.get("time") or r.get("date")
        pub = unix_to_iso(ts) if isinstance(ts, (int, float)) else (str(ts) if ts else None)
        items.append(
            make_item(
                title=pick("title", "name"),
                url=pick("url", "link", "note_url"),
                author=pick("author", "user", "nickname", "username", "company"),
                published_at=pub,
                text=pick("content", "text", "desc", "description", "body", "snippet"),
                completeness=completeness,
                raw=r,
            )
        )
    return items


# ── Local Direct HTML Reader ──

def local_read(
    url: str,
    *,
    timeout: float = 20.0,
    headers: Optional[Dict[str, str]] = None,
    preferred_selectors: Optional[List[Tuple[str, str]]] = None,
    mobile: bool = False,
) -> Dict[str, Any]:
    """Fetch a webpage directly and convert main article HTML to clean Markdown."""
    html_text, final_url = http_get_text(url, timeout=timeout, headers=headers, mobile=mobile)
    extracted = extract_article(html_text, url=final_url, preferred_selectors=preferred_selectors)
    wall = detect_block_or_wall(extracted.get("title") or "", extracted.get("text") or "")
    if wall == "PLATFORM_BLOCKED":
        raise FetchError(
            PLATFORM_BLOCKED,
            f"Target site returned an anti-bot or security verification page ({final_url})",
            hint="Stop retrying automatically. Ask the user to verify in browser or use an authenticated channel.",
        )
    if wall == "NEED_LOGIN":
        raise FetchError(
            NEED_LOGIN,
            f"Target page appears to require login ({final_url})",
            hint="Use an authenticated browser session or ask the user to open the page.",
        )
    text = extracted.get("text") or ""
    if len(text) < 40:
        raise FetchError(UPSTREAM_BROKEN, "Direct HTML extraction yielded insufficient readable content")
    return make_item(
        title=extracted.get("title"),
        url=final_url,
        author=extracted.get("author"),
        published_at=extracted.get("published_at"),
        text=text,
        completeness=COMPLETENESS_FULL if len(text) >= 120 else COMPLETENESS_PARTIAL,
    )


# ── Jina Reader Fallback ──

def jina_read(url: str, *, timeout: float = 25.0) -> Dict[str, Any]:
    """Read a public webpage through Jina Reader (https://r.jina.ai/<url>)."""
    clean_url = normalize_public_http_url(url)
    _, _, _, raw = http_get_bytes(
        f"https://r.jina.ai/{clean_url}",
        timeout=timeout,
        headers={"Accept": "text/plain"},
    )
    body = raw.decode("utf-8", errors="replace")
    sample = body[:4096].lower()
    if ("requiring captcha" in sample and "just a moment" in sample) or "attention required! | cloudflare" in sample:
        raise FetchError(UPSTREAM_BROKEN, "Jina Reader hit an anti-bot challenge page")
    header = body.split("Markdown Content:", 1)[0]
    sm = _JINA_STATUS_RE.search(header)
    if sm and int(sm.group(1)) in (404, 410):
        raise FetchError(NOT_FOUND, f"Target URL answered HTTP {sm.group(1)}")
    title_m = re.search(r"^Title:\s*(.*)$", body, re.M)
    pub_m = re.search(r"^Published Time:\s*(.*)$", body, re.M)
    content = body.split("Markdown Content:", 1)[1].strip() if "Markdown Content:" in body else body.strip()
    title = title_m.group(1).strip() if title_m else None
    wall = detect_block_or_wall(title or "", content)
    if wall == "PLATFORM_BLOCKED":
        raise FetchError(PLATFORM_BLOCKED, "Target returned a verification/block page via Jina Reader")
    if wall == "NEED_LOGIN":
        raise FetchError(NEED_LOGIN, "Target returned a login wall via Jina Reader")
    return make_item(
        title=title,
        url=clean_url,
        published_at=pub_m.group(1).strip() if pub_m else None,
        text=content,
        completeness=COMPLETENESS_PARTIAL,
        raw={"via": "jina"},
    )


# ── Exa Free Hosted MCP Backend ──

def _exa_rpc(tool: str, arguments: Dict[str, Any], timeout: float) -> str:
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }).encode("utf-8")
    raw_text, _ = http_get_text(
        EXA_MCP_URL,
        timeout=timeout,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    lines = [ln[5:].strip() for ln in raw_text.splitlines() if ln.startswith("data:")] or [raw_text]
    try:
        msg = json.loads(lines[-1])
    except ValueError:
        raise FetchError(UPSTREAM_BROKEN, "Exa MCP returned non-JSON payload") from None
    if "error" in msg:
        text = str(msg["error"].get("message", msg["error"]))
        if _EXA_LIMIT_RE.search(text):
            raise FetchError(RATE_LIMITED, f"Exa: {text[:300]}")
        raise FetchError(UPSTREAM_BROKEN, f"Exa: {text[:300]}")
    res = msg.get("result") or {}
    text = "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
    if res.get("isError"):
        if _EXA_LIMIT_RE.search(text):
            raise FetchError(RATE_LIMITED, f"Exa: {text[:300]}")
        raise FetchError(UPSTREAM_BROKEN, f"Exa: {text[:300]}")
    return text


def _parse_exa_blocks(text: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for block in re.split(r"\n(?=Title: )", "\n" + text.strip()):
        block = block.strip()
        if not block.startswith("Title:"):
            continue
        fields: Dict[str, str] = {}
        body: List[str] = []
        lines = block.splitlines()
        i = 0
        while i < len(lines):
            m = _EXA_HEADER_RE.match(lines[i])
            if not m:
                break
            fields[m.group(1).lower()] = m.group(2).strip()
            i += 1
        for ln in lines[i:]:
            if ln.strip() not in ("Highlights:", "Text:"):
                body.append(ln)
        na = lambda v: None if v in (None, "", "N/A") else v  # noqa: E731
        items.append(
            make_item(
                title=na(fields.get("title")),
                url=na(fields.get("url")),
                author=na(fields.get("author")),
                published_at=na(fields.get("published")),
                text="\n".join(body).strip(),
                completeness=COMPLETENESS_SUMMARY,
                raw={"via": "exa", **fields},
            )
        )
    return items


def exa_search(query: str, limit: int = 5, *, timeout: float = 20.0) -> List[Dict[str, Any]]:
    text = _exa_rpc("web_search_exa", {"query": query, "objective": query, "numResults": limit}, timeout)
    items = _parse_exa_blocks(text)
    if not items:
        raise FetchError(UPSTREAM_BROKEN, "Exa returned no recognizable search results")
    return items[:limit]


def exa_read(url: str, *, timeout: float = 20.0) -> Dict[str, Any]:
    clean_url = normalize_public_http_url(url)
    text = _exa_rpc("web_fetch_exa", {"urls": [clean_url], "maxCharacters": 20000}, timeout)
    items = _parse_exa_blocks(text)
    if items:
        items[0]["url"] = items[0]["url"] or clean_url
        items[0]["completeness"] = COMPLETENESS_PARTIAL
        return items[0]
    if not text.strip():
        raise FetchError(UPSTREAM_BROKEN, "Exa returned empty page content")
    return make_item(url=clean_url, text=text.strip(), completeness=COMPLETENESS_PARTIAL, raw={"via": "exa"})


# ── Domestic-Friendly Web Search (Bing CN & DuckDuckGo HTML Fallback) ──

def bing_cn_search(query: str, limit: int = 5, *, timeout: float = 15.0) -> List[Dict[str, Any]]:
    """Search via cn.bing.com public HTML — reliable from Mainland China without VPN."""
    q = urllib.parse.urlencode({"q": query, "count": str(max(limit * 2, 10))})
    html_text, _ = http_get_text(
        f"https://cn.bing.com/search?{q}",
        timeout=timeout,
        headers={"Accept-Language": "zh-CN,zh;q=0.9"},
    )
    items: List[Dict[str, Any]] = []
    for block in re.findall(r'<li class="b_algo"[^>]*>(.*?)</li>', html_text, re.S):
        hm = re.search(r'<h2[^>]*>.*?<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not hm:
            continue
        href = hm.group(1).strip()
        title = re.sub(r"<[^>]+>", "", hm.group(2)).strip()
        pm = re.search(r"<p[^>]*>(.*?)</p>", block, re.S)
        snippet = re.sub(r"<[^>]+>", "", pm.group(1)).strip() if pm else ""
        if href.startswith("http"):
            items.append(
                make_item(
                    title=title,
                    url=href,
                    text=snippet,
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"via": "bing-cn"},
                )
            )
        if len(items) >= limit:
            break
    if not items:
        raise FetchError(UPSTREAM_BROKEN, "Bing CN returned no parseable search results")
    return items


def ddg_search(query: str, limit: int = 5, *, timeout: float = 15.0) -> List[Dict[str, Any]]:
    """Search via DuckDuckGo HTML endpoint as an additional key-free fallback."""
    q = urllib.parse.urlencode({"q": query})
    html_text, _ = http_get_text(f"https://html.duckduckgo.com/html/?{q}", timeout=timeout)
    items: List[Dict[str, Any]] = []
    for m in re.finditer(
        r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?'
        r'(?:<a[^>]+class="result__snippet"[^>]*>(.*?)</a>)?',
        html_text,
        re.S,
    ):
        href = m.group(1).strip()
        if "uddg=" in href:
            qs = urllib.parse.parse_qs(urllib.parse.urlsplit(href).query)
            href = qs.get("uddg", [href])[0]
        title = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        snippet = re.sub(r"<[^>]+>", "", m.group(3) or "").strip()
        if href.startswith("http"):
            items.append(
                make_item(
                    title=title,
                    url=href,
                    text=snippet,
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"via": "ddg"},
                )
            )
        if len(items) >= limit:
            break
    if not items:
        raise FetchError(UPSTREAM_BROKEN, "DuckDuckGo returned no parseable results")
    return items


def public_site_search(
    query: str,
    domains: Sequence[str],
    limit: int = 5,
    *,
    timeout: float = 20.0,
) -> List[Dict[str, Any]]:
    """Scoped site: search trying Bing CN first (fast in CN), then Exa, then DDG."""
    scope = " OR ".join(f"site:{d}" for d in domains)
    scoped_query = f"{query} ({scope})" if scope else query
    last_err: Optional[FetchError] = None
    for fn in (bing_cn_search, exa_search, ddg_search):
        try:
            items = fn(scoped_query, limit=limit, timeout=timeout)
            if items:
                return items
        except FetchError as err:
            last_err = err
            continue
    raise last_err or FetchError(UPSTREAM_BROKEN, "All public search backends failed")
