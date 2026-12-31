---
name: adr
description: 架构决策记录（ADR）原语。当需要沉淀或修订 docs/adr/、锁住防未来 AI 误改的硬约束或刻意偏离，或被 grilling、arena、improve-codebase-architecture、retro 触达时使用。
argument-hint: "[决策主题]"
---

# ADR（防误改决策记录）

代码说明系统*做什么*，`docs/adr/` 只记录**代码看不出的*为什么***——防止未来的人类或 AI 把刻意留下的防线、边界或权衡当作冗余“顺手改坏”。

## 三门槛（同时满足才写，缺一跳过）

1. **代码藏不住理由**——只看实现，未来读者或 AI 很可能误判并重构/删掉它（例如保留某防线以免破坏 KV cache）。
2. **改错代价高**——难逆转、会引发隐性退化（缓存/性能/数据/协议兼容）或反复争论。
3. **真实权衡或外部硬约束**——刻意否决了合理替代方案，或受代码外协议/合规/平台约束锁定。

日常小改、临时妥协（如“现在没空”）和局部实现细节，跳过 ADR。

## 写入与演进

- **先确认再落盘**：由上游技能顺带触发时，先用一句话提议要记的决策与理由，获用户确认再写；用户直接要求记 ADR 时直接执行。
- **懒创建与编号**：首次需要时才建 `docs/adr/`，扫现有最大编号加一，命名为 `NNNN-slug.md`（如 `0001-keep-prefix-for-kv-cache.md`）。
- **最小模板**（沿用项目与当前对话语言）：

```md
# {决策的简短标题}

{1-3 句话：背景是什么、决定了什么、为什么（写清若被误改会破坏什么）。}
```

  仅在确有价值时追加 `## Considered Options`（防重提的被否决方案）或 `## Consequences`（非显而易见的下游影响）。
- **就近代码指针（可选）**：若该 ADR 守护某段易被误改的具体防线，在对应代码行补 1 行指针注释（如 `// See docs/adr/0003-keep-prefix-for-kv-cache.md`），让未来 AI 读代码即命中，不往 `AGENTS.md` 堆规则。
- **替代即删**：决策演进偏离旧 ADR 时，写新 ADR（将旧方案与放弃理由记入 `Considered Options`）并**直接删除旧 ADR**（Git 留史）；不再满足三门槛的旧 ADR 同样删除。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — domain-modeling (ADR) skill.
