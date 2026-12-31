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
  - 新功能：`feature-manager` →（文字聊不清先 `prototype`）→ `/to-spec` →（需多步再 `/to-tickets`）→ `/implement` → `pr`。
  - 难查 Bug：`issue-manager` → `diagnosing-bugs` → `/implement` → `issue-manager`。
- **L2 · 跨模块大功能 / 核心重构**：先 `/improve-codebase-architecture` 或 `/grill-with-docs`（多条靠谱方案难定夺时先跑 `/arena`）→ `/to-spec` → `/to-tickets` → `/implement-spec` → 交付前按需 `/interrogate`（实跑拷问真 Bug 与外溢影响）+ `/deslop`（清理削脂）→ `pr` → `/smart-release` → `/retro`。
- **L3 · 0→1 新项目**：`/grill-with-docs` 定首批 `GLOSSARY.md` 与关键 ADR（核心架构多路线博弈可跑 `/arena`）→ 先跑通最窄端到端垂直骨架 → 随真实迭代转 L1/L2，并用 `/retro` 把反复踩到的坑沉淀为确定性护栏。

## 高频单点场景

- **方案成型前有几种思路拿不准，想并行试做、盲评挑底座并嫁接亮点** → `/arena`（比 `prototype` 更完整，带隐藏 Rubric 与盲评）
- **想确认功能真修好了、拿真实运行证据** → `verify`（自然语言自动触发）
- **写完不太放心，想实跑抓真 Bug 或查会不会炸外围** → `/interrogate`（只读实证拷问，不改代码）
- **觉得分支代码/文档臃肿、过度封装或 AI 味重，想削薄清理** → `/deslop`（动手削脂，行为等价；文档用 `/deslop --prose`）
- **想对齐需求或理清思路** → `/grill-me`（纯对话无状态）或 `/grill-with-docs`（边聊边写 `GLOSSARY.md` / ADR）
- **查外部资料、国内站点或仓库 git/PR 历史动因** → `agent-fetch` + `research`（自然语言自动触发）
- **存量架构治理 / 找浅模块重构机会** → `/improve-codebase-architecture` + `codebase-design`
- **刚才没听懂 / 会话太长换窗口 / 会话结束改环境** → `/wait-what` · `/handoff` · `/retro`
- **生成人工验收清单 / 写 PR / 发版本** → `/human-test-guide` · `pr` · `/smart-release`

## 权威 Skill 速查表（30 个）

| skill | 调用 | 一句话 |
|---|---|---|
| **Model-invoked（14 个，自然语言自动触发）** | | |
| grilling | model | 轮次前沿质询原语 |
| tdd | model | 测试先行红绿循环原语 |
| verify | model | 真实运行面核验与原始取证原语 |
| code-review | model | 双轴静态代码评审（Standards + Spec） |
| diagnosing-bugs | model | 硬故障诊断循环（含前提反思与性能清单） |
| domain-modeling | model | 领域建模原语（`GLOSSARY.md` / ADR） |
| codebase-design | model | 深模块架构设计共享词汇与原则 |
| prototype | model | 抛弃式原型（逻辑单页 demo / 现有页 `?variant=` 对比） |
| feature-manager | model | 管 `FEATURE_LIST.md` 与 feature 设计块生命周期 |
| issue-manager | model | 管 `KNOWN_ISSUES.md` 与缺陷生命周期 |
| research | model | 后台一手源调研（含官方文档与本仓 git/PR 历史考古） |
| agent-fetch | model | 24 渠道多平台只读抓取（国内站深度覆盖，零安装引擎） |
| pr | model | PR 正文（Summary / Evidence / Merge Danger） |
| writing-for-agents | model | 写与审计 agent 消费的文档 |
| **User-invoked（16 个，人敲 `/name`，零常驻负载）** | | |
| arena | user | 多候选实战打擂台（隐藏 Rubric + 盲评挑底座 + 手工嫁接） |
| to-spec | user | 综合对话与代码理解，写入设计块 Part B |
| to-tickets | user | 拆成 tracer-bullet 垂直切片票与依赖 DAG |
| implement | user | 单票/小功能构建（`tdd` → `verify` → 提交 → `code-review`） |
| implement-spec | user | 多票 DAG 编排构建（每票全新上下文子代理） |
| interrogate | user | 只读实证拷问（实跑破拆抓真 Bug + 外溢影响面验证） |
| deslop | user | 审写分离削脂清理（AI 代码敷衍味 / `--prose` 文档套话） |
| improve-codebase-architecture | user | 存量架构热点扫描 + HTML 报告 + 重构质询 |
| smart-release | user | 同步 `CHANGELOG.md` 与版本发布 |
| human-test-guide | user | 面向人类验收者的手工测试指导 |
| grill-me | user | 无状态纯对话质询入口（薄委托 `grilling`） |
| grill-with-docs | user | 边质询边沉淀 `GLOSSARY.md` 与 `docs/adr/` |
| wait-what | user | 没听懂时沿用当前语言简明重讲 |
| handoff | user | 轻量会话交接文档 |
| retro | user | 会话复盘，按严重度产出 7 类环境改进候选 |
| which-skill | user | 本 skill，情景路由与权威索引 |

## 维护

本表是 skill 速查的权威映射，并由 `benchmark/skills-hygiene.test.ts` 自动核验。新增、重命名或删除任何 skill 时必须同步更新本表。
