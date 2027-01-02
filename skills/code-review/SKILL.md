---
name: code-review
description: 代码评审。当用户想评审一个分支/PR/工作区改动,或说"review 一下/review since X/代码评审/审查改动"时使用。对 diff 做双轴并行评审:Standards(编码规范+坏味道基线)与 Spec(是否忠实实现需求)。被 implement 调用。
argument-hint: "[fixed-point-ref]"
---

# Code Review(代码评审)

对自某个固定点以来的改动做评审。评审分两条**互不污染**的轴,各自独立给出发现:

- **Standards(规范轴)**——diff 是否遵循仓库的编码规范?外加一个 Fowler 坏味道基线(12 条固定 code smell,见 `SMELL-BASELINE.md`)。
- **Spec(需求轴)**——diff 是否忠实实现了它的来源需求(originating issue / spec / feature 设计块)?

两轴并行(各自独立 sub-agent 或独立遍历);每个子代理都以**全新上下文窗口**起步,不是 fork 当前对话。

## 工作流

1. **钉住固定点。** 确认 ref(commit / branch / tag)有效(`git rev-parse <fixed-point>`)。改动范围由两条命令构成:`git diff --merge-base <fixed-point>`(覆盖已提交与未提交的工作区改动)与 `git ls-files --others --exclude-standard`(未跟踪文件);commit 列表用 `git log <fixed-point>..HEAD --oneline`。先确认两项改动之和非空再派子代理,避免在并行子代理里才因坏 ref 或空 diff 失败。完成判据:fixed-point ref 有效,且 merge-base diff 或未跟踪文件至少一项非空。
2. **识别 spec 来源(按此顺序回落,不卡起跑线)。**
   1. 显式来源:commit message 里的 issue / spec 引用(`#123`、`Closes #45`、GitLab `!67`)、用户传入的路径、当前会话已确认的方案/plan 文档(含 `/arena` 产出)、或 `docs/`、`specs/` 下按分支/feature 匹配到的设计块;
   2. 轻量来源:上述文档均不存在时,直接以**当前对话中的原始需求与清晰的 commit messages** 作为轻量 Spec 继续双轴评审(无需停下来追问“spec 在哪”);
   3. 均无意图信息(全新空白会话且 commit 无法还原目标):不打断评审,先照常跑完 Standards 轴,并在最终报告的 `## Spec` 节明示未定位到 spec、欢迎补充路径或一句话目标以补跑 Spec 轴(**不得静默省略 `## Spec` 节**)。
   完成判据:已定位显式/轻量 spec 来源,或已明确记为无意图信息并将在 `## Spec` 节明示。
3. **识别规范来源。** **搜索全仓**所有记录"代码该怎么写"的文件;`CODING_STANDARDS.md` 或 `CONTRIBUTING.md` 存在时**必须**在清单里;若仓库存在 `docs/PRINCIPLES.md`,一并纳入清单(仅检查明确触犯其 `Veto Test` 的硬违反,不造主观风格意见)。在此之上,Standards 轴**固定携带**坏味道基线——即使仓库什么都没成文也照样带进评审。基线全文见 `SMELL-BASELINE.md`(Fowler《Refactoring》第 3 章 12 条),两条约束规则一并带走:
   - **仓库成文规范优先**:仓库规范明确认可的写法,即使基线会标出来,也**压制**对应 smell 报告。
   - **永远是判断题**:每条 smell 只是贴了标签的启发式("可能是 Feature Envy"),**不是硬违反**;工具已强制检查的内容跳过不报。
   完成判据:已列出规范来源文件清单(可以为空——仓库无成文规范时只剩基线,这不算缺步骤)。
4. **双轴并行派子代理。** 两个子代理调用**一起在前台发出**,拿到报告后再聚合;两轴各起一个独立子代理(互不污染上下文),两个 brief 各含:**两条 diff 命令**(`git diff --merge-base <fixed-point>` + `git ls-files --others --exclude-standard`)与 commit 列表。
   - **Standards 子代理**:brief 里额外粘上仓库规范文件清单,**并把 `SMELL-BASELINE.md` 那 12 条基线原文整段粘进去**(子代理没有其他途径拿到它)。brief 要求:"逐文件/逐 hunk 报告 (a) diff 违反成文规范之处:引用规范(文件 + 条款);(b) 发现的基线 smell:点名并引用对应 hunk。区分硬违反与判断题:违反成文规范可以是硬违反,基线 smell 永远是判断题,且仓库成文规范覆盖基线。工具已强制的跳过。"
   - **Spec 子代理**:brief 里附上 spec 的路径或抓取到的正文。brief 要求:"报告 (a) spec 要了但缺失或只做了一半的需求;(b) diff 里没被要求的行为(scope creep);(c) 看起来实现了但实现方式可能错了的需求。**每条 finding 附上 spec 原文引用。**"
   步骤 2 确认既无文档也无可用需求意图时跳过 Spec 子代理,并在最终报告的 `## Spec` 节明示原因与补跑方式。
   完成判据:两个子代理均已返回报告,或 Spec 轴跳过的原因已记录。
5. **复核关键项并并排报告,不合并不重排。** 汇总前,先对照真实 `file:line` 核实两轴报出的高危/关键 finding,剔除误报与幻觉。随后把两份报告逐字或轻度清理后放在 `## Standards` 与 `## Spec` 两节下,各自列 finding(文件:行 + 问题 + 建议)。**不要把两轴发现合并成一个列表**,也不要重排顺序——保持双轴分离是本 skill 的核心价值。末行汇总**每轴各自**的 finding 数与该轴最严重项;**不要跨轴选出"最严重的一个"**——那正是双轴分离要防的重新排序。完成判据:关键 finding 已对照真实代码核实,## Standards 与 ## Spec 两节各列齐 finding,末行按轴分别汇总。

## 纪律

- **只评审 diff,不评审全仓。** 固定点之外的代码不在范围内。
- **发现要可行动。** 每条 finding 指明文件:行 + 问题 + 具体建议,不写"建议优化"这类空话。
- **不替作者改代码。** 评审产出报告,不直接修改;改不改由作者决定。

## 与其他 skill 的关系

- `implement`:构建/修复完成后调用,双轴确认是否符合规范且未越界。
