# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""XiaoHongShu (小红书) — OpenCLI browser backend with public-web fallback and strict media honesty."""

from __future__ import annotations

from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_PARTIAL,
    Action,
    Channel,
    FetchError,
    Param,
)
from engine.http_client import host_matches


class XiaoHongShuChannel(Channel):
    name = "xiaohongshu"
    description = "小红书笔记搜索、正文与已加载评论（OpenCLI 浏览器主通道 + 公开网页兜底）"
    region = "cn"
    tier = "browser"
    domains = ("xiaohongshu.com", "xhslink.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "search",
            "Search XiaoHongShu notes (OpenCLI preferred; public-web fallback)",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("xiaohongshu.com/explore/", "xiaohongshu.com/discovery/item/"),
        ),
        Action(
            "read",
            "Read a XiaoHongShu note (text description only; does not inspect images/videos)",
            (Param("target", "full note URL (with xsec_token when from search)"),),
            (("opencli", "_opencli_read"),),
            public_web=("xiaohongshu.com/explore/", "xhslink.com/"),
        ),
        Action(
            "comments",
            "Read loaded top-level comments and replies for a note (requires OpenCLI)",
            (
                Param("target", "full note URL"),
                Param("limit", "max top-level comments (1..50)", required=False, type=int, default=20),
            ),
            (("opencli", "_opencli_comments"),),
            timeout=60,
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        rows = backends.opencli_call("xiaohongshu", ["search", query, "--limit", str(limit)], timeout=timeout)
        return backends.opencli_to_items(rows, completeness=COMPLETENESS_PARTIAL)[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, *self.domains):
            raise FetchError(BAD_INPUT, "target must be a xiaohongshu.com or xhslink.com URL")
        rows = backends.opencli_call("xiaohongshu", ["note", target], timeout=timeout)
        items = backends.opencli_to_items(rows, completeness=COMPLETENESS_PARTIAL)[:1]
        for item in items:
            item["url"] = item.get("url") or target
            raw = dict(item.get("raw") or {})
            raw["media_note"] = "Text description only; images and video frames are not analyzed."
            item["raw"] = raw
        return items

    def _opencli_comments(self, *, target: str, limit: int, timeout: float) -> List[dict]:
        if not host_matches(target, "xiaohongshu.com"):
            raise FetchError(BAD_INPUT, "target must be a direct xiaohongshu.com note URL")
        rows = backends.opencli_call(
            "xiaohongshu",
            ["comments", target, "--limit", str(min(max(limit, 1), 50)), "--with-replies", "true"],
            timeout=timeout,
        )
        items = backends.opencli_to_items(rows, completeness=COMPLETENESS_PARTIAL)
        for item in items:
            item["url"] = target
            raw = dict(item.get("raw") or {})
            raw.update(content_scope="loaded_comments", exhaustive=False)
            item["raw"] = raw
        return items
