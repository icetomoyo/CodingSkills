---
name: project-goals
description: 建立、校准与巡检项目及子系统两层可机测成功指标（docs/GOALS.md），含实测基线、目标值与防刷分护栏。
disable-model-invocation: true
argument-hint: "[init | add <子系统> | check | calibrate | retire <G#>]"
---

# Project Goals（项目与子系统目标契约）

维护 `docs/GOALS.md`——定义“项目与各子系统怎样才算变好”的**可机测契约**。所有目标必须由机器命令产出可复核数值，并配对防刷分护栏（Guardrail），防止局部优化刷绿指标却破坏真实体验。

## 准入三硬约束

1. **可机测（Machine-Checkable）**：每条指标必须附一条可在仓库直接执行的 `Measure Cmd`（单测、基准脚本、离线评测或构建指标命令）；无法机测的主观感受留给 `human-test-guide`，不放这里。
2. **基线真实（Real Baseline）**：`Baseline` 必须来自亲手执行 `Measure Cmd` 的真实输出（附日期）；当前环境暂无法运行时显式标 `UNMEASURED` 并注明缺口，严禁编造数字。
3. **防刷分护栏（Anti-Gaming Guardrail）**：每条主指标必须配至少一条反向约束（如提速指标配内存上限与零错误率，吞吐/精简指标配禁删用例或触发率红线），防 Goodhart 刷分。

## 流程

- **初始化 / 修订（`init` / `add` / `calibrate` / `retire`）**：
  1. 读现有 `docs/GOALS.md`（若有）、`docs/PRINCIPLES.md`（若有）及仓库脚本（`package.json` / `Makefile` / `benchmark/`）。有目标歧义时调用 `grilling` 快速对齐两层范围：**项目级（`G-P*`）** 与 **子系统级（`G-S*`，标明 `path/glob` 与关联 `Linked` 项目目标）**。
  2. 对每条新增或校准指标，以带超时的方式亲手运行 `Measure Cmd` 采出真实 `Baseline`（性能数字按需核对 `diagnosing-bugs/PERF-CHECKLIST.md`）；跑不通则如实标 `UNMEASURED`。
  3. 展示两层目标表请用户确认 `Target` 与 `Guardrail` 后写入 `docs/GOALS.md`。
- **巡检对照（`check`）**：按需运行全部或指定子系统的 `Measure Cmd` 并核查 `Guardrail`，输出 `Goal | Baseline | Current | Target | Guardrail | Status` 健康总览表；如实标出跑不通或失真的命令。

## 文件格式（单一事实源：`docs/GOALS.md`）

```md
# Project Goals

## Project Goals
| ID | Outcome | Metric | Measure Cmd | Baseline | Target | Guardrail | Last Measured |
|---|---|---|---|---|---|---|---|
| G-P1 | 回归保持快反馈 | 全量单测耗时 | `npm test` | 14.2s (2026-12-01) | ≤8.0s | 零跳过用例；不删集成测试 | 2026-12-01 |

## Subsystem Goals
| ID | Subsystem (`path/glob`) | Linked | Metric | Measure Cmd | Baseline | Target | Guardrail | Last Measured |
|---|---|---|---|---|---|---|---|---|
| G-S1 | `src/parser/**` | G-P1 | 10MB 解析 P95 | `npm run bench:parser` | 180ms (2026-12-01) | ≤80ms | 峰值内存 ≤256MB；错误率 0% | 2026-12-01 |
```

## 完成判据

- [ ] 每条目标含可执行 `Measure Cmd`、真实实测 `Baseline`（或明确 `UNMEASURED`）、`Target` 与 `Guardrail`
- [ ] 子系统目标已标注准确的 `path/glob` 与 `Linked` 项目目标，以便 `verify` / `interrogate` 自动命中
- [ ] `docs/GOALS.md` 已按用户确认落盘（或已输出完整 `check` 巡检报告）

## 与其他 skill 的关系

- `verify` / `interrogate` / `arena`：按改动路径自动命中 `Subsystem` 条目，执行 `Measure Cmd` 并核验 `Guardrail`。
- `empirical-research`：评估新想法时绑定目标 ID，实测后回填 `UNMEASURED` 基线或更新进展。
- `retro`：复盘发现“主指标绿但体验退化”或失效命令时触发本 skill 补强 `Guardrail` 或退役过时目标。

> Inspired by `@poteto`'s elemental skills & [elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills) (MIT).
