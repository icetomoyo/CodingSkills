# 可选工具、登录态与故障排查

遇到 `NEED_SETUP`、`NEED_LOGIN`、网络超时或需要扩展浏览器渠道时读这份。

## 1. 环境自检

先跑一次离线体检，确认本机已安装哪些可选工具与配置：

```bash
python skills/agent-fetch/scripts/fetch.py doctor --format md
```

再对具体渠道跑联网实测（可选）：

```bash
python skills/agent-fetch/scripts/fetch.py check juejin
python skills/agent-fetch/scripts/fetch.py check bilibili
```

## 2. 按需安装可选工具（核心引擎零依赖）

大部分国内/海外公开渠道（微信、掘金、V2EX、雪球行情、B站详情与热评、财联社、Gitee、GitHub REST、小宇宙 Shownotes、通用 Web）**无需任何额外依赖**。只有用到下列增强能力时才按需安装：

| 场景 | 工具 | 安装方式 |
|---|---|---|
| 小红书、Boss直聘、知乎深评、抖音站内、微博深搜、LinkedIn/X/IG/FB | **OpenCLI** | `npm install -g @jackwener/opencli`（需 Node.js，并在 Chrome 安装 OpenCLI 扩展复用登录态） |
| YouTube 搜索与完整字幕下载 | **yt-dlp** | `uv tool install yt-dlp` 或 `pip install yt-dlp` |
| B站搜索与登录字幕 | **bili-cli** | `uv tool install bilibili-cli`（字幕需用户本人执行 `bili login` 扫码） |
| GitHub 高限额与私有仓库 | **gh CLI** | 安装 GitHub CLI 并由用户本人执行 `gh auth login` |
| 播客音频切片转文字 | **ffmpeg** | 系统包管理器安装（Windows: `winget install Gyan.FFmpeg`） |

> 如果本机之前安装过 `Agent-Reach`，`agent-fetch` 会自动扫描 `~/.agent-reach/tools/` 下已有的 `opencli` / `bili` / `ffmpeg`，无需重复安装。

## 3. 配置代理与 API Key

所有凭据保存在 `~/.agent-fetch/config.json`（或通过环境变量注入），由用户本人在终端设置，绝不在对话中粘贴明文密钥：

```bash
# 国内访问海外站点（YouTube / Reddit / Twitter / Exa）时可配置代理
python skills/agent-fetch/scripts/fetch.py config set proxy http://127.0.0.1:7890

# 提高 GitHub API 限额（也支持环境变量 GITHUB_TOKEN / GH_TOKEN）
python skills/agent-fetch/scripts/fetch.py config set github_token <token>

# 小宇宙/YouTube 语音转文字（也支持环境变量 GROQ_API_KEY）
python skills/agent-fetch/scripts/fetch.py config set groq_api_key <key>
```

## 4. 登录与风控处理原则

1. **绝不代登、绝不要密码**：遇到 `NEED_LOGIN` 时，请用户在自己的浏览器登录对应平台（若走 OpenCLI，确认扩展已连接），完成后再重新运行原命令。
2. **熔断与冷却**：后端失败后会自动短暂停用 60–120 秒并尝试下一个后端；确认平台限流（`RATE_LIMITED`）后全渠道进入冷却。调试时可用 `--no-cache` 跳过本地冷却状态。
3. **强制指定后端**：
   - 只看公开网页兜底：`--backend public-web`
   - 强制用 Jina Reader 渲染 JS 重度页面：`--backend jina`
   - 强制用 OpenCLI：`--backend opencli`
