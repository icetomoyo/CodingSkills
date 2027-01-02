---
name: empirical-research
description: 对照项目原则与目标，用最低成本可证伪实验（基准/spike/抛弃式逻辑或 UI 原型）评估新需求与想法，输出明确裁决并回填证据。当用户提出新想法、评估"值不值得做/能不能行"、或需构建抛弃式原型验证状态机手感与 ?variant= UI 布局时使用；纯查外部文档或 git/PR 历史用 research。
argument-hint: "[新想法 | 待证假设 | 原型问题]"
---

# Empirical Research（实证评估与抛弃式实验）

在投入正式设计与实现之前，对照项目原则与目标，用**最低成本的可证伪实验**验清一个新想法或设计未知点，产出明确裁决并把真实数据回填到仓库记忆。

## 1. 原则与目标门禁（存在才读，L0 零负担）

- 若存在 `docs/PRINCIPLES.md`：核对该想法是否触发任何条款的 **Veto Test**。命中否决时**先停手亮牌**，不再写实验代码，直接给出 `NO-GO`（或请用户确认是否按 `Override` / `AMEND-PRINCIPLE` 方向继续验证）。
- 若存在 `docs/GOALS.md`：标明该想法预期推动哪个 `G-P*` / `G-S*` 指标（或显式标为 `Non-Goal`），直接复用对应 `Measure Cmd` 与 `Guardrail` 作为实验标尺。
- 顺手扫一眼 `docs/research/`：若已有同题 `NO-GO` 记录，先指出并询问“哪个前提已改变”。

## 2. 选最低成本的可证伪实验

动手前用一句话写清**假设与证伪门槛**（什么实测结果算成立、什么结果算推翻），再按未知点类型选最轻手段：

- **外部事实 / API / 仓库历史未知** → 先调用 `research`（必要时配 `agent-fetch`）查一手源，能读清就不写码。
- **可行性 / 性能 / 准确率 / 方案收益未知** → 写最小隔离 spike 或基准脚本（放系统临时目录或显式 `prototype-` 前缀），直接对着真实数据与 `Guardrail` 实跑。
- **状态机 / 业务逻辑手感未知** → 读 [EXPERIMENTS-LOGIC.md](EXPERIMENTS-LOGIC.md)（零摩擦单 HTML 抛弃式 demo）。
- **页面布局 / 交互结构未知** → 读 [EXPERIMENTS-UI.md](EXPERIMENTS-UI.md)（现有页 `?variant=` 结构对比）。

实验代码遵循抛弃式纪律：默认无持久化、跳过打磨与抽象、显性呈现关键状态与原始指标输出；命令一律带超时执行。

## 3. 明确裁决与真实回填

基于原始实测输出给出唯一裁决，不模棱两可：

- **`GO`**：假设成立且不破护栏 → 进入 `/to-spec` 或 `/implement`（可内联精炼决策或纯逻辑模块）。
- **`PIVOT`**：原假设部分证伪，但实测暴露更优路径 → 写清转向条件后再决定是否二轮实验。
- **`NO-GO`**：触发原则否决或未过证伪门槛 → 终止投入，记录反证防未来重提。
- **`AMEND-PRINCIPLE`**：实测收益显著但与既有原则冲突 → 提示人运行 `/design-principles amend` 拍板。

**收口落盘与 Outcome 回填**：将假设、命令/方法、原始证据、`Verdict:` 与 `Outcome: pending` 写入 `docs/research/<YYYY-MM-DD>-<slug>.md`（纯 L0 临时原型若用户明确无需留档可跳过）；若顺带测出 `docs/GOALS.md` 中 `UNMEASURED` 的基线，提示回填；功能交付并经 `verify` 后回填 `Outcome:`（预测 vs 实测 `G-*` 与 Guardrail 变化，置 `closed`）。实验代码清理删除，或作为原始证据提交至抛弃式分支 `prototype/<slug>` 并在笔记留指针，**绝不滞留主干**。

## 完成判据

- [ ] 若仓库存在 `docs/PRINCIPLES.md` / `docs/GOALS.md`，已完成原则否决检查与目标绑定
- [ ] 实验前已写明可证伪门槛，并以真实运行证据（非口头推演）支撑最终裁决
- [ ] 已给出明确四选一裁决并完成笔记落盘（含 `Verdict:` / `Outcome:`）与主干清理

## 与其他 skill 的关系

- `research` / `agent-fetch`：纯一手客观资料与 `git` 历史检索委派给它们，本 skill 专注对照原则/目标做实证裁决。
- `grilling` / `council` / `to-spec`：遇到无法靠读代码证实的高风险假设时调用本 skill 先验真伪。
- `design-principles` / `project-goals` / `retro`：消费原则与目标契约，反向联动修订原则、回填基线，并由 `/retro` 审计悬空 `Outcome: pending` 项。

> Inspired by `@poteto`'s elemental skills & [elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills) (MIT); logic/UI experiment recipes adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — prototype skill.
