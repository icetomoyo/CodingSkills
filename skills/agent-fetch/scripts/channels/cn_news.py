# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Chinese tech & finance news: 36Kr (36氪), WallstreetCN (华尔街见闻), Huxiu (虎嗅), ITHome (IT之家), CLS (财联社)."""

from __future__ import annotations

import html
import json
import re
import time
import xml.etree.ElementTree as ET
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_SUMMARY,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.http_client import host_matches, http_get_json, http_get_text


class CnNewsChannel(Channel):
    name = "cn_news"
    description = "国内科技财经实时快讯与深度报道（36氪 / 华尔街见闻 / 虎嗅 / IT之家 / 财联社，免登直连）"
    region = "cn"
    tier = "direct"
    domains = ("36kr.com", "wallstreetcn.com", "huxiu.com", "ithome.com", "cls.cn")

    actions = (
        Action(
            "flash",
            "Real-time Chinese tech & finance newsflashes (36kr | wscn | huxiu | ithome)",
            (
                Param("source", "36kr | wscn | huxiu | ithome", required=False, default="36kr"),
                Param("limit", "max items", required=False, type=int, default=10),
            ),
            (("cn-news-feed", "_flash"),),
            live_test={"source": "36kr", "limit": 3},
        ),
        Action(
            "read",
            "Read a full article from 36Kr, WallstreetCN, Huxiu, ITHome, or CLS",
            (Param("target", "article URL"),),
            (("cn-news-direct", "_direct_read"), ("jina", "_jina_read")),
            public_web=("36kr.com/p/", "wallstreetcn.com/articles/", "huxiu.com/article/", "ithome.com/", "cls.cn/detail/"),
        ),
        Action(
            "search",
            "Search across 36Kr, WallstreetCN, Huxiu, ITHome, and CLS",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("cn-news-search", "_search"),),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _36kr_flash(self, limit: int, timeout: float) -> List[dict]:
        payload = json.dumps({
            "partner_id": "web",
            "timestamp": int(time.time() * 1000),
            "param": {
                "pageSize": min(max(limit, 1), 30),
                "pageEvent": 0,
                "siteId": 1,
                "platformId": 2,
            },
        }).encode("utf-8")
        res = http_get_json(
            "https://gateway.36kr.com/api/mis/nav/newsflash/flow",
            timeout=timeout,
            headers={"Content-Type": "application/json", "Referer": "https://36kr.com/newsflashes"},
            data=payload,
        )
        rows = (res.get("data") or {}).get("itemList") or []
        if not rows:
            raise FetchError(UPSTREAM_BROKEN, "36Kr newsflash API returned empty list")
        items: List[dict] = []
        for r in rows[:limit]:
            m = r.get("templateMaterial") or {}
            iid = m.get("itemId") or r.get("itemId")
            title = (m.get("widgetTitle") or "").strip()
            content = (m.get("widgetContent") or "").strip()
            items.append(
                make_item(
                    title=title or content[:60],
                    url=f"https://36kr.com/newsflashes/{iid}" if iid else "https://36kr.com/newsflashes",
                    author="36氪快讯",
                    published_at=unix_to_iso(m.get("publishTime")),
                    text=content,
                    completeness=COMPLETENESS_FULL,
                    raw={"item_id": iid, "source_url": m.get("sourceUrlRoute")},
                )
            )
        return items

    def _wscn_flash(self, limit: int, timeout: float) -> List[dict]:
        res = http_get_json(
            f"https://api-one-wscn.awtmt.com/apiv1/content/lives?channel=global-channel&limit={min(max(limit, 1), 30)}",
            timeout=timeout,
            headers={"Referer": "https://wallstreetcn.com/live/global"},
        )
        rows = (res.get("data") or {}).get("items") or []
        if not rows:
            raise FetchError(UPSTREAM_BROKEN, "WallstreetCN live API returned empty list")
        items: List[dict] = []
        for r in rows[:limit]:
            lid = r.get("id")
            text = re.sub(r"<[^>]+>", "", html.unescape(r.get("content_text") or r.get("content") or "")).strip()
            title = (r.get("title") or "").strip() or text[:60]
            items.append(
                make_item(
                    title=title,
                    url=r.get("uri") or (f"https://wallstreetcn.com/livenews/{lid}" if lid else "https://wallstreetcn.com/live/global"),
                    author=(r.get("author") or {}).get("display_name") or "华尔街见闻",
                    published_at=unix_to_iso(r.get("display_time")),
                    text=text,
                    completeness=COMPLETENESS_FULL,
                    raw={"id": lid, "score": r.get("score"), "channels": r.get("channels")},
                )
            )
        return items

    def _rss_feed(self, rss_url: str, author_default: str, limit: int, timeout: float) -> List[dict]:
        xml_text, _ = http_get_text(rss_url, timeout=timeout)
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError as exc:
            raise FetchError(UPSTREAM_BROKEN, f"Failed to parse RSS feed {rss_url}: {exc}") from None
        items: List[dict] = []
        for node in root.findall(".//item")[:limit]:
            title = (node.findtext("title") or "").strip()
            link = (node.findtext("link") or "").strip()
            desc = re.sub(r"<[^>]+>", "", html.unescape(node.findtext("description") or "")).strip()
            pub = (node.findtext("pubDate") or "").strip()
            author = (node.findtext("author") or author_default).strip()
            items.append(
                make_item(
                    title=title,
                    url=link,
                    author=author,
                    published_at=pub or None,
                    text=desc[:600],
                    completeness=COMPLETENESS_SUMMARY,
                )
            )
        if not items:
            raise FetchError(UPSTREAM_BROKEN, f"RSS feed returned no items: {rss_url}")
        return items

    def _flash(self, *, source: str, limit: int, timeout: float) -> List[dict]:
        src = source.lower().strip()
        if src == "36kr":
            return self._36kr_flash(limit, timeout)
        if src in ("wscn", "wallstreetcn"):
            return self._wscn_flash(limit, timeout)
        if src == "huxiu":
            return self._rss_feed("https://www.huxiu.com/rss/0.xml", "虎嗅", limit, timeout)
        if src == "ithome":
            return self._rss_feed("https://www.ithome.com/rss/", "IT之家", limit, timeout)
        raise FetchError(BAD_INPUT, "source must be one of: 36kr, wscn, huxiu, ithome")

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        selectors = [
            ("class", "articleDetailContent"),
            ("class", "article__content"),
            ("class", "rich-text"),
            ("id", "paragraph"),
            ("class", "detail-content"),
            ("class", "article-content"),
        ]
        return [backends.local_read(target, timeout=timeout, preferred_selectors=selectors)]

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]

    def _search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.public_site_search(
            query,
            ("36kr.com/p/", "wallstreetcn.com/articles/", "huxiu.com/article/", "ithome.com/", "cls.cn/detail/"),
            limit=limit,
            timeout=timeout,
        )
