<p align="center">
  <img src="docs/assets/hero-en.png" alt="CodingSkills — Two-Layer Invocation · Human-Driven Delivery · 24-Channel Web Fetcher" width="100%" />
</p>

<p align="center">
  <a href="README.md">简体中文</a> &ensp;·&ensp; <strong>English</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v0.8.0-c44108?style=flat-square" alt="Version v0.8.0" />
  <img src="https://img.shields.io/badge/Skills-26%20(13%20Primitives%20%2B%2013%20Cmds)-1f2430?style=flat-square" alt="26 Skills" />
  <img src="https://img.shields.io/badge/agent--fetch-24%20Channels%20Zero--Install-1f5b8f?style=flat-square" alt="agent-fetch 24 Channels" />
  <img src="https://img.shields.io/badge/License-MIT-525b6c?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="#why-codingskills">Philosophy</a> &ensp;·&ensp;
  <a href="#two-layer-architecture--persistent-memory">Architecture</a> &ensp;·&ensp;
  <a href="#end-to-end-delivery-workflow">Workflow</a> &ensp;·&ensp;
  <a href="#flagship-engine-agent-fetch-24-channels">agent-fetch</a> &ensp;·&ensp;
  <a href="#complete-26-skill-catalog">All 26 Skills</a> &ensp;·&ensp;
  <a href="#quick-start">Quick Start</a>
</p>

---

> **Real engineering discipline for AI coding agents**: from structured requirement grilling and primary-source web fetching to tracer-bullet DAG slicing, fresh-context TDD subagents, dual-axis code review, and versioned releases — predictable, auditable, and resilient across sessions.

## Why CodingSkills?

Dumping dozens of ad-hoc prompts into a system prompt bloats every turn and invites drift. **CodingSkills** enforces four architectural guardrails:

| Common Failure Mode | How CodingSkills Solves It |
|---|---|
| **Prompt bloat eats the context window** | **Two-layer invocation**: 13 reusable primitives auto-trigger via natural language; 13 workflow commands set `disable-model-invocation: true` for **zero standing context cost** until explicitly invoked via `/name`. |
| **Runaway agents code in the wrong direction** | **Human-driven delivery chain**: `/to-spec` → `/to-tickets` → `/implement(-spec)` → `/smart-release` advances only when you trigger the next gate, writing each milestone into persistent design blocks. |
| **Long sessions lose state after compaction** | **Markdown tracker memory**: living state resides in Git (`FEATURE_LIST.md`, `KNOWN_ISSUES.md`, `GLOSSARY.md`, `docs/adr/`, `HANDOFF.md`), surviving session resets and model switches. |
| **Agents fail to read Chinese & community primary sources** | **Built-in `agent-fetch` engine**: a zero-install Python stdlib CLI covering **24 Chinese & global platforms** (WeChat, Zhihu, Juejin, Bilibili, V2EX, Xueqiu, 36Kr, Yuque, GitHub, Reddit, X, etc.), feeding clean citations straight into `research`. |

---

## Two-Layer Architecture & Persistent Memory

<p align="center">
  <img src="docs/assets/architecture-en.png" alt="CodingSkills Two-Layer Invocation Architecture" width="100%" />
</p>

- **01 · User-Invoked Workflows (13)**: Invoked explicitly via `/name` (`/to-spec`, `/implement-spec`, `/handoff`, etc.). Zero standing context load; orchestrates phase boundaries and file persistence.
- **02 · Model-Invoked Primitives (13)**: `grilling`, `tdd`, `code-review`, `agent-fetch`, `writing-for-agents`, etc. Automatically recruited by natural language or composed by higher-level workflows.
- **03 · Tracker Memory (Single Source of Truth)**: Feature design blocks, issue logs, domain glossaries, ADRs, and cited research notes live cleanly inside your repository. Every skill is authored and audited under [`writing-for-agents`](skills/writing-for-agents/SKILL.md).

---

## End-to-End Delivery Workflow

<p align="center">
  <img src="docs/assets/workflow-en.png" alt="CodingSkills Human-Driven Delivery Workflow" width="100%" />
</p>

### 30-Second Scenario Cheat Sheet

| Goal | Recommended Chain |
|---|---|
| **Ship a new feature** | `feature-manager` (register) → optional `prototype` → `/to-spec` → `/to-tickets` → `/implement` (single ticket) or `/implement-spec` (multi-ticket DAG via fresh-context subagents) → `pr` → `/smart-release` |
| **Track & fix a hard bug** | `issue-manager` (log) → `diagnosing-bugs` (feedback loop → repro → hypothesis → probe) → `/implement` → `issue-manager` (resolve) |
| **Refactor legacy architecture** | `/improve-codebase-architecture` (`git log` hotspot scan + self-contained HTML report) → `codebase-design` + `grilling` + `domain-modeling` |
| **Research with primary sources** | `agent-fetch` (grab WeChat/Zhihu/Juejin/GitHub/V2EX originals) → `research` (fresh-context agent writes cited `docs/research/*.md`) |
| **Not sure which skill fits** | Type `/which-skill` and describe your situation |

---

## Flagship Engine: `agent-fetch` (24 Channels)

<p align="center">
  <img src="docs/assets/agent-fetch-en.png" alt="agent-fetch Dual-Layer Fetching Pipeline" width="100%" />
</p>

Inspired by [Agent-Reach](https://github.com/Panniantong/Agent-Reach)'s read-only envelope and error-code state machine, **[`agent-fetch`](skills/agent-fetch/SKILL.md)** is re-architected for **zero-install portability** and **deep Chinese ecosystem coverage**:

- **Zero-Install Python Stdlib Core**: Self-contained in [`skills/agent-fetch/scripts/fetch.py`](skills/agent-fetch/scripts/fetch.py) (Python 3.10+, zero `pip install`). Copy the skill folder into any repo and run immediately.
- **Direct & Domestic-First**: Prioritizes zero-login official APIs and a pure-Python HTML→Markdown cleaner (stripping CSDN/WeChat chrome and ads), falling back to Bing CN, Jina Reader, and Exa only when needed.
- **Dual-Layer & Strict Guardrails**: Built-in SSRF protection, per-backend circuit breakers, and terminal error discipline (`PLATFORM_BLOCKED` / `NEED_LOGIN` / `RATE_LIMITED` halt immediately with zero password prompts). Login-gated platforms (Xiaohongshu, Boss Zhipin, Douyin) optionally bridge to OpenCLI.
- **Dual-Format & Batch Concurrency**: Outputs single-line JSON or clean Markdown (`--format json | md`), supports concurrent `batch` fetching, and labels every item with explicit `completeness` (`full` / `partial` / `summary`).

```bash
# Offline diagnostics & channel discovery
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py channels --format md

# Auto-route any URL or batch-fetch multiple sources as Markdown
python skills/agent-fetch/scripts/fetch.py read https://mp.weixin.qq.com/s/<id> --format md
python skills/agent-fetch/scripts/fetch.py batch https://juejin.cn/post/<id> https://www.v2ex.com/t/1000 --format md

# Zero-login hot lists, tech/finance newsflashes, quotes, and comments
python skills/agent-fetch/scripts/fetch.py zhihu hot --limit 5 --format md
python skills/agent-fetch/scripts/fetch.py cn_news flash 36kr --limit 5 --format md
python skills/agent-fetch/scripts/fetch.py xueqiu quote SH600519 --format md
python skills/agent-fetch/scripts/fetch.py bilibili comments BV1xx411c7mD --limit 5 --format md
```

<details>
<summary><strong>Expand: Full 24-Channel Matrix (16 Chinese + 7 Global + 1 Universal Web)</strong></summary>

| Group | Channels | Highlights |
|---|---|---|
| **Chinese Tech & Docs (6)** | `wechat` · `juejin` · `zhihu` · `cn_tech` · `cn_docs` · `gitee` | WeChat single-article `#js_content` cleaner + Sogou search; Juejin feed/articles; Zhihu hot/columns/Q&A; CSDN/Cnblogs/SegmentFault/Sspai ad-stripped Markdown; Yuque `appData` & Feishu public docs; Gitee REST v5 |
| **Chinese Community & News (6)** | `bilibili` · `v2ex` · `xueqiu` · `cn_news` · `douban` · `weibo` | Bilibili info/hot/top comments/subtitles; V2EX full threads; A/HK/US stock quotes via Tencent public API; 36Kr/WallstreetCN/Huxiu/ITHome live flashes; Douban ratings & reviews; Weibo hot search |
| **Anti-Bot / Podcasts / Jobs (4)** | `xiaohongshu` · `boss` · `douyin` · `xiaoyuzhou` | Xiaoyuzhou zero-key shownotes + audio URLs; Xiaohongshu, Boss Zhipin (with salary-encoding protection), and Douyin via public fallback + optional OpenCLI |
| **Global & Universal (8)** | `github` · `youtube` · `reddit` · `twitter` · `linkedin` · `instagram` · `facebook` · `web` | GitHub `gh` → REST; YouTube `yt-dlp` + zero-dep oEmbed; Reddit `.json` threads; FxTwitter single-tweet reader; Universal local HTML→MD → Jina → Exa |

</details>

---

## Complete 26-Skill Catalog

### Model-Invoked Primitives (13 — auto-triggered by natural language)

| Skill | Purpose | References / Scripts |
|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | Batched frontier interrogation with numbered options & recommendations | — |
| [`tdd`](skills/tdd/SKILL.md) | Red-green TDD loop with pre-agreed seams (refactoring kept outside the loop) | — |
| [`code-review`](skills/code-review/SKILL.md) | Dual-axis parallel review (Coding Standards + Spec Fidelity, incl. uncommitted diff) | [`SMELL-BASELINE.md`](skills/code-review/SMELL-BASELINE.md) |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | Closed-loop root-cause diagnosis (feedback loop → repro → hypothesis → probe → fix) | [`hitl-loop.template.sh`](skills/diagnosing-bugs/scripts/hitl-loop.template.sh) |
| [`domain-modeling`](skills/domain-modeling/SKILL.md) | Challenge domain terminology; maintain `GLOSSARY.md` and evolving ADRs | [`GLOSSARY-FORMAT.md`](skills/domain-modeling/GLOSSARY-FORMAT.md) · [`ADR-FORMAT.md`](skills/domain-modeling/ADR-FORMAT.md) |
| [`codebase-design`](skills/codebase-design/SKILL.md) | Shared vocabulary & principles for deep modules (Depth / Seam / Deletion Test) | [`DEEPENING.md`](skills/codebase-design/DEEPENING.md) · [`DESIGN-IT-TWICE.md`](skills/codebase-design/DESIGN-IT-TWICE.md) |
| [`prototype`](skills/prototype/SKILL.md) | Throwaway prototypes (single-HTML logic demos or `?variant=` UI layout comparisons) | [`LOGIC.md`](skills/prototype/LOGIC.md) · [`UI.md`](skills/prototype/UI.md) |
| [`agent-fetch`](skills/agent-fetch/SKILL.md) | 24-channel read-only web & community fetcher (zero-install Python stdlib engine) | [`fetch.py`](skills/agent-fetch/scripts/fetch.py) · [`references/`](skills/agent-fetch/references) |
| [`research`](skills/research/SKILL.md) | Fresh-context background agent reading primary sources into cited Markdown notes | — |
| [`feature-manager`](skills/feature-manager/SKILL.md) | Lifecycle manager for `FEATURE_LIST.md` and versioned design blocks | [`DESIGN-BLOCK-FORMAT.md`](skills/feature-manager/DESIGN-BLOCK-FORMAT.md) · [`REFERENCE.md`](skills/feature-manager/REFERENCE.md) |
| [`issue-manager`](skills/issue-manager/SKILL.md) | Lifecycle manager for `KNOWN_ISSUES.md` and resolved issue archiving | [`REFERENCE.md`](skills/issue-manager/REFERENCE.md) |
| [`pr`](skills/pr/SKILL.md) | 3-part PR body (Summary visual + Evidence before/after + Merge Danger) | [`EXAMPLES.md`](skills/pr/EXAMPLES.md) |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | Meta-methodology for writing & auditing agent-consumed docs and skills | [`SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) |

### User-Invoked Commands (13 — triggered via `/name`, zero standing context cost)

| Skill | Purpose |
|---|---|
| [`/to-spec`](skills/to-spec/SKILL.md) | Synthesize grilling & research outputs into Design Block Part B specs |
| [`/to-tickets`](skills/to-tickets/SKILL.md) | Slice specs into vertical tracer-bullet tickets with an explicit DAG |
| [`/implement`](skills/implement/SKILL.md) | Single-ticket build loop (`tdd` → commit → `code-review` → follow-up fix commit) |
| [`/implement-spec`](skills/implement-spec/SKILL.md) | Multi-ticket DAG orchestrator (fresh-context subagent per ticket, serial by default) |
| [`/improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | Hotspot scan for shallow modules + self-contained HTML report + refactor grilling |
| [`/smart-release`](skills/smart-release/SKILL.md) | Sync `CHANGELOG.md`, run release checks, and tag releases |
| [`/human-test-guide`](skills/human-test-guide/SKILL.md) | Generate actionable manual verification checklists for human reviewers |
| [`/grill-me`](skills/grill-me/SKILL.md) | Stateless ad-hoc requirement/design interrogation (thin wrapper over `grilling`) |
| [`/grill-with-docs`](skills/grill-with-docs/SKILL.md) | Interrogate while continuously persisting `GLOSSARY.md` and `docs/adr/` |
| [`/wait-what`](skills/wait-what/SKILL.md) | Plain-language reset when an explanation gets too dense (respects current language) |
| [`/handoff`](skills/handoff/SKILL.md) | Lightweight timestamped session handoff with stale-state verification guard |
| [`/which-skill`](skills/which-skill/SKILL.md) | Authoritative scenario router when you are unsure which skill to invoke |
| [`/retro`](skills/retro/SKILL.md) | End-of-session retrospective outputting severity-ranked agent environment upgrades |

---

## Quick Start

### Option 1: Install globally (recommended across all projects)

```bash
git clone https://github.com/icetomoyo/CodingSkills.git
# Claude Code / Codex / universal agent skills directories
cp -r CodingSkills/skills/* ~/.claude/skills/
# or
cp -r CodingSkills/skills/* ~/.agents/skills/
```

### Option 2: Use directly inside a repository

Keep the `skills/` directory at your repository root; any agent supporting the `SKILL.md` convention discovers and loads them automatically.

### Option 3: Try `agent-fetch` standalone in 10 seconds

```bash
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py github search Agent-Reach --limit 3 --format md
```

<details>
<summary><strong>Expand: Repository Layout & Generated Project Trackers</strong></summary>

```text
CodingSkills/
├── skills/                   # 26 self-contained skills (incl. zero-dep agent-fetch engine)
├── docs/
│   ├── assets/               # Hero banners & Diagsmith-exported 2x PNG/SVG diagrams
│   └── diagrams/             # Self-contained HTML+SVG diagram sources
├── benchmark/                # Skill Eval harness & multi-model empirical runs
├── .vismith/ & .diagsmith/   # Project visual & diagram design contracts
├── CHANGELOG.md              # Full release history
├── README.md                 # Simplified Chinese homepage
└── README.en.md              # English homepage
```

Persistent tracker files maintained in target repositories:

```text
docs/
├── CHANGELOG.md              # Release changelog (smart-release)
├── FEATURE_LIST.md           # Feature index & status (feature-manager)
├── features/                 # Versioned design blocks (Part A narrative + Part B spec/tickets)
├── research/                 # Primary-source research notes (research + agent-fetch)
├── test-guides/              # Manual QA checklists (human-test-guide)
├── adr/                      # Architecture Decision Records (domain-modeling)
├── KNOWN_ISSUES.md           # Active bug index (issue-manager)
└── ISSUES_ARCHIVED.md        # Archived issues
GLOSSARY.md                   # Ubiquitous domain glossary (domain-modeling)
.agent/handoff/HANDOFF.md     # Cross-session handoff file (handoff)
```

</details>

---

## Credits & License

- Core engineering skills (`implement`, `implement-spec`, `diagnosing-bugs`, `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `prototype`, `code-review`, `grilling`, `grill-me`, `grill-with-docs`, `handoff`, `tdd`, `to-spec`, `to-tickets`, `research`, `pr`, `retro`, `wait-what`, `writing-for-agents`) are adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT License).
- `agent-fetch`'s read-only envelope, public-first routing, and error-code state machine are inspired by [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT License), re-architected around zero-dependency Python stdlib execution and deep Chinese platform support.

Released under the **MIT License**.
