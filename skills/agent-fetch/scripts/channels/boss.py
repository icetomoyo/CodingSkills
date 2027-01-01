# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Boss Zhipin (Boss直聘) — job search & JD reading via OpenCLI with salary-encoding guard."""

from __future__ import annotations

import re
from typing import List

from engine import backends
from engine.core import (
    BAD_INPUT,
    COMPLETENESS_FULL,
    COMPLETENESS_PARTIAL,
    Action,
    Channel,
    FetchError,
    Param,
)
from engine.http_client import host_matches

_JOB_ID_RE = re.compile(r"/job_detail/([A-Za-z0-9_-]+)\.html")


class BossChannel(Channel):
    name = "boss"
    description = "Boss直聘职位搜索与 JD 详情（OpenCLI 浏览器通道 + 薪资字体加密防护）"
    region = "cn"
    tier = "browser"
    domains = ("zhipin.com",)
    optional_tools = ("opencli",)

    actions = (
        Action(
            "search",
            "Search Boss Zhipin jobs (note: salary may be font-encoded in search results; read JD for exact figures)",
            (
                Param("query", "job keywords"),
                Param("city", "city name, e.g. 深圳", required=False, default="全国"),
                Param("limit", "max results", required=False, type=int, default=10),
            ),
            (("opencli", "_opencli_search"),),
            timeout=60,
            public_web=("zhipin.com/job_detail/",),
        ),
        Action(
            "read",
            "Read full JD for a direct Boss Zhipin job URL",
            (Param("target", "https://www.zhipin.com/job_detail/<id>.html"),),
            (("opencli", "_opencli_read"),),
            timeout=60,
            public_web=("zhipin.com/job_detail/",),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return host_matches(url, "zhipin.com")

    def _opencli_search(self, *, query: str, city: str, limit: int, timeout: float) -> List[dict]:
        rows = backends.opencli_call(
            "boss", ["search", query, "--city", city or "全国", "--limit", str(limit)], timeout=timeout
        )
        return backends.opencli_to_items(rows, completeness=COMPLETENESS_PARTIAL)[:limit]

    def _opencli_read(self, *, target: str, timeout: float) -> List[dict]:
        m = _JOB_ID_RE.search(str(target))
        if not host_matches(target, "zhipin.com") or not m:
            raise FetchError(BAD_INPUT, "target must be a direct zhipin.com/job_detail/<id>.html URL")
        rows = backends.opencli_call("boss", ["detail", m.group(1)], timeout=timeout)
        return backends.opencli_to_items(rows, completeness=COMPLETENESS_FULL)[:1]
