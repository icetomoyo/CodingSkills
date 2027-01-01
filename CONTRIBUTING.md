# Contributing to CodingSkills

Thank you for your interest in contributing to **CodingSkills**!

Because `CodingSkills` is maintained as a **clean, commercial-safe**
open-source AI engineering skill suite (licensed under **MPL-2.0**) and also
supports commercial products and internal workflows by **KodaX-AI**, all
contributions must strictly comply with the license, provenance, and CLA rules
below.

---

## 1. Contributor License Agreement (CLA)

To allow **Wei Zhang (张伟) / KodaX-AI** to maintain `CodingSkills` under
MPL-2.0 while also retaining the ability to ship commercial/proprietary
integrations and dual-licensed distributions without license conflict:

By submitting a Pull Request, patch, or other contribution ("Contribution") to
this repository, you agree that:

1. **Originality & Authority**: Your Contribution is your original work (or you
   have full legal right to submit it), and does not contain any code or
   documentation copied from `GPL`, `AGPL`, `SSPL`, or proprietary/unlicensed
   repositories.
2. **Outgoing License**: Your Contribution may be distributed under the
   project's **MPL-2.0** license.
3. **Commercial & Dual-Licensing Grant to Maintainer**: You grant **Wei Zhang
   (张伟) / KodaX-AI** a perpetual, worldwide, non-exclusive, no-charge,
   royalty-free, irrevocable copyright and patent license to reproduce, prepare
   derivative works of, publicly display, publicly perform, sublicense, and
   distribute your Contribution and such derivative works under **MPL-2.0** as
   well as under separate commercial or proprietary license terms.

> Before merging external PRs, maintainers may require an explicit PR comment
> confirming:
> `I have read and agree to the CodingSkills Contributor License Agreement in CONTRIBUTING.md.`

---

## 2. File-Level License Header Standard

Every new source code file authored for `CodingSkills` (`.py`, `.ts`, `.js`,
`.mjs`, `.sh`) must include the standard MPL-2.0 header (Exhibit A):

For Python / Shell files (placed directly after any `#!` shebang or encoding
line):

```python
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
```

For TypeScript / JavaScript files:

```ts
// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
```

- If a file adapts code or documentation from an approved permissive upstream
  (e.g., `mattpocock/skills`), preserve the upstream attribution and keep
  `THIRD_PARTY_NOTICES.md` updated.
- Markdown skill prompts under `skills/` are covered by the repository-level
  `LICENSE` and `NOTICE` per MPL-2.0 Exhibit A (do not add multi-line license
  headers inside `SKILL.md` files, to preserve minimal LLM context budgets).

---

## 3. Clean-Room & Hygiene Rules

Before opening a PR, verify:

- [ ] No code or prompt text was copied from `AGPL`/`GPL`/`SSPL` or
      unlicensed projects.
- [ ] Any new dependency or adapted upstream is recorded in
      `THIRD_PARTY_NOTICES.md` with a permissive license (`MIT`, `Apache-2.0`,
      `BSD-*`, `ISC`, `MPL-2.0`).
- [ ] `skills/agent-fetch/scripts/` remains zero-dependency Python 3.10+ stdlib
      only.
- [ ] Static hygiene and unit tests pass:
  - `node --test --test-timeout=60000 benchmark/skills-hygiene.test.ts benchmark/harness/harness.test.ts`
  - `python -m unittest discover -s skills/agent-fetch/scripts/tests -v`
