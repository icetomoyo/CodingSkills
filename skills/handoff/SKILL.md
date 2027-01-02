---
name: handoff
description: 把当前对话压成轻量交接文档，让新会话或另一个 agent 无缝续接。
disable-model-invocation: true
argument-hint: "[下一会话的聚焦方向]"
---

将当前对话总结为一份轻量交接文档，让全新上下文的 agent 能直接接着干。

文档开头标注撰写日期与时间，并提醒下一位 agent：文中所有陈述仅在撰写当时成立，动手前先核对当前真实状态（分支、PR、issue、文件改动）。

只保留续接真正需要的信息（原始意图、当前进度与下一步、已踩坑或关键取舍），并附一节 **建议 skills**，点名下个 agent 该调用哪些 skill。

已有产物（spec、设计块、`FEATURE_LIST.md`、`KNOWN_ISSUES.md`、`docs/PRINCIPLES.md`、`docs/GOALS.md`、未闭环 `docs/research/`、ADR、commit、diff）**只引路径或链接，不复制正文**。移除一切密钥、令牌或个人隐私。

若用户传入参数，将其视为下一会话的聚焦方向并据此裁剪交接重点。

默认写入 `.agent/handoff/HANDOFF.md`（若用户另有偏好则按其路径）；本仓库刻意落在工作区内以支持跨会话与版本化。
