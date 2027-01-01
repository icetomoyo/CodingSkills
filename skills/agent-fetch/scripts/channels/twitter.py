# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Twitter / X — zero-login single tweet reader via FxTwitter API + OpenCLI for search/profile/threads."""

from __future__ import annotations

import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    NOT_FOUND,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.http_client import host_matches, http_get_json

_TWEET_RE = re.compile(r"(?:twitter\.com|x\.com)/([A-Za-z0-9_]+)/status/(\d+)")


class TwitterChannel(Channel):
    name = "twitter"
    description = "Twitter / X 单条推文免登直读（FxTwitter 公开 API）与搜索/主页/推文串（OpenCLI）"
    region = "global"
    tier = "hybrid"
    domains = ("x.com", "twitter.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "read",
            "Read a tweet by URL (no login via FxTwitter API; OpenCLI fallback)",
            (Param("target", "https://x.com/<user>/status/<id>"),),
            (("fxtwitter", "_fx_read"), ("opencli", "_opencli_read")),
            public_web=("x.com/", "twitter.com/"),
        ),
        Action(
            "search",
            "Search tweets (OpenCLI preferred; public-web fallback)",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("x.com/", "twitter.com/"),
        ),
        Action(
            "profile",
            "Read a user's X/Twitter profile (OpenCLI)",
            (Param("handle", "username without @"),),
            (("opencli", "_opencli_profile"),),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "x.com", "twitter.com")

    def _fx_read(self, *, target: str, timeout: float) -> List[dict]:
        m = _TWEET_RE.search(str(target))
        if not m:
            raise FetchError(BAD_INPUT, "target must be an x.com/<user>/status/<id> URL")
        user, tid = m.groups()
        data = http_get_json(f"https://api.fxtwitter.com/{user}/status/{tid}", timeout=timeout)
        tweet = data.get("tweet")
        if not isinstance(tweet, dict):
            raise FetchError(NOT_FOUND, f"Tweet {tid} not found")
        author_obj = tweet.get("author") or {}
        text = tweet.get("text") or ""
        article = tweet.get("article")
        if isinstance(article, dict) and article.get("title"):
            text = f"# {article['title']}\n\n{article.get('preview_text') or text}"
        return [
            make_item(
                title=f"@{author_obj.get('screen_name') or user}: {text[:60]}",
                url=tweet.get("url") or f"https://x.com/{user}/status/{tid}",
                author=author_obj.get("name") or user,
                published_at=tweet.get("created_at"),
                text=text,
                completeness=COMPLETENESS_FULL,
                raw={
                    "likes": tweet.get("likes"),
                    "retweets": tweet.get("retweets"),
                    "replies": tweet.get("replies"),
                    "views": tweet.get("views"),
                },
            )
        ]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("twitter", ["thread", target], timeout=timeout),
            completeness=COMPLETENESS_PARTIAL,
        )

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("twitter", ["search", query, "--limit", str(limit)], timeout=timeout),
            completeness=COMPLETENESS_PARTIAL,
        )[:limit]

    def _opencli_profile(self, *, handle: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("twitter", ["profile", handle.lstrip("@")], timeout=timeout),
            completeness=COMPLETENESS_PARTIAL,
        )[:1]
