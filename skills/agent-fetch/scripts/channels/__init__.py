# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Channel registry and automatic URL routing for agent-fetch."""

from __future__ import annotations

from typing import Dict, List, Optional

from engine.core import Channel

from .bilibili import BilibiliChannel
from .boss import BossChannel
from .cn_docs import CnDocsChannel
from .cn_news import CnNewsChannel
from .cn_tech import CnTechChannel
from .douban import DoubanChannel
from .douyin import DouyinChannel
from .gitee import GiteeChannel
from .github import GitHubChannel
from .juejin import JuejinChannel
from .reddit import RedditChannel
from .social_global import FacebookChannel, InstagramChannel, LinkedInChannel
from .twitter import TwitterChannel
from .v2ex import V2EXChannel
from .web import WebChannel
from .wechat import WeChatChannel
from .weibo import WeiboChannel
from .xiaohongshu import XiaoHongShuChannel
from .xiaoyuzhou import XiaoyuzhouChannel
from .xueqiu import XueqiuChannel
from .youtube import YouTubeChannel
from .zhihu import ZhihuChannel

# Order matters: specific site channels come before universal WebChannel fallback.
ALL_CHANNELS: List[Channel] = [
    # ── 国内技术、文档与内容（特色增量） ──
    WeChatChannel(),
    ZhihuChannel(),
    JuejinChannel(),
    CnTechChannel(),
    CnDocsChannel(),
    GiteeChannel(),
    CnNewsChannel(),
    DoubanChannel(),
    WeiboChannel(),
    DouyinChannel(),
    # ── 国内社区、视频、金融、招聘、播客（对齐并增强 Agent-Reach） ──
    BilibiliChannel(),
    V2EXChannel(),
    XueqiuChannel(),
    XiaoHongShuChannel(),
    BossChannel(),
    XiaoyuzhouChannel(),
    # ── 海外与通用 ──
    GitHubChannel(),
    YouTubeChannel(),
    RedditChannel(),
    TwitterChannel(),
    LinkedInChannel(),
    InstagramChannel(),
    FacebookChannel(),
    WebChannel(),
]

CHANNEL_MAP: Dict[str, Channel] = {ch.name: ch for ch in ALL_CHANNELS}


def get_channel(name: str) -> Optional[Channel]:
    return CHANNEL_MAP.get(name.lower().strip())


def detect_channel(url: str) -> Channel:
    """Return the first channel capable of handling `url`, falling back to WebChannel."""
    for ch in ALL_CHANNELS:
        if ch.name != "web" and ch.can_handle(url):
            return ch
    return CHANNEL_MAP["web"]
