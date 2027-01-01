# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Gitee (码云) — public REST API v5 for repositories, README, issues, and PRs."""

from __future__ import annotations

import base64
import re
import urllib.parse
from typing import List, Optional, Tuple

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
)
from engine.http_client import host_matches, http_get_json

_API = "https://gitee.com/api/v5"
_TARGET_RE = re.compile(
    r"^(?:https?://(?:www\.)?gitee\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?"
    r"(?:/(issues|pulls)/([A-Za-z0-9]+))?/?(?:[?#].*)?$"
)


def _parse_gitee_target(target: str) -> Tuple[str, str, Optional[str], Optional[str]]:
    m = _TARGET_RE.match(str(target).strip())
    if not m:
        raise FetchError(BAD_INPUT, "target must be owner/repo or a gitee.com repo/issue/pull URL")
    owner, repo, kind, ident = m.groups()
    if owner.strip(".") == "" or repo.strip(".") == "":
        raise FetchError(BAD_INPUT, "invalid owner/repo")
    return owner, repo, kind, ident


class GiteeChannel(Channel):
    name = "gitee"
    description = "Gitee 码云开源仓库、README 与 Issue/PR（官方公开 REST API v5）"
    region = "cn"
    tier = "direct"
    domains = ("gitee.com",)

    actions = (
        Action(
            "search",
            "Search Gitee repositories",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("gitee-api", "_api_search"),),
            live_test={"query": "ruoyi", "limit": 2},
            public_web=("gitee.com/",),
        ),
        Action(
            "read",
            "Read a Gitee repository (with README) or an issue / PR (with comments)",
            (Param("target", "owner/repo or gitee.com URL"),),
            (("gitee-api", "_api_read"),),
            live_test={"target": "mindspore/mindspore"},
        ),
    )

    def can_handle(self, url: str) -> bool:
        if not host_matches(url, "gitee.com"):
            return False
        try:
            _parse_gitee_target(url)
            return True
        except FetchError:
            return False

    def _api_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"q": query, "per_page": min(max(limit, 1), 20), "sort": "stars_count"})
        rows = http_get_json(f"{_API}/search/repositories?{qs}", timeout=timeout)
        if not isinstance(rows, list) or not rows:
            raise FetchError(UPSTREAM_BROKEN, "Gitee anonymous search API returned no results; falling back to public search")
        items: List[dict] = []
        for r in rows[:limit]:
            items.append(
                make_item(
                    title=r.get("full_name"),
                    url=r.get("html_url"),
                    author=(r.get("owner") or {}).get("login"),
                    published_at=r.get("created_at"),
                    text=r.get("description"),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={
                        "stars": r.get("stargazers_count"),
                        "forks": r.get("forks_count"),
                        "language": r.get("language"),
                        "license": r.get("license"),
                    },
                )
            )
        return items

    def _api_read(self, *, target: str, timeout: float) -> List[dict]:
        owner, repo, kind, ident = _parse_gitee_target(target)
        if kind is None:
            info = http_get_json(f"{_API}/repos/{owner}/{repo}", timeout=timeout / 2)
            readme_text = None
            try:
                rm = http_get_json(f"{_API}/repos/{owner}/{repo}/readme", timeout=timeout / 2)
                if isinstance(rm, dict) and rm.get("content"):
                    readme_text = base64.b64decode(rm["content"]).decode("utf-8", errors="replace")[:50_000]
            except FetchError as exc:
                if exc.code != NOT_FOUND:
                    raise
            return [
                make_item(
                    title=info.get("full_name"),
                    url=info.get("html_url"),
                    author=(info.get("owner") or {}).get("login"),
                    published_at=info.get("created_at"),
                    text=readme_text or info.get("description"),
                    completeness=COMPLETENESS_FULL if readme_text else COMPLETENESS_SUMMARY,
                    raw={
                        "stars": info.get("stargazers_count"),
                        "forks": info.get("forks_count"),
                        "language": info.get("language"),
                        "open_issues": info.get("open_issues_count"),
                    },
                )
            ]

        endpoint = "issues" if kind == "issues" else "pulls"
        doc = http_get_json(f"{_API}/repos/{owner}/{repo}/{endpoint}/{ident}", timeout=timeout / 2)
        comments = []
        try:
            comments = http_get_json(
                f"{_API}/repos/{owner}/{repo}/{endpoint}/{ident}/comments?per_page=30",
                timeout=timeout / 2,
            )
        except FetchError:
            pass
        parts = [doc.get("body") or ""]
        for c in comments if isinstance(comments, list) else []:
            who = (c.get("user") or {}).get("login") or ""
            parts.append(f"\n@{who}: {c.get('body') or ''}")
        return [
            make_item(
                title=doc.get("title"),
                url=doc.get("html_url"),
                author=(doc.get("user") or {}).get("login"),
                published_at=doc.get("created_at"),
                text="\n".join(parts).strip(),
                completeness=COMPLETENESS_FULL,
                raw={"state": doc.get("state"), "kind": kind},
            )
        ]
