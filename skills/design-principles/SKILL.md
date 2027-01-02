---
name: design-principles
description: 建立、修订与裁剪项目级设计原则（docs/PRINCIPLES.md），沉淀可否决具体方案的长期权衡规则。
disable-model-invocation: true
argument-hint: "[init | add <原则> | amend <P#> | prune]"
---

# Design Principles（项目设计原则）

维护 `docs/PRINCIPLES.md`——项目最高层级的**可否决权衡宪法**。原则只收跨模块、长期成立且能对合理方案说“不”的硬取舍；局部实现防误改理由留给 `adr`，不放这里。

## 准入双测（两条全过才收录）

1. **Opposite Test（反面测试）**：把原则反过来写（如把“快”反写成“慢”）。若反面显得荒谬，它只是空口号而非原则——删除或改写成真实权衡（`优先 X over 放弃 Y`）。
2. **Veto Test（否决测试）**：必须写出一条可判定的否决条件——“若某提案或 diff 做了 Z，即违背本原则，必须否决或走合法破例”。说不出它会否决什么，就不收录。

## 流程

1. **定位与基线检查**：读取现有 `docs/PRINCIPLES.md`（若存在）及近期 `docs/adr/`。首次创建时先调用 `grilling` 用 1–2 轮前沿提问逼出项目最关键的 3–5 条真实权衡，所有条款必须由用户拍板确认。
2. **起草与压测**：每条原则严格套用准入双测并按下方模板撰写，全文件保持 **≤9 条**（超过时先合并或裁剪已失效条款）。
3. **落盘与联动**：经用户确认后写入 `docs/PRINCIPLES.md`；若本次修订推翻或吸收了既有局部 ADR，顺手提示清理对应旧 ADR（Git 留史）。

## 文件格式（单一事实源：`docs/PRINCIPLES.md`）

```md
# Design Principles

## P1 · {短锚名}：{优先 X} over {放弃 Y}
- **Rule**: {1 句清晰权衡}
- **Veto Test**: {可判定的否决触发条件}
- **Override**: {何种实测证据或外部约束下允许局部破例；破例须经 `adr` 落盘}
- **Revisit When**: {什么外部前提变化时值得重审整条原则}
```

## 演进与裁剪

- **证据高于教条（amend）**：当 `empirical-research` 产出 `AMEND-PRINCIPLE` 裁决或真实业务前提变化时，主动提议修订条款并写明依据，不死守过时教条。
- **裁剪（prune）**：由 `/retro` 触发或定期清理——长期未触发过任何裁决的“僵尸原则”直接删除。

## 完成判据

- [ ] 每条新增/修订原则均通过 Opposite Test 与 Veto Test，且含 `Override` 与 `Revisit When`
- [ ] 总数 ≤9 条，无局部实现细节或通用工程口号混入
- [ ] `docs/PRINCIPLES.md` 已按用户确认落盘

## 与其他 skill 的关系

- `grilling`：起草或修订原则时调用其逼出真实权衡；下游消费端（`grilling`、`empirical-research`、`code-review`、`to-spec`、`council`、`arena`）按“存在才读”消费本文件。
- `adr`：管局部代码防误改理由，并承接原则合法 `Override` 破例留痕；同类 ADR 跨模块重复出现时提升至本 skill。
- `retro`：复盘审计僵尸原则或无 ADR 留痕的破例并触发修订。

> Inspired by `@poteto`'s elemental skills & [elemental-agent-skills](https://github.com/frankchu91/elemental-agent-skills) (MIT).
