# 用 `empirical-research` 替换 `prototype`，保留独立 `research` 与正交边界

在引入 `/design-principles`、`/project-goals` 与 `empirical-research` 时，刻意用 `empirical-research` 吸收并替换 `prototype`（保留 `EXPERIMENTS-LOGIC.md` / `EXPERIMENTS-UI.md`），维持 `model-invoked` 原语 14 个零增员，但**保持 `research`（纯只读一手源/git 历史查证）独立**，且**不合并 `adr`/`glossary`/`codebase-design` 或 `to-spec`/`to-tickets`、`implement`/`implement-spec`**。若未来重构把 `research` 并入 `empirical-research`，会诱发强模型对普通文档/`git blame` 查询过度设计实验并破坏 `agent-fetch` 联动；把顺序流程或不同触发层级的技能硬合并会诱发过早完成并增加常驻上下文税。

## Considered Options

- **全量叠加至 32 技能（不替换 `prototype`）**：`model-invoked` 扩至 15+ 个且与 `prototype` 职责正面重合。
- **激进压减至 23 技能（合并 `adr`+`codebase-design`+`glossary`、`research`+`prototype`、`to-spec`+`to-tickets`、`implement`+`implement-spec`）**：在 `/arena` 盲评中得分最低（63 vs 91），破坏正交边界并把零常驻的 `glossary` 拉入常驻上下文。
- **目录大搬家（`docs/governance/` + `docs/work/`）并将 `feature-manager`/`issue-manager` 降级为手动 `/backlog`**：引入长期双轨回退漂移，削弱自然语言登记功能/缺陷体验。
