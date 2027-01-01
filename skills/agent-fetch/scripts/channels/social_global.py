# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Global social & career platforms (LinkedIn, Instagram, Facebook) — public-web + OpenCLI."""

from __future__ import annotations

from typing import List

from engine import backends
from engine.core import COMPLETENESS_PARTIAL, Action, Channel, Param
from engine.http_client import host_matches


class LinkedInChannel(Channel):
    name = "linkedin"
    description = "LinkedIn 公开职位/主页搜索与详情（公开网页 + 可选 OpenCLI）"
    region = "global"
    tier = "browser"
    domains = ("linkedin.com",)
    optional_tools = ("opencli",)

    actions = (
        Action(
            "jobs",
            "Search LinkedIn job postings",
            (
                Param("query", "job title or keywords"),
                Param("location", "city or country", required=False, default=""),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_jobs"),),
            public_web=("linkedin.com/jobs/view/",),
        ),
        Action(
            "read",
            "Read a public LinkedIn job or post URL",
            (Param("target", "linkedin.com URL"),),
            (("opencli", "_opencli_read"),),
            public_web=("linkedin.com/jobs/view/", "linkedin.com/posts/"),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "linkedin.com")

    def _opencli_jobs(self, *, query: str, location: str, limit: int, timeout: float) -> List[dict]:
        args = ["jobs", query, "--limit", str(limit)]
        if location:
            args.extend(["--location", location])
        return backends.opencli_to_items(backends.opencli_call("linkedin", args, timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("linkedin", ["read", target], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:1]


class InstagramChannel(Channel):
    name = "instagram"
    description = "Instagram 用户搜索与帖子文字描述（OpenCLI + 公开网页兜底）"
    region = "global"
    tier = "browser"
    domains = ("instagram.com",)
    optional_tools = ("opencli",)

    actions = (
        Action(
            "search",
            "Search Instagram accounts",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("instagram.com/",),
        ),
        Action(
            "read",
            "Read an Instagram profile or post caption",
            (Param("target", "instagram.com URL or handle"),),
            (("opencli", "_opencli_read"),),
            public_web=("instagram.com/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "instagram.com")

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("instagram", ["search", query, "--limit", str(limit)], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("instagram", ["profile", target], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:1]


class FacebookChannel(Channel):
    name = "facebook"
    description = "Facebook 公开主页与搜索（OpenCLI + 公开网页兜底）"
    region = "global"
    tier = "browser"
    domains = ("facebook.com", "fb.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "search",
            "Search Facebook public pages/posts",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("facebook.com/",),
        ),
        Action(
            "read",
            "Read a public Facebook page",
            (Param("target", "facebook.com URL"),),
            (("opencli", "_opencli_read"),),
            public_web=("facebook.com/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "facebook.com", "fb.com")

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("facebook", ["search", query, "--limit", str(limit)], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("facebook", ["profile", target], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:1]
