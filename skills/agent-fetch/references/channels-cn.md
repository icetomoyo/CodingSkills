# 国内渠道能力边界（16 个）

需要确认某个国内平台支持哪些动作、是否免登、或判断结果完整度时读这份。实际可用动作以 `python skills/agent-fetch/scripts/fetch.py channels --region cn` 为准。

## 一、中文技术与文档（免登直连主力）

| 渠道 | 层级 | 动作 | 主后端 / 降级链 | 边界与注意 |
|---|---|---|---|---|
| `wechat` | direct | `read`, `search` | 单篇直连 `#js_content` 清洗 → Jina；搜索走搜狗微信 → 公开搜索 | 单篇 `mp.weixin.qq.com/s/...` 免登即可拿完整 Markdown 与代码块；若遇“环境异常”立即停手交人 |
| `juejin` | direct | `search`, `read`, `hot` | 掘金官方公开 JSON API | 免登直接拿 `mark_content` 完整 Markdown 正文与热榜，稳定度极高 |
| `zhihu` | hybrid | `hot`, `read`, `search` | 热榜/专栏 API + `js-initialData` 直解 → OpenCLI → 公开网页 | 专栏和部分问答免登可读；站内深度搜索与高赞评论完整流推荐接 OpenCLI |
| `cn_tech` | direct | `read`, `search`, `sspai_hot` | 少数派走官方 API；CSDN/博客园/思否走专属正文选择器去广告 → Jina | 自动剔除 CSDN 登录复制遮罩、侧边栏与推荐流 |
| `cn_docs` | hybrid | `read` | 语雀解码 `window.appData` 全文；飞书/腾讯文档公开页直连 → Jina | 仅支持已开启“互联网可查看”的公开分享页；私有文档返回 `NEED_LOGIN` |
| `gitee` | direct | `search`, `read` | Gitee 公开 REST API v5 | 支持仓库搜索、仓库+README、Issue/PR 及前 30 条评论，免登可用 |

## 二、国内社区、资讯与行情

| 渠道 | 层级 | 动作 | 主后端 / 降级链 | 边界与注意 |
|---|---|---|---|---|
| `bilibili` | direct | `read`, `hot`, `comments`, `search`, `subtitle` | 详情/热门/精选评论走 B 站公开 API；搜索/字幕走 `bili-cli` / OpenCLI | 精选评论免登可读前 20 条热评及子回复；字幕需 `bili login` 扫码或 OpenCLI |
| `v2ex` | direct | `hot`, `node`, `read`, `user` | V2EX 官方公开 JSON API（带 curl TLS 兜底） | `read` 返回完整主题正文与公开回复 |
| `xueqiu` | direct | `quote`, `search`, `hot_posts`, `read` | 实时行情与搜股走腾讯公开接口（免登）；社区热帖走 OpenCLI | 支持 A 股（`SH600519`/`600519`）、港股（`00700`）、美股（`AAPL`）实时行情 |
| `cn_news` | direct | `flash`, `read`, `search` | 36氪快讯网关 API / 华尔街见闻实时快讯 API (`wscn`) / 虎嗅 RSS / IT之家 RSS + 正文直连清洗 | `cn_news flash 36kr` / `cn_news flash wscn` / `cn_news flash ithome` 免登拿实时科技财经快讯 |
| `douban` | hybrid | `read`, `search` | 书影音页 JSON-LD + 可见精选短评 + 小组正文直连 → Jina | 书影音条目免登拿评分、简介与精选短评；全量长评/登录限制小组需浏览器 |
| `weibo` | hybrid | `hot`, `read`, `search` | `weibo.com/ajax/side/hotSearch` + `m.weibo.cn` 移动 API → OpenCLI | 热搜免登高可用；搜索和部分长微博若触发登录墙则切 OpenCLI |

## 三、国内强反爬 / 播客 / 招聘渠道

| 渠道 | 层级 | 动作 | 主后端 / 降级链 | 边界与注意 |
|---|---|---|---|---|
| `xiaohongshu` | browser | `search`, `read`, `comments` | OpenCLI 浏览器主通道 → 公开网页兜底 | 仅返回笔记文字与已加载评论，不声称看懂图片或视频；`read` 优先使用搜索返回的完整含 `xsec_token` 链接 |
| `boss` | browser | `search`, `read` | OpenCLI 浏览器主通道 → 公开网页兜底 | 搜索列表薪资可能经过字体编码，绝不猜测数字；必须 `read` 详情页获取准确 JD |
| `douyin` | hybrid | `read`, `search` | 分享页 `_ROUTER_DATA` 元信息直解 → OpenCLI → 公开网页 | 仅返回视频文案、作者与互动统计，不解析视频画面与语音 |
| `xiaoyuzhou` | direct | `read`, `search`, `transcribe` | 单集页 `__NEXT_DATA__` 免登直取 Shownotes 与音频直链；转文字需 Groq Key + ffmpeg | 相比仅支持转文字的方案，`read` 零 Key 即可拿到完整 Shownotes 与节目元数据 |
