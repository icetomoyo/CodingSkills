# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Zero-dependency HTML -> clean Markdown extractor tailored for Chinese and global web pages."""

from __future__ import annotations

import html
import json
import re
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin

# Tags whose entire subtree is discarded.
_SKIP_TAGS = frozenset({
    "script", "style", "noscript", "svg", "canvas", "iframe", "template",
    "nav", "footer", "aside", "form", "button", "input", "select", "textarea",
    "dialog", "menu", "audio", "video",
})

# Class/ID tokens strongly associated with boilerplate chrome or Chinese blog ads.
_NOISE_PATTERNS = re.compile(
    r"(?:^|[\s_-])(?:"
    r"sidebar|side-bar|aside|navbar|nav-bar|topbar|header-nav|footer|copyright|"
    r"breadcrumb|comment|comments|recommend|related|ad-box|advert|banner|popup|"
    r"modal|login-box|passport|qrcode|qr-code|share-bar|toolbar|toolbox|"
    r"toc-box|catalog|follow-btn|reward|sponsor|hot-list|right-box|left-box|"
    r"csdn-side|blog_container_aside|recommend-box|more-toolbox|template-box|"
    r"hide-article-box|hljs-button|signin"
    r")(?:$|[\s_-])",
    re.IGNORECASE,
)

# High-value main content containers (checked in priority order).
_CONTENT_HINTS = (
    ("id", "js_content"),                # 微信公众号
    ("id", "content_views"),             # CSDN
    ("id", "article_content"),           # CSDN fallback
    ("id", "cnblogs_post_body"),         # 博客园
    ("class", "rich_media_content"),     # 微信公众号
    ("class", "RichContent-inner"),      # 知乎回答
    ("class", "Post-RichTextContainer"), # 知乎专栏
    ("class", "markdown-body"),          # GitHub / 掘金 / Gitee / 语雀
    ("class", "article-content"),        # 思否 / 多数资讯站
    ("class", "articleDetailContent"),   # 36氪
    ("class", "article__content"),       # 虎嗅 / 少数派
    ("class", "content"),                # 通用正文
)

_LOGIN_WALL_TITLE_RE = re.compile(
    r"^(?:log\s*in|sign\s*in|登录|登入|注册|安全验证|访问验证|环境异常|just a moment|attention required|verify you are human|access denied)(?:\.{2,}|…|\s*[-|·:_!].*)?$",
    re.IGNORECASE,
)

_ANTIBOT_BODY_MARKERS = (
    "环境异常",
    "完成验证后即可继续访问",
    "just a moment...",
    "performing security verification",
    "attention required! | cloudflare",
    "/cdn-cgi/challenge-platform/",
    "请完成安全验证",
    "访问过于频繁",
)


def detect_block_or_wall(title: str, text: str) -> Optional[str]:
    """Return 'PLATFORM_BLOCKED', 'NEED_LOGIN', or None for extracted page content."""
    t = (title or "").strip()
    body = (text or "").strip()
    low_body = body[:3000].lower()

    if any(m in low_body for m in _ANTIBOT_BODY_MARKERS):
        return "PLATFORM_BLOCKED"
    if _LOGIN_WALL_TITLE_RE.match(t) and len(body) < 400:
        if any(w in t.lower() for w in ("验证", "异常", "moment", "cloudflare", "human", "denied")):
            return "PLATFORM_BLOCKED"
        return "NEED_LOGIN"
    if len(body) < 120:
        if re.search(r"^(?:请)?(?:登录|登入|log\s*in|sign\s*in)(?:后查看|后继续|以继续)?[。！!\s]*$", body, re.IGNORECASE):
            return "NEED_LOGIN"
    return None


def extract_meta(raw_html: str) -> Dict[str, Optional[str]]:
    """Extract title, author, description, published_at from HTML meta tags & JSON-LD."""
    meta: Dict[str, Optional[str]] = {
        "title": None,
        "author": None,
        "description": None,
        "published_at": None,
    }
    # 1. JSON-LD
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', raw_html, re.S | re.I):
        try:
            obj = json.loads(html.unescape(m.group(1).strip()))
        except ValueError:
            continue
        nodes = obj if isinstance(obj, list) else [obj]
        for node in nodes:
            if not isinstance(node, dict):
                continue
            if not meta["title"] and isinstance(node.get("headline") or node.get("name"), str):
                meta["title"] = (node.get("headline") or node.get("name")).strip()
            if not meta["published_at"] and isinstance(node.get("datePublished"), str):
                meta["published_at"] = node["datePublished"].strip()
            if not meta["author"]:
                author = node.get("author")
                if isinstance(author, dict) and isinstance(author.get("name"), str):
                    meta["author"] = author["name"].strip()
                elif isinstance(author, list) and author and isinstance(author[0], dict):
                    name = author[0].get("name")
                    if isinstance(name, str):
                        meta["author"] = name.strip()
                elif isinstance(author, str):
                    meta["author"] = author.strip()
            if not meta["description"] and isinstance(node.get("description"), str):
                meta["description"] = node["description"].strip()

    # 2. <meta> tags
    for tag in re.finditer(r"<meta\s+([^>]+?)/?>", raw_html, re.I | re.S):
        attrs = dict(re.findall(r'([a-zA-Z0-9_:-]+)\s*=\s*["\']([^"\']*)["\']', tag.group(1)))
        key = (attrs.get("property") or attrs.get("name") or "").lower()
        val = html.unescape(attrs.get("content") or "").strip()
        if not val:
            continue
        if key in ("og:title", "twitter:title") and not meta["title"]:
            meta["title"] = val
        elif key in ("author", "article:author", "og:article:author") and not meta["author"]:
            meta["author"] = val
        elif key in ("description", "og:description", "twitter:description") and not meta["description"]:
            meta["description"] = val
        elif key in ("article:published_time", "og:article:published_time", "publishdate", "pubdate") and not meta["published_at"]:
            meta["published_at"] = val

    # 3. <title> fallback
    if not meta["title"]:
        tm = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.I | re.S)
        if tm:
            meta["title"] = re.sub(r"\s+", " ", html.unescape(tm.group(1))).strip()

    return meta


def extract_element_by_attr(raw_html: str, attr_name: str, attr_value: str) -> Optional[str]:
    """Extract the inner HTML of the first element whose `id` or `class` matches `attr_value`."""
    if attr_name == "id":
        pat = re.compile(
            rf'<([a-zA-Z0-9]+)\b[^>]*\bid\s*=\s*["\']{re.escape(attr_value)}["\'][^>]*>',
            re.IGNORECASE,
        )
    else:
        pat = re.compile(
            rf'<([a-zA-Z0-9]+)\b[^>]*\bclass\s*=\s*["\'][^"\']*\b{re.escape(attr_value)}\b[^"\']*["\'][^>]*>',
            re.IGNORECASE,
        )
    m = pat.search(raw_html)
    if not m:
        return None
    tag = m.group(1).lower()
    start = m.end()
    # Walk matching open/close tags of the same name.
    token_re = re.compile(rf"<(/?){re.escape(tag)}\b[^>]*>", re.IGNORECASE)
    depth = 1
    for tm in token_re.finditer(raw_html, start):
        is_close = bool(tm.group(1))
        self_closing = tm.group(0).rstrip().endswith("/>")
        if is_close:
            depth -= 1
            if depth == 0:
                return raw_html[start:tm.start()]
        elif not self_closing:
            depth += 1
    return raw_html[start:start + 200_000]


class _MarkdownConverter(HTMLParser):
    """Lightweight HTML -> Markdown converter preserving headings, code blocks, lists, links, images."""

    def __init__(self, base_url: str = "", *, skip_noise: bool = True) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.skip_noise = skip_noise
        self._out: List[str] = []
        self._skip_depth = 0
        self._in_pre = False
        self._in_code = False
        self._code_lang = ""
        self._link_stack: List[Tuple[str, List[str]]] = []
        self._list_depth = 0
        self._in_table_cell = False

    def _emit(self, text: str) -> None:
        if self._link_stack:
            self._link_stack[-1][1].append(text)
        else:
            self._out.append(text)

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        if self._skip_depth > 0:
            if t not in ("br", "hr", "img", "meta", "link"):
                self._skip_depth += 1
            return

        attr_map = {k.lower(): (v or "") for k, v in attrs}
        style = attr_map.get("style", "").replace(" ", "").lower()
        if t in _SKIP_TAGS or "display:none" in style or "visibility:hidden" in style:
            if t not in ("br", "hr", "img", "meta", "link"):
                self._skip_depth = 1
            return
        if self.skip_noise and t in ("div", "section", "ul", "ol", "span", "header"):
            cls_id = f"{attr_map.get('id', '')} {attr_map.get('class', '')}"
            if cls_id.strip() and _NOISE_PATTERNS.search(cls_id):
                self._skip_depth = 1
                return

        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(t[1])
            self._emit(f"\n\n{'#' * level} ")
        elif t in ("p", "div", "section", "article", "blockquote"):
            if t == "blockquote":
                self._emit("\n\n> ")
            else:
                self._emit("\n\n")
        elif t == "br":
            self._emit("\n")
        elif t == "hr":
            self._emit("\n\n---\n\n")
        elif t in ("ul", "ol"):
            self._list_depth += 1
            self._emit("\n")
        elif t == "li":
            indent = "  " * max(0, self._list_depth - 1)
            self._emit(f"\n{indent}- ")
        elif t == "pre":
            self._in_pre = True
            self._code_lang = ""
            cls = attr_map.get("class", "")
            lm = re.search(r"(?:lang(?:uage)?-|prism-)([a-zA-Z0-9_+-]+)", cls)
            if lm:
                self._code_lang = lm.group(1)
            self._emit(f"\n\n```{self._code_lang}\n")
        elif t == "code":
            self._in_code = True
            if not self._in_pre:
                self._emit("`")
            elif not self._code_lang:
                cls = attr_map.get("class", "")
                lm = re.search(r"(?:lang(?:uage)?-|hljs\s+)([a-zA-Z0-9_+-]+)", cls)
                if lm and lm.group(1).lower() not in ("hljs", "code"):
                    self._code_lang = lm.group(1)
                    if self._out and self._out[-1] == "\n\n```\n":
                        self._out[-1] = f"\n\n```{self._code_lang}\n"
        elif t in ("strong", "b"):
            self._emit("**")
        elif t in ("em", "i"):
            self._emit("*")
        elif t == "a":
            href = (attr_map.get("href") or "").strip()
            if href and not href.startswith(("javascript:", "#")):
                href = urljoin(self.base_url, href) if self.base_url else href
                self._link_stack.append((href, []))
        elif t == "img":
            src = (
                attr_map.get("data-src")
                or attr_map.get("data-original")
                or attr_map.get("data-actualsrc")
                or attr_map.get("src")
                or ""
            ).strip()
            alt = (attr_map.get("alt") or "").strip()
            if src and not src.startswith("data:"):
                src = urljoin(self.base_url, src) if self.base_url else src
                self._emit(f" ![{alt}]({src}) ")
        elif t == "tr":
            self._emit("\n| ")
        elif t in ("td", "th"):
            self._in_table_cell = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self._skip_depth > 0:
            if t not in ("br", "hr", "img", "meta", "link"):
                self._skip_depth -= 1
            return

        if t in ("h1", "h2", "h3", "h4", "h5", "h6", "p", "blockquote"):
            self._emit("\n\n")
        elif t in ("ul", "ol"):
            self._list_depth = max(0, self._list_depth - 1)
            self._emit("\n")
        elif t == "pre":
            if self._in_pre:
                self._emit("\n```\n\n")
                self._in_pre = False
                self._code_lang = ""
        elif t == "code":
            if self._in_code and not self._in_pre:
                self._emit("`")
            self._in_code = False
        elif t in ("strong", "b"):
            self._emit("**")
        elif t in ("em", "i"):
            self._emit("*")
        elif t == "a" and self._link_stack:
            href, buf = self._link_stack.pop()
            label = re.sub(r"\s+", " ", "".join(buf)).strip()
            if label and label != href:
                self._emit(f"[{label}]({href})")
            elif label:
                self._emit(label)
        elif t in ("td", "th"):
            self._in_table_cell = False
            self._emit(" | ")

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._in_pre:
            self._emit(data)
            return
        text = re.sub(r"[ \t\r\n]+", " ", data)
        if text.strip():
            self._emit(text)
        elif text and self._out and not self._out[-1].endswith((" ", "\n")):
            self._emit(" ")

    def markdown(self) -> str:
        raw = "".join(self._out)
        # Clean excessive blank lines and trailing spaces while preserving code blocks.
        lines = [ln.rstrip() for ln in raw.splitlines()]
        cleaned: List[str] = []
        blank_run = 0
        for ln in lines:
            if not ln.strip():
                blank_run += 1
                if blank_run <= 2:
                    cleaned.append("")
            else:
                blank_run = 0
                cleaned.append(ln)
        return "\n".join(cleaned).strip()


def html_to_markdown(fragment: str, base_url: str = "", *, skip_noise: bool = True) -> str:
    """Convert an HTML fragment into clean Markdown."""
    parser = _MarkdownConverter(base_url=base_url, skip_noise=skip_noise)
    parser.feed(fragment)
    parser.close()
    return parser.markdown()


def extract_article(
    raw_html: str,
    url: str = "",
    *,
    preferred_selectors: Optional[List[Tuple[str, str]]] = None,
) -> Dict[str, Any]:
    """Extract {title, author, published_at, description, text} from a full HTML page."""
    meta = extract_meta(raw_html)
    selectors = list(preferred_selectors or []) + list(_CONTENT_HINTS)

    fragment: Optional[str] = None
    for attr_name, attr_val in selectors:
        found = extract_element_by_attr(raw_html, attr_name, attr_val)
        if found and len(re.sub(r"<[^>]+>", "", found).strip()) >= 80:
            fragment = found
            break

    if fragment is None:
        # Try <article> or <main>
        for tag in ("article", "main"):
            m = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", raw_html, re.I | re.S)
            if m and len(re.sub(r"<[^>]+>", "", m.group(1)).strip()) >= 80:
                fragment = m.group(1)
                break

    if fragment is None:
        body_m = re.search(r"<body\b[^>]*>(.*?)</body>", raw_html, re.I | re.S)
        fragment = body_m.group(1) if body_m else raw_html

    text = html_to_markdown(fragment, base_url=url, skip_noise=True)
    if len(text) < 60 and meta.get("description"):
        text = (text + "\n\n" + str(meta["description"])).strip()

    return {
        "title": meta["title"],
        "author": meta["author"],
        "published_at": meta["published_at"],
        "description": meta["description"],
        "text": text,
    }
