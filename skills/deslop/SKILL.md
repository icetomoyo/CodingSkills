---
name: deslop
description: 审写分离清理当前分支新增的 AI 代码敷衍味（废话注释、冗余防御、类型逃逸与调试残留），或按需清理文档套话。
disable-model-invocation: true
argument-hint: "[--prose | 目标路径或基线 ref]"
---

对当前分支相对基线的改动（或用户指定范围）做**行为等价的削脂清理**。

## 代码模式（默认）

1. **审写分离查注释与压制符**：派一个**全新上下文的只读子代理**按 [COMMENT-AUDIT.md](COMMENT-AUDIT.md) 审查 diff 中的新增注释及 lint/类型压制指令（返回后用 `git status` 确认子代理未改文件）。
2. **集中削脂（保持行为不变）**：
   - 清理确认冗余的注释与调试残留；对于掩盖代码惊奇或正确性检查的压制符，优先通过改名、收窄类型或理顺逻辑从根源消除，而非留下辩白注释。
   - 移除内部可信路径上多余的防御性 `try/catch` / 重复判空、为过编译塞入的 `as any` 逃逸、单调用方的薄包装与多余抽象层，以及可借 early return 扁平化的深层嵌套。
   - 仅处理本次改动引入的冗余，不顺手大改无关文件。
3. **验证行为未变**：以带超时的方式重跑相关测试与 typecheck，简洁汇报清理了什么（未发现冗余时直说无需清理）。

## 文本模式（`--prose` 或目标为纯文档 / PR 正文）

按 [PROSE-RULES.md](PROSE-RULES.md) 剔除 AI 套话、空洞升华与无信息量修饰，保留原意、事实与技术准确度。

> Inspired by `cursor-team-kit/deslop`, `pstack/no-comments` & `pstack/unslop`.
