# Diagsmith Decisions Log — CodingSkills

- **2026-12-27**: Inherited `.diagsmith/contract.json` from `.vismith/contract.json` (`doc-inline` 880x440, 4px grid, orthogonal connectors only, zero shadows, max 2 focal accents).
- **2026-12-27**: Generated 6 bilingual editorial diagrams (`architecture`, `workflow`, `agent-fetch` in `zh` and `en`) under `docs/diagrams/` and exported 2x Retina PNG + standalone SVG assets into `docs/assets/`. All 6 passed `checks.mjs --strict` (DG-01~DG-14) and Chrome CDP `render.mjs --strict` (DV-01~DV-08) with `0 error, 0 warning`, followed by six-dimension visual inspection.
- **2026-12-27**: Chose 2x CDP-exported PNGs as primary GitHub README embeds (while keeping standalone SVGs alongside) so CJK typography renders identically across macOS, Linux, Windows, and GitHub Mobile regardless of viewer system fonts.
