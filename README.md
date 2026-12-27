<p align="center">
  <img src="docs/assets/hero-zh.png" alt="CodingSkills — 双层调用架构 · 人驱动交付闭环 · 24 渠道零安装抓取引擎" width="100%" />
</p>

<p align="center">
  <strong>简体中文</strong> &ensp;·&ensp; <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v0.8.0-c44108?style=flat-square" alt="Version v0.8.0" />
  <img src="https://img.shields.io/badge/Skills-26%20(13%20Primitives%20%2B%2013%20Cmds)-1f2430?style=flat-square" alt="26 Skills" />
  <img src="https://img.shields.io/badge/agent--fetch-24%20Channels%20Zero--Install-1f5b8f?style=flat-square" alt="agent-fetch 24 Channels" />
  <img src="https://img.shields.io/badge/License-MIT-525b6c?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="#为什么是-codingskills">核心理念</a> &ensp;·&ensp;
  <a href="#双层架构与持久化记忆">架构图示</a> &ensp;·&ensp;
  <a href="#端到端工程交付链路">交付链路</a> &ensp;·&ensp;
  <a href="#特色引擎agent-fetch24-渠道国内外只读抓取">agent-fetch</a> &ensp;·&ensp;
  <a href="#26-个-skill-全景清单">Skill 清单</a> &ensp;·&ensp;
  <a href="#快速开始">快速安装</a>
</p>

---

> **给 AI 编程代理装上真正的工程纪律**：从需求质询、一手调研抓取、垂直拆票、测试先行与独立子代理构建，到双轴代码评审和版本发布——每一步可预测、可追踪、可跨会话续接。

## 为什么是 CodingSkills？

把几十份零散 Prompt 塞进系统提示词，只会撑爆上下文窗口、让 Agent 凭感觉乱跑。**CodingSkills** 用四条工程约束解决这两个痛点：

| 痛点 | CodingSkills 的解法 |
|---|---|
| **提示词太长，常驻上下文爆炸** | **调用二分架构**：13 个高频原语由模型自然语言自主触发；13 个流程命令设 `disable-model-invocation: true`，**零常驻上下文成本**，仅在人敲 `/name` 时加载。 |
| **Agent 一口气写完，方向偏了才发现** | **人驱动交付链**：`/to-spec` → `/to-tickets` → `/implement(-spec)` → `/smart-release` 由人逐步敲命令推进，每步产出落盘设计块，关键节点先对齐再动代码。 |
| **长会话上下文压缩后记忆丢失** | **Markdown Tracker 持久化**：状态住在仓库的 `FEATURE_LIST.md`、`KNOWN_ISSUES.md`、`GLOSSARY.md`、`docs/adr/` 与 `HANDOFF.md` 中，换模型、换会话无缝续接。 |
| **AI 调研读不到国内站点与一手原帖** | **内置 `agent-fetch` 零安装引擎**：纯 Python 标准库覆盖 **24 个国内外高频站点**（微信公众号、知乎、掘金、B站、V2EX、雪球、36氪、语雀、GitHub、Reddit 等），直接喂给 `research` 产出带引用笔记。 |

---

## 双层架构与持久化记忆

<p align="center">
  <img src="docs/assets/architecture-zh.png" alt="CodingSkills 双层调用架构与持久化状态图" width="100%" />
</p>

- **01 · User-Invoked（13 个流程入口）**：人敲 `/to-spec`、`/implement-spec`、`/handoff` 等触发，不占用日常对话 token，负责编排阶段与落盘。
- **02 · Model Primitives（13 个能力原语）**：`grilling`、`tdd`、`code-review`、`agent-fetch`、`writing-for-agents` 等可被自然语言直接唤起，也可被上层命令组合调用。
- **03 · Tracker Memory（单一事实源）**：需求设计块、缺陷清单、领域词汇表、ADR 与调研笔记全部留在 Git 仓库中，所有 Skill 均按 [`writing-for-agents`](skills/writing-for-agents/SKILL.md) 方法论精修与审计。

---

## 端到端工程交付链路

<p align="center">
  <img src="docs/assets/workflow-zh.png" alt="CodingSkills 人驱动端到端工程交付链路图" width="100%" />
</p>

### 30 秒场景速查

| 你想做什么 | 推荐链路 |
|---|---|
| **从零做一个新功能** | `feature-manager` 建块 →（可选 `prototype` 验手感）→ `/to-spec` → `/to-tickets` → `/implement`（单票）或 `/implement-spec`（多票 DAG 全新子代理）→ `pr` → `/smart-release` |
| **定位并修复棘手 Bug** | `issue-manager` 登记 → `diagnosing-bugs`（反馈循环 → 复现 → 假设 → 探针）→ `/implement` → `issue-manager` 归档 |
| **治理存量代码架构** | `/improve-codebase-architecture`（`git log` 热点扫描 + 自包含 HTML 报告）→ `codebase-design` + `grilling` + `domain-modeling` |
| **做一手资料技术调研** | `agent-fetch` 抓取微信/掘金/知乎/GitHub/V2EX 原文 → `research` 后台子代理产出带引用 `docs/research/*.md` |
| **不确定该用哪个 Skill** | 直接敲 `/which-skill`，描述你的场景即可自动路由 |

---

## 特色引擎：`agent-fetch`（24 渠道国内外只读抓取）

<p align="center">
  <img src="docs/assets/agent-fetch-zh.png" alt="agent-fetch 24 渠道双层抓取与熔断降级管线图" width="100%" />
</p>

借鉴 [Agent-Reach](https://github.com/Panniantong/Agent-Reach) 的只读信封与错误码状态机思想，**[`agent-fetch`](skills/agent-fetch/SKILL.md)** 面向中文开发者与自包含项目场景做了深度重构：

- **零安装即插即用**：核心引擎位于 [`skills/agent-fetch/scripts/fetch.py`](skills/agent-fetch/scripts/fetch.py)，纯 Python 3.10+ 标准库驱动，无需 `pip install`，复制目录即可运行。
- **国内网络友好**：免登公开 API + 纯 Python HTML→Markdown 正文清洗优先（自动去 CSDN/微信广告与导航噪点），Bing CN / Jina / Exa 仅作兜底，不绑死海外 SaaS。
- **双层扩展与安全边界**：内置 SSRF 内网拦截、每后端熔断冷却与严格错误码状态机（遇 `PLATFORM_BLOCKED` / `NEED_LOGIN` / `RATE_LIMITED` 立即停手交人，绝不循环重试或索要密码）；小红书/Boss/抖音等登录站点按需无缝对接 OpenCLI。
- **双模输出 + 批量并发**：原生支持 `--format json | md` 与 `batch` 多链接并发抓取，每条结果显式标注 `completeness`（`full` / `partial` / `summary`）。

```bash
# 离线体检 & 查看 24 渠道动作清单
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py channels --region cn --format md

# 自动识别域名读取任意国内/海外链接（输出干净 Markdown）
python skills/agent-fetch/scripts/fetch.py read https://mp.weixin.qq.com/s/<id> --format md
python skills/agent-fetch/scripts/fetch.py batch https://juejin.cn/post/<id> https://www.v2ex.com/t/1000 --format md

# 热榜、快讯、行情与社区评论（免登直出）
python skills/agent-fetch/scripts/fetch.py zhihu hot --limit 5 --format md
python skills/agent-fetch/scripts/fetch.py cn_news flash 36kr --limit 5 --format md
python skills/agent-fetch/scripts/fetch.py xueqiu quote SH600519 --format md
python skills/agent-fetch/scripts/fetch.py bilibili comments BV1xx411c7mD --limit 5 --format md
```

<details>
<summary><strong>点击展开：24 个渠道完整覆盖清单（16 国内 + 7 海外 + 1 通用 Web）</strong></summary>

| 分组 | 渠道 | 动作与亮点 |
|---|---|---|
| **中文技术与文档（6）** | `wechat` · `juejin` · `zhihu` · `cn_tech` · `cn_docs` · `gitee` | 微信公众号单篇 `#js_content` 清洗 + 搜狗搜索；掘金热榜/全文；知乎热榜/专栏/问答；CSDN/博客园/思否/少数派去广告正文；语雀 `appData` / 飞书公开页；Gitee REST v5 |
| **国内社区与资讯（6）** | `bilibili` · `v2ex` · `xueqiu` · `cn_news` · `douban` · `weibo` | B站视频/热门/免登热评/字幕；V2EX 热帖与完整回复；A股/港股/美股腾讯免登实时行情；36氪/华尔街见闻/虎嗅/IT之家实时快讯；豆瓣书影音评分与短评；微博热搜/单帖 |
| **强反爬/播客/招聘（4）** | `xiaohongshu` · `boss` · `douyin` · `xiaoyuzhou` | 小宇宙零 Key 直取 Shownotes 与音频链接；小红书/Boss直聘（含薪资编码防护）/抖音支持公开兜底 + OpenCLI 浏览器通道 |
| **海外与通用（8）** | `github` · `youtube` · `reddit` · `twitter` · `linkedin` · `instagram` · `facebook` · `web` | GitHub `gh` → REST；YouTube `yt-dlp` + 免依赖 oEmbed；Reddit `.json` 直读；X/Twitter FxTwitter 单帖免登；通用 Web 本地清洗 → Jina → Exa |

</details>

---

## 26 个 Skill 全景清单

### Model-Invoked 原语（13 个，自然语言自动触发）

| Skill | 一句话定位 | 关联文档 / 脚本 |
|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | 轮次批量质询原语（每题编号附推荐答案，事实未查清前不抢问） | — |
| [`tdd`](skills/tdd/SKILL.md) | 测试先行红绿循环（pre-agreed seams，重构与循环解耦） | — |
| [`code-review`](skills/code-review/SKILL.md) | 双轴并行评审（编码规范 + 需求 Spec 忠实度，覆盖未提交改动） | [`SMELL-BASELINE.md`](skills/code-review/SMELL-BASELINE.md) |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | 硬故障闭环诊断（反馈循环 → 复现 → 假设 → 探针 → 修复） | [`hitl-loop.template.sh`](skills/diagnosing-bugs/scripts/hitl-loop.template.sh) |
| [`domain-modeling`](skills/domain-modeling/SKILL.md) | 领域建模与术语挑战，沉淀统一语言与架构演进 | [`GLOSSARY-FORMAT.md`](skills/domain-modeling/GLOSSARY-FORMAT.md) · [`ADR-FORMAT.md`](skills/domain-modeling/ADR-FORMAT.md) |
| [`codebase-design`](skills/codebase-design/SKILL.md) | 深模块架构设计共享词汇与原则（Depth / Seam / Deletion Test） | [`DEEPENING.md`](skills/codebase-design/DEEPENING.md) · [`DESIGN-IT-TWICE.md`](skills/codebase-design/DESIGN-IT-TWICE.md) |
| [`prototype`](skills/prototype/SKILL.md) | 抛弃式原型验题（单 HTML 逻辑 demo / 现有页 `?variant=` 结构对比） | [`LOGIC.md`](skills/prototype/LOGIC.md) · [`UI.md`](skills/prototype/UI.md) |
| [`agent-fetch`](skills/agent-fetch/SKILL.md) | 24 渠道多平台只读抓取与搜索（零安装 Python 引擎，国内站深度覆盖） | [`fetch.py`](skills/agent-fetch/scripts/fetch.py) · [`references/`](skills/agent-fetch/references) |
| [`research`](skills/research/SKILL.md) | 全新上下文后台子代理只读一手源，产出带引用调研笔记 | — |
| [`feature-manager`](skills/feature-manager/SKILL.md) | 管理 `FEATURE_LIST.md` 与 Feature 设计块全生命周期 | [`DESIGN-BLOCK-FORMAT.md`](skills/feature-manager/DESIGN-BLOCK-FORMAT.md) · [`REFERENCE.md`](skills/feature-manager/REFERENCE.md) |
| [`issue-manager`](skills/issue-manager/SKILL.md) | 管理 `KNOWN_ISSUES.md` 与缺陷修复归档流程 | [`REFERENCE.md`](skills/issue-manager/REFERENCE.md) |
| [`pr`](skills/pr/SKILL.md) | 三段式 PR 正文（Summary 可视化 + Evidence + Merge Danger） | [`EXAMPLES.md`](skills/pr/EXAMPLES.md) |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | 撰写与审计 Agent 文档的元方法论（完成判据 / 锚词 / 反蔓生） | [`SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) |

### User-Invoked 命令（13 个，人敲 `/name` 触发，零常驻负载）

| Skill | 一句话定位 |
|---|---|
| [`/to-spec`](skills/to-spec/SKILL.md) | 综合质询与调研结果，撰写规格落盘至设计块 Part B |
| [`/to-tickets`](skills/to-tickets/SKILL.md) | 将规格拆解为 Tracer-Bullet 垂直切片票与依赖 DAG |
| [`/implement`](skills/implement/SKILL.md) | 单票 / 小功能构建闭环（`tdd` → 提交 → `code-review` → 追加修复提交） |
| [`/implement-spec`](skills/implement-spec/SKILL.md) | 多票 DAG 编排器（每票派全新上下文子代理，默认单分支串行零冲突） |
| [`/improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | 存量架构热点扫描 + 可视化自包含 HTML 报告 + 质询重构入口 |
| [`/smart-release`](skills/smart-release/SKILL.md) | 同步 `CHANGELOG.md`、核对发布清单与版本发布 |
| [`/human-test-guide`](skills/human-test-guide/SKILL.md) | 为人类验收者生成可执行的手工测试指导文档 |
| [`/grill-me`](skills/grill-me/SKILL.md) | 无状态纯对话质询入口（薄委托 `grilling`） |
| [`/grill-with-docs`](skills/grill-with-docs/SKILL.md) | 边质询需求边实时沉淀 `GLOSSARY.md` 与 `docs/adr/` |
| [`/wait-what`](skills/wait-what/SKILL.md) | 没听懂时沿用当前对话语言，先锚定背景再简明直白重讲 |
| [`/handoff`](skills/handoff/SKILL.md) | 轻量会话交接（带时间戳与过期状态核对警示，替代暴力压缩） |
| [`/which-skill`](skills/which-skill/SKILL.md) | 权威场景路由导航中心（不知道用哪个时问它） |
| [`/retro`](skills/retro/SKILL.md) | 编码会话复盘，按严重度产出 7 类 Agent 环境改进候选 |

---

## 快速开始

### 方式一：安装到全局用户目录（推荐，所有项目通用）

```bash
git clone https://github.com/icetomoyo/CodingSkills.git
# Claude Code / Codex / 通用 Agent Skills 目录
cp -r CodingSkills/skills/* ~/.claude/skills/
# 或复制到 ~/.agents/skills/
cp -r CodingSkills/skills/* ~/.agents/skills/
```

### 方式二：直接放进单个项目仓库

将 `skills/` 目录保持在项目根路径下，支持标准 `SKILL.md` 规范的编程代理会自动发现并加载。

### 方式三：单独试用 `agent-fetch`（零依赖，10 秒上手）

```bash
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py juejin hot --limit 5 --format md
```

<details>
<summary><strong>点击展开：仓库结构 & 使用后生成的项目追踪文件布局</strong></summary>

```text
CodingSkills/
├── skills/                   # 26 个自包含 skill（含 agent-fetch 零依赖引擎）
├── docs/
│   ├── assets/               # README 横幅与 Diagsmith 导出的高清 PNG/SVG 示意图
│   └── diagrams/             # Diagsmith 自包含 HTML+SVG 源文件（可随时复审重绘）
├── benchmark/                # Skill Eval 评测底座与多模型实证
├── .vismith/ & .diagsmith/   # 本仓库的视觉与图表设计契约
├── CHANGELOG.md              # 完整版本变更记录
├── README.md                 # 简体中文主页
└── README.en.md              # English README
```

在业务项目中使用后会自动维护的持久化追踪文件：

```text
docs/
├── CHANGELOG.md              # 版本变更日志 (smart-release)
├── FEATURE_LIST.md           # Feature 索引与状态 (feature-manager)
├── features/                 # 按版本组织的设计块 (Part A 叙事 + Part B 规格/票)
├── research/                 # 一手调研笔记 (research + agent-fetch)
├── test-guides/              # 人工验收指南 (human-test-guide)
├── adr/                      # 架构决策记录 (domain-modeling)
├── KNOWN_ISSUES.md           # 缺陷索引 (issue-manager)
└── ISSUES_ARCHIVED.md        # 已归档缺陷
GLOSSARY.md                   # 领域统一词汇表 (domain-modeling)
.agent/handoff/HANDOFF.md     # 跨会话交接文档 (handoff)
```

</details>

---

## 致谢与许可

- 本仓库的核心工程技能（`implement`、`implement-spec`、`diagnosing-bugs`、`domain-modeling`、`codebase-design`、`improve-codebase-architecture`、`prototype`、`code-review`、`grilling`、`grill-me`、`grill-with-docs`、`handoff`、`tdd`、`to-spec`、`to-tickets`、`research`、`pr`、`retro`、`wait-what`、`writing-for-agents`）改编自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT License），感谢 Matt Pocock 的工程纪律启发。
- `agent-fetch` 的统一只读信封、公开优先路由与错误码状态机设计受 [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)（MIT License）启发，并围绕国内高频站点与零安装标准库运行时进行了重新架构。

Released under the **MIT License**.
