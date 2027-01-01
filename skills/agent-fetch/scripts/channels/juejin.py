# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Juejin (稀土掘金) — official public JSON APIs for search, full Markdown article read, and hot feed."""

from __future__ import annotations

import json
import re
from typing import List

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
    unix_to_iso,
)
from engine.html_extract import html_to_markdown
from engine.http_client import host_matches, http_get_json

_POST_ID_RE = re.compile(r"juejin\.cn/(?:post|spost)/(\d+)")
_JUEJIN_HEADERS = {
    "Content-Type": "application/json",
    "Origin": "https://juejin.cn",
    "Referer": "https://juejin.cn/",
}


def _extract_article_id(target: str) -> str:
    t = str(target).strip()
    if t.isdigit():
        return t
    m = _POST_ID_RE.search(t)
    if m:
        return m.group(1)
    raise FetchError(BAD_INPUT, "target must be a juejin.cn/post/<id> URL or numeric article ID")


class JuejinChannel(Channel):
    name = "juejin"
    description = "稀土掘金技术文章（官方公开 JSON API 免登搜索、读完整 Markdown 正文与热榜）"
    region = "cn"
    tier = "direct"
    domains = ("juejin.cn",)

    actions = (
        Action(
            "search",
            "Search Juejin technical articles",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("juejin-api", "_api_search"),),
            live_test={"query": "Python", "limit": 2},
            public_web=("juejin.cn/post/",),
        ),
        Action(
            "read",
            "Read full Markdown body of a Juejin article",
            (Param("target", "juejin.cn/post/<id> URL or article ID"),),
            (("juejin-api", "_api_read"), ("juejin-html", "_html_read")),
            public_web=("juejin.cn/post/",),
        ),
        Action(
            "hot",
            "Trending recommended articles on Juejin",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("juejin-api", "_api_hot"),),
            live_test={"limit": 3},
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "juejin.cn")

    def _api_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        payload = json.dumps({
            "key_word": query,
            "id_type": 2,
            "cursor": "0",
            "limit": min(max(limit, 1), 20),
            "search_type": 0,
            "sort_type": 0,
            "version": 1,
        }).encode("utf-8")
        res = http_get_json(
            "https://api.juejin.cn/search_api/v1/search",
            timeout=timeout,
            headers=_JUEJIN_HEADERS,
            data=payload,
        )
        if res.get("err_no") != 0:
            raise FetchError(UPSTREAM_BROKEN, f"Juejin search error: {res.get('err_msg')}")
        items: List[dict] = []
        for entry in (res.get("data") or []):
            model = entry.get("result_model") or {}
            info = model.get("article_info") or {}
            aid = info.get("article_id") or model.get("article_id")
            if not aid:
                continue
            author = (model.get("author_user_info") or {}).get("user_name")
            items.append(
                make_item(
                    title=info.get("title"),
                    url=f"https://juejin.cn/post/{aid}",
                    author=author,
                    published_at=unix_to_iso(int(info["ctime"])) if str(info.get("ctime", "")).isdigit() else None,
                    text=info.get("brief_content"),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={
                        "article_id": aid,
                        "digg_count": info.get("digg_count"),
                        "view_count": info.get("view_count"),
                        "comment_count": info.get("comment_count"),
                    },
                )
            )
            if len(items) >= limit:
                break
        if not items:
            raise FetchError(NOT_FOUND, f"No Juejin articles found for '{query}'")
        return items

    def _api_read(self, *, target: str, timeout: float) -> List[dict]:
        aid = _extract_article_id(target)
        payload = json.dumps({"article_id": aid, "need_theme": False}).encode("utf-8")
        res = http_get_json(
            "https://api.juejin.cn/content_api/v1/article/detail?aid=2608&spider=0",
            timeout=timeout,
            headers=_JUEJIN_HEADERS,
            data=payload,
        )
        if res.get("err_no") != 0 or not res.get("data"):
            raise FetchError(UPSTREAM_BROKEN, f"Juejin detail API error: {res.get('err_msg')}")
        data = res["data"]
        info = data.get("article_info") or {}
        author = (data.get("author_user_info") or {}).get("user_name")
        md = (info.get("mark_content") or "").strip()
        if not md and info.get("content"):
            md = html_to_markdown(info["content"], base_url=f"https://juejin.cn/post/{aid}", skip_noise=False)
        return [
            make_item(
                title=info.get("title"),
                url=f"https://juejin.cn/post/{aid}",
                author=author,
                published_at=unix_to_iso(int(info["ctime"])) if str(info.get("ctime", "")).isdigit() else None,
                text=md or info.get("brief_content"),
                completeness=COMPLETENESS_FULL if md else COMPLETENESS_SUMMARY,
                raw={
                    "article_id": aid,
                    "digg_count": info.get("digg_count"),
                    "view_count": info.get("view_count"),
                    "comment_count": info.get("comment_count"),
                    "tags": [t.get("tag_name") for t in (data.get("tags") or []) if isinstance(t, dict)],
                },
            )
        ]

    def _html_read(self, *, target: str, timeout: float) -> List[dict]:
        from engine import backends

        aid = _extract_article_id(target)
        url = f"https://juejin.cn/post/{aid}"
        return [
            backends.local_read(
                url,
                timeout=timeout,
                preferred_selectors=[("class", "markdown-body"), ("id", "article-root")],
            )
        ]

    def _api_hot(self, *, limit: int, timeout: float) -> List[dict]:
        payload = json.dumps({
            "id_type": 2,
            "client_type": 2608,
            "sort_type": 200,
            "cursor": "0",
            "limit": min(max(limit, 1), 20),
        }).encode("utf-8")
        res = http_get_json(
            "https://api.juejin.cn/recommend_api/v1/article/recommend_all_feed",
            timeout=timeout,
            headers=_JUEJIN_HEADERS,
            data=payload,
        )
        if res.get("err_no") != 0:
            raise FetchError(UPSTREAM_BROKEN, f"Juejin feed error: {res.get('err_msg')}")
        items: List[dict] = []
        for entry in (res.get("data") or []):
            item_info = entry.get("item_info") or {}
            info = item_info.get("article_info") or {}
            aid = info.get("article_id")
            if not aid:
                continue
            author = (item_info.get("author_user_info") or {}).get("user_name")
            items.append(
                make_item(
                    title=info.get("title"),
                    url=f"https://juejin.cn/post/{aid}",
                    author=author,
                    published_at=unix_to_iso(int(info["ctime"])) if str(info.get("ctime", "")).isdigit() else None,
                    text=info.get("brief_content"),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"article_id": aid, "digg_count": info.get("digg_count"), "view_count": info.get("view_count")},
                )
            )
            if len(items) >= limit:
                break
        return items
