# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

---

## [1.1.0] - 2027-01-02

引入「原则 × 目标 × 实证」三元治理闭环（总计 **31 个自包含 Skill：14 Model 原语零增员 + 17 User 零负载命令**），完成 6 模型 Layer 2 盲评验证、全生命周期三层节奏图与全仓无 `/` 蓝绿配色统一。

### Added
- **design-principles skill**（user-invoked，零常驻负载，52 行）：建立、修订与裁剪项目级可否决设计原则（`docs/PRINCIPLES.md`，严控 ≤9 条、要求“选 A 舍 B”可否决句式，合法破例通过 `Override` 指向防误改短 ADR）
- **project-goals skill**（user-invoked，零常驻负载，54 行）：建立、校准与 `check` 巡检项目及子系统两层可机测成功指标（`docs/GOALS.md`，含 `Subsystem (path/glob)`、真实测量命令、基线与防刷分 `Guardrail`）
- **empirical-research skill**（model-invoked，51 行，替代下线的 `prototype` 并保留 `EXPERIMENTS-LOGIC.md` / `EXPERIMENTS-UI.md` 配方）：先过 `PRINCIPLES.md` / `GOALS.md` 门禁，再以最低成本可证伪实验或抛弃式逻辑/`?variant=` UI 原型输出唯一裁决（`GO / PIVOT / NO-GO / AMEND-PRINCIPLE`）并追踪交付后 `Outcome` 回填
- **三元闭环多模型盲评套件与 ADR**：新增 `benchmark/elemental-loop.eval.ts`（6 模型全胜、盲评独胜 30 vs 3、新想法触发 12/12、Veto 界定 12/12、`research` 零劫持 0/12）与 `docs/adr/0001-elemental-loop-replace-prototype-keep-research.md`
- **双语全生命周期节奏与闭环飞轮图**：新增 `docs/diagrams/lifecycle-{zh,en}.html` 及 2x 导出资产 `docs/assets/lifecycle-{zh,en}.{png,svg}`，直观展示「低频立宪（定红线 vs 定体检）× 每日热路径（高频双引擎 `council` + `empirical-research` → `implement`）× `retro` 反哺闭环」

### Changed
- **全链路自动消费闭环接线**：`verify` 命中 `GOALS.md` 子系统 `path/glob` 时自动跑测量命令与护栏；`code-review` Standards 轴自动执行 `PRINCIPLES.md` Veto 硬检；`interrogate` 专打防刷分护栏；`retro` 新增僵尸原则、无 ADR 破例、护栏刷分与悬空实验 `Outcome` 防腐审计；同步更新 `grilling`、`arena`、`research`、`adr`、`to-spec`、`diagnosing-bugs`、`improve-codebase-architecture`、`feature-manager`、`implement-spec`、`pr`、`handoff`、`which-skill`
- **council 精炼强化**：明确盲态独立取证、假共识反制与围绕决定性分叉（Crux）收敛，并打通到 `empirical-research` / `arena` 的接力出口
- **全仓无 `/` 命名与蓝/绿双色视觉统一**：全部 8 张双语示意图（`hero`、`architecture`、`workflow`、`lifecycle`）、中英文 `README` 与 `docs/playbook.html` 统一移除技能名前缀 `/`（并在图例与说明框注明所有 31 技能均支持 `/name` 触发），改用**蓝色（零负载手动命令）** vs **绿色（常驻自动原语）**直觉区分；同步修复 `docs/playbook.html` 罗盘按钮共享 `.filter-btn` 误触目录筛选的问题
- **NOTICE / THIRD_PARTY_NOTICES / skills-hygiene.test.ts**：补齐 `@poteto` 与 `frankchu91/elemental-agent-skills`（MIT）洁净室溯源，卫生单测升级至 31 技能与下线 `prototype` 守门

### Removed
- 下线 `skills/prototype/`（逻辑/UI 抛弃式原型配方完整并入 `skills/empirical-research/`，维持 14 个常驻原语零增员）

---

## [1.0.1] - 2027-01-01

### Changed
- **授权协议切换为 MPL-2.0（+ 商业双授权与 CLA）**：新增仓库根级 `LICENSE`（Mozilla Public License 2.0）、`NOTICE`（Wei Zhang / KodaX-AI 版权与商业双授权声明）、`CONTRIBUTING.md`（CLA 与文件头规范）与 `THIRD_PARTY_NOTICES.md`（上游 MIT 溯源与依赖台账）；为全部 40 个源码文件补齐 `SPDX-License-Identifier: MPL-2.0` 头；同步更新中英文 `README` 与 Hero 横幅
- **grilling**：收紧 `description`（去日常泛词与硬编码调用方枚举）；推荐答案附关键取舍；事实自查后“查实前提有误先挑明”；单轮轻标 `[待记 ADR]` 防长对话遗忘；收尾复述锚定已拍板决策、关键边界与不做项（如有），并明确被上游局部调用时仅收口该分叉即返
- **to-spec / improve-codebase-architecture / to-tickets / adr**：上游调用 `grilling` 改为显式加载（去掉可能诱发跳过全文的 12 字微锚点，并在 `to-spec` 限定局部收口即返）；移除 `to-tickets` 文末空挂引用与 `adr` 描述中的硬编码调用方枚举

### Documentation
- 强化 `/council` 在中英文 `README`、三组示意图与 `docs/playbook.html` 中的核心展示地位

---

## [1.0.0] - 2026-12-31

CodingSkills 首个正式大版本（**29 个自包含 Skill：14 Model 原语 + 15 User 零负载命令**），完成“人对齐方向 × 多视角对抗会审 × 同题打擂选优 × 机实证真伪 × 审写分离去敷衍 × 24 渠道零安装抓取”的完整闭环。

### Added
- **/council skill**（user-invoked，零常驻负载，16 行，跨宿主自包含）：通用多视角并行深挖与交叉对抗讨论——按互补切面或对抗立场并发派发全新上下文子代理独立查证一手证据，存在分歧或高风险断言时交叉送交对立视角/复核代理做对抗质证（高度收敛时不空转），最终输出站住脚的共识、被证伪假设、需人拍板的残余分歧与下一步建议；与单路 `research` 及同题竞标 `/arena` 三者严格正交

### Changed
- **arena / which-skill**：`/arena` 第 4 步极度发散回炉对齐补上 `grilling` 或 `/council` 接力指针；`/which-skill` L2 路由同步补入 `/council` 入口
- **README / 图示 / playbook.html / 卫生单测**：全量同步至 **v1.0.0** 与 **29 个 skill**（14 原语 + 15 命令）

---

## [0.10.0] - 2026-12-31

通过 `/arena` 盲评与三方源码交叉重构完成 **30 → 28 技能收敛融合**（14 Model 原语 + 14 User 零负载命令）：质询零跳合一、将 `domain-modeling` 解绑为防 AI 误改的 `adr` 原语与按需 `/glossary`、打通 `/arena` ↔ `/implement` / `/implement-spec` / `code-review` 全链路契约、精修自研 `feature-manager` 与 `smart-release`，并上线离线交互式最佳实践手册 `docs/playbook.html`。

### Added
- **/arena skill**（user-invoked，零常驻负载，跨宿主自包含）：面向高锁定成本、核心模块或多点外溢且存在多条路线的设计/接口/实现（不按行数一刀切），收编原 `DESIGN-IT-TWICE.md`，并发盲评挑底座并手工嫁接亮点；明确双出口（方案/切片直通 `/implement` 或 `/implement-spec`，真代码打擂验真后直通 `code-review`/`pr`）
- **adr skill**（model-invoked，38 行单文件自包含）与 **/glossary skill**（user-invoked，零常驻负载）：通过 `/arena` 盲评将原 `domain-modeling` 解绑为高 ROI 的防 AI 误改短 ADR 原语（1–3 句 + 代码行内 1 行指针）与按需手动激活的术语冲突工具 `/glossary`
- **交互式最佳实践手册**（`docs/playbook.html`）：基于 Vismith `warm-studio`（建筑制图总平面）构建单文件零外链离线手册，内置 L0–L3 风险分轨路由器、三道质量闸门解剖、五组高频组合拳与 28 技能检索图谱

### Changed
- **质询收口与契约解耦**：`grilling` 成为唯一零跳质询入口（默认纯对话不写盘，收敛硬决策时提议调 `adr`），上游 `to-spec` / `to-tickets` / `improve-codebase-architecture` 附极短行为微锚点；`implement`、`implement-spec`、`code-review` 解耦上游输入，直接消费 `/arena` 等已确认方案与切片；`retro` 补 `docs/adr/` 巡检
- **自研双技能精修**：`feature-manager` 100% 保留 `FEATURE_LIST.md` 与 `docs/features/` 双层落地机制，Part B 6 节与 `to-spec` 1:1 对齐并补 `/arena` 快轨；`smart-release` 功能零删减，模板与 Monorepo 参考下沉至 `REFERENCE.md`（主 `SKILL.md` 269→51 行）
- **deslop / code-review / retro / tdd**：`deslop` 补充内联单调用方薄包装与多余抽象层；`code-review` 汇总前对照真实 `file:line` 复核高危项，且无正式 spec 文档时自动回落到对话需求/commit 或先出 Standards 报告并在 `## Spec` 明示（不再卡起跑线反问“spec 在哪”）；`retro` 支持确认后直接落地确定性检查并用违规样例证真；`tdd` 反模式补充宁用 `verify` 跑真实面也不写只测 mock 的浅单测
- **which-skill / README / 图示 / 卫生单测**：全量收敛至 **28 个 skill**（14 原语 + 14 命令），`benchmark/skills-hygiene.test.ts` 新增下线技能孤儿引用守门

### Removed
- 移除 4 个冗余/重绑技能目录与 1 份重复参考：`grill-me`、`grill-with-docs`（并入零跳 `grilling`）、`domain-modeling`（拆分为 `adr` + `/glossary`）、`wait-what`（纯 no-op 命令）、`codebase-design/DESIGN-IT-TWICE.md`（并入 `/arena`）

---

## [0.9.0] - 2026-12-30

围绕“人对齐方向 × 机实证真伪 × 审写分离去敷衍 × 极简克制不降智”完成架构融合（总计 26 → 29 个：14 model-invoked + 15 user-invoked），同步完成 6 个既有膨胀 skill 瘦身、多模型盲评验证，以及 `archival-ink` 双语视觉与文档精修。

### Added
- **verify skill**（model-invoked，14 个原语之一，17 行）：真实运行面核验与原始取证原语，拒绝以编译通过或 mock 单测替代用户可见运行面；与 `implement`、`implement-spec`、`diagnosing-bugs` 衔接
- **/interrogate skill**（user-invoked，零常驻负载，19 行）：只读实证拷问——整合内部对抗破拆（独立全新上下文子代理尝试跑挂真实代码 + 父代理重跑复验）与外溢影响面实证（越过 grep 核验核心安全事实），分区报告已复现缺陷与未即时复现的深层风险
- **/deslop skill**（user-invoked，零常驻负载，23 行）：审写分离的行为等价削脂清理——默认代码模式先派只读子代理按自包含 `COMMENT-AUDIT.md` 审注释/压制符，再清分支新增冗余防御、类型逃逸与调试残留并重跑测试；`--prose` 模式按 `PROSE-RULES.md` 清工程文档套话
- **diagnosing-bugs 性能核对披露参考**：新增 `skills/diagnosing-bugs/PERF-CHECKLIST.md`（仅性能分支按需加载）
- **Layer 1 静态卫生单测 & `verify` 多模型盲评**：新增 `benchmark/skills-hygiene.test.ts`（自动核验 29 个 skill frontmatter、目录内链接自包含、`/which-skill` 索引零漂移与安全/精简不变量）与 `benchmark/verify-primitive.eval.ts`（6 模型 56 组有效盲评全部正向：触发 12/12、零劫持 24/24、CLI 假绿拦截 10/10）

### Changed
- **现有膨胀 skill 全面瘦身（回归极简，去除规则填表负担）**：精简 `grill-me`（26→8 行）、`grill-with-docs`（24→8 行）、`implement`（41→18 行，同步上游 `#1654` 改行为前先调 `tdd` + 实证有效的 `+7 字` 超时纪律 + 收尾 `verify`）、`research`（43→12 行，去 4 格模板并纳入本仓 `git`/`PR` 历史考古）、`handoff`（48→18 行，去 7 项固定必填模板）、`human-test-guide`（49→14 行，删除强制凑 7 种测试类型的机械配额）
- **微创增强**：`to-spec` 移除“一长串”偏置修饰；`implement-spec` Step 5 衔接 `verify`（Step 4 保持极简不动）；`diagnosing-bugs` Phase 3 增 1 句无数字阈值的隐含前提证伪引导；`retro` 补半句“新检查替代旧文档时标出可删条款”；`improve-codebase-architecture/HTML-REPORT.md` 同步上游 `#1652` 移除 Mermaid `securityLevel: "loose"`
- **which-skill 重构**：借鉴 `ask-matt` 重构为 L0–L3 情景快选 + 高频单点导航 + 29 个 skill 权威映射表
- **视觉体系与双语 README 换代**：`.vismith/contract.json` 与 `.diagsmith/contract.json` 升级至 `archival-ink`（印版宣石与群青），重绘并导出 8 张中英文 2x PNG/SVG 横幅与示意图（`DG-01~DG-14` & Chrome CDP `DV-01~DV-08` 全部 0 error / 0 warning）；建立 `.wordsmith/contract.json` 精修中英文 README（`aiScore` 均降至 `0/100`）

---

## [0.8.0] - 2026-12-27

新增 **`agent-fetch`**（24 渠道零安装国内外只读抓取引擎与 skill，总计 25 → 26 个：13 model-invoked + 13 user-invoked），并完成中英文 GitHub 主页与编辑级示意图重构。

### Added
- **agent-fetch skill**（model-invoked）：自包含、零外部依赖的纯 Python 3.10+ 标准库抓取引擎（[`skills/agent-fetch/scripts/fetch.py`](skills/agent-fetch/scripts/fetch.py)），按 `writing-for-agents` 渐进披露拆分为 `SKILL.md` + 3 份参考文档（`channels-cn.md` / `channels-global.md` / `auth-and-tools.md`）
  - **24 个国内外渠道**：国内特色增量 10 个（微信公众号单篇 `#js_content` 清洗 + 搜狗搜索、知乎热榜/专栏/问答、掘金热榜/全文、CSDN/博客园/思否/少数派去广告正文、语雀/飞书/腾讯文档公开页、Gitee REST v5、36氪/华尔街见闻/虎嗅/IT之家实时快讯、豆瓣书影音、微博热搜/单帖、抖音分享页），对齐并增强 Agent-Reach 14 个渠道（B站新增免登热评、V2EX、雪球腾讯免登实时行情、小红书、Boss直聘薪资编码防护、小宇宙免 Key Shownotes、GitHub、YouTube oEmbed 保底、Reddit `.json`、X/Twitter FxTwitter 单帖免登、LinkedIn/Instagram/Facebook、本地清洗优先的通用 Web）
  - **工程护栏**：SSRF 内网拦截、每后端熔断冷却、严格错误码状态机（遇 `PLATFORM_BLOCKED` / `NEED_LOGIN` / `RATE_LIMITED` 即停不循环重试）、`completeness` 完整度诚实标注、JSON/Markdown 双模输出与 `batch` 并发抓取，附 16 项离线单元测试与实网烟测
- **中英文 README 与编辑级示意图**：新增英文主页 [README.en.md](README.en.md) 并重构 [README.md](README.md)；建立 `.vismith/contract.json`（`tangerine-craft` 暖石焦橘工作室风）与 `.diagsmith/contract.json`，绘制并导出中英文 Hero 横幅与 6 张 2x 高清架构/链路/抓取管线示意图（全部通过 Diagsmith 静态几何 `DG-01~DG-14` 与 Chrome CDP 真实 `getBBox()` `DV-01~DV-08` 零告警校验）

### Changed
- **which-skill**：新增 `agent-fetch` 场景路由与速查条目
- **.gitignore**：补充忽略 Python 字节码（`__pycache__/`、`*.py[cod]`）

---

## [0.7.2] - 2026-12-27

同步上游 [mattpocock/skills](https://github.com/mattpocock/skills) 至 `c00d736`(2026-12-27)。

### Changed
- **tdd**:反模式新增 **Mock 漂移(mock drift)**——边界 mock 行为同样必须来自独立真值(录制响应、依赖文档/类型或契约测试),防止测试对着不存在的依赖行为通过(对齐上游 `#1580`)
- **code-review**:移除双轴子代理报告的 400 字上限,避免大 diff 或较多 finding 时被迫截断漏报(对齐上游 `#1605`)
- **implement**:明确步骤 5 调用 `code-review` 审查**本次会话产生的全部提交**,防止多票多次提交时漏审早期 commit(对齐上游 `#1608`)
- **domain-modeling**:新增「限定通用名词」规则——同一上下文内出现二义性的通用名词用所属概念限定(如 **Message Action**),跨上下文保持裸词(对齐上游 `#1642`)

---

## [0.7.1] - 2026-12-11

同步上游 [mattpocock/skills](https://github.com/mattpocock/skills) 至 `de544d8`(2026-12-10)。

### Changed
- **grilling**:删除"查证不阻塞整轮"(子代理探索事实期间不再抢先向用户提问,对齐上游 `#1553`);收尾判据新增**每项事实均已查证**(对齐上游 `#1574`);补充对 `grill-with-docs` / `improve-codebase-architecture` 的协作关系
- **handoff**:要求文档开头标注撰写日期时间并附过期状态核对警示(动手前先核对分支、PR、issue、文件现状,对齐上游 `#1554`),同步更新完成判据
- **implement-spec**:明确将**所有动手工作(包括排查失败与调试)**全部委派给全新上下文子代理,防止主会话编排器下场调试污染上下文(对齐上游 `#1556`)

---

## [0.7.0] - 2026-12-05

基于上游 [mattpocock/skills](https://github.com/mattpocock/skills)(`5da0a43`)按需增补并本地化改编 6 个 skill(总计 19 → 25 个:12 model-invoked + 13 user-invoked)。

### Added
- **codebase-design skill**(model-invoked):深模块架构设计共享词汇表与原则(8 个锚词:**Module / Interface / Implementation / Depth / Seam / Adapter / Leverage / Locality** + Deletion Test),含披露参考 `DEEPENING.md`(四类依赖与"替换而非叠加"测试策略)与 `DESIGN-IT-TWICE.md`(3+ 独立全新上下文子代理并行探索接口)
- **improve-codebase-architecture skill**(user-invoked):存量架构治理入口——按 `git log` 热点定界扫描浅模块,在系统临时目录生成可视化自包含 HTML 报告(含 `HTML-REPORT.md` 脚手架,兼容 Windows/macOS/Linux 自动打开),对选中候选启动 `grilling` + `domain-modeling` 闭环并可选接入 `feature-manager` / `/to-spec`
- **prototype skill**(model-invoked,收紧触发边界):代码库内抛弃式原型工具,含 `LOGIC.md`(零依赖双击即开单 HTML + 可抬出纯逻辑模块)与 `UI.md`(优先挂现有真实页面用 `?variant=` 对比 3 套结构级变体 + 悬浮切换条);结论沉淀改落设计块 Part B 或 `docs/research/`
- **grill-with-docs skill**(user-invoked):薄委托 `grilling` + `domain-modeling`,边质询需求/设计边实时沉淀 `GLOSSARY.md` 与 `docs/adr/`
- **implement-spec skill**(user-invoked):消费 feature 设计块 Part B + 实现步骤 DAG 的多票编排器——**每票派独立全新上下文子代理**跑 `tdd` 并提交,本地化改造为**默认单条集成分支按 frontier 串行**(零合并冲突、跨平台稳定),多 worktree 并行保留为显式可选分支;全票完成后统一 `code-review` 并集中修复
- **wait-what skill**(user-invoked):没听懂时的沟通复位开关——改为**严格沿用当前对话语言**(不强制切换英文),先用 1–2 句锚定当前处境,再用简明直白句式 + `GLOSSARY.md` 术语重讲

### Changed
- **domain-modeling (`GLOSSARY-FORMAT.md`)**:补充"沿用项目与对话语言"规则,防止英文示例诱发语言切换
- **to-spec / tdd / implement / feature-manager**:补齐与 `codebase-design`、`prototype`、`implement-spec` 的协作指针与分工边界
- **README / which-skill**:更新 25 个 skill 的全景清单、链路图、场景路由与致谢

---

## [0.6.1] - 2026-12-04

同步上游 [mattpocock/skills](https://github.com/mattpocock/skills) 至 `5da0a43`(2026-12-04)。

### Changed
- **code-review**:diff 范围从 `git diff <ref>...HEAD` 改为 `git diff --merge-base <ref>` + `git ls-files --others --exclude-standard`,同时评审未提交的工作区改动与未跟踪文件;双轴子代理 brief 同步传入两条 diff 命令(对齐上游 `#1532`)
- **implement**:流程调整为**先提交构建改动,再调用 `code-review`,修复作为追加提交**(对齐上游 `#1478`);传入票引用时同步抓取关联 spec 并报出标题(对齐上游 `#1548`)
- **domain-modeling**:
  - `GLOSSARY-FORMAT.md`:定义内**加粗引用其他术语**表达概念关系(对齐上游 `#1485`);明确按**限界上下文**而非 package 数量决定是否拆 `GLOSSARY-MAP.md`(对齐上游 `#1552`)
  - `ADR-FORMAT.md`:移除可选 `Status` frontmatter,新增「当决策变化时」规则——代码演进偏离旧 ADR 时写新 ADR(旧方案记入 Considered Options)并删除旧 ADR,由 Git 留史(对齐上游 `#1507`)
  - `SKILL.md`:明确单上下文对应 DDD Bounded Context 并附 Fowler 参考链接(对齐上游 `#1551`)
- **retro**:步骤 1 收窄为调用 `writing-for-agents` 获取 **steering 文件**的写作规范(对齐上游 `#1547`)
- **README / which-skill / feature-manager**:更新链路顺序表述,并在 `README.md` 致谢中补齐 `writing-for-agents`

---

## [0.6.0] - 2026-11-09

### Added
- **pr skill**(model-invoked):PR 正文三段式模板——Summary(最小可视化:伪代码/调用树/组件树/文件树/Mermaid/diff/整块代码)、Evidence(before/after;截图 S 级、执行结果 A 级)、Merge Danger(单向门/双向门 + 爆炸半径);可视化形状收在 `EXAMPLES.md`
- **retro skill**(user-invoked):一次编码会话的复盘,七类环境改进候选(导航 / 自动检查 / 编码规范 / 全局 AGENTS.md / 工具经济 / 空操作 / 信息获取),按严重度排序;含本仓库产物检查清单

### Changed
- **writing-for-agents 改为 model-invoked**:删除 `disable-model-invocation`,描述改为面向模型并按触发分支重写;常驻成本仅 description(约 111 字符),低于多数现有 model-invoked skill。`retro` 因此可调用它

---

## [0.5.2] - 2026-11-09

### Changed
- **domain-modeling 约定改名**:`CONTEXT.md` / `CONTEXT-MAP.md` / `CONTEXT-FORMAT.md` → `GLOSSARY.md` / `GLOSSARY-MAP.md` / `GLOSSARY-FORMAT.md`(对齐上游 `006a52b`);tdd、diagnosing-bugs、to-spec、research、which-skill、README 引用同步更新
- **writing-great-skills → writing-for-agents**:吸收上游重构——GLOSSARY 合并进 SKILL.md、skill 专属机制拆到 `SKILL-MECHANICS.md`、适用范围扩展到任何 agent 消费的文档(skill / AGENTS.md / CLAUDE.md / 被指针指向的 docs)
- **code-review**:子代理改用全新上下文窗口;规范来源改为主动搜索全仓(`CODING_STANDARDS.md` / `CONTRIBUTING.md` 必须在列);两轴子代理一起在前台发出
- **diagnosing-bugs**:人为造红后先 `diff` 对照 pristine 副本,证明变更真的落地
- **tdd**:每个提议 seam 附一行"抓住什么 / 漏掉什么"
- **grilling**:问题措辞让"是"= 接受推荐答案;查证子代理全新上下文
- **implement**:用户传入票引用时先抓取并报出标题
- **research**:后台 agent 全新上下文窗口启动

### Removed
- **resolving-merge-conflicts skill**:跟随上游删除(`daa01d8`),通用 agent 已能处理 merge/rebase 冲突

---

## [0.5.1] - 2026-09-07

### Added
- **research skill**(model-invoked):只读 primary sources 的调研,产出带引用笔记(`docs/research/`)
- **resolving-merge-conflicts skill**(model-invoked):冲突还原两侧意图再融合,不挑行
- **code-review 坏味道基线**:Fowler 12 条(是什么→怎么改)+ 仓库成文规范优先 + 启发式非硬违反(`SMELL-BASELINE.md`)
- **diagnosing-bugs 脱敏纪律**:展示命令/输出/捕获产物前先脱敏;补齐 `scripts/hitl-loop.template.sh`(修悬空引用)
- **to-tickets 宽重构第三级兜底**:批共享集成分支 + 最终 integrate-and-verify 票

### Changed
- **grilling 轮次模型**:一次一问 → 一轮问完整条 frontier(编号 + 推荐答案 + 轮内 `---` 分隔);查证不阻塞整轮
- **handoff**:必含项加「建议 skills」;写明刻意落工作区的取舍
- **domain-modeling 触发面**:动词式(写/改 CONTEXT.md、记录/改 ADR),删除死分支
- **to-spec**:清 PRD 残留,spec 为唯一术语
- **code-review**:spec 来源有序四级搜索(找不到先问用户,不得静默跳过 Spec 轴);brief 400 字上限;finding 引 spec 原文
- **README / which-skill**:索引更新(16 → 18 skill,model-invoked 7 → 9)

---
## [0.5.0] - 2026-08-01

### Added
- **两层架构**: 对齐 [mattpocock/skills](https://github.com/mattpocock/skills) 的 model-invoked 原语 / user-invoked 设计
- **人驱动构建链**: `/to-spec` → `/to-tickets` → `/implement`(tdd + code-review) → 提交
- **5 个 model-invoked 原语**（自然语言触发）:
  - `grilling` — 质询原语（一次一问，附推荐答案，决策才问人）
  - `tdd` — 测试先行原语（pre-agreed seams，red-green，重构不在循环内）
  - `code-review` — 双轴代码评审（Standards + Spec）
  - `diagnosing-bugs` — 诊断原语（反馈循环→复现→假设→探针→修→清理）
  - `domain-modeling` — 领域建模原语（挑战术语，写 CONTEXT.md / ADR）
- **11 个 user-invoked skill**（人敲 `/name`）:
  - `to-spec` / `to-tickets` / `implement` — 构建链三步
  - `feature-manager` / `issue-manager` — 生命周期管理（替代旧 tracker）
  - `smart-release` — CHANGELOG + 版本发布
  - `human-test-guide` — 人工测试指导（重写为渐进披露）
  - `grill-me` — ad-hoc 质询入口（薄委托 grilling）
  - `handoff` — 会话交接
  - `router` — skill 导航中心
  - `writing-great-skills` — 写/审计 skill 的方法论（含 GLOSSARY.md）
- **方法论审计**: 全部 16 个 skill 按 writing-great-skills 方法论审计通过

### Changed
- **README 完全重写**（424 → 123 行）: 从逐 skill 文档 → 架构总览
- **smart-changelog → smart-release** 重命名
- **human-test-guide 重写**: 385 → 49 行 SKILL + 236 行 REFERENCE（渐进披露）
- **feature-manager / issue-manager**: 重构为构建链/修复链人驱动流程 + 双层设计文档 + 状态流转

### Removed
- **commands/ 目录**（9 个命令全部移除，操作并入 skill）
- **smart-context** 技能（已无价值）
- **feature-list-tracker** / **known-issues-tracker**（被 feature-manager / issue-manager 替代）

---

## [0.3.0] - 2026-03-28

### Refactoring
- **smart-context**: 基于 Factory.ai 压缩评估研究进行重大改进
  - 引入增量合并机制（anchored iterative summarization）替代全量重新生成
  - 新增文件操作日志 section（Artifact tracking），只追加不删除
  - 新增 Step 4 Probe 自验证（Recall/Artifact/Continuation/Decision）
  - 优化目标从固定 6k Token 限制改为 Tokens-per-Task 恢复成本加权裁剪
  - 强化原始意图 section（首次写入后冻结）和下一步 section（可执行步骤）
  - 上下文路径从 `docs/context/` 迁移至 `.agent/`
  - 同步更新 `/context-snapshot` 和 `/load-context` 命令
  - 三步清洗法升级为四步清洗法（Step 3 改为增量合并）

---

## [0.2.10] - 2026-03-15

### Documentation
- **Skills**: 为所有技能添加 `argument-hint` 字段符合官方规范
  - smart-changelog: `"[--release] [patch|minor|major|vX.Y.Z]"`
  - known-issues-tracker: `"[description] | [id]"`
  - smart-context: `"[keyword] | --snapshot | --load"`
  - human-test-guide: `"[feature-name] | [-f file]"`
  - feature-list-tracker: `"[description] | [id] | [-v version]"`

### Refactoring
- **smart-changelog**: 重构发布流程支持模块化操作
  - 支持自然语言和斜杠命令双重触发方式
  - 添加 Tag 相关触发词
  - Monorepo 检测和版本策略选择
  - 版本号确认机制
  - 文档更新检测

---

## [0.2.9] - 2026-03-15

### Features
- **smart-changelog**: 智能 changelog 管理技能
  - 从 git 历史增量同步到 CHANGELOG.md
  - 支持语义化版本发布 (patch/minor/major)
  - 自动同步版本号、打 Tag、推送

---

## [0.2.8] - 2026-03-14

### Bug Fixes
- **Commands**: 修复 `start-next-feature.md` 的 YAML frontmatter 语法错误
  - 为 `description` 字段添加双引号包裹
  - 避免文本中的冒号 (`: `) 被 YAML 解析器误认为 key-value 分隔符
  - 修复前：`description: ... Runs complete workflow: Plan → ...`
  - 修复后：`description: "... Runs complete workflow: Plan → ..."`

---

## [0.2.7] - 2026-03-14

### Documentation
- **Commands**: 清理过时的命令引用
  - 移除 7 个 command 文件中对已废弃命令 `/list-features` 和 `/list-issues` 的引用
  - 添加 Note 说明列出功能已整合到对应 skill 中
  - 修改的文件：
    - `commands/add-feature.md`
    - `commands/complete-feature.md`
    - `commands/archive-features.md`
    - `commands/start-next-feature.md`
    - `commands/add-issue.md`
    - `commands/archive-issues.md`
    - `commands/resolve-next-issue.md`

---

## [0.2.6] - 2026-03-14

### Features
- **Testing**: 标准化测试指南文件命名规范
  - 测试指南文件名格式统一为 `FEATURE_{ID}_{VERSION}_TEST_GUIDE.md`

---

## [0.2.5] - 2026-03-13

### Performance
- **smart-context**: 添加英文支持和中文关键词
  - skill description 添加英文关键词
  - 支持中英文触发条件

### Documentation
- **Skills**: 精简 skill description 并添加中文关键词支持
  - known-issues-tracker: 添加 "问题/报错/错误" 等中文关键词
  - feature-list-tracker: 添加 "功能/特性" 等中文关键词
  - human-test-guide: 添加 "测试指导/测试用例" 等中文关键词
  - smart-context: 添加 "压缩/上下文/快照" 等中文关键词

- **README**: 更新文档，反映命令合并和路径变更
  - 移除 `/list-features` 和 `/list-issues` 命令说明
  - 添加 skill 整合说明
  - 更新上下文快照路径为 `docs/context`

### Refactoring
- **Context**: 将上下文快照路径从 `.claude/context` 改为 `docs/context`
  - 统一文档结构，所有生成的文档都在 `docs/` 目录下

---

## [0.2.4] - 2026-03-12

### Chores
- 移除 hooks 文件夹
- 移除 Git 追踪中的 `.claude` 目录

---

## [0.2.3] - 2026-03-12

### Refactoring
- **smart-context**: 改为完全手动流程
  - 移除自动触发条件
  - 移除自动归档功能
  - 保留 `/context-snapshot` 和 `/load-context` 手动命令

---

## [0.1.2] - 2026-03-11

### Refactoring
- **Commands**: 合并查询类 command 到对应 skill
  - `/list-features` 功能整合到 `feature-list-tracker` skill
  - `/list-issues` 功能整合到 `known-issues-tracker` skill
  - 用户可以直接对话或调用 skill 来列出 features/issues

---

## [0.1.1] - 2026-03-11

### Refactoring
- **Skills**: 重构 skill 目录结构符合官方规范
  - 将 skill 定义文件从 `skill.md` 重命名为 `SKILL.md`
  - 确保所有 skill 文件名符合 Claude Code 官方规范

---

## [0.2.2] - 2026-03-11

### Features
- **smart-context**: 智能上下文管理技能
  - 双轨制记忆：热轨（< 6k Token）+ 冷轨（无限）
  - 三步清洗法：无损提取 → 有损修剪 → 生成快照
  - 完全手动流程：`/context-snapshot` + `/load-context`
  - 避坑墓碑：记录失败尝试

---

## [0.2.1] - 2026-03-10

### Features
- **human-test-guide**: 人工测试指导生成技能
  - 自动生成包含测试用例和预期效果的测试文档
  - 支持 7 种测试类型
  - 与 `feature-list-tracker` 集成

---

## [0.2.0] - 2026-03-09

### Features
- **feature-list-tracker**: Feature 功能管理技能
  - 自动维护 `FEATURE_LIST.md` 和 `docs/features/` 设计文档
  - 版本规划与管理
  - 自动化开发流程：Plan → TDD → 测试 → 生成测试指导
  - `/add-feature`, `/start-next-feature`, `/complete-feature` 命令

---

## [0.1.0] - 2026-03-08

### Features
- **known-issues-tracker**: Issue 追踪管理技能
  - 自动维护 `KNOWN_ISSUES.md` 文件
  - 版本自动追踪（Introduced/Fixed）
  - `/add-issue`, `/resolve-next-issue`, `/archive-issues` 命令

### Documentation
- 添加 README.md 说明项目结构和使用方法
- 添加 skills 和 commands 的详细文档

---

[Unreleased]: https://github.com/icetomoyo/CodingSkills/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/icetomoyo/CodingSkills/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/icetomoyo/CodingSkills/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.10.0...v1.0.0
[0.10.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.7.2...v0.8.0
[0.7.2]: https://github.com/icetomoyo/CodingSkills/compare/v0.7.1...v0.7.2
[0.7.1]: https://github.com/icetomoyo/CodingSkills/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.6.1...v0.7.0
[0.6.1]: https://github.com/icetomoyo/CodingSkills/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/icetomoyo/CodingSkills/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/icetomoyo/CodingSkills/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.3.0...v0.5.0
[0.3.0]: https://github.com/icetomoyo/CodingSkills/compare/v0.2.10...v0.3.0
[0.2.10]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.9...v0.2.10
[0.2.9]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.8...v0.2.9
[0.2.8]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.7...v0.2.8
[0.2.7]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.6...v0.2.7
[0.2.6]: https://github.com/icetomoyo/CodingSkills/compare/v0.2.5...v0.2.6
[0.2.5]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.4...v0.2.5
[0.2.4]: https://github.com/icetomoyo/CodingSkills/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/icetomoyo/CodingSkills/compare/v0.1.2...v0.2.3
[0.1.2]: https://github.com/icetomuyo/CodingSkills/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.2...v0.1.1
[0.2.2]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/icetomuyo/CodingSkills/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/icetomuyo/CodingSkills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/icetomoyo/CodingSkills/releases/tag/v0.1.0
