<div align="center">

<img src="docs/assets/hero-zh.png" alt="CodingSkills — 人对齐方向 · 机实证真伪 · 审写分离去敷衍 · 24 渠道零安装抓取" width="100%" />

**简体中文** &ensp;·&ensp; [English](README.en.md)

![Version v1.0.1](https://img.shields.io/badge/Version-v1.0.1-1d3b8b?style=flat-square)
![31 Skills](https://img.shields.io/badge/Skills-31%20(14%20Primitives%20%2B%2017%20Cmds)-1f2430?style=flat-square)
![agent-fetch 24 Channels](https://img.shields.io/badge/agent--fetch-24%20Channels%20Zero--Install-1f5b8f?style=flat-square)
[![MPL-2.0 License](https://img.shields.io/badge/License-MPL--2.0-525b6c?style=flat-square)](LICENSE)

[交互式最佳实践手册](docs/playbook.html) &ensp;·&ensp; [设计理念](#为什么是-codingskills) &ensp;·&ensp; [架构与记忆](#双层架构与持久化记忆) &ensp;·&ensp; [工作流与级别路由](#端到端交付与处境路由) &ensp;·&ensp; [agent-fetch](#特色引擎agent-fetch24-渠道国内外只读抓取) &ensp;·&ensp; [31 个 Skill 清单](#31-个-skill-全景清单) &ensp;·&ensp; [快速安装](#快速开始)

</div>

---

AI 编程代理写代码常见的翻车方式只有两种：没对齐方向就埋头乱写，或者跑了个 mock 单测就宣称“修好了”。**CodingSkills** 用 31 个自包含 Markdown Skill 管住这两头——方向与边界由人拍板，运行真伪靠机器举证，状态留在 Git 仓库里跨会话续接。想交互式体验方法论与 L0–L3 风险路由器，可直接打开离线版 [最佳实践手册](docs/playbook.html)。

## 为什么是 CodingSkills？

把几十条规矩堆进系统提示词，既烧上下文又拉低模型推理质量（本仓 [`benchmark/`](benchmark/EVAL_GUIDELINES.md) 的 7 模型盲评实测过：只加 7 个字锚点全模型正向，硬写 55 字解释反而在强模型上回退）。CodingSkills 按四条克制原则组织：

| 常见痛点 | CodingSkills 的做法 |
|---|---|
| 提示词过长，每轮对话白烧上下文 | **调用二分**：14 个高频原语常驻、说人话自动触发；17 个流程与专项命令设 `disable-model-invocation: true`，平时零上下文成本，需显式调用才加载（所有 31 个技能在支持的客户端均可用 `/name` 触发）。 |
| 代理埋头写完，返工才发现跑偏 | **按处境分流**：小改动直走 `implement`；新想法先用 [`empirical-research`](skills/empirical-research/SKILL.md) 对照原则与目标跑最小可证伪实验；盲区多的复杂选型先跑 [`council`](skills/council/SKILL.md) 交叉质证；高锁定成本多路线跑 [`arena`](skills/arena/SKILL.md) 直通执行；跨多会话工程走 `to-spec` → `to-tickets` → `implement-spec`。 |
| 单测绿了，实际运行却坏着或带一堆 AI 敷衍味 | **实证与削脂分离**：19 行 [`verify`](skills/verify/SKILL.md) 原语在真实运行面取证并联动子系统目标护栏；高风险交付前用只读 [`interrogate`](skills/interrogate/SKILL.md) 实跑破拆并查外溢与刷分风险，用 [`deslop`](skills/deslop/SKILL.md) 审写分离削薄冗余代码与废话注释。 |
| 长会话压缩丢记忆，国内一手资料抓不到 | **仓库级持久化 + 零安装抓取**：状态存在 `docs/PRINCIPLES.md`、`docs/GOALS.md`、`FEATURE_LIST.md`、`KNOWN_ISSUES.md`、`docs/adr/` 与 `HANDOFF.md`（按需用 `glossary` 管 `GLOSSARY.md`）；内置纯 Python 标准库 [`agent-fetch`](skills/agent-fetch/SKILL.md) 覆盖 24 个国内外高频站点。 |

---

## 双层架构与持久化记忆

<p align="center">
  <img src="docs/assets/architecture-zh.png" alt="CodingSkills 双层调用架构与持久化状态图" width="100%" />
</p>

整套 Skill 分为三层，彼此职责不交叉：

1. **User-Invoked 手动命令（17 个，图中蓝字）**：`design-principles`、`project-goals`、`council`、`arena`、`to-spec`、`implement-spec`、`interrogate`、`deslop`、`glossary`、`handoff` 等，平时不占任何对话 token，需人主动调用才加载。
2. **Model Primitives 自动原语（14 个，图中绿字）**：`grilling`、`empirical-research`、`adr`、`tdd`、`verify`、`code-review`、`diagnosing-bugs`、`agent-fetch` 等，平时由自然语言或上层流程自动调起。
3. **Tracker Memory（单一事实源）**：可否决设计原则、两层可机测目标、需求设计块、缺陷清单、防误改 ADR、调研/实证笔记与按需词汇表全部留在 Git 仓库里，所有 Skill 均按 [`writing-for-agents`](skills/writing-for-agents/SKILL.md) 压短去重，并由 [`benchmark/skills-hygiene.test.ts`](benchmark/skills-hygiene.test.ts) 自动守门。

> **为什么不用 `/` 区分？** 所有 31 个技能在支持斜杠命令的客户端（如 Claude Code / Antigravity）里**都可以用 `/skill-name` 触发**（Codex 等客户端可用 `$skill-name` 或直接点名）。本文统一写纯技能名，并用图表中的**蓝字（零负载手动命令）** vs **绿字（常驻自动原语）**区分平时是否占上下文。

---

## 端到端交付与处境路由

<p align="center">
  <img src="docs/assets/lifecycle-zh.png" alt="CodingSkills 全生命周期节奏与闭环飞轮图" width="100%" />
</p>

整套 31 个技能不用每次全走一遍，按**三层节奏**运转：**① 低频立宪**（项目启动或大版本偶尔用 `design-principles` + `project-goals` 定好裁判标准，L0 小改可完全跳过）→ **② 每日热路径**（直接 `implement` 或 `implement-spec`，自动串联 `tdd` → `verify` 联动 `GOALS.md` → `code-review` 核 `PRINCIPLES.md` Veto）→ **③ 阶段反哺**（大改交付前先 `interrogate` 后 `deslop`，阶段末 `retro` 固化检查、清理漂移并回填实验结果）。

平时不需要背下 31 个名字——**只需记住 `which-skill`**，把你此刻的处境一句话丢给它。

### 动手前不用背菜单：日常说人话 + 两个高频起手动作

- **平时直接说人话（绿字自动原语，系统自动接球，不用手动选）**：
  - 冒出新想法、不确定值不值得做或改完真更快 → 自动触发 **`empirical-research`**（高频止损：先过原则/目标门禁，跑最小实验或抛弃式原型定 `GO / NO-GO`）；
  - 方向已定但细节模糊 → 自动触发 **`grilling`**；纯查官方文档/`git` 历史 → 自动触发 **`research`**（配 `agent-fetch`）。
- **主动加码只需记 2 个蓝字命令**：
  - **怕有视角盲区、防 AI 顺着你瞎附和** → 随手触发 **`council`**（中大型任务最高频起手式，多视角查证 + 匿名对抗质证）；
  - **确定要做、且 2–3 条高锁定成本路线难挑底座** → 触发 **`arena`**（低频重武器，盲评挑底座直通执行）。

### `design-principles` vs `project-goals`：什么时候用哪个？

| 技能 | 一句话理解 | 什么时候去用它？ | 谁在后面自动消费它？ |
|---|---|---|---|
| **`design-principles`** | **交通法规（定绝不做什么）** | 当你在 PR 或对话里**反复纠正同一类取舍**（如“宁可手写纯 JS，绝不引原生编译依赖”），或立项先定不可逾越的底线时 | `empirical-research`（一票否决）+ `code-review`（自动拦撞红线 diff） |
| **`project-goals`** | **体检指标（定怎样算变好）** | 当你要做**性能、准确率或核心模块长期迭代**，不想靠 AI 嘴上说“应该更快了”，想钉死「测量命令 + 基线 + 目标 + 防刷分护栏」时 | `verify`（命中子系统路径自动跑）+ `interrogate`（专打护栏）+ `project-goals check` 一键体检 |

<details>
<summary><strong>点击展开：细粒度五阶段交付链路图（含调研与排障支路）</strong></summary>

<p align="center">
  <img src="docs/assets/workflow-zh.png" alt="CodingSkills 端到端工程交付与实证链路图" width="100%" />
</p>

</details>

### 按处境与风险级别快选

| 处境 | 推荐路径 |
|---|---|
| **L0 · 明确小改 / 单点修复** | 直接 `implement`（改行为前 `tdd` → `verify` 真实面取证 → 提交 → `code-review`）；不建设计块，碰公共底层补一次 `interrogate` |
| **L1 · 常规功能 / 疑难 Bug** | 功能先 `grilling` 对齐（高风险假设、状态手感或 UI 布局不确定先 `empirical-research`），单会话直走 `implement`，需留档再走 `feature-manager` → `to-spec` → `implement`；硬 Bug 走 `issue-manager` → `diagnosing-bugs` → `implement` |
| **L2 · 核心模块重构 / 多路线高风险改动** | 新想法先跑 `empirical-research`（对照原则与目标低成本证伪）；盲区多的跨模块决策先按需跑 `council` 多视角交叉质证，多路线难定夺再跑 `arena`（方案/切片直接进 `implement` 或 `implement-spec`，真代码打擂验真后直通 `code-review`）；跨多会话大工程走 `to-spec` → `to-tickets` → `implement-spec` → 按需 `interrogate` → `deslop` → `pr` → `smart-release` → `retro` |
| **L3 · 0→1 新项目启航** | `grilling` 对齐边界 → 按需 `design-principles` 立权衡铁律 + `adr` 锁首批防误改决策 → `project-goals` 建两层可机测基线与护栏 → 先跑通最窄端到端垂直骨架 → 随迭代转 L1/L2，遇命名打架按需跑 `glossary` 并用 `retro` 沉淀确定性护栏与清理治理漂移 |
| **`council` · 复杂分析 / 对抗讨论** | 跨模块决策、疑难排障、风险评审或广度调研易有单线程盲区时跑 `council`（多视角并行深挖 + 交叉对抗质证 + 证据收敛），需多套完整实现再接 `arena` |
| **一手资料调研 / 查历史动因** | `agent-fetch` 抓取微信/知乎/掘金/B站/GitHub 原文 → `research` 后台子代理查官方文档或本仓 `git`/`PR` 历史产出 `docs/research/*.md` |

---

## 特色引擎：`agent-fetch`（24 渠道国内外只读抓取）

<p align="center">
  <img src="docs/assets/agent-fetch-zh.png" alt="agent-fetch 24 渠道双层抓取与熔断降级管线图" width="100%" />
</p>

[`agent-fetch`](skills/agent-fetch/SKILL.md) 借鉴 [Agent-Reach](https://github.com/Panniantong/Agent-Reach) 的只读信封与错误码状态机思路，针对国内网络和免安装复用做了重写：

- 核心脚本 [`skills/agent-fetch/scripts/fetch.py`](skills/agent-fetch/scripts/fetch.py) 纯 Python 3.10+ 标准库运行，零 `pip install`，复制目录即可用。
- 优先走免登公开 API 与纯 Python HTML→Markdown 正文清洗（去 CSDN/微信广告与导航噪点），Bing CN / Jina / Exa 仅作兜底。
- 内置 SSRF 内网拦截、每后端熔断冷却与终止错误码（遇 `PLATFORM_BLOCKED` / `NEED_LOGIN` / `RATE_LIMITED` 立即停手，不循环重试也不索要密码）；小红书/Boss/抖音按需对接 OpenCLI。
- 支持 `--format json | md` 双模输出与 `batch` 并发抓取，每条结果标明 `completeness`（`full` / `partial` / `summary`）。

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

## 31 个 Skill 全景清单

### Model-Invoked 原语（14 个，自然语言自动触发）

| Skill | 一句话定位 | 关联文档 / 脚本 |
|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | 轮次前沿质询原语（零跳唯一入口，默认纯对话不写盘，按需提议 `adr`） | — |
| [`adr`](skills/adr/SKILL.md) | 防误改短 ADR 原语（1–3 句记录代码看不出的理由与原则合法破例，支持代码行内指针） | — |
| [`tdd`](skills/tdd/SKILL.md) | 测试先行红绿循环（pre-agreed seams，拒绝只测 mock 的浅单测） | — |
| [`verify`](skills/verify/SKILL.md) | 真实运行面核验与原始取证原语（命中 `GOALS.md` 子系统时自动核指标与护栏） | — |
| [`code-review`](skills/code-review/SKILL.md) | 双轴并行评审（Standards 含 `PRINCIPLES.md` Veto 硬检 + Spec 忠实度，覆盖未提交改动） | [`SMELL-BASELINE.md`](skills/code-review/SMELL-BASELINE.md) |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | 硬故障闭环诊断（反馈循环 → 复现 → 假设与前提反思 → 探针 → 修复） | [`PERF-CHECKLIST.md`](skills/diagnosing-bugs/PERF-CHECKLIST.md) · [`hitl-loop.template.sh`](skills/diagnosing-bugs/scripts/hitl-loop.template.sh) |
| [`codebase-design`](skills/codebase-design/SKILL.md) | 深模块架构设计共享词汇与原则（Depth / Seam / Deletion Test） | [`DEEPENING.md`](skills/codebase-design/DEEPENING.md) |
| [`empirical-research`](skills/empirical-research/SKILL.md) | 对照原则/目标做最低成本可证伪实验与抛弃式逻辑/UI 原型，输出裁决并回填 | [`EXPERIMENTS-LOGIC.md`](skills/empirical-research/EXPERIMENTS-LOGIC.md) · [`EXPERIMENTS-UI.md`](skills/empirical-research/EXPERIMENTS-UI.md) |
| [`agent-fetch`](skills/agent-fetch/SKILL.md) | 24 渠道多平台只读抓取与搜索（零安装 Python 引擎，国内站覆盖） | [`fetch.py`](skills/agent-fetch/scripts/fetch.py) · [`references/`](skills/agent-fetch/references) |
| [`research`](skills/research/SKILL.md) | 全新上下文后台子代理只读一手源（含官方文档与本仓 git/PR 历史） | — |
| [`feature-manager`](skills/feature-manager/SKILL.md) | 管理 `FEATURE_LIST.md` 与 `docs/features/` 双层设计块生命周期 | [`DESIGN-BLOCK-FORMAT.md`](skills/feature-manager/DESIGN-BLOCK-FORMAT.md) · [`REFERENCE.md`](skills/feature-manager/REFERENCE.md) |
| [`issue-manager`](skills/issue-manager/SKILL.md) | 管理 `KNOWN_ISSUES.md` 与缺陷修复归档流程 | [`REFERENCE.md`](skills/issue-manager/REFERENCE.md) |
| [`pr`](skills/pr/SKILL.md) | 三段式 PR 正文（Summary 可视化 + Evidence + Merge Danger） | [`EXAMPLES.md`](skills/pr/EXAMPLES.md) |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | 撰写与审计 Agent 文档的方法论（完成判据 / 锚词 / 反蔓生） | [`SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) |

### User-Invoked 命令（17 个，图中蓝字 · 平时零常驻负载，需手动调用）

| Skill | 一句话定位 |
|---|---|
| [`design-principles`](skills/design-principles/SKILL.md) | 建立、修订与裁剪项目级可否决设计原则（`docs/PRINCIPLES.md`，含 `Override` 破例须落 ADR） |
| [`project-goals`](skills/project-goals/SKILL.md) | 建立、校准与 `check` 巡检项目及子系统两层可机测指标、真实基线与防刷分护栏（`docs/GOALS.md`） |
| [`council`](skills/council/SKILL.md) | 多视角并行深挖与交叉对抗讨论（分角取证 + 互相质证纠偏 + 基于一手证据收敛共识与分歧） |
| [`arena`](skills/arena/SKILL.md) | 多候选实战打擂台（纸面接口/真代码盲评挑底座 + 手工嫁接 + 直通执行/交付） |
| [`to-spec`](skills/to-spec/SKILL.md) | 综合质询与调研结果，写入设计块 Part B（跨会话/需留档时使用） |
| [`to-tickets`](skills/to-tickets/SKILL.md) | 将规格拆解为 Tracer-Bullet 垂直切片票与依赖 DAG |
| [`implement`](skills/implement/SKILL.md) | 单票 / 小中型切片构建闭环（消费对话、`arena` 方案、spec 或 issue） |
| [`implement-spec`](skills/implement-spec/SKILL.md) | 多票 / 多切片 DAG 编排器（每片派全新上下文子代理，默认单分支串行零冲突） |
| [`interrogate`](skills/interrogate/SKILL.md) | 只读实证拷问（独立对抗子代理实跑抓真 Bug + 外溢影响面验证） |
| [`deslop`](skills/deslop/SKILL.md) | 审写分离削脂清理（废话注释、冗余防御、薄包装与 `--prose` 文档套话，行为等价） |
| [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | 存量架构热点扫描 + 可视化自包含 HTML 报告 + 质询重构入口 |
| [`glossary`](skills/glossary/SKILL.md) | 按需解决真实术语冲突并维护 `GLOSSARY.md`（平时零常驻负载） |
| [`smart-release`](skills/smart-release/SKILL.md) | 同步 `CHANGELOG.md`、版本文件与版本发布（细则按需读 `REFERENCE.md`） |
| [`human-test-guide`](skills/human-test-guide/SKILL.md) | 为人类验收者生成可执行的手工测试指导文档 |
| [`handoff`](skills/handoff/SKILL.md) | 轻量会话交接（带时间戳与过期状态核对警示） |
| [`which-skill`](skills/which-skill/SKILL.md) | 权威情景路由导航中心（平时只需记住这一个命令） |
| [`retro`](skills/retro/SKILL.md) | 编码会话复盘，按严重度产出 7 类改进候选（确认后可直接落地确定性检查与 ADR） |

---

## 快速开始

### 安装到全局用户目录（推荐，所有项目通用）

```bash
git clone https://github.com/icetomoyo/CodingSkills.git
# Claude Code / Codex / 通用 Agent Skills 目录
cp -r CodingSkills/skills/* ~/.claude/skills/
# 或复制到 ~/.agents/skills/
cp -r CodingSkills/skills/* ~/.agents/skills/
```

每个 Skill 均在 `skills/<name>/` 内自包含，复制后无外部路径依赖；也可以直接把 `skills/` 留在单个项目仓库根目录由代理自动发现。

### 运行静态卫生检查或试用 `agent-fetch`

```bash
# 运行 Skill 静态卫生与评测底座单测（零网络）
node --test --test-timeout=60000 benchmark/skills-hygiene.test.ts benchmark/harness/harness.test.ts

# 10 秒试用零安装多平台抓取
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py juejin hot --limit 5 --format md
```

<details>
<summary><strong>点击展开：仓库结构 & 使用后生成的项目追踪文件布局</strong></summary>

```text
CodingSkills/
├── skills/                   # 31 个自包含 skill（含 agent-fetch 零依赖引擎）
├── docs/
│   ├── playbook.html         # 离线交互式最佳实践手册（Vismith warm-studio）
│   ├── assets/               # README 横幅与 Diagsmith 导出的 2x PNG/SVG 示意图
│   └── diagrams/             # Diagsmith 自包含 HTML+SVG 源文件（archival-ink 体系）
├── benchmark/                # Skill Eval 评测底座、静态单测与多模型实证
├── .vismith/ & .diagsmith/   # 视觉与图表设计契约（archival-ink 印版宣石与群青）
├── .wordsmith/               # 双语文风与事实保真契约
├── LICENSE                   # Mozilla Public License 2.0 (MPL-2.0)
├── NOTICE                    # 版权署名、商业双授权与第三方溯源声明
├── CONTRIBUTING.md           # 贡献者许可协议 (CLA) 与源码头规范
├── THIRD_PARTY_NOTICES.md    # 第三方宽松协议台账与洁净室边界
├── CHANGELOG.md              # 完整版本变更记录
├── README.md                 # 简体中文主页
└── README.en.md              # English README
```

在业务项目中使用后会自动维护的持久化追踪文件：

```text
docs/
├── PRINCIPLES.md             # 按需项目级可否决设计原则 (design-principles)
├── GOALS.md                  # 按需两层可机测目标与护栏 (project-goals)
├── CHANGELOG.md              # 版本变更日志 (smart-release)
├── FEATURE_LIST.md           # Feature 索引与状态 (feature-manager)
├── features/                 # 按版本组织的设计块 (Part A 叙事 + Part B 规格/票)
├── research/                 # 一手调研与实证裁决笔记 (research / empirical-research + agent-fetch)
├── test-guides/              # 人工验收指南 (human-test-guide)
├── adr/                      # 防误改架构决策记录 (adr)
├── KNOWN_ISSUES.md           # 缺陷索引 (issue-manager)
└── ISSUES_ARCHIVED.md        # 已归档缺陷
GLOSSARY.md                   # 按需领域词汇表 (glossary)
.agent/handoff/HANDOFF.md     # 跨会话交接文档 (handoff)
```

</details>

---

## 致谢与许可

### 开源协议（`MPL-2.0`）与商业双授权

- **源码与技能文档协议**：本项目采用 **[Mozilla Public License 2.0（`LICENSE`）](LICENSE)** —— 文件级弱传染协议：修改并分发 `CodingSkills` 现有文件需按 `MPL-2.0` 开源回馈；在闭源商业产品、内部研发平台或代理工作流中集成与使用本仓库完全合法，仅需保留 [`LICENSE`](LICENSE) 与 [`NOTICE`](NOTICE) 署名。
- **版权与商业双授权**：Copyright © 2026–2027 **Wei Zhang (张伟) / KodaX-AI**（`icetomoyo`）。如需不受 `MPL-2.0` 限制的独立商业/专有授权，见 [`NOTICE`](NOTICE)；外部 PR 需遵守 [`CONTRIBUTING.md`](CONTRIBUTING.md) 中的贡献者许可协议（CLA）。

### 致谢与第三方溯源（[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）

- 核心工程技能（`implement`、`implement-spec`、`diagnosing-bugs`、`adr`、`glossary`、`codebase-design`、`improve-codebase-architecture`、`empirical-research` 中的逻辑/UI 抛弃式原型配方、`code-review`、`grilling`、`handoff`、`tdd`、`to-spec`、`to-tickets`、`research`、`pr`、`retro`、`writing-for-agents`）改编自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT License）。
- `verify`、`interrogate`、`deslop`、`arena` 与性能测量核对清单受 [cursor/plugins](https://github.com/cursor/plugins)（`pstack` 与 `cursor-team-kit`，MIT License）中“对抗 AI Slop 与真实运行面举证”理念启发，按跨模型极简自包含原则重新设计。
- `design-principles`、`project-goals` 与 `empirical-research` 的可否决原则、两层可机测目标与低成本证伪闭环受 `@poteto`（Lauren Tan）的三元技能理念及 [frankchu91/elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills)（MIT License）启发，围绕 `Subsystem (path/glob)` 自动消费闭环与极简防回退红线重新设计。
- `agent-fetch` 的只读信封、公开优先路由与错误码状态机设计受 [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)（MIT License）启发，围绕国内高频站点与零安装标准库运行时进行了重新架构。
- `council` 的多视角盲态取证与匿名交叉质证机制受 Andrej Karpathy 的 *LLM Council* 及红队对抗审议（Red-Team Deliberation）思路启发。
