<div align="center">

<img src="docs/assets/hero-en.png" alt="CodingSkills — Human alignment · Real-surface verification · Anti-slop cleanup · 24-channel fetch" width="100%" />

[简体中文](README.md) &ensp;·&ensp; **English**

![Version v1.1.0](https://img.shields.io/badge/Version-v1.1.0-1d3b8b?style=flat-square)
![31 Skills](https://img.shields.io/badge/Skills-31%20(14%20Primitives%20%2B%2017%20Cmds)-1f2430?style=flat-square)
![agent-fetch 24 Channels](https://img.shields.io/badge/agent--fetch-24%20Channels%20Zero--Install-1f5b8f?style=flat-square)
[![MPL-2.0 License](https://img.shields.io/badge/License-MPL--2.0-525b6c?style=flat-square)](LICENSE)

[Interactive Playbook](docs/playbook.html) &ensp;·&ensp; [Philosophy](#why-codingskills) &ensp;·&ensp; [Architecture](#two-layer-architecture--persistent-memory) &ensp;·&ensp; [Workflow](#end-to-end-delivery--level-routing) &ensp;·&ensp; [agent-fetch](#flagship-engine-agent-fetch-24-channels) &ensp;·&ensp; [All 31 Skills](#complete-31-skill-catalog) &ensp;·&ensp; [Quick Start](#quick-start)

</div>

---

AI coding agents fail in two predictable ways: coding before alignment, or calling a task done after one mocked unit test passes. **CodingSkills** ships 31 self-contained Markdown skills that guard both ends — humans steer scope and decisions, agents prove changes on real surfaces, and living state stays in Git across sessions. For an interactive L0–L3 workflow router and methodology guide, open [docs/playbook.html](docs/playbook.html).

## Why CodingSkills?

Stuffing rigid rulebooks into system prompts burns context and degrades reasoning. In our own 7-model blind eval ([`benchmark/`](benchmark/EVAL_GUIDELINES.md)), a 7-character anchor improved every model while a 55-character explanation regressed strong models. CodingSkills follows four restrained design rules:

| Failure Mode | How CodingSkills Addresses It |
|---|---|
| Prompt bloat eats the context window | **Two-layer invocation**: 14 primitives auto-trigger via natural language; 17 workflow and specialist commands set `disable-model-invocation: true` for zero standing context cost until explicitly called (all 31 skills can also be invoked with `/name` in slash-enabled clients). |
| Agents build in the wrong direction | **Right-sized routing**: small fixes enter straight at `implement`; new ideas pass through [`empirical-research`](skills/empirical-research/SKILL.md) against project principles and goals; blind-spot-prone decisions run [`council`](skills/council/SKILL.md); high-lock-in competing paths run [`arena`](skills/arena/SKILL.md) straight into execution; multi-session work steps through `to-spec` → `to-tickets` → `implement-spec`. |
| Mocked tests pass while real behavior breaks or gathers AI slop | **Separate proof and cleanup**: a 19-line [`verify`](skills/verify/SKILL.md) primitive checks real surfaces and matched `GOALS.md` subsystem guardrails; [`interrogate`](skills/interrogate/SKILL.md) runs read-only adversarial repros and anti-gaming checks; [`deslop`](skills/deslop/SKILL.md) strips redundant code and comments in a separate pass. |
| Compaction drops context and agents miss Chinese primary sources | **Git trackers + zero-install fetching**: living state resides in `docs/PRINCIPLES.md`, `docs/GOALS.md`, `FEATURE_LIST.md`, `KNOWN_ISSUES.md`, `docs/adr/`, and `HANDOFF.md` (with optional `glossary`); the stdlib Python [`agent-fetch`](skills/agent-fetch/SKILL.md) CLI reads 24 Chinese and global platforms. |

---

## Two-Layer Architecture & Persistent Memory

<p align="center">
  <img src="docs/assets/architecture-en.png" alt="CodingSkills Two-Layer Invocation Architecture" width="100%" />
</p>

The repository splits into three non-overlapping layers:

1. **User-Invoked Commands (17 — Blue in diagrams)**: `design-principles`, `project-goals`, `council`, `arena`, `to-spec`, `implement-spec`, `interrogate`, `deslop`, `glossary`, `handoff`, etc. Zero standing context load; loaded only when invoked explicitly.
2. **Model-Invoked Primitives (14 — Green in diagrams)**: `grilling`, `empirical-research`, `adr`, `tdd`, `verify`, `code-review`, `diagnosing-bugs`, `agent-fetch`, and peers recruited automatically by natural language or higher-level workflows.
3. **Tracker Memory (Single Source of Truth)**: Vetoable design principles, two-tier machine-checkable goals, design blocks, issue logs, anti-regression ADRs, cited/empirical notes, and on-demand glossaries stay inside the target repository. Every skill follows [`writing-for-agents`](skills/writing-for-agents/SKILL.md) and is checked automatically by [`benchmark/skills-hygiene.test.ts`](benchmark/skills-hygiene.test.ts).

> **Why color instead of `/`?** Every skill can be triggered manually with `/skill-name` in slash-enabled clients (like Claude Code / Antigravity) or `$skill-name` in Codex. Docs use bare skill names everywhere, and diagrams use **Blue (0-overhead manual command)** vs **Green (auto-triggered primitive)** to show context load without slash ambiguity.

---

## End-to-End Delivery & Level Routing

<p align="center">
  <img src="docs/assets/lifecycle-en.png" alt="CodingSkills Full Lifecycle Cadence and Closed-Loop Flywheel" width="100%" />
</p>

You never run all 31 skills on every task. The system runs on **three cadences**: **1) Rare Charter** (run `design-principles` + `project-goals` at kickoff or major milestones; skip entirely on L0 fixes) → **2) Daily Hot Path** (`implement` or `implement-spec` automatically chains `tdd` → `verify` checking matched `GOALS.md` guardrails → `code-review` checking `PRINCIPLES.md` Veto rules) → **3) Retro Flywheel** (`interrogate` before `deslop` on risky ships, then `retro` to harden CI checks, prune stale rules, and write back empirical outcomes).

You do not need to memorize 31 skills — **remember `which-skill`** and describe where you are in one sentence.

### Before Writing Code: Talk Naturally + Two Explicit Escalations

- **Just describe what you need (Green auto-primitives route automatically)**:
  - New idea or optimization claim ("is this worth building / actually faster?") → auto-triggers **`empirical-research`** (high-frequency stop-loss: principle/goal gate + cheapest falsifiable test → `GO / NO-GO`);
  - Direction is clear, edge cases are fuzzy → auto-triggers **`grilling`**; pure docs/`git` archaeology → auto-triggers **`research`** (+ `agent-fetch`).
- **Only 2 Blue explicit commands to remember when stakes rise**:
  - **Worried about blind spots or single-thread sycophancy** → invoke **`council`** (high-frequency opener for non-trivial decisions and triage);
  - **Committed to build, but 2–3 high-lock-in architectures compete** → invoke **`arena`** (rare heavyweight bakeoff straight into execution).

### `design-principles` vs `project-goals`: When to Use Which?

| Skill | Plain Analogy | When to run it | Who enforces it automatically later |
|---|---|---|---|
| **`design-principles`** | **Traffic laws (what to veto)** | Whenever you keep repeating the same tradeoff in PRs (e.g., "pure stdlib over native compiled deps") or want hard red lines at kickoff | `empirical-research` (early veto) + `code-review` (flags Veto violations) |
| **`project-goals`** | **Health checkup (what counts as better)** | Before optimizing latency, accuracy, or evolving core subsystems so agents report real command outputs + guardrails instead of vibes | `verify` (auto-runs matched `path/glob` cmds) + `interrogate` (attacks guardrails) + `project-goals check` |

<details>
<summary><strong>Expand: Detailed 5-Stage Delivery Pipeline (with Research & Bug Tracks)</strong></summary>

<p align="center">
  <img src="docs/assets/workflow-en.png" alt="CodingSkills End-to-End Delivery Workflow" width="100%" />
</p>

</details>

### Routing by Situation & Risk Level

| Situation | Recommended Path |
|---|---|
| **L0 · Clear small fix** | Run `implement` directly (`tdd` → `verify` → commit → `code-review`); skip specs and tickets. Add `interrogate` when touching shared foundations. |
| **L1 · Standard feature or hard bug** | Feature: align with `grilling` (run `empirical-research` for unverified assumptions, state feel, or `?variant=` UI layouts) → `implement` for single-session work, or `feature-manager` → `to-spec` → `implement`. Bug: `issue-manager` → `diagnosing-bugs` → `implement`. |
| **L2 · Core refactor or high-lock-in change** | Run `empirical-research` first to falsify new proposals cheaply against principles and goals; run `council` when blind spots dominate, then `arena` when competing paths carry high lock-in (plan/slices feed straight into `implement` or `implement-spec`; code bakeoffs go straight to `code-review`); multi-session work uses `to-spec` → `to-tickets` → `implement-spec` → `interrogate` → `deslop` → `pr` → `smart-release` → `retro`. |
| **L3 · Greenfield 0→1 start** | Align boundaries with `grilling` → establish durable tradeoffs with `design-principles` + initial `adr`s → define machine-checkable metrics & guardrails with `project-goals` → build the thinnest vertical slice → transition to L1/L2, run `glossary` only if terms collide, and audit guardrails/drift via `retro`. |
| **`council` · Multi-angle debate & cross-verification** | Run `council` for complex decisions, incident diagnosis, risk reviews, or wide analysis (parallel perspectives + adversarial cross-check + evidence synthesis); follow with `arena` if competing implementations need a bakeoff. |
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

## Complete 31-Skill Catalog

### Model-Invoked Primitives (14 — auto-triggered by natural language)

| Skill | Purpose | References / Scripts |
|---|---|---|
| [`grilling`](skills/grilling/SKILL.md) | Zero-hop batched frontier interrogation (pure chat by default; proposes `adr` when needed) | — |
| [`adr`](skills/adr/SKILL.md) | Short anti-regression ADRs & principle `Override` records (1–3 sentences + inline code pointer) | — |
| [`tdd`](skills/tdd/SKILL.md) | Red-green TDD loop with pre-agreed seams (skips mock-only tests in favor of `verify`) | — |
| [`verify`](skills/verify/SKILL.md) | Real-surface verification primitive capturing raw runtime evidence & matched `GOALS.md` guardrails | — |
| [`code-review`](skills/code-review/SKILL.md) | Dual-axis parallel review (Standards incl. `PRINCIPLES.md` Veto + Spec Fidelity) | [`SMELL-BASELINE.md`](skills/code-review/SMELL-BASELINE.md) |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | Closed-loop root-cause diagnosis (feedback loop → repro → hypothesis & premise check → probe) | [`PERF-CHECKLIST.md`](skills/diagnosing-bugs/PERF-CHECKLIST.md) · [`hitl-loop.template.sh`](skills/diagnosing-bugs/scripts/hitl-loop.template.sh) |
| [`codebase-design`](skills/codebase-design/SKILL.md) | Shared vocabulary & principles for deep modules (Depth / Seam / Deletion Test) | [`DEEPENING.md`](skills/codebase-design/DEEPENING.md) |
| [`empirical-research`](skills/empirical-research/SKILL.md) | Falsifiable low-cost experiments & throwaway logic/`?variant=` UI prototypes against principles & goals | [`EXPERIMENTS-LOGIC.md`](skills/empirical-research/EXPERIMENTS-LOGIC.md) · [`EXPERIMENTS-UI.md`](skills/empirical-research/EXPERIMENTS-UI.md) |
| [`agent-fetch`](skills/agent-fetch/SKILL.md) | 24-channel read-only web & community fetcher (zero-install Python stdlib engine) | [`fetch.py`](skills/agent-fetch/scripts/fetch.py) · [`references/`](skills/agent-fetch/references) |
| [`research`](skills/research/SKILL.md) | Fresh-context background agent reading primary sources (incl. repo git/PR history) | — |
| [`feature-manager`](skills/feature-manager/SKILL.md) | Lifecycle manager for `FEATURE_LIST.md` and versioned design blocks | [`DESIGN-BLOCK-FORMAT.md`](skills/feature-manager/DESIGN-BLOCK-FORMAT.md) · [`REFERENCE.md`](skills/feature-manager/REFERENCE.md) |
| [`issue-manager`](skills/issue-manager/SKILL.md) | Lifecycle manager for `KNOWN_ISSUES.md` and resolved issue archiving | [`REFERENCE.md`](skills/issue-manager/REFERENCE.md) |
| [`pr`](skills/pr/SKILL.md) | 3-part PR body (Summary visual + Evidence before/after + Merge Danger) | [`EXAMPLES.md`](skills/pr/EXAMPLES.md) |
| [`writing-for-agents`](skills/writing-for-agents/SKILL.md) | Methodology for writing & auditing agent-consumed docs and skills | [`SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) |

### User-Invoked Commands (17 — Blue in diagrams · zero standing context cost, invoke explicitly)

| Skill | Purpose |
|---|---|
| [`design-principles`](skills/design-principles/SKILL.md) | Establish, amend, and prune vetoable project-level design principles (`docs/PRINCIPLES.md`) |
| [`project-goals`](skills/project-goals/SKILL.md) | Define, calibrate, and `check` two-tier machine-checkable metrics, baselines, and guardrails (`docs/GOALS.md`) |
| [`council`](skills/council/SKILL.md) | Parallel multi-perspective deep dive & adversarial cross-examination grounded in primary evidence |
| [`arena`](skills/arena/SKILL.md) | Parallel candidate bakeoff for high-lock-in designs or code (blind pick + graft + direct handoff) |
| [`to-spec`](skills/to-spec/SKILL.md) | Synthesize grilling & research outputs into Design Block Part B specs (for multi-session work) |
| [`to-tickets`](skills/to-tickets/SKILL.md) | Slice specs into vertical tracer-bullet tickets with an explicit DAG |
| [`implement`](skills/implement/SKILL.md) | Single-ticket or slice build loop (consumes conversation plans, `arena` slices, specs, or issues) |
| [`implement-spec`](skills/implement-spec/SKILL.md) | Multi-ticket / multi-slice DAG orchestrator (fresh-context subagent per slice, serial by default) |
| [`interrogate`](skills/interrogate/SKILL.md) | Read-only empirical interrogation (adversarial repro + blast-radius safety verification) |
| [`deslop`](skills/deslop/SKILL.md) | Behavior-preserving AI slop cleanup (comment audit, redundant guards, thin wrappers & `--prose`) |
| [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md) | Hotspot scan for shallow modules + self-contained HTML report + refactor grilling |
| [`glossary`](skills/glossary/SKILL.md) | On-demand terminology conflict resolver maintaining `GLOSSARY.md` (zero standing context cost) |
| [`smart-release`](skills/smart-release/SKILL.md) | Sync `CHANGELOG.md`, version files, and releases (`REFERENCE.md` loaded on demand) |
| [`human-test-guide`](skills/human-test-guide/SKILL.md) | Generate actionable manual verification checklists for human reviewers |
| [`handoff`](skills/handoff/SKILL.md) | Lightweight timestamped session handoff with stale-state verification guard |
| [`which-skill`](skills/which-skill/SKILL.md) | Authoritative scenario router (the only command you need to remember) |
| [`retro`](skills/retro/SKILL.md) | End-of-session retrospective outputting severity-ranked upgrades (can implement checks & ADRs) |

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
├── skills/                   # 31 self-contained skills (incl. zero-dep agent-fetch engine)
├── docs/
│   ├── playbook.html         # Offline interactive methodology & workflow playbook
│   ├── assets/               # Hero banners & Diagsmith-exported 2x PNG/SVG diagrams
│   └── diagrams/             # Self-contained HTML+SVG diagram sources (archival-ink palette)
├── benchmark/                # Skill Eval harness, static hygiene tests & multi-model runs
├── .vismith/ & .diagsmith/   # Project visual & diagram contracts (archival-ink)
├── .wordsmith/               # Bilingual voice & factual-fidelity contract
├── LICENSE                   # Mozilla Public License 2.0 (MPL-2.0)
├── NOTICE                    # Copyright, commercial dual-licensing & provenance notice
├── CONTRIBUTING.md           # Contributor License Agreement (CLA) & header standards
├── THIRD_PARTY_NOTICES.md    # Third-party permissive license ledger & clean-room boundary
├── CHANGELOG.md              # Full release history
├── README.md                 # Simplified Chinese homepage
└── README.en.md              # English homepage
```

Persistent tracker files maintained in target repositories:

```text
docs/
├── PRINCIPLES.md             # On-demand vetoable design principles (design-principles)
├── GOALS.md                  # On-demand two-tier metrics & guardrails (project-goals)
├── CHANGELOG.md              # Release changelog (smart-release)
├── FEATURE_LIST.md           # Feature index & status (feature-manager)
├── features/                 # Versioned design blocks (Part A narrative + Part B spec/tickets)
├── research/                 # Primary-source & empirical verdict notes (research / empirical-research + agent-fetch)
├── test-guides/              # Manual QA checklists (human-test-guide)
├── adr/                      # Anti-regression Architecture Decision Records (adr)
├── KNOWN_ISSUES.md           # Active bug index (issue-manager)
└── ISSUES_ARCHIVED.md        # Archived issues
GLOSSARY.md                   # On-demand domain glossary (glossary)
.agent/handoff/HANDOFF.md     # Cross-session handoff file (handoff)
```

</details>

---

## Credits & License

### Open-Source License (`MPL-2.0`) & Commercial Dual-Licensing

- **Source & Skill License**: Released under the **[Mozilla Public License 2.0 (`LICENSE`)](LICENSE)** — file-level weak copyleft: distributed modifications to existing `CodingSkills` files must be shared under `MPL-2.0`, while embedding or using `CodingSkills` within closed-source commercial software, internal engineering platforms, or agent products is permitted with standard attribution ([`LICENSE`](LICENSE) and [`NOTICE`](NOTICE)).
- **Copyright & Commercial Licensing**: Copyright © 2026–2027 **Wei Zhang (张伟) / KodaX-AI** (`icetomoyo`). Separate commercial/proprietary dual-licensing is available from **KodaX-AI** (see [`NOTICE`](NOTICE)). External contributions are governed by the CLA in [`CONTRIBUTING.md`](CONTRIBUTING.md).

### Upstream Credits ([`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md))

- Core engineering skills (`implement`, `implement-spec`, `diagnosing-bugs`, `adr`, `glossary`, `codebase-design`, `improve-codebase-architecture`, throwaway logic/UI recipes inside `empirical-research`, `code-review`, `grilling`, `handoff`, `tdd`, `to-spec`, `to-tickets`, `research`, `pr`, `retro`, `writing-for-agents`) are adapted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT License).
- `verify`, `interrogate`, `deslop`, `arena`, and the performance measurement checklist are inspired by anti-slop and real-surface verification ideas from [cursor/plugins](https://github.com/cursor/plugins) (`pstack` & `cursor-team-kit`, MIT License), redesigned to stay model-agnostic, minimal, and self-contained.
- `design-principles`, `project-goals`, and `empirical-research` are inspired by `@poteto` (Lauren Tan)'s elemental skills concept and [frankchu91/elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills) (MIT License), redesigned around `Subsystem (path/glob)` closed-loop consumption and strict anti-bloat guardrails.
- `agent-fetch`'s read-only envelope, public-first routing, and error-code state machine are inspired by [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT License), re-architected around zero-dependency Python stdlib execution and deep Chinese platform support.
- `council`'s multi-perspective blind evidence gathering and anonymous cross-examination are inspired by Andrej Karpathy's *LLM Council* and Red-Team Deliberation practices.
