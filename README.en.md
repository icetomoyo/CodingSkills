<div align="center">

<img src="docs/assets/hero-en.png" alt="CodingSkills — Human alignment · Real-surface verification · Anti-slop cleanup · 24-channel fetch" width="100%" />

[简体中文](README.md) &ensp;·&ensp; **English**

![Version v0.9.0](https://img.shields.io/badge/Version-v0.9.0-1d3b8b?style=flat-square)
![30 Skills](https://img.shields.io/badge/Skills-30%20(14%20Primitives%20%2B%2016%20Cmds)-1f2430?style=flat-square)
![agent-fetch 24 Channels](https://img.shields.io/badge/agent--fetch-24%20Channels%20Zero--Install-1f5b8f?style=flat-square)
![MIT License](https://img.shields.io/badge/License-MIT-525b6c?style=flat-square)

[Philosophy](#why-codingskills) &ensp;·&ensp; [Architecture](#two-layer-architecture--persistent-memory) &ensp;·&ensp; [Workflow](#end-to-end-delivery--level-routing) &ensp;·&ensp; [agent-fetch](#flagship-engine-agent-fetch-24-channels) &ensp;·&ensp; [All 30 Skills](#complete-30-skill-catalog) &ensp;·&ensp; [Quick Start](#quick-start)

</div>

---

AI coding agents fail in two predictable ways: coding before alignment, or calling a task done after one mocked unit test passes. **CodingSkills** ships 30 self-contained Markdown skills that guard both ends — humans steer scope and decisions, agents prove changes on real surfaces, and living state stays in Git across sessions.

## Why CodingSkills?

Stuffing rigid rulebooks into system prompts burns context and degrades reasoning. In our own 7-model blind eval ([`benchmark/`](benchmark/EVAL_GUIDELINES.md)), a 7-character anchor improved every model while a 55-character explanation regressed strong models. CodingSkills follows four restrained design rules:

| Failure Mode | How CodingSkills Addresses It |
|---|---|
| Prompt bloat eats the context window | **Two-layer invocation**: 14 primitives trigger via natural language; 16 workflow and specialist commands set `disable-model-invocation: true` for zero standing context cost until invoked with `/name`. |
| Agents build in the wrong direction | **Right-sized routing**: small fixes enter straight at `/implement`; larger work steps through `/to-spec` → `/to-tickets` → `/implement-spec`, writing each milestone to persistent design blocks. |
| Mocked tests pass while real behavior breaks or gathers AI slop | **Separate proof and cleanup**: a 17-line [`verify`](skills/verify/SKILL.md) primitive checks changes on real surfaces; [`/interrogate`](skills/interrogate/SKILL.md) runs read-only adversarial repros and blast-radius checks; [`/deslop`](skills/deslop/SKILL.md) strips redundant code and comments in a separate pass. |
| Compaction drops context and agents miss Chinese primary sources | **Git trackers + zero-install fetching**: living state resides in `FEATURE_LIST.md`, `KNOWN_ISSUES.md`, `GLOSSARY.md`, `docs/adr/`, and `HANDOFF.md`; the stdlib Python [`agent-fetch`](skills/agent-fetch/SKILL.md) CLI reads 24 Chinese and global platforms. |

---

## Two-Layer Architecture & Persistent Memory

<p align="center">
  <img src="docs/assets/architecture-en.png" alt="CodingSkills Two-Layer Invocation Architecture" width="100%" />
</p>

The repository splits into three non-overlapping layers:

1. **User-Invoked Commands (16)**: Explicitly called via `/name` (`/arena`, `/to-spec`, `/implement-spec`, `/interrogate`, `/deslop`, `/handoff`, etc.) with zero standing context load.
2. **Model-Invoked Primitives (14)**: `grilling`, `tdd`, `verify`, `code-review`, `diagnosing-bugs`, `agent-fetch`, and peers recruited automatically by natural language or higher-level workflows.
3. **Tracker Memory (Single Source of Truth)**: Design blocks, issue logs, domain glossaries, ADRs, and cited notes stay inside the target repository. Every skill follows [`writing-for-agents`](skills/writing-for-agents/SKILL.md) and is checked automatically by [`benchmark/skills-hygiene.test.ts`](benchmark/skills-hygiene.test.ts).

---

## End-to-End Delivery & Level Routing

<p align="center">
  <img src="docs/assets/workflow-en.png" alt="CodingSkills End-to-End Delivery Workflow" width="100%" />
</p>

You do not need to memorize 30 skills — **remember `/which-skill`** and describe where you are in one sentence. Work routes across four levels by certainty and blast radius:

| Situation | Recommended Path |
|---|---|
| **L0 · Clear small fix** | Run `/implement` directly (`tdd` → `verify` → commit → `code-review`); skip specs and tickets. Add `/interrogate` when touching shared foundations. |
| **L1 · Standard feature or hard bug** | Feature: `feature-manager` → optional `prototype` → `/to-spec` → `/implement`. Bug: `issue-manager` → `diagnosing-bugs` (with premise checks and `PERF-CHECKLIST.md`) → `/implement`. |
| **L2 · Cross-module feature or core refactor** | `/improve-codebase-architecture` or `/grill-with-docs` (`/arena` for competing designs) → `/to-spec` → `/to-tickets` → `/implement-spec` → optional `/interrogate` + `/deslop` → `pr` → `/smart-release` → `/retro`. |
| **L3 · Greenfield 0→1 start** | `/grill-with-docs` for initial `GLOSSARY.md` and ADRs → build the thinnest end-to-end vertical slice → transition to L1/L2 and harden guardrails via `/retro`. |
| **Primary-source research & git archaeology** | `agent-fetch` grabs WeChat/Zhihu/Juejin/Bilibili/GitHub originals → `research` background agent checks official docs or repo git/PR history into `docs/research/*.md`. |

---

## Flagship Engine: `agent-fetch` (24 Channels)

<p align="center">
  <img src="docs/assets/agent-fetch-en.png" alt="agent-fetch Dual-Layer Fetching Pipeline" width="100%" />
</p>

Inspired by [Agent-Reach](https://github.com/Panniantong/Agent-Reach)'s read-only envelope and error-code state machine, [`agent-fetch`](skills/agent-fetch/SKILL.md) targets zero-install portability and domestic Chinese ecosystem coverage:

- Core CLI [`skills/agent-fetch/scripts/fetch.py`](skills/agent-fetch/scripts/fetch.py) runs on Python 3.10+ stdlib alone — no `pip install`, just copy the folder.
- Direct zero-login APIs and a pure-Python HTML-to-Markdown cleaner run first (stripping CSDN and WeChat chrome); Bing CN, Jina Reader, and Exa act as fallbacks.
- Built-in SSRF blocking, per-backend cooldowns, and terminal error discipline (`PLATFORM_BLOCKED`, `NEED_LOGIN`, `RATE_LIMITED` stop immediately without credential prompts). Login-gated platforms (Xiaohongshu, Boss Zhipin, Douyin) optionally bridge to OpenCLI.
- Outputs JSON or clean Markdown (`--format json | md`), supports concurrent `batch` fetches, and tags every item with `completeness` (`full`, `partial`, or `summary`).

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

## Complete 30-Skill Catalog

### Model-Invoked Primitives (14 — auto-triggered by natural language)

| Skill | Purpose | References / Scripts |
|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | Batched frontier interrogation with numbered options & recommendations | — |
| [`tdd`](skills/tdd/SKILL.md) | Red-green TDD loop with pre-agreed seams (refactoring kept outside the loop) | — |
| [`verify`](skills/verify/SKILL.md) | Real-surface verification primitive capturing raw runtime evidence (no proxy greens) | — |
| [`code-review`](skills/code-review/SKILL.md) | Dual-axis parallel review (Coding Standards + Spec Fidelity; verifies high findings against `file:line`) | [`SMELL-BASELINE.md`](skills/code-review/SMELL-BASELINE.md) |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | Closed-loop root-cause diagnosis (feedback loop → repro → hypothesis & premise check → probe) | [`PERF-CHECKLIST.md`](skills/diagnosing-bugs/PERF-CHECKLIST.md) · [`hitl-loop.template.sh`](skills/diagnosing-bugs/scripts/hitl-loop.template.sh) |
| [`domain-modeling`](skills/domain-modeling/SKILL.md) | Challenge domain terminology; maintain `GLOSSARY.md` and evolving ADRs | [`GLOSSARY-FORMAT.md`](skills/domain-modeling/GLOSSARY-FORMAT.md) · [`ADR-FORMAT.md`](skills/domain-modeling/ADR-FORMAT.md) |
| [`codebase-design`](skills/codebase-design/SKILL.md) | Shared vocabulary & principles for deep modules (Depth / Seam / Deletion Test) | [`DEEPENING.md`](skills/codebase-design/DEEPENING.md) · [`DESIGN-IT-TWICE.md`](skills/codebase-design/DESIGN-IT-TWICE.md) |
| [`prototype`](skills/prototype/SKILL.md) | Throwaway prototypes (single-HTML logic demos or `?variant=` UI layout comparisons) | [`LOGIC.md`](skills/prototype/LOGIC.md) · [`UI.md`](skills/prototype/UI.md) |
| [`agent-fetch`](skills/agent-fetch/SKILL.md) | 24-channel read-only web & community fetcher (zero-install Python stdlib engine) | [`fetch.py`](skills/agent-fetch/scripts/fetch.py) · [`references/`](skills/agent-fetch/references) |
| [`research`](skills/research/SKILL.md) | Fresh-context background agent reading primary sources (incl. repo git/PR history) | — |
| [`feature-manager`](skills/feature-manager/SKILL.md) | Lifecycle manager for `FEATURE_LIST.md` and versioned design blocks | [`DESIGN-BLOCK-FORMAT.md`](skills/feature-manager/DESIGN-BLOCK-FORMAT.md) · [`REFERENCE.md`](skills/feature-manager/REFERENCE.md) |
| [`issue-manager`](skills/issue-manager/SKILL.md) | Lifecycle manager for `KNOWN_ISSUES.md` and resolved issue archiving | [`REFERENCE.md`](skills/issue-manager/REFERENCE.md) |
| [`pr`](skills/pr/SKILL.md) | 3-part PR body (Summary visual + Evidence before/after + Merge Danger) | [`EXAMPLES.md`](skills/pr/EXAMPLES.md) |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | Methodology for writing & auditing agent-consumed docs and skills | [`SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) |

### User-Invoked Commands (16 — triggered via `/name`, zero standing context cost)

| Skill | Purpose |
|---|---|
| [`/arena`](skills/arena/SKILL.md) | Parallel candidate bakeoff (hidden rubric, independent blind pick, hand-grafted winner) |
| [`/to-spec`](skills/to-spec/SKILL.md) | Synthesize grilling & research outputs into Design Block Part B specs |
| [`/to-tickets`](skills/to-tickets/SKILL.md) | Slice specs into vertical tracer-bullet tickets with an explicit DAG |
| [`/implement`](skills/implement/SKILL.md) | Single-ticket build loop (`tdd` → `verify` → commit → `code-review` → follow-up fix) |
| [`/implement-spec`](skills/implement-spec/SKILL.md) | Multi-ticket DAG orchestrator (fresh-context subagent per ticket, serial by default) |
| [`/interrogate`](skills/interrogate/SKILL.md) | Read-only empirical interrogation (adversarial repro + blast-radius safety verification) |
| [`/deslop`](skills/deslop/SKILL.md) | Behavior-preserving AI slop cleanup (comment audit, redundant guards, thin wrappers & `--prose`) |
| [`/improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | Hotspot scan for shallow modules + self-contained HTML report + refactor grilling |
| [`/smart-release`](skills/smart-release/SKILL.md) | Sync `CHANGELOG.md`, run release checks, and tag releases |
| [`/human-test-guide`](skills/human-test-guide/SKILL.md) | Generate actionable manual verification checklists for human reviewers |
| [`/grill-me`](skills/grill-me/SKILL.md) | Stateless ad-hoc requirement/design interrogation (thin wrapper over `grilling`) |
| [`/grill-with-docs`](skills/grill-with-docs/SKILL.md) | Interrogate while continuously persisting `GLOSSARY.md` and `docs/adr/` |
| [`/wait-what`](skills/wait-what/SKILL.md) | Plain-language reset when an explanation gets too dense (respects current language) |
| [`/handoff`](skills/handoff/SKILL.md) | Lightweight timestamped session handoff with stale-state verification guard |
| [`/which-skill`](skills/which-skill/SKILL.md) | Authoritative scenario router (the only command you need to remember) |
| [`/retro`](skills/retro/SKILL.md) | End-of-session retrospective outputting severity-ranked upgrades (can implement confirmed checks) |

---

## Quick Start

### Install globally (recommended across all projects)

```bash
git clone https://github.com/icetomoyo/CodingSkills.git
# Claude Code / Codex / universal agent skills directories
cp -r CodingSkills/skills/* ~/.claude/skills/
# or
cp -r CodingSkills/skills/* ~/.agents/skills/
```

Every skill is self-contained inside `skills/<name>/` with zero external path dependencies. You can also keep `skills/` directly at a single repository root for automatic discovery.

### Run static hygiene tests or try `agent-fetch`

```bash
# Run offline skill hygiene and eval harness tests
node --test --test-timeout=60000 benchmark/skills-hygiene.test.ts benchmark/harness/harness.test.ts

# Try zero-install multi-platform fetching in 10 seconds
python skills/agent-fetch/scripts/fetch.py doctor --format md
python skills/agent-fetch/scripts/fetch.py github search Agent-Reach --limit 3 --format md
```

<details>
<summary><strong>Expand: Repository Layout & Generated Project Trackers</strong></summary>

```text
CodingSkills/
├── skills/                   # 30 self-contained skills (incl. zero-dep agent-fetch engine)
├── docs/
│   ├── assets/               # Hero banners & Diagsmith-exported 2x PNG/SVG diagrams
│   └── diagrams/             # Self-contained HTML+SVG diagram sources (archival-ink palette)
├── benchmark/                # Skill Eval harness, static hygiene tests & multi-model runs
├── .vismith/ & .diagsmith/   # Project visual & diagram contracts (archival-ink)
├── .wordsmith/               # Bilingual voice & factual-fidelity contract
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
- `verify`, `/interrogate`, `/deslop`, `/arena`, and the performance measurement checklist are inspired by anti-slop and real-surface verification ideas from [cursor/plugins](https://github.com/cursor/plugins) (`pstack` & `cursor-team-kit`, MIT License), redesigned to stay model-agnostic, minimal, and self-contained.
- `agent-fetch`'s read-only envelope, public-first routing, and error-code state machine are inspired by [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT License), re-architected around zero-dependency Python stdlib execution and deep Chinese platform support.

Released under the **MIT License**.
