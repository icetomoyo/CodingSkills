---
name: implement-spec
description: 按已确认的多切片方案、spec 或票图 DAG 编排构建:每片/票派全新上下文子代理跑 tdd 并提交,全量完成后统一 code-review 与修复。
disable-model-invocation: true
argument-hint: "[plan-path | feature-id | spec-path]"
---

# Implement Spec(多票/多切片 DAG 编排构建)

消费 `/to-spec` + `/to-tickets` 产出的设计块，或任意已确认的带分期切片方案（如 `/arena` 合成计划），由主会话担任轻量**编排器**，把每张票/每个切片交给**独立全新上下文窗口的 implementer 子代理**执行，避免长链路构建导致上下文膨胀腐烂。

## 核心纪律

- **所有动手工作(含调试)全部委派给全新上下文子代理。** 包括单票实现、排查失败、调试修复在内,所有动手活都交由从干净上下文起步的子代理执行;主会话只管编排进度,不亲自下场调试污染上下文。
- **稀疏通信,只传指针。** 给子代理的 brief 用**上下文指针**(feature 设计块路径与对应票编号、相关研究笔记/ADR/`GLOSSARY.md` 路径、关键前置 commit SHA),不整段抄录已有文档。
- **按 DAG 前沿推进(work the frontier)。** 票不是死板清单,而是带阻塞边的任务图;始终只调度阻塞边已全部清零的前沿票。
- **默认单分支串行,并行 worktree 显式可选。** 默认在单条集成分支上按前沿逐票派新上下文子代理(零合并冲突、跨平台稳定);仅当前沿存在多张无文件重叠的独立大票,且用户明确要求加速(且宿主支持 worktree 隔离)时,才启用多 worktree 并行。

## 流程

1. **读方案/spec 与票图。** 定位对应 feature 设计块(Part B spec 与实现步骤 DAG,格式见 `feature-manager/DESIGN-BLOCK-FORMAT.md`)或用户指定的已确认方案/切片路径(如 `/arena` 产出),梳理出切片/阻塞边与初始前沿,向用户简要报出数量、前沿顺序及执行分支。
   完成判据:方案/spec、全量票或切片与依赖顺序已解析清晰,并向用户确认开工范围。

2. **前置探索(可选)。** 若多张票共用陌生的代码区域或外部文档,先派一个全新上下文的探索子代理做一次只读摸底,把精炼的发现笔记写到临时/scratch 路径供后续子代理按指针读取,省去每票重复探索。
   完成判据:无需探索,或探索笔记路径已产出。

3. **准备集成分支。** 从基线分支创建(或确认已在)本次 feature 专属的集成分支;记录基线 commit / 分支名作为后续 `code-review` 的固定点。
   完成判据:处于本次 spec 专属集成分支,基线固定点已记录。

4. **按前沿逐票派发全新上下文子代理(默认单分支串行)。** 从当前前沿取下一张未完成票,启动一个**全新上下文的 implementer 子代理**,brief 包含:
   - 上下文指针:设计块路径 + 当前票描述、相关 `GLOSSARY.md` / `docs/PRINCIPLES.md` / ADR / 探索笔记路径、前置关键 commit;
   - 执行要求:调用 `tdd` 在 pre-agreed seam 上测试先行开发,以带超时的方式跑通本票相关单测与 typecheck,将本票改动干净提交到当前集成分支,并返回 commit SHA 与改动摘要。
   子代理完成后,主会话核对测试与提交状态,在设计块实现步骤中标记该票完成,并刷新前沿继续下一张票。
   *(可选并行分支:仅当用户显式要求加速、前沿多张票无文件重叠且宿主支持隔离 worktree 时,可为每张前沿票各开一个基于集成分支的 worktree 并行跑 implementer 子代理,完成后按序合回集成分支、确认全绿再清理 worktree。)*
   完成判据:DAG 中全部票均已由独立新上下文子代理完成并提交到集成分支,设计块进度已更新。

5. **全量验证与双轴代码评审。** 全部票合齐后,跑一次全量测试套件 + typecheck + lint + build;若 spec 涉及用户可见运行面,调用 `verify` 原语在真实面核验;确认通过后,调用 `code-review` 以第 3 步记录的基线为固定点做双轴评审(Standards + Spec)。
   完成判据:全量验证(含适用的真实面核验)通过,且已拿到 `code-review` 双轴报告。

6. **集中修复与收尾。** 若 `code-review` 存在需修复的 finding,派**单个全新上下文的 implementer 子代理**集中修复、跑通全量验证并追加提交到集成分支。随后:
   - 若本次走 PR 交付,调用 `pr` 生成正文(可附评审摘要);
   - 若开了并行 worktree,清理全部临时 worktree;
   - 向用户汇报集成分支、提交清单与评审结论,并提示运行 `feature-manager`(complete) 更新状态。
   完成判据:Critical/High finding 已修复并追加提交(或用户明确接受),工作区与临时 worktree 干净,已向用户汇总交付结果。

## 与 `/implement` 的分工

- `/implement`:单票、小型 feature 或 bug 修复——当前会话直接执行,轻量且随时可插话调整。
- `/implement-spec`:多票 DAG 的中大型 feature——主会话轻量编排,每票隔离在全新上下文子代理里执行。

## 与其他 skill 的关系

- `to-spec` / `to-tickets`:产出本 skill 消费的 spec 与 DAG 票。
- `tdd`:由每个 implementer 子代理在 pre-agreed seams 上调用。
- `code-review`:全票完成后在集成分支上统一调用。
- `pr`:走 PR 交付时用于生成正文。
- `feature-manager`:收尾后由其将 feature 状态流转为 Completed。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — implement-spec skill.
