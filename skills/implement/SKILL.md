---
name: implement
description: 按已确认的计划/切片、spec、tickets 或 issue 构建实现，测试先行、真实运行面核验，提交后双轴 code-review 并追加修复提交。
disable-model-invocation: true
argument-hint: "[plan | ticket-ref | feature-id]"
---

按用户指定的已确认计划/切片（来自当前对话、`/arena` 合成方案、feature 设计块 Part B 或 issue 详情）构建代码。

用户传入票引用时，先抓取该票及其关联 spec（若有）并报出标题再开始；引用有歧义就问。

在改变任何行为之前，先调用 `tdd` 原语。

以带超时的方式定期跑 typecheck 与相关测试文件，完成后跑一次全量测试套件、lint 与 build。若改动有用户可见的运行面（CLI / HTTP / UI / 脚本），调用 `verify` 原语在真实运行面核验。

完成后将改动提交到当前分支。

接着调用 `code-review` 评审本次会话产生的全部提交，针对采纳的 finding 做修复并追加提交。交付走 PR 时调用 `pr` 写正文。
