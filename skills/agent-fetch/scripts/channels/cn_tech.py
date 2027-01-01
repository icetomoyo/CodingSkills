# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Chinese tech & digital blogs: CSDN, Cnblogs (博客园), SegmentFault (思否), Sspai (少数派)."""

from __future__ import annotations

import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_SUMMARY,
    NOT_FOUND,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.html_extract import html_to_markdown
from engine.http_client import host_matches, http_get_json

_SSPAI_ID_RE = re.compile(r"sspai\.com/post/(\d+)")


class CnTechChannel(Channel):
    name = "cn_tech"
    description = "中文技术与数字生活博客（CSDN / 博客园 / 思否 SegmentFault / 少数派 sspai，去广告纯净正文）"
    region = "cn"
    tier = "direct"
    domains = ("csdn.net", "cnblogs.com", "segmentfault.com", "sspai.com")

    actions = (
        Action(
            "read",
            "Read an article from CSDN, Cnblogs, SegmentFault, or Sspai with ad/chrome stripping",
            (Param("target", "article URL from csdn.net / cnblogs.com / segmentfault.com / sspai.com"),),
            (("cn-tech-direct", "_direct_read"), ("jina", "_jina_read")),
            public_web=("blog.csdn.net", "cnblogs.com", "segmentfault.com/a/", "sspai.com/post/"),
        ),
        Action(
            "search",
            "Search across CSDN, Cnblogs, SegmentFault, and Sspai",
            (
                Param("query", "search keywords"),
                Param("site", "optional filter: csdn | cnblogs | segmentfault | sspai | all", required=False, default="all"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("cn-tech-search", "_search"),),
        ),
        Action(
            "sspai_hot",
            "Latest featured articles from Sspai (少数派)",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("sspai-api", "_sspai_hot"),),
            live_test={"limit": 3},
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _read_sspai(self, url: str, timeout: float) -> List[dict]:
        m = _SSPAI_ID_RE.search(url)
        if not m:
            return [backends.local_read(url, timeout=timeout, preferred_selectors=[("class", "article__content")])]
        pid = m.group(1)
        res = http_get_json(
            f"https://sspai.com/api/v1/article/info/get?id={pid}&view=second&support_webp=true",
            timeout=timeout,
            headers={"Referer": url},
        )
        data = res.get("data") or {}
        body = data.get("body") or ""
        if not body:
            raise FetchError(NOT_FOUND, f"Sspai article {pid} body unavailable")
        author = (data.get("author") or {}).get("nickname")
        return [
            make_item(
                title=data.get("title"),
                url=f"https://sspai.com/post/{pid}",
                author=author,
                published_at=unix_to_iso(data.get("released_time")),
                text=html_to_markdown(body, base_url=url, skip_noise=False),
                completeness=COMPLETENESS_FULL,
                raw={"like_count": data.get("like_count"), "comment_count": data.get("comment_count")},
            )
        ]

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if host_matches(target, "sspai.com"):
            return self._read_sspai(target, timeout)
        if host_matches(target, "csdn.net"):
            return [
                backends.local_read(
                    target,
                    timeout=timeout,
                    preferred_selectors=[("id", "content_views"), ("id", "article_content")],
                )
            ]
        if host_matches(target, "cnblogs.com"):
            return [
                backends.local_read(
                    target,
                    timeout=timeout,
                    preferred_selectors=[("id", "cnblogs_post_body"), ("class", "postBody")],
                )
            ]
        if host_matches(target, "segmentfault.com"):
            return [
                backends.local_read(
                    target,
                    timeout=timeout,
                    preferred_selectors=[("class", "article-content"), ("class", "article")],
                )
            ]
        raise FetchError(BAD_INPUT, "target must belong to csdn.net, cnblogs.com, segmentfault.com, or sspai.com")

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]

    def _search(self, *, query: str, site: str, limit: int, timeout: float) -> List[dict]:
        mapping = {
            "csdn": ("blog.csdn.net",),
            "cnblogs": ("cnblogs.com",),
            "segmentfault": ("segmentfault.com/a/",),
            "sspai": ("sspai.com/post/",),
            "all": ("blog.csdn.net", "cnblogs.com", "segmentfault.com/a/", "sspai.com/post/"),
        }
        scopes = mapping.get(site.lower())
        if not scopes:
            raise FetchError(BAD_INPUT, "site must be one of: csdn, cnblogs, segmentfault, sspai, all")
        return backends.public_site_search(query, scopes, limit=limit, timeout=timeout)

    def _sspai_hot(self, *, limit: int, timeout: float) -> List[dict]:
        res = http_get_json(
            f"https://sspai.com/api/v1/article/index/page/get?limit={min(max(limit, 1), 20)}&offset=0&created_at=0",
            timeout=timeout,
            headers={"Referer": "https://sspai.com/"},
        )
        rows = res.get("data") or []
        items: List[dict] = []
        for r in rows[:limit]:
            pid = r.get("id")
            items.append(
                make_item(
                    title=r.get("title"),
                    url=f"https://sspai.com/post/{pid}" if pid else None,
                    author=(r.get("author") or {}).get("nickname"),
                    published_at=unix_to_iso(r.get("released_time")),
                    text=r.get("summary"),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"like_count": r.get("like_count"), "comment_count": r.get("comment_count")},
                )
            )
        return items
