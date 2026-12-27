---
name: implement
description: 在 spec/tickets 的 pre-agreed seams 上测试先行开发,提交后 code-review 并将修复追加提交。
disable-model-invocation: true
argument-hint: "[ticket-ref | feature-id]"
---

# Implement(构建)

在 spec 和 tickets 描述的工作上构建代码。逐票推进,每张票一个 tdd 循环,做完后提交、code-review,再将修复追加提交。

## 流程

1. **读 spec/tickets**——从 feature 设计块(Part B,格式见 `feature-manager/DESIGN-BLOCK-FORMAT.md`)或 issue 详情中读出要构建的内容。用户传入票引用(ticket-ref)时,**先抓取该票及其关联 spec(若有)并报出标题**再开始;引用有歧义就问。
2. **逐票构建**——对每张 tracer-bullet 票:
   - 在 pre-agreed seam 上调用 `tdd`(先红后绿,一个 seam 一个循环)
   - 定期跑 typecheck 和单测
   一张票做完再做下一张(work the frontier——推进无阻塞的前沿票)。
3. **收尾全量测试**——全部票做完后,跑一次完整测试套件 + typecheck + lint + build,确保全绿。
4. **提交**——将本次构建改动提交到当前分支。
5. **代码评审与修复**——调用 `code-review`,对**本次会话产生的全部提交**做双轴评审(Standards + Spec);针对采纳的 finding 做修复并追加提交到当前分支。
6. **PR(可选)**——交付走 PR 时,调用 `pr` 写正文。

## 完成判据

- 每张票有测试通过(tdd red→green 已执行)
- 全量测试 + typecheck + lint + build 无错
- 构建改动已提交到当前分支
- code-review 已跑,Critical/High finding 已修复并追加提交,或用户明确接受

## 与其他 skill 的关系

- `tdd`:逐票调用,在 pre-agreed seams 上测试先行
- `code-review`:构建提交后调用,双轴评审
- `pr`:交付走 PR 时,构建完成后调用它写 PR 正文
- `to-spec` / `to-tickets`:产出本 skill 消费的 spec 和票
- `implement-spec`:多票 DAG 大 feature 的编排替代(每票独立全新上下文子代理);单票、小 feature 或 bug 修复用本 skill
- `feature-manager`:构建链的上一步(Start 指向本 skill),下一步(Complete)
- `issue-manager`:修复链中本 skill 负责构建修复

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — implement skill.
