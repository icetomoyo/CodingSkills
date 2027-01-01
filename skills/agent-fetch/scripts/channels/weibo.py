# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Weibo (微博) — hot search, single post & search via m.weibo.cn API + optional OpenCLI."""

from __future__ import annotations

import html
import re
import urllib.parse
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_SUMMARY,
    NOT_FOUND,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.http_client import host_matches, http_get_json

_STATUS_ID_RE = re.compile(r"(?:weibo\.com/\d+/|m\.weibo\.cn/(?:detail|status)/)([A-Za-z0-9]+)")
_WEIBO_HEADERS = {
    "Referer": "https://m.weibo.cn/",
    "X-Requested-With": "XMLHttpRequest",
}


def _strip_weibo_html(text: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", text or "", flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


class WeiboChannel(Channel):
    name = "weibo"
    description = "微博热搜、单条微博正文与搜索（移动端公开 API + 可选 OpenCLI）"
    region = "cn"
    tier = "hybrid"
    domains = ("weibo.com", "m.weibo.cn", "s.weibo.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "hot",
            "Weibo real-time hot search rankings",
            (Param("limit", "max items", required=False, type=int, default=15),),
            (("weibo-ajax", "_api_hot"), ("weibo-mobile", "_mobile_hot"), ("opencli", "_opencli_hot")),
            live_test={"limit": 3},
        ),
        Action(
            "read",
            "Read a single Weibo post by URL or mid/bid",
            (Param("target", "weibo.com / m.weibo.cn post URL or id"),),
            (("weibo-mobile", "_mobile_read"), ("opencli", "_opencli_read")),
            public_web=("weibo.com/", "m.weibo.cn/"),
        ),
        Action(
            "search",
            "Search Weibo posts",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("weibo-mobile", "_mobile_search"), ("opencli", "_opencli_search")),
            public_web=("weibo.com/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "weibo.com", "m.weibo.cn")

    def _api_hot(self, *, limit: int, timeout: float) -> List[dict]:
        res = http_get_json(
            "https://weibo.com/ajax/side/hotSearch",
            timeout=timeout,
            headers={"Referer": "https://weibo.com/"},
        )
        rows = (res.get("data") or {}).get("realtime") or []
        if not rows:
            raise FetchError(UPSTREAM_BROKEN, "Weibo ajax hotSearch returned empty list")
        items: List[dict] = []
        for idx, r in enumerate(rows[:limit], 1):
            word = r.get("word") or r.get("note") or ""
            if not word:
                continue
            raw_heat = r.get("num") or r.get("raw_hot")
            label = r.get("label_name") or ""
            q = urllib.parse.quote(f"#{word}#")
            items.append(
                make_item(
                    title=f"{idx}. {word}",
                    url=f"https://s.weibo.com/weibo?q={q}",
                    text=f"热度 {raw_heat or '-'} {label}".strip(),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"rank": idx, "hot": raw_heat, "category": r.get("category"), "label": label},
                )
            )
        return items

    def _mobile_hot(self, *, limit: int, timeout: float) -> List[dict]:
        res = http_get_json(
            "https://m.weibo.cn/api/container/getIndex?containerid=106003type%3D25%26t%3D3%26disable_hot%3D1%26filter_type%3Drealtimehot",
            timeout=timeout,
            headers=_WEIBO_HEADERS,
            mobile=True,
        )
        cards = (res.get("data") or {}).get("cards") or []
        group = cards[0].get("card_group") if cards else []
        items: List[dict] = []
        for c in (group or [])[:limit]:
            desc = c.get("desc")
            if not desc:
                continue
            items.append(
                make_item(
                    title=desc,
                    url=c.get("scheme") or f"https://s.weibo.com/weibo?q={urllib.parse.quote(desc)}",
                    text=str(c.get("desc_extr") or ""),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"hot": c.get("desc_extr")},
                )
            )
        if not items:
            raise FetchError(UPSTREAM_BROKEN, "m.weibo.cn hot API returned no items")
        return items

    def _mobile_read(self, *, target: str, timeout: float) -> List[dict]:
        t = str(target).strip()
        m = _STATUS_ID_RE.search(t)
        sid = m.group(1) if m else (t if re.fullmatch(r"[A-Za-z0-9]{6,20}", t) else None)
        if not sid:
            raise FetchError(BAD_INPUT, "target must be a weibo.com / m.weibo.cn status URL or ID")
        res = http_get_json(
            f"https://m.weibo.cn/statuses/show?id={sid}",
            timeout=timeout,
            headers=_WEIBO_HEADERS,
            mobile=True,
        )
        if res.get("ok") != 1 or not res.get("data"):
            raise FetchError(NOT_FOUND, f"Weibo status {sid} not found or requires login")
        d = res["data"]
        user = d.get("user") or {}
        long_text = (d.get("longText") or {}).get("longTextContent")
        body = _strip_weibo_html(long_text or d.get("text") or "")
        return [
            make_item(
                title=(body[:60] + "…") if len(body) > 60 else body,
                url=f"https://m.weibo.cn/detail/{d.get('id') or sid}",
                author=user.get("screen_name"),
                published_at=d.get("created_at"),
                text=body,
                completeness=COMPLETENESS_FULL,
                raw={
                    "reposts": d.get("reposts_count"),
                    "comments": d.get("comments_count"),
                    "likes": d.get("attitudes_count"),
                },
            )
        ]

    def _mobile_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        cid = urllib.parse.quote(f"100103type=1&q={query}")
        res = http_get_json(
            f"https://m.weibo.cn/api/container/getIndex?containerid={cid}&page_type=searchall",
            timeout=timeout,
            headers=_WEIBO_HEADERS,
            mobile=True,
        )
        items: List[dict] = []
        for card in (res.get("data") or {}).get("cards") or []:
            sub_cards = card.get("card_group") or [card]
            for sc in sub_cards:
                mblog = sc.get("mblog")
                if not isinstance(mblog, dict):
                    continue
                body = _strip_weibo_html(mblog.get("text") or "")
                user = mblog.get("user") or {}
                mid = mblog.get("id")
                items.append(
                    make_item(
                        title=(body[:60] + "…") if len(body) > 60 else body,
                        url=f"https://m.weibo.cn/detail/{mid}" if mid else None,
                        author=user.get("screen_name"),
                        published_at=mblog.get("created_at"),
                        text=body,
                        completeness=COMPLETENESS_SUMMARY,
                        raw={"likes": mblog.get("attitudes_count"), "comments": mblog.get("comments_count")},
                    )
                )
                if len(items) >= limit:
                    return items
        if not items:
            raise FetchError(UPSTREAM_BROKEN, "m.weibo.cn search returned no posts")
        return items

    def _opencli_hot(self, *, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("weibo", ["hot", "--limit", str(limit)], timeout=timeout))[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("weibo", ["read", target], timeout=timeout))[:1]

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("weibo", ["search", query, "--limit", str(limit)], timeout=timeout)
        )[:limit]
