# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Zhihu (知乎) — hot list, column articles, questions/answers via direct/API + optional OpenCLI."""

from __future__ import annotations

import html
import json
import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    COMPLETENESS_SUMMARY,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.html_extract import detect_block_or_wall, html_to_markdown
from engine.http_client import host_matches, http_get_json, http_get_text

_ZHUANLAN_RE = re.compile(r"zhuanlan\.zhihu\.com/p/(\d+)")
_ANSWER_RE = re.compile(r"zhihu\.com/question/(\d+)/answer/(\d+)")
_QUESTION_RE = re.compile(r"zhihu\.com/question/(\d+)")


class ZhihuChannel(Channel):
    name = "zhihu"
    description = "知乎热榜、专栏文章、问答与搜索（公开 API/直连 + 可选 OpenCLI）"
    region = "cn"
    tier = "hybrid"
    domains = ("zhihu.com", "zhuanlan.zhihu.com")
    optional_tools = ("opencli",)

    actions = (
        Action(
            "hot",
            "Zhihu trending hot list",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("zhihu-api", "_api_hot"), ("opencli", "_opencli_hot")),
            live_test={"limit": 3},
        ),
        Action(
            "read",
            "Read a Zhihu column article (zhuanlan.zhihu.com/p/...) or question/answer",
            (Param("target", "Zhihu URL"),),
            (("zhihu-direct", "_direct_read"), ("opencli", "_opencli_read")),
            public_web=("zhihu.com/question/", "zhuanlan.zhihu.com/p/"),
        ),
        Action(
            "search",
            "Search Zhihu discussions and articles",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("opencli", "_opencli_search"),),
            public_web=("zhihu.com/question/", "zhuanlan.zhihu.com/p/"),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "zhihu.com", "zhuanlan.zhihu.com")

    def _api_hot(self, *, limit: int, timeout: float) -> List[dict]:
        data = http_get_json(
            f"https://www.zhihu.com/api/v3/feed/topstory/hot-list-web?limit={min(max(limit, 1), 50)}&desktop=true",
            timeout=timeout,
            headers={"Referer": "https://www.zhihu.com/hot"},
        )
        rows = data.get("data") or []
        if not rows:
            raise FetchError(UPSTREAM_BROKEN, "Zhihu hot API returned empty data")
        items: List[dict] = []
        for row in rows[:limit]:
            target = row.get("target") or {}
            title = (target.get("title_area") or {}).get("text") or target.get("title")
            excerpt = (target.get("excerpt_area") or {}).get("text") or target.get("excerpt") or ""
            heat = (target.get("metrics_area") or {}).get("text") or row.get("detail_text") or ""
            url = (target.get("link") or {}).get("url")
            if not url and target.get("id"):
                url = f"https://www.zhihu.com/question/{target['id']}"
            text = f"[{heat}] {excerpt}".strip() if heat else excerpt
            items.append(
                make_item(
                    title=title,
                    url=url,
                    published_at=unix_to_iso(target.get("created")),
                    text=text,
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"heat": heat, "answer_count": (row.get("feed_specific") or {}).get("answer_count")},
                )
            )
        return items

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, "zhihu.com", "zhuanlan.zhihu.com"):
            raise FetchError(BAD_INPUT, "target must be a zhihu.com or zhuanlan.zhihu.com URL")

        # 1. Try Zhuanlan public JSON API first
        zm = _ZHUANLAN_RE.search(target)
        if zm:
            pid = zm.group(1)
            try:
                art = http_get_json(
                    f"https://zhuanlan.zhihu.com/api/articles/{pid}",
                    timeout=timeout,
                    headers={"Referer": target},
                )
                body_html = art.get("content") or ""
                if body_html:
                    author = (art.get("author") or {}).get("name")
                    return [
                        make_item(
                            title=art.get("title"),
                            url=f"https://zhuanlan.zhihu.com/p/{pid}",
                            author=author,
                            published_at=unix_to_iso(art.get("created")),
                            text=html_to_markdown(body_html, base_url=target, skip_noise=False),
                            completeness=COMPLETENESS_FULL,
                            raw={"voteup_count": art.get("voteup_count"), "comment_count": art.get("comment_count")},
                        )
                    ]
            except FetchError:
                pass

        # 2. Direct HTML + js-initialData extraction
        raw_html, final_url = http_get_text(target, timeout=timeout, headers={"Referer": "https://www.zhihu.com/"})
        m = re.search(r'<script id="js-initialData" type="text/json">(.*?)</script>', raw_html, re.S)
        if m:
            try:
                init = json.loads(html.unescape(m.group(1)))
                entities = (init.get("initialState") or {}).get("entities") or {}
                articles = entities.get("articles") or {}
                if zm and zm.group(1) in articles:
                    a = articles[zm.group(1)]
                    return [
                        make_item(
                            title=a.get("title"),
                            url=final_url,
                            author=(a.get("author") or {}).get("name"),
                            published_at=unix_to_iso(a.get("created")),
                            text=html_to_markdown(a.get("content") or "", base_url=final_url, skip_noise=False),
                            completeness=COMPLETENESS_FULL,
                        )
                    ]
                am = _ANSWER_RE.search(target)
                answers = entities.get("answers") or {}
                questions = entities.get("questions") or {}
                if am and am.group(2) in answers:
                    ans = answers[am.group(2)]
                    q = questions.get(am.group(1)) or ans.get("question") or {}
                    return [
                        make_item(
                            title=q.get("title"),
                            url=final_url,
                            author=(ans.get("author") or {}).get("name"),
                            published_at=unix_to_iso(ans.get("createdTime") or ans.get("created_time")),
                            text=html_to_markdown(ans.get("content") or "", base_url=final_url, skip_noise=False),
                            completeness=COMPLETENESS_FULL,
                            raw={"voteup_count": ans.get("voteupCount")},
                        )
                    ]
                qm = _QUESTION_RE.search(target)
                if qm and qm.group(1) in questions:
                    q = questions[qm.group(1)]
                    parts = [html_to_markdown(q.get("detail") or "", base_url=final_url, skip_noise=False)]
                    for ans in list(answers.values())[:5]:
                        who = (ans.get("author") or {}).get("name") or "匿名"
                        parts.append(f"\n---\n### 回答（{who}）\n" + html_to_markdown(ans.get("content") or "", base_url=final_url, skip_noise=False))
                    return [
                        make_item(
                            title=q.get("title"),
                            url=final_url,
                            text="\n".join(p for p in parts if p.strip()),
                            completeness=COMPLETENESS_PARTIAL,
                            raw={"answer_count": q.get("answerCount")},
                        )
                    ]
            except ValueError:
                pass

        # 3. Fallback to generic local HTML extractor
        item = backends.local_read(
            target,
            timeout=timeout,
            preferred_selectors=[("class", "Post-RichTextContainer"), ("class", "RichContent-inner")],
        )
        wall = detect_block_or_wall(item.get("title") or "", item.get("text") or "")
        if wall:
            raise FetchError(UPSTREAM_BROKEN, f"Zhihu direct fetch blocked ({wall}); falling back")
        return [item]

    def _opencli_hot(self, *, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("zhihu", ["hot", "--limit", str(limit)], timeout=timeout))[:limit]

    def _opencli_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("zhihu", ["search", query, "--limit", str(limit)], timeout=timeout)
        )[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return backends.opencli_to_items(backends.opencli_call("zhihu", ["read", target], timeout=timeout))[:1]
