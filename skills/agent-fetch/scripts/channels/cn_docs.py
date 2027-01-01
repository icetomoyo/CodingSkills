# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Chinese collaborative docs: Yuque (语雀), Feishu/Lark (飞书公开文档), Tencent Docs (腾讯文档公开页)."""

from __future__ import annotations

import json
import re
import urllib.parse
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    NEED_LOGIN,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.html_extract import html_to_markdown
from engine.http_client import host_matches, http_get_text

_YUQUE_APPDATA_RE = re.compile(r'window\.appData\s*=\s*JSON\.parse\(decodeURIComponent\("([^"]+)"\)\)')


def _parse_yuque(raw_html: str, url: str) -> dict:
    m = _YUQUE_APPDATA_RE.search(raw_html)
    if m:
        try:
            data = json.loads(urllib.parse.unquote(m.group(1)))
            doc = data.get("doc") or {}
            body = doc.get("content") or doc.get("body") or ""
            if body:
                text = html_to_markdown(body, base_url=url, skip_noise=False) if "<" in body else body
                return make_item(
                    title=doc.get("title"),
                    url=url,
                    author=(doc.get("user") or {}).get("name") or (data.get("book") or {}).get("user", {}).get("name"),
                    published_at=doc.get("content_updated_at") or doc.get("updated_at"),
                    text=text,
                    completeness=COMPLETENESS_FULL,
                    raw={"source": "yuque-appData", "word_count": doc.get("word_count")},
                )
        except ValueError:
            pass
    if "请登录" in raw_html[:5000] or "无权访问" in raw_html[:5000]:
        raise FetchError(NEED_LOGIN, "This Yuque document is private and requires login")
    raise FetchError(UPSTREAM_BROKEN, "Could not extract Yuque appData; trying fallback")


class CnDocsChannel(Channel):
    name = "cn_docs"
    description = "国内在线协作文档公开页（语雀 / 飞书文档 / 腾讯文档）"
    region = "cn"
    tier = "hybrid"
    domains = ("yuque.com", "feishu.cn", "larkoffice.com", "docs.qq.com")

    actions = (
        Action(
            "read",
            "Read a publicly shared Yuque, Feishu/Lark, or Tencent Docs page",
            (Param("target", "public document URL"),),
            (("cn-docs-direct", "_direct_read"), ("jina", "_jina_read")),
            public_web=("yuque.com", "feishu.cn", "docs.qq.com"),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, *self.domains)

    def _direct_read(self, *, target: str, timeout: float) -> List[dict]:
        if host_matches(target, "yuque.com"):
            raw_html, final_url = http_get_text(target, timeout=timeout)
            return [_parse_yuque(raw_html, final_url)]

        if host_matches(target, "feishu.cn", "larkoffice.com", "docs.qq.com"):
            raw_html, final_url = http_get_text(target, timeout=timeout)
            if any(k in raw_html[:6000] for k in ("无权限访问", "暂无权限", "请登录", "passport.feishu.cn", "accounts.feishu.cn")):
                raise FetchError(
                    NEED_LOGIN,
                    "This collaborative document requires permission/login to view",
                    hint="Ask the user to enable public link viewing or paste/export the document as Markdown.",
                )
            item = backends.local_read(target, timeout=timeout)
            item["completeness"] = COMPLETENESS_PARTIAL
            return [item]

        raise FetchError(BAD_INPUT, "target must be a yuque.com, feishu.cn, larkoffice.com, or docs.qq.com URL")

    def _jina_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.jina_read(target, timeout=timeout)]
