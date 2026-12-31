---
name: glossary
description: 按需解决真实术语冲突并维护 GLOSSARY.md / GLOSSARY-MAP.md（手动触发，日常零常驻负载）。
disable-model-invocation: true
argument-hint: "[冲突术语或领域范围]"
---

# Glossary（按需领域词汇表）

仅在仓库出现**真实术语冲突**（同一词在不同处含义打架、同一概念被混用多种叫法导致接口或沟通分歧）或复杂多上下文项目需要对齐语言时手动激活。无歧义的日常仓库与小改动保持零介入。

## 流程

1. **定位词汇表**：根目录有 `GLOSSARY-MAP.md` → 读它定位当前上下文；只有根 `GLOSSARY.md` → 单上下文；都没有 → 确认存在真实术语冲突后，在首个术语敲定时懒创建根 `GLOSSARY.md`。
2. **交叉核验与收敛冲突**：对照现有代码实现与词汇表，浮现矛盾并向用户确认规范词。同一上下文内通用名词（action、status、event）重载时，加所属概念限定（如 `Message Action`）；跨上下文保留裸词。
3. **当场落盘**：术语敲定即写入对应 `GLOSSARY.md`；暂无法拍板的显式标为“暂不决定”。

## 格式规范

```md
# {上下文名称}

{1-2 句话说明该上下文是什么、为什么存在。}

## Language

**Order**:
{1-2 句话定义它是什么，不是它做什么。}
_Avoid_: Purchase, transaction

**Invoice**:
向 **Customer** 发送的针对 **Order** 的付款请求。
_Avoid_: Bill, payment request
```

- **只收本上下文特有词**：通用编程概念（timeout、error、helper）与实现细节、代码片段、任务进度一律不收录。
- **有主见且紧凑**：同概念选定唯一规范词，其余进 `_Avoid_`；定义 ≤2 句，互引词表内术语用 `**加粗**`；保持精短（通常 20–60 行）。
- **多上下文拆分**：仅当**同一词在仓库不同部分有不同含义且各自都对**时，在根目录建 `GLOSSARY-MAP.md`，用 `## Contexts` 与 `## Relationships` 索引各子目录 `GLOSSARY.md`。

## 完成判据

- [ ] 全部冲突术语已有明确定义，或显式标为“暂不决定”
- [ ] 已与对应代码实现交叉核验，且未混入通用编程概念或实现细节
- [ ] `GLOSSARY.md`（及适用时的 `GLOSSARY-MAP.md`）已更新落盘

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — domain-modeling (Glossary) skill.
