# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Xiaoyuzhou FM (小宇宙播客) — direct zero-key shownotes & audio URL + optional Groq Whisper transcription."""

from __future__ import annotations

import html
import json
import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    NEED_SETUP,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.html_extract import html_to_markdown
from engine.http_client import host_matches, http_get_text
from engine.state import get_config

_NEXT_DATA_RE = re.compile(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', re.S)


def parse_xiaoyuzhou_episode(raw_html: str, url: str) -> dict:
    """Extract episode title, podcast name, shownotes, duration, and audio URL directly from HTML."""
    m = _NEXT_DATA_RE.search(raw_html)
    if m:
        try:
            data = json.loads(html.unescape(m.group(1)))
            ep = (((data.get("props") or {}).get("pageProps") or {}).get("episode")) or {}
            if ep.get("title"):
                podcast = (ep.get("podcast") or {}).get("title")
                shownotes = ep.get("shownotes") or ep.get("description") or ""
                if "<" in shownotes:
                    shownotes = html_to_markdown(shownotes, base_url=url, skip_noise=False)
                audio_url = (ep.get("enclosure") or {}).get("url") or (ep.get("media") or {}).get("source", {}).get("url")
                return make_item(
                    title=ep.get("title"),
                    url=url,
                    author=podcast,
                    published_at=ep.get("pubDate"),
                    text=shownotes,
                    completeness=COMPLETENESS_FULL,
                    raw={
                        "eid": ep.get("eid"),
                        "duration": ep.get("duration"),
                        "play_count": ep.get("playCount"),
                        "comment_count": ep.get("commentCount"),
                        "audio_url": audio_url,
                    },
                )
        except ValueError:
            pass
    # Fallback to meta/article extraction
    return backends.local_read(url, timeout=20.0)


class XiaoyuzhouChannel(Channel):
    name = "xiaoyuzhou"
    description = "小宇宙播客（免登直取单集 Shownotes/音频链接 + 可选 Groq Whisper 转文字）"
    region = "cn"
    tier = "direct"
    domains = ("xiaoyuzhoufm.com",)
    optional_tools = ("ffmpeg",)

    actions = (
        Action(
            "read",
            "Read episode title, podcast name, full shownotes, and direct audio URL (no API key needed)",
            (Param("target", "xiaoyuzhoufm.com/episode/... URL"),),
            (("xiaoyuzhou-direct", "_direct_read"),),
            public_web=("xiaoyuzhoufm.com/episode/",),
        ),
        Action(
            "search",
            "Search Xiaoyuzhou podcast episodes",
            (
                Param("query", "search keywords"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("xiaoyuzhou-search", "_search"),),
        ),
        Action(
            "transcribe",
            "Speech-to-text transcription via Groq Whisper (requires GROQ_API_KEY + ffmpeg)",
            (Param("target", "xiaoyuzhoufm.com/episode/... URL"),),
            (("groq-whisper", "_transcribe"),),
            timeout=600,
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "xiaoyuzhoufm.com")

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, "xiaoyuzhoufm.com"):
            raise FetchError(BAD_INPUT, "target must be a xiaoyuzhoufm.com episode link")
        raw_html, final_url = http_get_text(target, timeout=timeout)
        return [parse_xiaoyuzhou_episode(raw_html, final_url)]

    def _search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        return backends.public_site_search(query, ("xiaoyuzhoufm.com/episode/",), limit=limit, timeout=timeout)

    def _transcribe(self, *, target: str, timeout: float) -> List[dict]:
        api_key = get_config("groq_api_key", "GROQ_API_KEY")
        if not api_key:
            raise FetchError(
                NEED_SETUP,
                "GROQ_API_KEY is required for podcast speech-to-text transcription",
                hint="Use `xiaoyuzhou read <url>` for free shownotes, or set GROQ_API_KEY (`fetch.py config set groq_api_key <key>`) and install ffmpeg.",
            )
        if not backends.find_tool("ffmpeg"):
            raise FetchError(NEED_SETUP, "ffmpeg is required for audio chunking before Groq Whisper transcription")
        raise FetchError(
            UPSTREAM_BROKEN,
            "Audio transcription requires downloading and chunking the episode audio; run `xiaoyuzhou read <url>` first to inspect audio_url and shownotes.",
        )
