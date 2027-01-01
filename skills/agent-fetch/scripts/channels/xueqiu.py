# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Xueqiu (雪球) — real-time A/HK/US stock quotes via Tencent public API + Xueqiu community via OpenCLI."""

from __future__ import annotations

import json
import re
import urllib.parse
from typing import List

from engine import backends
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
)
from engine.http_client import host_matches, http_get_bytes

_TENCENT_US_VENUE_RE = re.compile(r"\.(?:N|OQ|AM|PS)$")


def _tencent_code(symbol: str) -> str:
    s = str(symbol).strip().upper()
    if re.fullmatch(r"(SH|SZ|BJ)\d{6}", s):
        return s.lower()
    if re.fullmatch(r"\d{6}", s):
        if s.startswith("920"):
            return "bj" + s
        prefix = "sh" if s[0] in "569" else ("bj" if s[0] in "48" else "sz")
        return prefix + s
    if re.fullmatch(r"HK\d{1,5}", s):
        return "hk" + s[2:].zfill(5)
    if re.fullmatch(r"\d{1,5}", s):
        return "hk" + s.zfill(5)
    if re.fullmatch(r"[A-Z][A-Z.\-]{0,9}", s):
        return "us" + s
    raise FetchError(BAD_INPUT, "symbol must look like SH600519, 600519, 00700, or AAPL")


def _xueqiu_symbol(market: str, code: str) -> str:
    m = market.lower()
    if m in ("sh", "sz", "bj"):
        return m.upper() + code
    if m == "hk":
        return code
    return _TENCENT_US_VENUE_RE.sub("", code.upper())


class XueqiuChannel(Channel):
    name = "xueqiu"
    description = "雪球/A股港美股实时行情与搜股（腾讯行情免登）及雪球社区热帖（OpenCLI）"
    region = "cn"
    tier = "direct"
    domains = ("xueqiu.com",)
    optional_tools = ("opencli",)

    actions = (
        Action(
            "quote",
            "Real-time stock quote for A-share, HK, or US stocks (no login)",
            (Param("symbol", "e.g. SH600519, 600519, 00700, AAPL"),),
            (("tencent-quote", "_tencent_quote"),),
            live_test={"symbol": "SH600519"},
        ),
        Action(
            "search",
            "Search stocks by Chinese name, ticker, or code (no login)",
            (
                Param("query", "name or code, e.g. 茅台"),
                Param("limit", "max results", required=False, type=int, default=5),
            ),
            (("tencent-smartbox", "_tencent_search"),),
            live_test={"query": "茅台", "limit": 3},
        ),
        Action(
            "hot_posts",
            "Trending Xueqiu community posts (OpenCLI)",
            (Param("limit", "max items", required=False, type=int, default=10),),
            (("opencli", "_opencli_hot_posts"),),
            public_web=("xueqiu.com/",),
        ),
        Action(
            "read",
            "Read a Xueqiu post or stock page",
            (Param("target", "xueqiu.com URL"),),
            (("opencli", "_opencli_read"),),
            public_web=("xueqiu.com/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "xueqiu.com")

    def _tencent_quote(self, *, symbol: str, timeout: float) -> List[dict]:
        code = _tencent_code(symbol)
        _, _, _, raw = http_get_bytes(f"https://qt.gtimg.cn/q={code}", timeout=timeout)
        body = raw.decode("gb18030", errors="replace")
        m = re.search(r'="([^"]*)"', body)
        if not m or m.group(1).count("~") < 34:
            raise FetchError(NOT_FOUND, f"No stock quote found for {symbol}")
        f = m.group(1).split("~")
        xq = _xueqiu_symbol(code[:2], f[2])
        quote = {
            "symbol": xq,
            "name": f[1],
            "current": f[3],
            "last_close": f[4],
            "open": f[5],
            "change": f[31],
            "percent": f[32],
            "high": f[33],
            "low": f[34],
            "time": f[30],
        }
        return [
            make_item(
                title=f"{f[1]} ({xq})",
                url=f"https://xueqiu.com/S/{xq}",
                text=f"{f[1]} ({xq}) 现价 {f[3]} | 涨跌 {f[31]} ({f[32]}%) | 今开 {f[5]} 最高 {f[33]} 最低 {f[34]} | 时间 {f[30]}",
                completeness=COMPLETENESS_FULL,
                raw=quote,
            )
        ]

    def _tencent_search(self, *, query: str, limit: int, timeout: float) -> List[dict]:
        q = urllib.parse.quote(query)
        _, _, _, raw = http_get_bytes(f"https://smartbox.gtimg.cn/s3/?v=2&q={q}&t=all", timeout=timeout)
        body = raw.decode("utf-8", errors="replace")
        m = re.search(r'="([^"]*)"', body)
        if not m or m.group(1) in ("", "N"):
            raise FetchError(NOT_FOUND, f"No stocks matched '{query}'")
        decoded = json.loads(f'"{m.group(1)}"')
        items: List[dict] = []
        for entry in decoded.split("^")[:limit]:
            parts = entry.split("~")
            if len(parts) < 3:
                continue
            market, code, name = parts[0], parts[1], parts[2]
            xq = _xueqiu_symbol(market, code)
            items.append(
                make_item(
                    title=f"{name} ({xq})",
                    url=f"https://xueqiu.com/S/{xq}",
                    text=f"{name} | 代码 {xq} | 市场 {market.upper()}",
                    completeness=COMPLETENESS_SUMMARY,
                    raw={"symbol": xq, "name": name, "market": market},
                )
            )
        return items

    def _opencli_hot_posts(self, *, limit: int, timeout: float) -> List[dict]:
        return backends.opencli_to_items(
            backends.opencli_call("xueqiu", ["hot", "--limit", str(limit)], timeout=timeout)
        )[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        return [backends.local_read(target, timeout=timeout)]
