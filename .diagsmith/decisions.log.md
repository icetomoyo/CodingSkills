# Diagsmith Decisions Log — CodingSkills

- **2026-12-27**: Inherited `.diagsmith/contract.json` from `.vismith/contract.json` (`doc-inline` 880x440, 4px grid, orthogonal connectors only, zero shadows, max 2 focal accents).
- **2026-12-27**: Generated 6 bilingual editorial diagrams (`architecture`, `workflow`, `agent-fetch` in `zh` and `en`) under `docs/diagrams/` and exported 2x Retina PNG + standalone SVG assets into `docs/assets/`. All 6 passed `checks.mjs --strict` (DG-01~DG-14) and Chrome CDP `render.mjs --strict` (DV-01~DV-08) with `0 error, 0 warning`, followed by six-dimension visual inspection.
- **2026-12-27**: Chose 2x CDP-exported PNGs as primary GitHub README embeds (while keeping standalone SVGs alongside) so CJK typography renders identically across macOS, Linux, Windows, and GitHub Mobile regardless of viewer system fonts.

## 2026-12-30 — v0.9.0 Diagram Refresh (29 Skills, `archival-ink`)
- Inherited updated `archival-ink` tokens from `.vismith/contract.json`.
- Added self-contained `docs/diagrams/hero-zh.html` & `hero-en.html` sources and refreshed `architecture`, `workflow`, and `agent-fetch` diagrams for 29 Skills (`14 Model Primitives + 15 User Commands`, highlighting `verify`, `/interrogate`, `/deslop`).
- Verified all 8 HTML+SVG diagrams at 0 error / 0 warning on both `checks.mjs --strict` (DG-01~DG-14) and Chrome CDP `render.mjs --strict` (DV-01~DV-08) with visual inspection of exported 2x PNGs.

## 2026-12-31 — 30 Skills & Workflow Diagram Sync (`/arena` + `interrogate -> deslop`)
- Synced `docs/diagrams/workflow-zh.html` & `workflow-en.html` (and exported 2x PNG/SVG) to include `/arena` in Stage 1 and unify Stage 4 order to `interrogate · deslop` (matching `which-skill` and README).
- Passed `checks.mjs --strict` (DG-01~DG-14), Chrome CDP `render.mjs --strict` (DV-01~DV-08), and visual inspection at 0 error / 0 warning.

## 2026-12-31 — 28 Skills Consolidation (`grilling` + `adr` + `/glossary`, `/arena` Dual Exit)
- Synced `hero-{zh,en}`, `architecture-{zh,en}`, and `workflow-{zh,en}` (and exported 2x PNG/SVG) to 28 Skills (`14 Model Primitives + 14 User Commands`), reflecting `grilling`, `adr`, and `/glossary`.
- Passed `checks.mjs --strict` (DG-01~DG-14), Chrome CDP `render.mjs --strict` (DV-01~DV-08), and visual inspection at 0 error / 0 warning.

## 2027-01-01 — Highlight `/council` Across Hero, Architecture & Workflow Diagrams
- Refined `hero-{zh,en}`, `architecture-{zh,en}`, and `workflow-{zh,en}` (and re-exported 2x PNG/SVG) so `/council` surfaces alongside `/arena` in Hero `01 ALIGN`, Architecture `Debate, Proof & Cleanup`, and Workflow Stage 1 (`1. Align`), while preserving `maxFocal: 2` and all `.diagsmith/contract.json` invariants.
- Passed `checks.mjs --strict` (DG-01~DG-14), Chrome CDP `render.mjs --strict` (DV-01~DV-08), and six-dimension visual inspection on all 6 diagrams at `0 error, 0 warning`.

## 2027-01-02 — 31 Skills Refresh (`/design-principles`, `/project-goals`, `empirical-research`)
- Refined `hero-{zh,en}`, `architecture-{zh,en}`, and `workflow-{zh,en}` (and re-exported 2x PNG/SVG) for 31 Skills (`14 Model Primitives + 17 User Commands`), replacing retired `prototype` with `empirical-research` and surfacing `PRINCIPLES.md` / `GOALS.md` across Hero pills, Architecture layers, and Workflow tracks.
- Eliminated all abbreviated or non-existent command labels (`/goals`, `/rel`, `/release`, `empirical`, `writing`, `/implement(-spec)`) across all 6 diagrams so every command shown matches its exact `skills/<name>/` identifier verbatim (while styling Hero Pill 3 as concept text `原则 · 目标 · 实证` / `Principles & Goals`).
- Verified all 6 updated diagrams at `0 error, 0 warning` on both `checks.mjs --strict` (DG-01~DG-14) and Chrome CDP `render.mjs --strict` (DV-01~DV-08), plus six-dimension PNG visual inspection.

## 2027-01-02 — Unified Slash-Free Skill Naming & Blue/Green Color Coding (All 8 Diagrams)
- Removed leading `/` prefixes from skill names across all 8 diagrams (`hero-{zh,en}`, `architecture-{zh,en}`, `workflow-{zh,en}`, `lifecycle-{zh,en}`) because all 31 skills can be invoked with `/name` in slash-enabled clients.
- Switched to semantic two-color skill typography (`#1d3b8b` Ultramarine Blue = 0-overhead manual command; `#0f5c4d` Deep Pine Green = auto-triggered primitive) with explicit color + `/name` legend notes on `architecture`, `workflow`, and `lifecycle`.
- Verified all 8 diagrams at `0 error, 0 warning` on both `checks.mjs --strict` (DG-01~DG-14) and Chrome CDP `render.mjs --strict --scale 2` (DV-01~DV-08), plus PNG visual inspection.
