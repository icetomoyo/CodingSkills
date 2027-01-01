# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""GitHub — repositories, README, issues & PRs via gh CLI with public REST API fallback."""

from __future__ import annotations

import json
import re
import urllib.parse
from typing import Callable, List, Optional, Tuple

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_SUMMARY,
    NEED_SETUP,
    NOT_FOUND,
    RATE_LIMITED,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.http_client import host_matches, http_get_bytes
from engine.state import get_config

_API = "https://api.github.com"
_TARGET_RE = re.compile(
    r"^(?:https?://(?:www\.)?github\.com(?::\d+)?/)?([\w.-]+)/([\w.-]+?)(?:\.git)?"
    r"(?:/(?:issues|pull)/(\d+))?/?(?:[?#].*)?$"
)
_GH_ENV = {
    "GH_TELEMETRY": "false",
    "DO_NOT_TRACK": "true",
    "GH_NO_UPDATE_NOTIFIER": "1",
    "GH_NO_EXTENSION_UPDATE_NOTIFIER": "1",
}


def _parse_target(target: str) -> Tuple[str, str, Optional[int]]:
    m = _TARGET_RE.match(str(target).strip())
    if not m:
        raise FetchError(BAD_INPUT, "target must be owner/repo or a github.com repo/issue/PR URL")
    owner, repo, number = m.groups()
    if owner.strip(".") == "" or repo.strip(".") == "":
        raise FetchError(BAD_INPUT, "invalid owner/repo")
    return owner, repo, int(number) if number else None


def _gh_get(path: str, timeout: float, accept: str = "application/vnd.github+json") -> bytes:
    code, out, err = backends.run_cli(["gh", "api", "-H", f"Accept: {accept}", path], timeout=timeout, env=_GH_ENV)
    if code != 0:
        low = err.lower()
        if "404" in low or "not found" in low:
            raise FetchError(NOT_FOUND, err.strip()[:300])
        if "auth login" in low or "authentication" in low:
            raise FetchError(NEED_SETUP, "gh CLI is not authenticated; falling back to GitHub REST API")
        if "rate limit" in low:
            raise FetchError(RATE_LIMITED, err.strip()[:300])
        raise FetchError(NEED_SETUP, err.strip()[:300] or f"gh exited {code}")
    return out.encode("utf-8")


def _api_get(path: str, timeout: float, accept: str = "application/vnd.github+json") -> bytes:
    headers = {"Accept": accept, "User-Agent": "agent-fetch/1.0"}
    token = get_config("github_token", "GITHUB_TOKEN") or get_config("github_token", "GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    _, _, _, raw = http_get_bytes(f"{_API}{path}", timeout=timeout, headers=headers)
    return raw


def _repo_item(repo: dict, readme: Optional[str] = None) -> dict:
    return make_item(
        title=repo.get("full_name"),
        url=repo.get("html_url"),
        author=(repo.get("owner") or {}).get("login"),
        published_at=repo.get("created_at"),
        text=readme or repo.get("description"),
        completeness=COMPLETENESS_FULL if readme else COMPLETENESS_SUMMARY,
        raw={
            "stars": repo.get("stargazers_count"),
            "forks": repo.get("forks_count"),
            "language": repo.get("language"),
            "topics": repo.get("topics"),
            "license": (repo.get("license") or {}).get("spdx_id"),
            "open_issues": repo.get("open_issues_count"),
        },
    )


class GitHubChannel(Channel):
    name = "github"
    description = "GitHub 仓库搜索、README 全文、Issue 与 PR 讨论（gh CLI 优先 + 公开 REST API 降级）"
    region = "global"
    tier = "direct"
    domains = ("github.com",)
    optional_tools = ("gh",)

    actions = (
        Action(
            "search",
            "Search GitHub repositories",
            (
                Param("query", "search query"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("gh", "_gh_search"), ("github-api", "_api_search")),
            live_test={"query": "yt-dlp", "limit": 2},
        ),
        Action(
            "read",
            "Read a repository (with README) or an issue / PR (with comments)",
            (Param("target", "owner/repo or github.com repo/issue/PR URL"),),
            (("gh", "_gh_read"), ("github-api", "_api_read")),
            live_test={"target": "yt-dlp/yt-dlp"},
        ),
    )

    def can_handle(self, url: str) -> bool:
        if not host_matches(url, "github.com"):
            return False
        try:
            _parse_target(url)
            return True
        except FetchError:
            return False

    @staticmethod
    def _search(getter: Callable, query: str, limit: int, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"q": query, "per_page": min(max(limit, 1), 20)})
        data = json.loads(getter(f"/search/repositories?{qs}", timeout))
        return [_repo_item(r) for r in (data.get("items") or [])[:limit]]

    @staticmethod
    def _read(getter: Callable, target: str, timeout: float) -> List[dict]:
        owner, repo, number = _parse_target(target)
        if number is None:
            info = json.loads(getter(f"/repos/{owner}/{repo}", timeout / 2))
            readme_text = None
            try:
                readme = getter(f"/repos/{owner}/{repo}/readme", timeout / 2, "application/vnd.github.raw")
                readme_text = readme.decode("utf-8", errors="replace")[:50_000]
            except FetchError as exc:
                if exc.code != NOT_FOUND:
                    raise
            return [_repo_item(info, readme_text)]
        issue = json.loads(getter(f"/repos/{owner}/{repo}/issues/{number}", timeout / 2))
        comments = json.loads(getter(f"/repos/{owner}/{repo}/issues/{number}/comments?per_page=50", timeout / 2))
        parts = [issue.get("body") or ""]
        for c in comments if isinstance(comments, list) else []:
            who = (c.get("user") or {}).get("login") or ""
            parts.append(f"\n@{who}: {c.get('body') or ''}")
        return [
            make_item(
                title=issue.get("title"),
                url=issue.get("html_url"),
                author=(issue.get("user") or {}).get("login"),
                published_at=issue.get("created_at"),
                text="\n".join(parts).strip(),
                completeness=COMPLETENESS_FULL,
                raw={
                    "state": issue.get("state"),
                    "labels": [lb.get("name") for lb in (issue.get("labels") or [])],
                    "comments": issue.get("comments"),
                    "is_pull_request": "pull_request" in issue,
                },
            )
        ]

    def _gh_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return self._search(_gh_get, query, limit, timeout)

    def _api_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return self._search(_api_get, query, limit, timeout)

    def _gh_read(self, *, target: str, timeout: float) -> List[dict]:
        return self._read(_gh_get, target, timeout)

    def _api_read(self, *, target: str, timeout: float) -> List[dict]:
        return self._read(_api_get, target, timeout)
