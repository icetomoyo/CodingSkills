---
name: which-skill
description: CodingSkills 导航。不知道该用哪个 skill 时,描述你的场景,我告诉你该用哪个 skill 或操作。
disable-model-invocation: true
---

# Which Skill(用哪个 skill)

CodingSkills 的 skill 导航中心。说出你想做什么,我指向对应的 skill。

## 怎么用

直接描述场景或意图(如"我要加个功能"、"有个 bug 要修"、"想发布版本"),我告诉你该用哪个 skill。

## 场景 → skill

### 我要开发一个新功能
人驱动构建链:
1. `feature-manager`(add)—— 自动触发,登记 FEATURE_LIST.md + 建设计块
2. `prototype`(可选)—— 文字聊不清状态手感或 UI 结构时,先做抛弃式原型验题
3. `/to-spec` —— 综合 spec → 设计块 Part B
4. `/to-tickets` —— 拆票 → 设计块实现步骤
5. `/implement`(小 feature/单票:tdd → 提交 → code-review)或 `/implement-spec`(多票 DAG:每票全新上下文子代理编排)
6. `/human-test-guide`(可选)—— 生成测试指导
7. `feature-manager`(complete)—— 更新状态
8. `/smart-release` —— 发布

### 我要修一个 bug
1. `issue-manager`(add)—— 自动触发,登记 KNOWN_ISSUES.md + 分类
2. hard bug: `/diagnosing-bugs` —— 定位根因
3. `/implement` —— 修复(tdd → 提交 → code-review)
4. `issue-manager`(resolve)—— 更新状态

### 我要调研一个主题
- `research` —— 派后台 agent 读 primary sources,产出带引用笔记(自然语言触发)
- `agent-fetch` —— 抓取国内/海外高频网站原文与社区讨论(微信公众号、知乎、掘金、CSDN/博客园/少数派、语雀/飞书公开页、Gitee、财联社/36氪、豆瓣、微博、B站、V2EX、雪球、小红书、Boss直聘、小宇宙、GitHub、YouTube、Reddit、X 等,自然语言触发)

### 我要对齐需求 / 理清思路
- `/grill-me` —— 纯对话无状态质询(不写文档)
- `/grill-with-docs` —— 边质询边实时沉淀 `GLOSSARY.md` 与 `docs/adr/`

### 我想先做个抛弃式原型验一下手感或结构
`prototype` —— 单文件逻辑/状态机 demo,或现有页面的 `?variant=` 多结构 UI 对比(自然语言触发)

### 我想治理存量代码架构 / 找重构机会
- `codebase-design` —— 深模块架构设计共享词汇与原则(自然语言触发,含 `DEEPENING.md` 与 `DESIGN-IT-TWICE.md`)
- `/improve-codebase-architecture` —— 热点扫描浅模块 → 生成可视化 HTML 报告 → 选中质询与领域建模

### 刚才那段回复没听懂
`/wait-what` —— 沿用当前对话语言,先锚定背景再用简明直白句式 + `GLOSSARY.md` 术语重讲

### 我要评审代码改动
`code-review` —— 双轴评审(Standards + Spec)(自然语言触发)

### 我要测试先行开发
`tdd` —— red-green 循环(pre-agreed seams,重构不在循环内)(自然语言触发)

### 我要诊断一个 bug
`diagnosing-bugs` —— 建反馈循环→复现→假设→探针→修(自然语言触发)

### 我要建/磨领域模型
`domain-modeling` —— 挑战术语,写 GLOSSARY.md / ADR(自然语言触发)

### 我要写 PR 正文
`pr` —— 三段式:Summary(最小可视化)+ Evidence(before/after)+ Merge Danger(自然语言触发)

### 我要发布版本 / 更新 changelog
`/smart-release` —— 同步 CHANGELOG + 版本发布

### 对话太长 / 要换会话继续
`/handoff` —— 压成交接文档

### 我要写 / 审计 agent 消费的文档
`writing-for-agents` —— 方法论参考(自然语言触发)

### 会话结束 / 想改进 agent 环境
`/retro` —— 复盘七类环境改进,按严重度排序

## skill 速查

| skill | 调用 | 一句话 |
|------|------|--------|
| **Model-invoked(自然语言触发)** | | |
| grilling | model | 质询原语 |
| tdd | model | 测试先行原语 |
| code-review | model | 双轴代码评审 |
| diagnosing-bugs | model | 诊断原语(反馈循环→复现→假设→修) |
| domain-modeling | model | 领域建模原语(术语,GLOSSARY.md / ADR) |
| codebase-design | model | 深模块架构设计共享词汇与原则 |
| prototype | model | 抛弃式原型(逻辑单页 demo / 现有页 ?variant= UI 对比) |
| feature-manager | model | 管 FEATURE_LIST.md + feature 生命周期 |
| issue-manager | model | 管 KNOWN_ISSUES.md + issue 生命周期 |
| research | model | primary sources 调研,带引用笔记 |
| agent-fetch | model | 24 渠道多平台只读抓取(国内站深度覆盖,零安装引擎) |
| pr | model | PR 正文(Summary / Evidence / Merge Danger) |
| writing-for-agents | model | 写 / 审计 agent 消费的文档 |
| **User-invoked(人敲 /name)** | | |
| to-spec | user | 综合 spec → 设计块 Part B |
| to-tickets | user | 拆票 → 设计块实现步骤 |
| implement | user | 构建(单票/小功能:tdd → 提交 → code-review) |
| implement-spec | user | 多票 DAG 编排构建(每票全新上下文子代理) |
| improve-codebase-architecture | user | 存量架构热点扫描 + HTML 报告 + 质询 |
| smart-release | user | 管 CHANGELOG.md + 发布 |
| human-test-guide | user | 人工测试指导生成 |
| grill-me | user | 无状态质询入口(纯对话) |
| grill-with-docs | user | 边质询边沉淀 GLOSSARY.md / ADR |
| wait-what | user | 没听懂时沿用当前语言简明重讲 |
| handoff | user | 会话交接 |
| which-skill | user | 本 skill,导航 |
| retro | user | 会话复盘,环境改进候选 |

## 维护

本表是 skill 速查的权威映射。新增 / 重命名 / 删除任何 skill 时,必须同步更新本表与场景映射,避免"说谎的导航"——一个指向已删或不存在 skill 的导航比没有还糟。
