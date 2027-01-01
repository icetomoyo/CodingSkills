# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""V2EX — public JSON API for hot topics, nodes, full topics with replies, and member profiles."""

from __future__ import annotations

import re
import urllib.parse
from typing import List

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
from engine.http_client import host_matches, http_get_json

_TOPIC_URL_RE = re.compile(r"^(?:https?://)?(?:www\.)?v2ex\.com/t/(\d+)")
_V2EX_BASE = "https://www.v2ex.com"


def _parse_topic_id(target: str) -> int:
    t = str(target).strip()
    if t.isdigit():
        return int(t)
    m = _TOPIC_URL_RE.match(t)
    if m:
        return int(m.group(1))
    raise FetchError(BAD_INPUT, "target must be a V2EX topic ID or https://www.v2ex.com/t/<id> link")


def _topic_item(topic: dict, *, text: str | None = None, completeness: str = COMPLETENESS_SUMMARY, raw: object = None) -> dict:
    member = topic.get("member") or {}
    return make_item(
        title=topic.get("title"),
        url=topic.get("url"),
        author=member.get("username"),
        published_at=unix_to_iso(topic.get("created")),
        text=topic.get("content") if text is None else text,
        completeness=completeness,
        raw=topic if raw is None else raw,
    )


class V2EXChannel(Channel):
    name = "v2ex"
    description = "V2EX 热门主题、节点列表、完整帖子与回复、用户资料（公开 API 免登）"
    region = "cn"
    tier = "direct"
    domains = ("v2ex.com",)

    actions = (
        Action(
            "hot",
            "Today's hot topics on V2EX",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("v2ex-api", "_api_hot"),),
            live_test={"limit": 3},
        ),
        Action(
            "node",
            "Latest topics in a V2EX node (e.g. python, programmer, jobs)",
            (
                Param("node_name", "node name"),
                Param("limit", "max items", required=False, type=int, default=10),
            ),
            (("v2ex-api", "_api_node"),),
            live_test={"node_name": "python", "limit": 3},
        ),
        Action(
            "read",
            "Read a V2EX topic along with its public replies",
            (Param("target", "topic link or numeric id"),),
            (("v2ex-api", "_api_read"),),
            live_test={"target": "https://www.v2ex.com/t/1000"},
        ),
        Action(
            "user",
            "Read a V2EX member profile",
            (Param("username", "V2EX username"),),
            (("v2ex-api", "_api_user"),),
            live_test={"username": "Livid"},
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "v2ex.com")

    def _api_hot(self, *, limit: int, timeout: float) -> List[dict]:
        rows = http_get_json(f"{_V2EX_BASE}/api/topics/hot.json", timeout=timeout)
        return [_topic_item(t) for t in (rows if isinstance(rows, list) else [])[:limit]]

    def _api_node(self, *, node_name: str, limit: int, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"node_name": node_name, "page": 1})
        rows = http_get_json(f"{_V2EX_BASE}/api/topics/show.json?{qs}", timeout=timeout)
        if not isinstance(rows, list):
            raise FetchError(NOT_FOUND, f"V2EX node not found: {node_name}")
        return [_topic_item(t) for t in rows[:limit]]

    def _api_read(self, *, target: str, timeout: float) -> List[dict]:
        tid = _parse_topic_id(target)
        data = http_get_json(f"{_V2EX_BASE}/api/topics/show.json?id={tid}", timeout=timeout / 2)
        topic = data[0] if isinstance(data, list) and data else data
        if not isinstance(topic, dict) or not topic.get("id"):
            raise FetchError(NOT_FOUND, f"V2EX topic {tid} not found")
        replies = http_get_json(f"{_V2EX_BASE}/api/replies/show.json?topic_id={tid}&page=1", timeout=timeout / 2)
        replies = replies if isinstance(replies, list) else []
        lines = [topic.get("content") or ""]
        for r in replies:
            who = (r.get("member") or {}).get("username") or ""
            lines.append(f"\n@{who}: {r.get('content', '')}")
        return [
            _topic_item(
                topic,
                text="\n".join(lines).strip(),
                completeness=COMPLETENESS_FULL,
                raw={"topic_id": tid, "reply_count": len(replies)},
            )
        ]

    def _api_user(self, *, username: str, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"username": username})
        data = http_get_json(f"{_V2EX_BASE}/api/members/show.json?{qs}", timeout=timeout)
        if not isinstance(data, dict) or not data.get("id"):
            raise FetchError(NOT_FOUND, f"V2EX user not found: {username}")
        return [
            make_item(
                title=data.get("username"),
                url=data.get("url"),
                author=data.get("username"),
                published_at=unix_to_iso(data.get("created")),
                text=data.get("bio"),
                completeness=COMPLETENESS_FULL,
                raw=data,
            )
        ]
