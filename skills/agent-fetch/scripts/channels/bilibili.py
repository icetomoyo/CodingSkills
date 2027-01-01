# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Bilibili (B站) — public API for video info/hot/comments + optional bili-cli/OpenCLI for search & subtitles."""

from __future__ import annotations

import json
import re
import urllib.request
from typing import Any, List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    COMPLETENESS_SUMMARY,
    NEED_LOGIN,
    NOT_FOUND,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.http_client import DESKTOP_UA, host_matches, http_get_json

_BV_RE = re.compile(r"BV[0-9A-Za-z]{10}")
_BILI_HEADERS = {"Referer": "https://www.bilibili.com/", "Origin": "https://www.bilibili.com"}


def _resolve_bvid(target: str, timeout: float) -> str:
    t = str(target).strip()
    m = _BV_RE.search(t)
    if m:
        return m.group(0)
    url = t if "://" in t else f"https://{t}"
    if host_matches(url, "b23.tv"):
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": DESKTOP_UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            m = _BV_RE.search(resp.geturl())
            if m:
                return m.group(0)
    raise FetchError(BAD_INPUT, "target must be a BV id or bilibili.com / b23.tv video link")


def _bili_api(path: str, timeout: float) -> Any:
    res = http_get_json(f"https://api.bilibili.com{path}", timeout=timeout, headers=_BILI_HEADERS)
    code = res.get("code")
    if code == -404:
        raise FetchError(NOT_FOUND, "Bilibili video or resource not found")
    if code != 0:
        raise FetchError(UPSTREAM_BROKEN, f"Bilibili API code {code}: {res.get('message')}")
    return res.get("data") or {}


def _bili_cli_json(args: List[str], timeout: float) -> Any:
    code, out, err = backends.run_cli(["bili", *args, "--json"], timeout=timeout)
    raw = out if "{" in out else err
    if "{" not in raw:
        raise FetchError(UPSTREAM_BROKEN, raw.strip()[:300] or f"bili exited {code}")
    payload = json.loads(raw[raw.index("{"):])
    if not payload.get("ok"):
        e = payload.get("error") or {}
        ecode = str(e.get("code", "")).lower()
        msg = str(e.get("message", "bili-cli failed"))
        if any(w in ecode for w in ("login", "auth", "credential")):
            raise FetchError(NEED_LOGIN, msg, hint="Run `bili login` (QR scan) to access Bilibili subtitles.")
        if ecode == "not_found":
            raise FetchError(NOT_FOUND, msg)
        raise FetchError(UPSTREAM_BROKEN, msg)
    return payload.get("data") or {}


class BilibiliChannel(Channel):
    name = "bilibili"
    description = "B站视频详情、热门、精选评论（免登公开 API）与搜索/字幕（bili-cli / OpenCLI）"
    region = "cn"
    tier = "direct"
    domains = ("bilibili.com", "b23.tv")
    optional_tools = ("bili", "opencli")

    actions = (
        Action(
            "read",
            "Read Bilibili video info, description, and stats",
            (Param("target", "BV id or video URL"),),
            (("bilibili-api", "_api_read"), ("bili-cli", "_cli_read")),
            live_test={"target": "BV1xx411c7mD"},
        ),
        Action(
            "hot",
            "Trending Bilibili videos",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("bilibili-api", "_api_hot"), ("bili-cli", "_cli_hot")),
            live_test={"limit": 3},
        ),
        Action(
            "comments",
            "Top public comments for a Bilibili video",
            (
                Param("target", "BV id or video URL"),
                Param("limit", "max top-level comments", required=False, type=int, default=15),
            ),
            (("bilibili-api", "_api_comments"),),
        ),
        Action(
            "search",
            "Search Bilibili videos",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("bili-cli", "_cli_search"), ("opencli", "_opencli_search")),
            public_web=("bilibili.com/video/",),
        ),
        Action(
            "subtitle",
            "Fetch video subtitle text (requires bili-cli login or OpenCLI)",
            (Param("target", "BV id or video URL"),),
            (("bili-cli", "_cli_subtitle"), ("opencli", "_opencli_subtitle")),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "bilibili.com", "b23.tv")

    def _api_read(self, *, target: str, timeout: float) -> List[dict]:
        bvid = _resolve_bvid(target, timeout)
        v = _bili_api(f"/x/web-interface/view?bvid={bvid}", timeout)
        stat = v.get("stat") or {}
        return [
            make_item(
                title=v.get("title"),
                url=f"https://www.bilibili.com/video/{bvid}",
                author=(v.get("owner") or {}).get("name"),
                published_at=unix_to_iso(v.get("pubdate")),
                text=v.get("desc") or "",
                completeness=COMPLETENESS_FULL,
                raw={
                    "bvid": bvid,
                    "aid": v.get("aid"),
                    "duration": v.get("duration"),
                    "tname": v.get("tname"),
                    "view": stat.get("view"),
                    "like": stat.get("like"),
                    "coin": stat.get("coin"),
                    "favorite": stat.get("favorite"),
                    "reply": stat.get("reply"),
                },
            )
        ]

    def _api_hot(self, *, limit: int, timeout: float) -> List[dict]:
        data = _bili_api(f"/x/web-interface/popular?ps={min(max(limit, 1), 20)}&pn=1", timeout)
        items: List[dict] = []
        for v in (data.get("list") or [])[:limit]:
            bvid = v.get("bvid")
            items.append(
                make_item(
                    title=v.get("title"),
                    url=f"https://www.bilibili.com/video/{bvid}" if bvid else None,
                    author=(v.get("owner") or {}).get("name"),
                    published_at=unix_to_iso(v.get("pubdate")),
                    text=v.get("desc") or "",
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"bvid": bvid, "tname": v.get("tname"), "stat": v.get("stat")},
                )
            )
        return items

    def _api_comments(self, *, target: str, limit: int, timeout: float) -> List[dict]:
        bvid = _resolve_bvid(target, timeout)
        v = _bili_api(f"/x/web-interface/view?bvid={bvid}", timeout / 2)
        aid = v.get("aid")
        if not aid:
            raise FetchError(NOT_FOUND, f"Could not resolve aid for {bvid}")
        data = _bili_api(f"/x/v2/reply/main?type=1&oid={aid}&mode=3&ps={min(max(limit, 1), 20)}", timeout / 2)
        replies = data.get("replies") or []
        items: List[dict] = []
        for r in replies[:limit]:
            member = r.get("member") or {}
            msg = (r.get("content") or {}).get("message") or ""
            sub_lines = []
            for sr in (r.get("replies") or [])[:3]:
                swho = (sr.get("member") or {}).get("uname") or ""
                smsg = (sr.get("content") or {}).get("message") or ""
                sub_lines.append(f"  - @{swho}: {smsg}")
            full_text = msg + ("\n" + "\n".join(sub_lines) if sub_lines else "")
            items.append(
                make_item(
                    title=v.get("title"),
                    url=f"https://www.bilibili.com/video/{bvid}",
                    author=member.get("uname"),
                    published_at=unix_to_iso(r.get("ctime")),
                    text=full_text,
                    completeness=COMPLETENESS_PARTIAL,
                    raw={"like": r.get("like"), "rpid": r.get("rpid")},
                )
            )
        if not items:
            raise FetchError(NOT_FOUND, "No public comments returned for this video")
        return items

    def _cli_read(self, *, target: str, timeout: float) -> List[dict]:
        bvid = _resolve_bvid(target, timeout)
        data = _bili_cli_json(["video", bvid], timeout)
        v = data.get("video") or {}
        return [
            make_item(
                title=v.get("title"),
                url=f"https://www.bilibili.com/video/{bvid}",
                author=(v.get("owner") or {}).get("name") or v.get("author"),
                text=v.get("description"),
                completeness=COMPLETENESS_FULL,
                raw=v,
            )
        ]

    def _cli_hot(self, *, limit: int, timeout: float) -> List[dict]:
        data = _bili_cli_json(["hot", "-n", str(limit)], timeout)
        return [
            make_item(
                title=v.get("title"),
                url=v.get("url") or (f"https://www.bilibili.com/video/{v['bvid']}" if v.get("bvid") else None),
                author=(v.get("owner") or {}).get("name") or v.get("author"),
                text=v.get("description"),
                completeness=COMPLETENESS_SUMMARY,
                raw=v,
            )
            for v in (data.get("items") or [])[:limit]
        ]

    def _cli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        data = _bili_cli_json(["search", query, "--type", "video", "-n", str(limit)], timeout)
        rows = data if isinstance(data, list) else (data.get("items") or [])
        return [
            make_item(
                title=v.get("title"),
                url=v.get("url") or (f"https://www.bilibili.com/video/{v['bvid']}" if v.get("bvid") else None),
                author=(v.get("owner") or {}).get("name") or v.get("author"),
                text=v.get("description"),
                completeness=COMPLETENESS_SUMMARY,
                raw=v,
            )
            for v in rows[:limit]
        ]

    def _cli_subtitle(self, *, target: str, timeout: float) -> List[dict]:
        bvid = _resolve_bvid(target, timeout)
        data = _bili_cli_json(["video", bvid, "--subtitle"], timeout)
        sub = data.get("subtitle") or {}
        if not sub.get("available"):
            raise FetchError(NOT_FOUND, "No subtitle available (or Bilibili login needed via `bili login`)")
        text = sub.get("text") or "\n".join(i.get("content", "") for i in sub.get("items") or [])
        v = data.get("video") or {}
        return [make_item(title=v.get("title"), url=f"https://www.bilibili.com/video/{bvid}", text=text, completeness=COMPLETENESS_FULL)]

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("bilibili", ["search", query, "--limit", str(limit)], timeout=timeout)
        )[:limit]

    def _opencli_subtitle(self, *, target: str, timeout: float) -> List[dict]:
        bvid = _resolve_bvid(target, timeout)
        return backends.opencli_to_items(backends.opencli_call("bilibili", ["subtitle", bvid], timeout=timeout))[:1]
