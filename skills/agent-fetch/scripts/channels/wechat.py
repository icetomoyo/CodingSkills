# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""WeChat Official Accounts (微信公众号) — direct single-article reader & Sogou Weixin search."""

from __future__ import annotations

import html
import re
import urllib.parse
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_SUMMARY,
    PLATFORM_BLOCKED,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
    unix_to_iso,
)
from engine.html_extract import detect_block_or_wall, extract_element_by_attr, html_to_markdown
from engine.http_client import host_matches, http_get_text

_CT_RE = re.compile(r'var\s+ct\s*=\s*["\']?(\d{9,12})["\']?')
_MSG_TITLE_RE = re.compile(r'var\s+msg_title\s*=\s*[\'"](.+?)[\'"](?:\.html\(false\))?;')
_NICKNAME_RE = re.compile(r'var\s+nickname\s*=\s*htmlDecode\(["\'](.+?)["\']\)')
_META_TITLE_RE = re.compile(r'<meta\s+property=["\']og:title["\']\s+content=["\']([^"\']+)["\']', re.I)


def parse_wechat_article(raw_html: str, url: str) -> dict:
    """Parse a mp.weixin.qq.com article HTML into a structured item."""
    if "环境异常" in raw_html[:6000] and "完成验证后即可继续访问" in raw_html[:6000]:
        raise FetchError(
            PLATFORM_BLOCKED,
            "WeChat requested security verification (环境异常) for this article",
            hint="Ask the user to open the article in browser or paste its content; do not retry in a loop.",
        )

    title = None
    m = _MSG_TITLE_RE.search(raw_html)
    if m:
        title = html.unescape(m.group(1)).strip()
    if not title:
        h1 = extract_element_by_attr(raw_html, "id", "activity-name")
        if h1:
            title = re.sub(r"<[^>]+>", "", html.unescape(h1)).strip()
    if not title:
        mm = _META_TITLE_RE.search(raw_html)
        if mm:
            title = html.unescape(mm.group(1)).strip()

    author = None
    nm = _NICKNAME_RE.search(raw_html)
    if nm:
        author = html.unescape(nm.group(1)).strip()
    if not author:
        js_name = extract_element_by_attr(raw_html, "id", "js_name")
        if js_name:
            author = re.sub(r"<[^>]+>", "", html.unescape(js_name)).strip()

    pub = None
    ct = _CT_RE.search(raw_html)
    if ct:
        pub = unix_to_iso(int(ct.group(1)))

    content_html = (
        extract_element_by_attr(raw_html, "id", "js_content")
        or extract_element_by_attr(raw_html, "class", "rich_media_content")
    )
    if not content_html:
        wall = detect_block_or_wall(title or "", re.sub(r"<[^>]+>", " ", raw_html[:3000]))
        if wall == "PLATFORM_BLOCKED":
            raise FetchError(PLATFORM_BLOCKED, "WeChat returned an anti-bot verification page")
        raise FetchError(UPSTREAM_BROKEN, "Could not locate #js_content in WeChat article HTML")

    text = html_to_markdown(content_html, base_url=url, skip_noise=False)
    if len(text) < 20:
        raise FetchError(UPSTREAM_BROKEN, "WeChat article body is empty after extraction")

    return make_item(
        title=title,
        url=url,
        author=author,
        published_at=pub,
        text=text,
        completeness=COMPLETENESS_FULL,
        raw={"source": "mp.weixin.qq.com", "account": author},
    )


class WeChatChannel(Channel):
    name = "wechat"
    description = "微信公众号文章（单篇免登深度正文清洗 + 搜狗微信搜索）"
    region = "cn"
    tier = "direct"
    domains = ("mp.weixin.qq.com",)

    actions = (
        Action(
            "read",
            "Read a WeChat Official Account article (mp.weixin.qq.com/s/...)",
            (Param("target", "mp.weixin.qq.com article URL"),),
            (("wechat-direct", "_direct_read"), ("jina", "_jina_read")),
            public_web=("mp.weixin.qq.com/s",),
        ),
        Action(
            "search",
            "Search WeChat Official Account articles (Sogou Weixin -> public web)",
            (
                Param("query", "keywords to search"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("sogou-weixin", "_sogou_search"),),
            public_web=("mp.weixin.qq.com/s",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "mp.weixin.qq.com")

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if not host_matches(target, "mp.weixin.qq.com"):
            raise FetchError(BAD_INPUT, "target must be a mp.weixin.qq.com article URL")
        raw_html, final_url = http_get_text(
            target,
            timeout=timeout,
            headers={"Referer": "https://mp.weixin.qq.com/"},
        )
        return [parse_wechat_article(raw_html, final_url)]

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]

    def _sogou_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        qs = urllib.parse.urlencode({"type": "2", "query": query, "ie": "utf8"})
        raw_html, _ = http_get_text(
            f"https://weixin.sogou.com/weixin?{qs}",
            timeout=timeout,
            headers={"Referer": "https://weixin.sogou.com/"},
        )
        if "antispider" in raw_html.lower() or "请输入验证码" in raw_html:
            raise FetchError(UPSTREAM_BROKEN, "Sogou Weixin requested captcha; falling back to public search")
        items: List[dict] = []
        for block in re.findall(r'<div class="txt-box">(.*?)</div>\s*</li>', raw_html, re.S):
            tm = re.search(r'<h3[^>]*>.*?<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
            if not tm:
                continue
            href = html.unescape(tm.group(1))
            if href.startswith("/"):
                href = "https://weixin.sogou.com" + href
            title = re.sub(r"<[^>]+>", "", html.unescape(tm.group(2))).strip()
            pm = re.search(r'<p class="txt-info"[^>]*>(.*?)</p>', block, re.S)
            snippet = re.sub(r"<[^>]+>", "", html.unescape(pm.group(1))).strip() if pm else ""
            am = re.search(r'class="account"[^>]*>(.*?)</a>', block, re.S)
            account = re.sub(r"<[^>]+>", "", html.unescape(am.group(1))).strip() if am else None
            ts_m = re.search(r"timeConvert\('(\d+)'\)", block)
            pub = unix_to_iso(int(ts_m.group(1))) if ts_m else None
            items.append(
                make_item(
                    title=title,
                    url=href,
                    author=account,
                    published_at=pub,
                    text=snippet,
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"via": "sogou-weixin"},
                )
            )
            if len(items) >= limit:
                break
        if not items:
            raise FetchError(UPSTREAM_BROKEN, "Sogou Weixin returned no parseable results")
        return items
