---
name: wait-what
description: 停下来,刚才那条回复没听懂:先给背景锚点,再用当前对话语言简明直白地重讲一遍。
disable-model-invocation: true
---

# Wait What(没听懂,重讲一遍)

刚才那条消息没让用户听懂。停下推进,按以下要求重讲:

1. **严格沿用当前对话语言**(中文对话用简体中文,英文对话用英文,不切换语言)。
2. **先锚定背景**:用 1–2 句话交代我们现在卡在哪一步、刚才在解决什么问题。
3. **简明直白重讲**:短句、直白、一词一义,剥掉多余行话与跳步,优先用具体例子说明。
4. **对齐领域词汇**:若仓库有 `GLOSSARY.md`(多上下文按 `GLOSSARY-MAP.md` 定位),严格使用其中的规范术语指代领域概念。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — wait-what skill.
