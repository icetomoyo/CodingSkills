# 海外与通用渠道能力边界（8 个）

需要查询海外站点或通用 Web 抓取的能力边界时读这份。实际动作列表可运行 `python skills/agent-fetch/scripts/fetch.py channels --region global`。

| 渠道 | 层级 | 动作 | 主后端 / 降级链 | 边界与注意 |
|---|---|---|---|---|
| `github` | direct | `search`, `read` | `gh` CLI → GitHub REST API v3 | 支持仓库搜索、仓库+README（前 50K 字符）、Issue/PR 及其前 50 条评论；无 Token 时 REST API 限 60 次/小时，配 `GITHUB_TOKEN` 或登录 `gh` 可大幅提额 |
| `youtube` | direct | `read`, `search`, `subtitle` | `yt-dlp` 优先 → oEmbed 免依赖保底；字幕走 `yt-dlp` | 没装 `yt-dlp` 时 `read` 仍可通过 oEmbed 拿到标题与频道；要拿完整简介、站内搜索和 VTT 清洗后字幕需装 `yt-dlp` |
| `reddit` | hybrid | `read`, `subreddit`, `search` | Reddit 公开 `.json` 接口 → OpenCLI | 免登即可读取帖子正文与前 20 条热门评论；若当前出口 IP 被 Reddit 风控（403/block 页），切 OpenCLI 浏览器会话 |
| `twitter` | hybrid | `read`, `search`, `profile` | 单条推文走 `api.fxtwitter.com` 免登直读 → OpenCLI；搜索/主页走 OpenCLI → 公开网页 | 单条推文链接无需登录即可拿全文与互动数；推文串深度回复与站内搜索需 OpenCLI |
| `linkedin` | browser | `jobs`, `read` | OpenCLI → 公开网页兜底 | 公开职位详情可先走公开网页；站内搜索需 OpenCLI 登录态 |
| `instagram` | browser | `search`, `read` | OpenCLI → 公开网页兜底 | 仅返回账号资料与帖子文字描述，不分析图片/视频 |
| `facebook` | browser | `search`, `read` | OpenCLI → 公开网页兜底 | 仅返回公开主页/搜索摘要，不把搜索摘要当全文 |
| `web` | direct | `read`, `search` | `read`：本地直连 HTML→Markdown 清洗 → Jina Reader → Exa；`search`：Bing CN → Exa → DuckDuckGo | 国内网络优先走本地直连与 Bing CN，避免被海外 Jina/Exa 限流卡死；遇 JS 强渲染单页会自动降级到 Jina/Exa |
