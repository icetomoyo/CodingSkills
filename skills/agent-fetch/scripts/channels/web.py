# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Universal web channel — domestic-friendly local-first reader + multi-engine search."""

from __future__ import annotations

from typing import List

from engine import backends
from engine.core import Action, Channel, Param


class WebChannel(Channel):
    name = "web"
    description = "通用网页搜索与阅读（本地直连正文清洗优先，Jina/Exa 兜底）"
    region = "universal"
    tier = "direct"

    actions = (
        Action(
            "read",
            "Read any public web page as clean Markdown",
            (Param("target", "public http(s) URL"),),
            (
                ("local", "_local_read"),
                ("jina", "_jina_read"),
                ("exa", "_exa_read"),
            ),
            live_test={"target": "https://example.com"},
        ),
        Action(
            "search",
            "Search the web (Bing CN -> Exa -> DuckDuckGo fallback)",
            (
                Param("query", "search query"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (
                ("bing-cn", "_bing_search"),
                ("exa", "_exa_search"),
                ("ddg", "_ddg_search"),
            ),
            live_test={"query": "Python official site", "limit": 2},
        ),
    )

    def can_handle(self, url: str) -> bool:
        return True

    def _local_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.local_read(target, timeout=timeout)]

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]

    def _exa_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.exa_read(target, timeout=timeout)]

    def _bing_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.bing_cn_search(query, limit=limit, timeout=timeout)

    def _exa_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.exa_search(query, limit=limit, timeout=timeout)

    def _ddg_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.ddg_search(query, limit=limit, timeout=timeout)
