# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""YouTube — zero-dependency oEmbed/watch metadata + yt-dlp for full search and subtitles."""

from __future__ import annotations

import html
import json
import os
import re
import tempfile
import urllib.parse
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    COMPLETENESS_SUMMARY,
    NOT_FOUND,
    PLATFORM_BLOCKED,
    RATE_LIMITED,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.http_client import host_matches, http_get_json

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_VTT_TIME_RE = re.compile(r"^(?:\d{2,}:)?\d{2}:\d{2}\.\d{3}\s+-->\s+")
_TAG_RE = re.compile(r"<[^>]+>")


def _video_url(target: str) -> str:
    t = str(target).strip()
    if _VIDEO_ID_RE.match(t):
        return f"https://www.youtube.com/watch?v={t}"
    cand = t if "://" in t else f"https://{t}"
    if host_matches(cand, "youtube.com", "youtu.be"):
        return cand
    raise FetchError(BAD_INPUT, "target must be a YouTube link or 11-character video id")


def vtt_to_text(vtt: str) -> str:
    """Strip WebVTT timestamps/tags and collapse duplicate auto-caption lines."""
    out: List[str] = []
    in_cue = False
    for line in vtt.splitlines():
        s = line.strip()
        if not s:
            in_cue = False
            continue
        if _VTT_TIME_RE.match(s):
            in_cue = True
            continue
        if not in_cue:
            continue
        cleaned = html.unescape(_TAG_RE.sub("", s)).strip()
        if cleaned and (not out or out[-1] != cleaned):
            out.append(cleaned)
    return "\n".join(out)


def _run_ytdlp(args: List[str], timeout: float, cwd: str | None = None) -> str:
    code, out, err = backends.run_cli(["yt-dlp", "--no-warnings", *args], timeout=timeout, cwd=cwd)
    if code != 0:
        low = err.lower()
        if any(s in low for s in ("video unavailable", "private video", "does not exist")):
            raise FetchError(NOT_FOUND, err.strip()[:300])
        if "sign in to confirm" in low or "not a bot" in low:
            raise FetchError(PLATFORM_BLOCKED, err.strip()[:300])
        if "429" in low or "too many requests" in low:
            raise FetchError(RATE_LIMITED, err.strip()[:300])
        raise FetchError(UPSTREAM_BROKEN, err.strip()[:300] or f"yt-dlp exited {code}")
    return out


class YouTubeChannel(Channel):
    name = "youtube"
    description = "YouTube 视频信息（免依赖 oEmbed 直读）与搜索/字幕（yt-dlp）"
    region = "global"
    tier = "direct"
    domains = ("youtube.com", "youtu.be")
    optional_tools = ("yt-dlp",)

    actions = (
        Action(
            "read",
            "Read YouTube video metadata and description",
            (Param("target", "YouTube URL or 11-char video ID"),),
            (("yt-dlp", "_ytdlp_read"), ("oembed", "_oembed_read")),
            live_test={"target": "https://www.youtube.com/watch?v=jNQXAC9IVRw"},
        ),
        Action(
            "search",
            "Search YouTube videos",
            (
                Param("query", "search query"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("yt-dlp", "_ytdlp_search"),),
            public_web=("youtube.com/watch",),
        ),
        Action(
            "subtitle",
            "Download and clean full subtitle text (requires yt-dlp)",
            (
                Param("target", "YouTube URL or 11-char video ID"),
                Param("lang", "comma-separated languages", required=False, default="zh-Hans,zh,en"),
            ),
            (("yt-dlp", "_ytdlp_subtitle"),),
            timeout=60,
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "youtube.com", "youtu.be")

    def _oembed_read(self, *, target: str, timeout: float) -> List[dict]:
        url = _video_url(target)
        qs = urllib.parse.urlencode({"url": url, "format": "json"})
        data = http_get_json(f"https://www.youtube.com/oembed?{qs}", timeout=timeout)
        return [
            make_item(
                title=data.get("title"),
                url=url,
                author=data.get("author_name"),
                text=f"Channel: {data.get('author_name')} ({data.get('author_url')})",
                completeness=COMPLETENESS_PARTIAL,
                raw=data,
            )
        ]

    def _ytdlp_read(self, *, target: str, timeout: float) -> List[dict]:
        url = _video_url(target)
        out = _run_ytdlp(["--dump-json", "--skip-download", "--no-playlist", url], timeout)
        info = json.loads(out.splitlines()[-1])
        return [
            make_item(
                title=info.get("title"),
                url=info.get("webpage_url") or url,
                author=info.get("uploader") or info.get("channel"),
                published_at=info.get("upload_date"),
                text=info.get("description"),
                completeness=COMPLETENESS_FULL,
                raw={k: info.get(k) for k in ("id", "duration", "view_count", "like_count", "tags")},
            )
        ]

    def _ytdlp_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        out = _run_ytdlp(["--flat-playlist", "--dump-json", f"ytsearch{limit}:{query}"], timeout)
        items: List[dict] = []
        for ln in out.splitlines():
            if not ln.strip():
                continue
            info = json.loads(ln)
            vid = info.get("id")
            items.append(
                make_item(
                    title=info.get("title"),
                    url=info.get("url") or (f"https://www.youtube.com/watch?v={vid}" if vid else None),
                    author=info.get("channel") or info.get("uploader"),
                    text=info.get("description"),
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"id": vid, "duration": info.get("duration"), "view_count": info.get("view_count")},
                )
            )
        return items

    def _ytdlp_subtitle(self, *, target: str, lang: str, timeout: float) -> List[dict]:
        url = _video_url(target)
        with tempfile.TemporaryDirectory(prefix="agent-fetch-yt-") as tmp:
            _run_ytdlp(
                [
                    "--skip-download",
                    "--write-subs",
                    "--write-auto-subs",
                    "--sub-langs", lang,
                    "--sub-format", "vtt",
                    "-o", "%(id)s.%(ext)s",
                    url,
                ],
                timeout,
                cwd=tmp,
            )
            vtts = [f for f in os.listdir(tmp) if f.endswith(".vtt")]
            if not vtts:
                raise FetchError(NOT_FOUND, f"No subtitles found in languages: {lang}")
            with open(os.path.join(tmp, vtts[0]), encoding="utf-8", errors="replace") as fh:
                text = vtt_to_text(fh.read())
        return [make_item(url=url, text=text, completeness=COMPLETENESS_FULL, raw={"file": vtts[0]})]
