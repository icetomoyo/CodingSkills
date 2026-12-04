---
name: grill-with-docs
description: 边多轮质询需求/设计,边实时把定型术语写入 GLOSSARY.md、关键权衡写入 docs/adr/。薄委托 grilling + domain-modeling。
disable-model-invocation: true
argument-hint: "[要质询的设计或领域主题]"
---

# Grill with Docs(带文档沉淀的质询)

同时调用 `grilling` 与 `domain-modeling` 两个原语:一边用轮次质询清空设计决策前沿,一边把定型的领域术语即时写入 `GLOSSARY.md`、把满足三条件的难逆转权衡记入 `docs/adr/`。

本 skill 是薄组合入口——质询纪律全部在 `grilling`,词汇表与 ADR 规范全部在 `domain-modeling`,本文件不重复。

## 与 `/grill-me` 的分工

- `/grill-me`:纯无状态对话质询,不产生文档副作用。
- `/grill-with-docs`:涉及领域概念命名、边界划分或长期架构权衡时使用,边聊边沉淀 `GLOSSARY.md` 与 `docs/adr/`(没有新术语或达标权衡时懒创建,不空建文件)。

## 与其他 skill 的关系

- `grilling`:负责轮次质询与清空决策前沿。
- `domain-modeling`:负责挑战术语、即时维护 `GLOSSARY.md` 与谨慎记录 ADR。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — grill-with-docs skill.
