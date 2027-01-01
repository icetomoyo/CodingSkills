# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Unit tests for agent-fetch core engine, extractors, routing, and parsers."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import fetch  # noqa: E402
from channels import ALL_CHANNELS, detect_channel, get_channel  # noqa: E402
from channels.wechat import parse_wechat_article  # noqa: E402
from channels.xiaoyuzhou import parse_xiaoyuzhou_episode  # noqa: E402
from channels.xueqiu import _tencent_code, _xueqiu_symbol  # noqa: E402
from channels.youtube import vtt_to_text  # noqa: E402
from engine.core import (  # noqa: E402
    BAD_INPUT,
    PLATFORM_BLOCKED,
    RATE_LIMITED,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    Param,
    make_item,
)
from engine.dispatch import run_action  # noqa: E402
from engine.html_extract import detect_block_or_wall, extract_article, html_to_markdown  # noqa: E402
from engine.http_client import host_matches, normalize_public_http_url  # noqa: E402


class TestURLAndSSRF(unittest.TestCase):
    def test_public_url_accepted(self):
        self.assertEqual(
            normalize_public_http_url("https://mp.weixin.qq.com/s/abc#frag"),
            "https://mp.weixin.qq.com/s/abc",
        )
        self.assertEqual(normalize_public_http_url("juejin.cn/post/123"), "https://juejin.cn/post/123")

    def test_private_and_non_http_rejected(self):
        for bad in (
            "file:///etc/passwd",
            "http://localhost:8080/admin",
            "http://127.0.0.1/secret",
            "http://10.0.0.1/internal",
            "http://192.168.1.1/router",
            "http://169.254.169.254/latest/meta-data/",
            "https://user:pass@example.com/",
        ):
            with self.assertRaises(ValueError, msg=f"Should reject {bad}"):
                normalize_public_http_url(bad)

    def test_host_matches(self):
        self.assertTrue(host_matches("https://mp.weixin.qq.com/s/1", "mp.weixin.qq.com"))
        self.assertTrue(host_matches("https://blog.csdn.net/a/article/details/1", "csdn.net"))
        self.assertFalse(host_matches("https://evilcsdn.net/a", "csdn.net"))


class TestChannelRouting(unittest.TestCase):
    def test_registry_has_expected_channels(self):
        self.assertGreaterEqual(len(ALL_CHANNELS), 24)
        for name in (
            "wechat", "zhihu", "juejin", "cn_tech", "cn_docs", "gitee",
            "cn_news", "douban", "weibo", "douyin", "bilibili", "v2ex",
            "xueqiu", "xiaohongshu", "boss", "xiaoyuzhou",
            "github", "youtube", "reddit", "twitter", "linkedin", "instagram", "facebook", "web",
        ):
            self.assertIsNotNone(get_channel(name), f"Missing channel: {name}")

    def test_detect_channel_routes_domestic_and_global_urls(self):
        cases = {
            "https://mp.weixin.qq.com/s/abcdefg": "wechat",
            "https://zhuanlan.zhihu.com/p/123456": "zhihu",
            "https://juejin.cn/post/7123456789": "juejin",
            "https://blog.csdn.net/user/article/details/123": "cn_tech",
            "https://www.cnblogs.com/user/p/123.html": "cn_tech",
            "https://sspai.com/post/88888": "cn_tech",
            "https://www.yuque.com/org/book/doc": "cn_docs",
            "https://bytedance.feishu.cn/docx/abc": "cn_docs",
            "https://gitee.com/mindspore/mindspore": "gitee",
            "https://www.cls.cn/detail/12345": "cn_news",
            "https://36kr.com/p/12345": "cn_news",
            "https://movie.douban.com/subject/1292052/": "douban",
            "https://m.weibo.cn/detail/123456": "weibo",
            "https://www.douyin.com/video/123456": "douyin",
            "https://www.bilibili.com/video/BV1xx411c7mD": "bilibili",
            "https://www.v2ex.com/t/1000": "v2ex",
            "https://xueqiu.com/S/SH600519": "xueqiu",
            "https://www.xiaohongshu.com/explore/abc": "xiaohongshu",
            "https://www.zhipin.com/job_detail/abc.html": "boss",
            "https://www.xiaoyuzhoufm.com/episode/abc": "xiaoyuzhou",
            "https://github.com/python/cpython": "github",
            "https://www.youtube.com/watch?v=jNQXAC9IVRw": "youtube",
            "https://www.reddit.com/r/Python/comments/abc/test/": "reddit",
            "https://x.com/jack/status/20": "twitter",
            "https://example.com/blog/post": "web",
        }
        for url, expected in cases.items():
            self.assertEqual(detect_channel(url).name, expected, f"Routing failed for {url}")


class TestHTMLExtractionAndParsers(unittest.TestCase):
    def test_html_to_markdown_strips_noise_and_keeps_code(self):
        sample = """
        <html><head><title>测试文章</title></head><body>
          <div class="sidebar">广告侧边栏</div>
          <article id="content_views">
            <h1>标题一</h1>
            <p>第一段正文，包含 <a href="/doc">相对链接</a> 和 <strong>加粗</strong>。</p>
            <pre class="language-python"><code>print("hello")</code></pre>
            <img data-src="https://img.example.com/a.png" alt="示意图" />
          </article>
          <footer>版权声明</footer>
        </body></html>
        """
        out = extract_article(sample, url="https://blog.csdn.net/u/article/details/1")
        self.assertEqual(out["title"], "测试文章")
        self.assertIn("# 标题一", out["text"])
        self.assertIn("[相对链接](https://blog.csdn.net/doc)", out["text"])
        self.assertIn("```python", out["text"])
        self.assertIn('print("hello")', out["text"])
        self.assertIn("![示意图](https://img.example.com/a.png)", out["text"])
        self.assertNotIn("广告侧边栏", out["text"])
        self.assertNotIn("版权声明", out["text"])

    def test_wechat_parser_extracts_body_and_detects_block(self):
        sample = """
        <html><script>
        var msg_title = '深度解析 Agent 架构';
        var nickname = htmlDecode("极客研究");
        var ct = "1700000000";
        </script>
        <div id="js_content"><p>这是一篇完整的微信公众号技术文章正文内容，用于验证抽取器的准确性。</p></div></html>
        """
        item = parse_wechat_article(sample, "https://mp.weixin.qq.com/s/test")
        self.assertEqual(item["title"], "深度解析 Agent 架构")
        self.assertEqual(item["author"], "极客研究")
        self.assertEqual(item["published_at"], "2023-11-14T22:13:20Z")
        self.assertIn("微信公众号技术文章正文", item["text"])

        blocked_html = "<div>环境异常，当前环境异常，完成验证后即可继续访问</div>"
        with self.assertRaises(FetchError) as ctx:
            parse_wechat_article(blocked_html, "https://mp.weixin.qq.com/s/blocked")
        self.assertEqual(ctx.exception.code, PLATFORM_BLOCKED)

    def test_xiaoyuzhou_parser(self):
        payload = {
            "props": {
                "pageProps": {
                    "episode": {
                        "eid": "ep123",
                        "title": "第 10 期：AI 工程实践",
                        "podcast": {"title": "代码电台"},
                        "pubDate": "2026-01-01T00:00:00Z",
                        "duration": 3600,
                        "shownotes": "<p>本期聊 <strong>Agent</strong> 架构。</p>",
                        "enclosure": {"url": "https://cdn.example.com/ep123.m4a"},
                    }
                }
            }
        }
        raw_html = f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps(payload)}</script></html>'
        item = parse_xiaoyuzhou_episode(raw_html, "https://www.xiaoyuzhoufm.com/episode/ep123")
        self.assertEqual(item["title"], "第 10 期：AI 工程实践")
        self.assertEqual(item["author"], "代码电台")
        self.assertIn("**Agent**", item["text"])
        self.assertEqual(item["raw"]["audio_url"], "https://cdn.example.com/ep123.m4a")

    def test_xueqiu_symbol_mapping(self):
        self.assertEqual(_tencent_code("600519"), "sh600519")
        self.assertEqual(_tencent_code("00700"), "hk00700")
        self.assertEqual(_tencent_code("AAPL"), "usAAPL")
        self.assertEqual(_xueqiu_symbol("sh", "600519"), "SH600519")
        self.assertEqual(_xueqiu_symbol("us", "AAPL.OQ"), "AAPL")

    def test_vtt_cleaner(self):
        vtt = "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nHello <c>world</c>\n\n00:00:03.000 --> 00:00:05.000\nHello world\nSecond line\n"
        self.assertEqual(vtt_to_text(vtt), "Hello world\nSecond line")

    def test_block_and_wall_detection(self):
        self.assertEqual(detect_block_or_wall("Just a moment...", "Checking..."), "PLATFORM_BLOCKED")
        self.assertEqual(detect_block_or_wall("登录", "请登录后继续"), "NEED_LOGIN")
        self.assertIsNone(detect_block_or_wall("正常文章", "这是足够长的文章正文内容，说明页面并没有被拦截。"))


class _DummyChannel(Channel):
    name = "dummy"
    description = "Dummy test channel"
    actions = (
        Action(
            "run",
            "Test fallback and terminal error",
            (Param("mode", "ok | fallback | block | rate"),),
            (("primary", "_primary"), ("backup", "_backup")),
        ),
    )

    def can_handle(self, url: str) -> bool:
        return False

    def _primary(self, *, mode: str, timeout: float):
        if mode == "ok":
            return [make_item(title="Primary OK", text="body")]
        if mode == "fallback":
            raise FetchError(UPSTREAM_BROKEN, "primary down")
        if mode == "block":
            raise FetchError(PLATFORM_BLOCKED, "captcha")
        if mode == "rate":
            raise FetchError(RATE_LIMITED, "429", retry_after_seconds=60)
        return []

    def _backup(self, *, mode: str, timeout: float):
        return [make_item(title="Backup OK", text="recovered")]


class TestDispatcherAndCLI(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._prev_home = os.environ.get("AGENT_FETCH_HOME")
        os.environ["AGENT_FETCH_HOME"] = self._tmp.name

    def tearDown(self):
        if self._prev_home is None:
            os.environ.pop("AGENT_FETCH_HOME", None)
        else:
            os.environ["AGENT_FETCH_HOME"] = self._prev_home
        self._tmp.cleanup()

    def test_fallback_on_upstream_broken(self):
        ch = _DummyChannel()
        env = run_action(ch, "run", {"mode": "fallback"})
        self.assertTrue(env["ok"])
        self.assertEqual(env["backend"], "backup")
        self.assertEqual(len(env["meta"]["attempts"]), 2)

    def test_terminal_error_stops_immediately_without_fallback(self):
        ch = _DummyChannel()
        env = run_action(ch, "run", {"mode": "block"})
        self.assertFalse(env["ok"])
        self.assertEqual(env["error"]["code"], PLATFORM_BLOCKED)
        self.assertEqual(len(env["meta"]["attempts"]), 1)

    def test_rate_limit_triggers_channel_cooldown(self):
        ch = _DummyChannel()
        first = run_action(ch, "run", {"mode": "rate"})
        self.assertFalse(first["ok"])
        self.assertEqual(first["error"]["code"], RATE_LIMITED)
        second = run_action(ch, "run", {"mode": "ok"})
        self.assertFalse(second["ok"])
        self.assertEqual(second["error"]["code"], RATE_LIMITED)

    def test_invalid_action_returns_bad_input(self):
        ch = _DummyChannel()
        env = run_action(ch, "nope", {})
        self.assertFalse(env["ok"])
        self.assertEqual(env["error"]["code"], BAD_INPUT)

    def test_cli_channels_and_doctor(self):
        with mock.patch("builtins.print") as mp:
            self.assertEqual(fetch.main(["channels"]), 0)
            payload = json.loads(mp.call_args[0][0])
            self.assertTrue(payload["ok"])
            self.assertGreaterEqual(payload["count"], 24)
        with mock.patch("builtins.print") as mp:
            self.assertEqual(fetch.main(["doctor"]), 0)
            doc = json.loads(mp.call_args[0][0])
            self.assertTrue(doc["ok"])
            self.assertGreaterEqual(doc["cn_channels"], 16)


if __name__ == "__main__":
    unittest.main()
