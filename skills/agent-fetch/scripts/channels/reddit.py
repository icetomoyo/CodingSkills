# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Reddit — public JSON endpoints for posts/comments/subreddits + optional OpenCLI browser backend."""

from __future__ import annotations

import urllib.parse
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    COMPLETENESS_SUMMARY,
    NOT_FOUND,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.http_client import host_matches, http_get_json

_REDDIT_HEADERS = {"User-Agent": "agent-fetch:v1.0 (read-only research tool)"}


class RedditChannel(Channel):
    name = "reddit"
    description = "Reddit 帖子、评论与版块（公开 .json 接口优先 + 可选 OpenCLI 浏览器通道）"
    region = "global"
    tier = "hybrid"
    domains = ("reddit.com", "redd.it", "old.reddit.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "read",
            "Read a Reddit post and top comments",
            (Param("target", "reddit.com post URL"),),
            (("reddit-json", "_json_read"), ("opencli", "_opencli_read")),
            public_web=("reddit.com/r/",),
        ),
        Action(
            "subreddit",
            "List hot posts in a subreddit",
            (
                Param("name", "subreddit name without r/, e.g. python"),
                Param("limit", "max posts", required=False, type=int, default=10),
            ),
            (("reddit-json", "_json_subreddit"), ("opencli", "_opencli_subreddit")),
        ),
        Action(
            "search",
            "Search Reddit posts",
            (
                Param("query", "search query"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("reddit-json", "_json_search"), ("opencli", "_opencli_search")),
            public_web=("reddit.com/r/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _json_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, *self.domains):
            raise FetchError(BAD_INPUT, "target must be a reddit.com URL")
        clean = target.split("?")[0].rstrip("/")
        json_url = clean if clean.endswith(".json") else clean + ".json"
        data = http_get_json(json_url + "?limit=30&raw_json=1", timeout=timeout, headers=_REDDIT_HEADERS)
        if not isinstance(data, list) or not data:
            raise FetchError(NOT_FOUND, "Unexpected Reddit JSON payload")
        post_children = ((data[0].get("data") or {}).get("children")) or []
        if not post_children:
            raise FetchError(NOT_FOUND, "Reddit post not found")
        post = post_children[0].get("data") or {}
        lines = [post.get("selftext") or post.get("url") or ""]
        if len(data) > 1:
            comments = ((data[1].get("data") or {}).get("children")) or []
            if comments:
                lines.append("\n### Top Comments")
                for c in comments[:20]:
                    cd = c.get("data") or {}
                    body = cd.get("body")
                    if body:
                        lines.append(f"- u/{cd.get('author', 'deleted')} ({cd.get('score', 0)}): {body}")
        return [
            make_item(
                title=post.get("title"),
                url="https://www.reddit.com" + str(post.get("permalink") or ""),
                author=post.get("author"),
                published_at=unix_to_iso(post.get("created_utc")),
                text="\n".join(lines).strip(),
                completeness=COMPLETENESS_FULL,
                raw={"score": post.get("score"), "num_comments": post.get("num_comments"), "subreddit": post.get("subreddit")},
            )
        ]

    def _json_subreddit(self, *, name: str, limit: int, timeout: float) -> List[dict]:
        sub = name.strip().lstrip("r/").strip("/")
        data = http_get_json(
            f"https://www.reddit.com/r/{urllib.parse.quote(sub)}/hot.json?limit={min(max(limit, 1), 25)}&raw_json=1",
            timeout=timeout,
            headers=_REDDIT_HEADERS,
        )
        children = ((data.get("data") or {}).get("children")) or []
        items: List[dict] = []
        for c in children[:limit]:
            d = c.get("data") or {}
            items.append(
                make_item(
                    title=d.get("title"),
                    url="https://www.reddit.com" + str(d.get("permalink") or ""),
                    author=d.get("author"),
                    published_at=unix_to_iso(d.get("created_utc")),
                    text=(d.get("selftext") or "")[:400],
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"score": d.get("score"), "num_comments": d.get("num_comments")},
                )
            )
        return items

    def _json_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"q": query, "limit": min(max(limit, 1), 25), "sort": "relevance", "raw_json": "1"})
        data = http_get_json(f"https://www.reddit.com/search.json?{qs}", timeout=timeout, headers=_REDDIT_HEADERS)
        children = ((data.get("data") or {}).get("children")) or []
        items: List[dict] = []
        for c in children[:limit]:
            d = c.get("data") or {}
            items.append(
                make_item(
                    title=d.get("title"),
                    url="https://www.reddit.com" + str(d.get("permalink") or ""),
                    author=d.get("author"),
                    published_at=unix_to_iso(d.get("created_utc")),
                    text=(d.get("selftext") or "")[:400],
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"score": d.get("score"), "subreddit": d.get("subreddit")},
                )
            )
        return items

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("reddit", ["read", target], timeout=timeout), completeness=COMPLETENESS_PARTIAL)[:1]

    def _opencli_subreddit(self, *, name: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("reddit", ["subreddit", name, "--limit", str(limit)], timeout=timeout)
        )[:limit]

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("reddit", ["search", query, "--limit", str(limit)], timeout=timeout)
        )[:limit]
