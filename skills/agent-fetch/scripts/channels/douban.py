# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Douban (豆瓣) — movie/book/music subject metadata, ratings, reviews & group topics."""

from __future__ import annotations

import html
import json
import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.html_extract import extract_element_by_attr, html_to_markdown
from engine.http_client import host_matches, http_get_text


class DoubanChannel(Channel):
    name = "douban"
    description = "豆瓣电影/读书/小组帖子（免登评分、简介、可见短评与小组正文 + 可选 OpenCLI）"
    region = "cn"
    tier = "hybrid"
    domains = ("douban.com", "movie.douban.com", "book.douban.com", "music.douban.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "read",
            "Read a Douban movie/book subject page or group topic",
            (Param("target", "douban.com URL"),),
            (("douban-direct", "_direct_read"), ("jina", "_jina_read")),
            public_web=("movie.douban.com/subject/", "book.douban.com/subject/", "douban.com/group/topic/"),
        ),
        Action(
            "search",
            "Search Douban movies, books, and group discussions",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("douban-search", "_search"),),
            public_web=("movie.douban.com/subject/", "book.douban.com/subject/", "douban.com/group/topic/"),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "douban.com")

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, "douban.com"):
            raise FetchError(BAD_INPUT, "target must be a douban.com URL")
        raw_html, final_url = http_get_text(
            target,
            timeout=timeout,
            headers={"Referer": "https://www.douban.com/"},
        )

        # Group topic
        if "/group/topic/" in final_url:
            body_html = extract_element_by_attr(raw_html, "class", "topic-richtext") or extract_element_by_attr(
                raw_html, "class", "topic-content"
            )
            title_m = re.search(r"<h1[^>]*>(.*?)</h1>", raw_html, re.S)
            title = re.sub(r"<[^>]+>", "", html.unescape(title_m.group(1))).strip() if title_m else None
            if body_html:
                return [
                    make_item(
                        title=title,
                        url=final_url,
                        text=html_to_markdown(body_html, base_url=final_url, skip_noise=False),
                        completeness=COMPLETENESS_PARTIAL,
                    )
                ]

        # Movie / Book JSON-LD + visible short comments
        ld_data = {}
        for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', raw_html, re.S | re.I):
            try:
                obj = json.loads(html.unescape(m.group(1).strip()))
                if isinstance(obj, dict) and obj.get("name"):
                    ld_data = obj
                    break
            except ValueError:
                continue

        if ld_data:
            rating = (ld_data.get("aggregateRating") or {}).get("ratingValue")
            rcount = (ld_data.get("aggregateRating") or {}).get("ratingCount")
            lines = []
            if rating:
                lines.append(f"评分：{rating} / 10（{rcount or '?'} 人评价）")
            if ld_data.get("datePublished"):
                lines.append(f"发布日期：{ld_data['datePublished']}")
            if ld_data.get("genre"):
                genres = ld_data["genre"] if isinstance(ld_data["genre"], list) else [ld_data["genre"]]
                lines.append("类型：" + " / ".join(str(g) for g in genres))
            if ld_data.get("description"):
                lines.append("\n### 简介\n" + str(ld_data["description"]).strip())

            # Extract visible hot short comments
            short_comments = re.findall(r'<span class="short">(.*?)</span>', raw_html, re.S)
            if short_comments:
                lines.append("\n### 精选短评")
                for c in short_comments[:8]:
                    lines.append("- " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip())

            return [
                make_item(
                    title=str(ld_data.get("name")).strip(),
                    url=final_url,
                    published_at=ld_data.get("datePublished"),
                    text="\n".join(lines).strip(),
                    completeness=COMPLETENESS_FULL,
                    raw={"rating": rating, "rating_count": rcount, "type": ld_data.get("@type")},
                )
            ]

        return [backends.local_read(target, timeout=timeout)]

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]

    def _search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.public_site_search(
            query,
            ("movie.douban.com/subject/", "book.douban.com/subject/", "douban.com/group/topic/"),
            limit=limit,
            timeout=timeout,
        )
