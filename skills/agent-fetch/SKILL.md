---
name: agent-fetch
description: >
  多平台只读内容抓取与搜索（零安装 Python 引擎，国内站点深度覆盖）。
  触发分支：(1) 用户贴出或查询国内站点——微信公众号、知乎、掘金、CSDN/博客园/思否/少数派、语雀/飞书/腾讯文档公开页、Gitee、财联社电报/36氪/虎嗅、豆瓣、微博、抖音、B站、V2EX、雪球/A股港美股行情、小红书、Boss直聘、小宇宙播客；
  (2) 用户查询海外站点——GitHub、YouTube、Reddit、Twitter/X、LinkedIn、Instagram、Facebook；
  (3) 自带网页读取拿不到正文或国内直连超时，需要本地 DOM 清洗/批量抓取；
  (4) `research` skill 需要获取一手网页或社区原始讨论作为引用源。
---

# Agent Fetch（多平台只读抓取）

一个零外部依赖的 Python 引擎读取 24 个国内外平台，本地直连正文清洗与公开 API 优先，登录站点可选对接 OpenCLI。脚本入口固定为本 skill 目录下的 `scripts/fetch.py`。

```bash
python skills/agent-fetch/scripts/fetch.py read <url> [--format json|md]
python skills/agent-fetch/scripts/fetch.py batch <url1> <url2> ... --format md
python skills/agent-fetch/scripts/fetch.py <channel> <action> [args...] [--limit N]
python skills/agent-fetch/scripts/fetch.py channels [--region cn|global]
python skills/agent-fetch/scripts/fetch.py doctor
```

> 若 skill 安装在 `~/.claude/skills/agent-fetch/` 或其他根目录，将命令前缀替换为该 skill 的实际路径。

## 执行步骤

1. **选路（公开直连优先）**：
   - 已有具体链接 → 直接跑 `fetch.py read <url>`（按域名自动路由到专属解析器，未命中时回落 `web` 本地正文清洗 → Jina → Exa）。
   - 多条链接横向对比 → 用 `fetch.py batch <url...> --format md` 一次并发拉取。
   - 按平台搜索/热榜/行情/快讯 → 跑 `fetch.py <channel> <action> ...`；不确定动作或参数时先跑 `fetch.py channels`。
   - 只需通用公开事实且自带搜索已返回完整答案时，直接交付已有结果。
2. **核对完整度（Completeness Honesty）**：
   - 检查每条结果的 `completeness`（`full` / `partial` / `summary` / `shell`）与 `meta.access`。
   - 摘要、页面壳、评论计数和未加载回复都不是完整正文；向用户交付时明确标出实际拿到的是全文、摘要还是部分评论。
3. **按错误码收口（无盲目重试）**：
   - `ok: true` → 基于 `items` 交付结果，保留原始 URL 作为引用。
   - `ok: false` → 严格按下方错误码状态机处理，绝不循环重试或私自绕过验证。

## 错误码状态机

| `error.code` | 动作 |
|---|---|
| `NEED_SETUP` | 缺可选工具或 Key（如 `opencli`、`yt-dlp`、`bili`、`GROQ_API_KEY`）。交付已获得的公开降级结果，并按 [auth-and-tools.md](references/auth-and-tools.md) 给出安装/配置命令 |
| `NEED_LOGIN` | 保留已有公开结果并停手；说明该路径需要用户在自己浏览器登录（或通过 OpenCLI 连接已登录会话），由用户本人完成 |
| `PLATFORM_BLOCKED` | 触发验证码/风控/环境异常。**立即停手**，告知平台与原因，请用户在浏览器手动打开或提供文本 |
| `RATE_LIMITED` | 平台限流，引擎已写入冷却。按 `retry_after_seconds` 等待，停止继续请求该渠道 |
| `UPSTREAM_BROKEN` | 上游接口变更或页面结构变化。报出平台名与原始 `message`；需要确认本地环境时跑一次 `fetch.py doctor` |
| `TIMEOUT` | 增大 `--timeout` 重试至多一次，或改用 `--backend public-web` 试公开缓存；区分网络超时与登录失效 |
| `NOT_FOUND` | 链接失效或 ID 错误，向用户核对目标 |
| `BAD_INPUT` | 参数不合法，先查 `fetch.py channels` 修正参数 |

## 平台硬规则

- **小红书 / 抖音 / Instagram**：只返回文字与元信息，明确说明未分析图片或视频画面。
- **Boss 直聘**：搜索结果可能带字体加密薪资，读取具体职位详情 URL 后再引用精确薪资数字。
- **微信公众号 / 语雀 / 飞书**：直连遇到“环境异常”或“无权限访问”时直接交人，不反复刷新。
- **只读与凭据边界**：仅执行查询与读取；凭据（代理、Token、Key）交由用户在自己终端通过 `fetch.py config set` 或环境变量配置，绝不在对话中索要密码或输出 Cookie。

## 按需查阅的参考（渐进披露）

- 查询国内 16 个渠道的动作清单、免登边界与避坑 → 读 [references/channels-cn.md](references/channels-cn.md)
- 查询海外 7 个渠道与通用 Web 渠道的能力边界 → 读 [references/channels-global.md](references/channels-global.md)
- 遇到 `NEED_SETUP` / `NEED_LOGIN`、配置 OpenCLI/代理/Key 或排障 → 读 [references/auth-and-tools.md](references/auth-and-tools.md)

## 完成判据

- [ ] 每个交付条目均来自真实抓取响应，附带可核对的来源 URL
- [ ] 已按 `completeness` 诚实说明结果范围（全文 / 摘要 / 部分评论），未把摘要或页面壳充当正文
- [ ] 遇到 `PLATFORM_BLOCKED` / `RATE_LIMITED` / `NEED_LOGIN` 时立即停手并给出清晰下一步，未循环重试
- [ ] 全程只读，未索要密码或泄露本地凭据

## 与其他 skill 的关系

- `research`：当调研需要读取微信公众号、掘金、知乎、GitHub Issue、V2EX 等一手源时，由 `agent-fetch` 拉取干净 Markdown/JSON 原文并保留 URL 引用。
