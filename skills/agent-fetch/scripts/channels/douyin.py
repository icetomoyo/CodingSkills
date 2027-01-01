# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Douyin (抖音) — direct share-link metadata extraction + OpenCLI browser search/read."""

from __future__ import annotations

import json
import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_PARTIAL,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.http_client import host_matches, http_get_text

_ROUTER_DATA_RE = re.compile(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", re.S)


class DouyinChannel(Channel):
    name = "douyin"
    description = "抖音短视频信息与文案（分享页直取元信息 + OpenCLI 浏览器通道）"
    region = "cn"
    tier = "hybrid"
    domains = ("douyin.com", "iesdouyin.com", "v.douyin.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "read",
            "Read metadata and caption of a Douyin video link",
            (Param("target", "douyin.com / v.douyin.com / iesdouyin.com URL"),),
            (("douyin-direct", "_direct_read"), ("opencli", "_opencli_read")),
            public_web=("douyin.com/video/",),
        ),
        Action(
            "search",
            "Search Douyin videos (OpenCLI preferred; public-web fallback)",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("douyin.com/video/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, *self.domains):
            raise FetchError(BAD_INPUT, "target must be a douyin.com / v.douyin.com / iesdouyin.com URL")
        raw_html, final_url = http_get_text(target, timeout=timeout, mobile=True)
        m = _ROUTER_DATA_RE.search(raw_html)
        if m:
            try:
                data = json.loads(m.group(1))
                loader = data.get("loaderData") or {}
                for val in loader.values():
                    if not isinstance(val, dict):
                        continue
                    item_list = (val.get("videoInfoRes") or {}).get("item_list") or []
                    if item_list:
                        v = item_list[0]
                        author = (v.get("author") or {}).get("nickname")
                        stat = v.get("statistics") or {}
                        desc = v.get("desc") or ""
                        return [
                            make_item(
                                title=desc[:80] or "抖音视频",
                                url=final_url,
                                author=author,
                                published_at=unix_to_iso(v.get("create_time")),
                                text=desc,
                                completeness=COMPLETENESS_PARTIAL,
                                raw={
                                    "aweme_id": v.get("aweme_id"),
                                    "digg_count": stat.get("digg_count"),
                                    "comment_count": stat.get("comment_count"),
                                    "share_count": stat.get("share_count"),
                                    "note": "Video caption & stats only; video frames/audio not analyzed.",
                                },
                            )
                        ]
            except ValueError:
                pass
        raise FetchError(UPSTREAM_BROKEN, "Could not extract Douyin _ROUTER_DATA; try OpenCLI or public-web")

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("douyin", ["video", target], timeout=timeout))[:1]

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("douyin", ["search", query, "--limit", str(limit)], timeout=timeout)
        )[:limit]
