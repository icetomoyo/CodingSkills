# Third-Party Notices & Clean-Room Boundary

`CodingSkills` is maintained with a **clean, auditable, commercial-safe**
dependency and provenance boundary.

- **Allowed upstream / dependency licenses**: `MIT`, `Apache-2.0`,
  `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `Unlicense`, `CC0-1.0`, `MPL-2.0`,
  `PSF-2.0`.
- **Strictly prohibited in this repository**: `GPL-*`, `AGPL-*`, `SSPL`,
  `CC-BY-NC-*`, `CC-BY-SA-*` (for code/docs intended for proprietary or
  dual-licensed distribution), and unlicensed/all-rights-reserved third-party
  material.

---

## 1. Upstream Open-Source Projects (MIT)

When skills, scripts, or design patterns derived from or inspired by the
following MIT-licensed projects are incorporated into `CodingSkills`, their
attributions and license notices are preserved below.

### 1.1 mattpocock/skills (MIT)

- Upstream: https://github.com/mattpocock/skills
- Scope of adaptation: Core engineering skills (`implement`, `implement-spec`,
  `diagnosing-bugs` including `hitl-loop.template.sh`, `adr`, `glossary`,
  `codebase-design`, `improve-codebase-architecture`, throwaway logic/UI
  experiment recipes in `empirical-research`, `code-review`, `grilling`,
  `handoff`, `tdd`, `to-spec`, `to-tickets`, `research`, `pr`, `retro`,
  `writing-for-agents`).

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 1.2 cursor/plugins (MIT)

- Upstream: https://github.com/cursor/plugins (`pstack` & `cursor-team-kit`)
- Scope of inspiration: Anti-slop and real-surface verification concepts behind
  `verify`, `/interrogate`, `/deslop`, `/arena`, and `PERF-CHECKLIST.md`,
  redesigned from scratch to stay model-agnostic, minimal, and self-contained.

### 1.3 Panniantong/Agent-Reach (MIT)

- Upstream: https://github.com/Panniantong/Agent-Reach
- Scope of inspiration: Read-only envelope, public-first routing, and
  error-code state machine concepts behind `agent-fetch`, re-architected from
  scratch around zero-dependency Python 3.10+ standard library execution and
  deep Chinese platform support.

### 1.4 frankchu91/elemental-agent-skills (MIT)

- Upstream: https://github.com/frankchu91/elemental-agent-skills
- Scope of inspiration: Conceptual inspiration (alongside `@poteto` / Lauren
  Tan's 3 elemental skills post) for vetoable project principles
  (`/design-principles`), two-tier machine-checkable goals with guardrails
  (`/project-goals`), and falsifiable low-cost proposal verdicts
  (`empirical-research`), redesigned from scratch with `Subsystem (path/glob)`
  closed-loop hooks and zero external scripts.

---

## 2. Runtime & Tooling Dependency Ledger

Every bundled or required runtime dependency MUST be recorded below before
merging.

| Component / Runtime | Role | License | Status |
| :--- | :--- | :--- | :--- |
| Python 3.10+ Standard Library | `skills/agent-fetch/scripts/` zero-install execution | PSF-2.0 | Allowed (zero third-party `pip` packages bundled) |
| Node.js Built-in Modules (`node:test`, `node:assert`, `node:fs`, `node:path`) | `benchmark/` static hygiene & eval harness tests | MIT | Allowed (zero third-party `npm` packages bundled) |
| Optional External CLIs (`gh`, `yt-dlp`, `opencli`, etc.) | Optional user-installed fetch backends discovered at runtime | Upstream respective licenses | Not bundled in repository |

> **Hard Gate**: Do NOT vendor or depend on any `GPL`, `AGPL`, `SSPL`, or
> non-commercial (`NC`) packages or scripts inside this repository.
