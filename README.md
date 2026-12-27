# CodingSkills

借鉴 [mattpocock/skills](https://github.com/mattpocock/skills) 的两层架构 + 人驱动构建链 + tracker 文件持久化。

**当前版本：v0.7.2**

## 设计理念

- **调用二分**(对齐 mattpocock):model-invoked(原语,自然语言触发,可被 user-invoked 调)/ user-invoked(人敲 `/name`,不被自然语言触发)。
- **人驱动主链**:构建链 `/to-spec` → `/to-tickets` → `/implement` 人逐个敲,每步产出流入设计块。
- **tracker 持久化**:FEATURE_LIST.md / KNOWN_ISSUES.md / CHANGELOG.md 管理生命周期,构建链产出流入设计块。
- **方法论驱动**:所有 skill 按 `writing-for-agents` 编写与审计——可预测性根原则、完成判据、锚词、no-op/negation 审计、反蔓生。

## 致谢

本仓库的 `implement`、`implement-spec`、`diagnosing-bugs`、`domain-modeling`、`codebase-design`、`improve-codebase-architecture`、`prototype`、`code-review`、`grilling`、`grill-me`、`grill-with-docs`、`handoff`、`tdd`、`to-spec`、`to-tickets`、`research`、`pr`、`retro`、`wait-what`、`writing-for-agents` skill 改编自 [mattpocock/skills](https://github.com/mattpocock/skills)(MIT License)。感谢 Matt Pocock 的工程纪律启发。

## Skill 清单(25 个)

### Model-invoked(12 个,自然语言触发)

| skill | 用途 |
|------|------|
| grilling | 质询原语(轮次批量问 frontier,每题编号附推荐答案) |
| tdd | 测试先行原语(pre-agreed seams,red-green,重构不在循环内) |
| code-review | 双轴代码评审(Standards + Spec) |
| diagnosing-bugs | 诊断原语(反馈循环→复现→假设→探针→修→清理) |
| domain-modeling | 领域建模原语(挑战术语,写 GLOSSARY.md / ADR) |
| codebase-design | 深模块架构设计共享词汇与原则(含 DEEPENING / DESIGN-IT-TWICE) |
| prototype | 抛弃式原型(逻辑单文件 demo / 现有页 `?variant=` 结构对比) |
| feature-manager | 管 FEATURE_LIST.md + 设计块生命周期(Add → 指向链 → Complete) |
| issue-manager | 管 KNOWN_ISSUES.md + 修复流程(Add → 指向链 → Archive) |
| research | 对着 primary sources 调研,产出带引用的调研笔记 |
| pr | PR 正文三段式(Summary + Evidence + Merge Danger) |
| writing-for-agents | 写 / 审计 agent 消费的文档(含 SKILL-MECHANICS.md) |

### User-invoked(13 个,人敲 `/name`)

| skill | 用途 |
|------|------|
| to-spec | 综合 spec → 写入设计块 Part B |
| to-tickets | 拆 tracer-bullet 垂直切片票 → 写入设计块实现步骤 |
| implement | 构建(单票/小功能:tdd → 提交 → code-review → 追加修复提交) |
| implement-spec | 多票 DAG 编排构建(每票全新上下文子代理,默认单分支串行,并行可选) |
| improve-codebase-architecture | 存量架构热点扫描 + 可视化 HTML 报告 + 质询建模 |
| smart-release | 管 CHANGELOG.md + 版本发布 |
| human-test-guide | 人工测试指导生成 |
| grill-me | ad-hoc 无状态质询入口(薄委托 grilling) |
| grill-with-docs | 边质询边实时沉淀 GLOSSARY.md / ADR(薄委托 grilling + domain-modeling) |
| wait-what | 没听懂时沿用当前对话语言简明重讲(结合 GLOSSARY.md) |
| handoff | 会话交接(替代上下文压缩的轻量方案) |
| which-skill | skill 导航(不知道用哪个时问它) |
| retro | 会话复盘,产出 agent 环境改进候选 |

## 链路

```
FEATURE: feature-manager(add) → 建设计块 → prototype(可选,先验手感/结构)
  → /to-spec → /to-tickets → /implement(小功能) 或 /implement-spec(多票 DAG)
  → pr(可选,走 PR 时) → /human-test-guide(可选) → feature-manager(complete) → /smart-release

ISSUE:   issue-manager(add) → diagnosing-bugs(hard bug,自动触发) → /implement → issue-manager(resolve)

REFACTOR: /improve-codebase-architecture(codebase-design + HTML 报告 + 质询) → 可选接 FEATURE 链

辅助:    research(primary sources 调研) · codebase-design(深模块原语) · prototype(抛弃式原型)

META:    which-skill(导航) · grill-me / grill-with-docs(质询) · wait-what(简明重讲) · handoff(交接) · writing-for-agents(审计) · retro(复盘)
```

## 项目结构

```
CodingSkills/
├── skills/              # 25 个 skill(每个一个目录,含 SKILL.md)
│   ├── grilling/                       # model 原语
│   ├── tdd/                            # model 原语
│   ├── code-review/                    # model 原语
│   ├── diagnosing-bugs/                # model 原语
│   ├── domain-modeling/                # model 原语(含 GLOSSARY-FORMAT.md, ADR-FORMAT.md)
│   ├── codebase-design/                # model 原语(含 DEEPENING.md, DESIGN-IT-TWICE.md)
│   ├── prototype/                      # model 原语(含 LOGIC.md, UI.md)
│   ├── to-spec/                        # user
│   ├── to-tickets/                     # user
│   ├── implement/                      # user
│   ├── implement-spec/                 # user
│   ├── improve-codebase-architecture/  # user(含 HTML-REPORT.md)
│   ├── feature-manager/                # model(含 DESIGN-BLOCK-FORMAT.md, REFERENCE.md)
│   ├── issue-manager/                  # model(含 REFERENCE.md)
│   ├── smart-release/                  # user
│   ├── human-test-guide/               # user(含 REFERENCE.md)
│   ├── grill-me/                       # user
│   ├── grill-with-docs/                # user
│   ├── wait-what/                      # user
│   ├── handoff/                        # user
│   ├── which-skill/                    # user
│   ├── research/                       # model(调研)
│   ├── pr/                             # model(含 EXAMPLES.md)
│   ├── retro/                          # user
│   └── writing-for-agents/             # model(含 SKILL-MECHANICS.md)
├── agents/              # 自定义 Agents（预留）
├── rules/               # 自定义 Rules（预留）
└── .claude/             # Claude Code 配置
```

## 使用 skill 后生成的文件结构

```
docs/
├── CHANGELOG.md            # 变更日志(smart-release)
├── FEATURE_LIST.md         # Feature 索引和状态(feature-manager)
├── features/               # Feature 设计文档(按版本,Part A 版本叙事 + Part B per-feature 设计块)
│   ├── v1.0.0.md
│   └── unplanned.md
├── test-guides/            # 测试指导文档(human-test-guide)
├── research/               # 调研笔记(research)
├── KNOWN_ISSUES.md         # Issue 索引(issue-manager)
└── ISSUES_ARCHIVED.md      # 归档的 issues
GLOSSARY.md                 # 领域词汇表(domain-modeling)
docs/adr/                   # 架构决策记录(domain-modeling)
.agent/handoff/HANDOFF.md   # 会话交接文档(handoff)
```

## 安装使用

### 方式一:复制到用户目录
```bash
cp -r skills/* ~/.claude/skills/
```

### 方式二:在项目中使用
直接在项目根目录保持此结构,Claude Code 会自动识别。

## 开发计划

- [x] 两层架构对齐 mattpocock(model-invoked 原语 / user-invoked 其他)
- [x] 人驱动构建链(to-spec → to-tickets → implement → code-review)
- [x] tracker 文件架构保留(FEATURE_LIST.md / KNOWN_ISSUES.md / 设计块 / CHANGELOG.md)
- [x] 新增 implement / diagnosing-bugs / domain-modeling(改编自 mattpocock,致谢)
- [x] 改名 feature-manager / issue-manager / smart-release
- [x] to-spec / to-tickets / human-test-guide / smart-release 改为 user-invoked
- [x] commands/ 移除,操作并入 skill
- [x] v0.5.1 同步上游:grilling 轮次模型 / code-review 坏味道基线 / diagnosing-bugs 脱敏,新增 research + resolving-merge-conflicts
- [x] v0.5.2 同步上游:CONTEXT→GLOSSARY 改名 / writing-for-agents 重构 / 6 skill 补丁 / 删除 resolving-merge-conflicts
- [x] v0.6.0 新增 pr + retro,writing-for-agents 改 model-invoked
- [x] v0.6.1 同步上游至 `5da0a43`:code-review 覆盖未提交改动 / implement 先提交再评审并抓关联 spec / domain-modeling 术语关系与 ADR 演进删旧 / retro 收窄规范范围
- [x] v0.7.0 新增 6 个 skill(19 → 25):`codebase-design`、`improve-codebase-architecture`、`prototype`、`grill-with-docs`、`implement-spec`、`wait-what`
- [x] v0.7.1 同步上游至 `de544d8`:grilling 删查证抢问并补齐事实查清判据 / handoff 标日期时间与过期核对警示 / implement-spec 明确所有动手工作(含调试)委派全新上下文子代理
- [x] v0.7.2 同步上游至 `c00d736`:tdd 补 Mock 漂移反模式 / code-review 取消 400 字上限 / implement 明确审本次会话全部提交 / domain-modeling 补限定通用名词规则
- [ ] 持续按 writing-for-agents 方法论审计
- [ ] 添加自定义 agents
- [ ] 添加项目特定的 rules

## License

MIT
