---
name: which-skill
description: CodingSkills 导航。不知道该用哪个 skill 时，一句话描述你的处境，我告诉你下一步该用哪个。
disable-model-invocation: true
---

# Which Skill（用哪个 skill）

你不需要背下全部 skill——只需记住 `/which-skill`，把你现在的处境一句话告诉我，我直接给出下一步最合适的一个命令或原语。

在向用户解释某个 skill 的细节或建议跳过某一步之前，先读对应 `SKILL.md`；本页仅作路由。

## 按处境与风险级别快选

- **L0 · 明确小改 / 单点修复**（意图清楚、局部可逆）：直接 `/implement`（自动走 `tdd` → `verify` → `code-review`）；不建设计块、不拆票。碰公共底层不太放心时，补一次 `/interrogate`。
- **L1 · 常规功能 / 疑难 Bug**：
  - 新功能：先用 `grilling` 对齐边界（高风险假设、状态手感或 UI 布局不确定先 `empirical-research`）；单会话能做完直接 `/implement`，需留档或跨会话再走 `feature-manager` → `/to-spec` → `/implement` → `pr`。
  - 难查 Bug：`issue-manager` → `diagnosing-bugs` → `/implement` → `issue-manager`。
- **L2 · 核心模块重构 / 高锁定成本多路线改动**：
  - **评估新需求 / 新想法值不值得做**：先跑 `empirical-research`（对照 `PRINCIPLES.md` / `GOALS.md` 跑最低成本可证伪实验，先拿 `GO/NO-GO/PIVOT` 裁决再开工）。
  - **问题尚有盲区或需多视角权衡/排障**：先跑 `/council`（并行深挖 + 交叉对抗质证），摸清事实与分歧后再定夺。
  - **多路线难定夺（不按行数，看锁定成本与多点外溢）**：直接 `/arena`（方案/切片打擂完成后直接接 `/implement` 或 `/implement-spec`，**无需重复抄写 `/to-spec`**；真代码打擂验真后直通 `code-review` → `pr`）。
  - **跨多会话 / 4+ 票复杂工程**：`/improve-codebase-architecture` 或 `grilling` → `/to-spec` → `/to-tickets` → `/implement-spec`；交付前按需 **先 `/interrogate`（实跑抓真 Bug、外溢与护栏刷分）→ 再 `/deslop`（行为等价削脂）** → `pr` → `/smart-release` → `/retro`。
- **L3 · 0→1 新项目**：`grilling` 对齐核心边界 → 按需 `/design-principles` 立权衡铁律 + `adr` 锁首批防误改硬决策 → `/project-goals` 定可机测指标与护栏（核心架构多路线博弈跑 `/arena`）→ 先跑通最窄端到端垂直骨架并测出首批真实基线 → 随迭代转 L1/L2；长大出现术语打架跑 `/glossary`，并用 `/retro` 沉淀确定性护栏与清理治理漂移。

## 高频单点场景

- **评估新想法值不值得做、跑最小可证伪实验或抛弃式逻辑/UI 原型** → `empirical-research`（自然语言自动触发）
- **立/改/裁剪项目级可否决设计原则（`docs/PRINCIPLES.md`）** → `/design-principles`
- **定/校准/巡检（`check`）项目与子系统可机测目标及防刷分护栏（`docs/GOALS.md`）** → `/project-goals`
- **复杂问题视角易有盲区，想多路并行深挖、交叉验证并做对抗讨论**（调研、决策、排障、风险评审皆可）→ `/council`
- **高锁定成本核心改动或多种架构路线拿不准，想同题竞标、盲评挑底座并嫁接亮点** → `/arena`（覆盖纸面接口打擂与真代码 worktree 打擂）
- **想确认功能真修好了、拿真实运行证据（含命中子系统指标与护栏）** → `verify`（自然语言自动触发）
- **写完不太放心，想实跑抓真 Bug、查外溢或破拆防刷分护栏** → `/interrogate`（只读实证拷问，不改代码）
- **觉得分支代码/文档臃肿、过度封装或 AI 味重，想削薄清理** → `/deslop`（动手削脂，行为等价；文档用 `/deslop --prose`）
- **想对齐需求或理清思路** → `grilling`（自然语言或 `/grilling`，默认纯对话不写盘）
- **拍板了防未来 AI 误改的硬约束/弃用理由或原则合法破例** → `adr`（自然语言或 `/adr`，1–3 句配代码行内指针）
- **大项目出现真实术语冲突、同一概念被叫出多个别名** → `/glossary`（按需手动激活，平时 0 负载）
- **查外部资料、国内站点或仓库 git/PR 历史动因** → `agent-fetch` + `research`（自然语言自动触发）
- **存量架构治理 / 找浅模块重构机会** → `/improve-codebase-architecture` + `codebase-design`
- **会话太长换窗口 / 会话结束改环境与治理防腐** → `/handoff` · `/retro`
- **生成人工验收清单 / 写 PR / 发版本** → `/human-test-guide` · `pr` · `/smart-release`

## 权威 Skill 速查表（31 个）

| skill | 调用 | 一句话 |
|---|---|---|
| **Model-invoked（14 个，自然语言自动触发）** | | |
| grilling | model | 轮次前沿质询原语（零跳直达，默认纯对话不写盘） |
| adr | model | 防误改短 ADR 原语（1–3 句记录代码看不出的理由，支持代码行内指针） |
| tdd | model | 测试先行红绿循环原语（拒绝只测 mock 的浅单测） |
| verify | model | 真实运行面核验与原始取证原语（命中 `GOALS.md` 子系统时自动核指标与护栏） |
| code-review | model | 双轴静态代码评审（Standards 含原则 Veto 硬检 + Spec，汇总前复核高危项） |
| diagnosing-bugs | model | 硬故障诊断循环（含前提反思与性能清单） |
| codebase-design | model | 深模块架构设计共享词汇与原则 |
| empirical-research | model | 对照原则/目标做最低成本可证伪实验与抛弃式逻辑/UI 原型，输出裁决并回填 |
| feature-manager | model | 管 `FEATURE_LIST.md` 与 `docs/features/` 双层设计块生命周期 |
| issue-manager | model | 管 `KNOWN_ISSUES.md` 与缺陷生命周期 |
| research | model | 后台纯一手源客观调研（官方文档与本仓 git/PR 历史考古） |
| agent-fetch | model | 24 渠道多平台只读抓取（国内站深度覆盖，零安装引擎） |
| pr | model | PR 正文（Summary / Evidence / Merge Danger） |
| writing-for-agents | model | 写与审计 agent 消费的文档 |
| **User-invoked（17 个，人敲 `/name`，零常驻负载）** | | |
| design-principles | user | 建立、修订与裁剪项目级可否决设计原则（`docs/PRINCIPLES.md`） |
| project-goals | user | 建立、校准与 `check` 巡检项目及子系统可机测目标与防刷分护栏（`docs/GOALS.md`） |
| council | user | 多视角并行深挖与交叉对抗讨论（分角取证 + 互相质证 + 证据收敛） |
| arena | user | 多候选实战打擂台（纸面接口/真代码盲评挑底座 + 手工嫁接 + 直通执行/交付） |
| to-spec | user | 综合对话与代码理解，写入设计块 Part B（跨会话/需留档时使用） |
| to-tickets | user | 拆成 tracer-bullet 垂直切片票与依赖 DAG |
| implement | user | 单票/小中型切片构建（直接消费对话、`/arena` 方案、spec 或 issue） |
| implement-spec | user | 多票/多切片 DAG 编排构建（每片全新上下文子代理，默认单分支串行） |
| interrogate | user | 只读实证拷问（实跑破拆抓真 Bug、外溢影响面与护栏防刷分） |
| deslop | user | 审写分离削脂清理（薄包装、废话注释、多余防御与 `--prose` 文档套话） |
| improve-codebase-architecture | user | 存量架构热点扫描 + HTML 报告 + 重构质询 |
| glossary | user | 按需解决真实术语冲突并维护 `GLOSSARY.md`（平时零负载） |
| smart-release | user | 同步 `CHANGELOG.md`、版本文件与发布（细节按需读 `REFERENCE.md`） |
| human-test-guide | user | 面向人类验收者的手工测试指导 |
| handoff | user | 轻量会话交接文档 |
| retro | user | 会话复盘，产出 7 类环境改进候选与原则/目标/实验回填防腐审计 |
| which-skill | user | 本 skill，情景路由与权威索引 |

## 维护

本表是 skill 速查的权威映射，并由 `benchmark/skills-hygiene.test.ts` 自动核验。新增、重命名或删除任何 skill 时必须同步更新本表。
