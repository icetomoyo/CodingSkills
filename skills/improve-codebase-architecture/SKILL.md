---
name: improve-codebase-architecture
description: 扫描存量代码库的浅模块与架构摩擦,生成可视化 HTML 重构报告,并对选中候选展开质询与领域建模。
disable-model-invocation: true
argument-hint: "[module-or-area]"
---

# Improve Codebase Architecture(存量架构治理)

扫描代码库中的架构摩擦,提出**加深机会(deepening opportunities)**——把一组浅模块收敛为深模块,提升可测试性与 AI 可导航性。

本 skill 建立在统一架构语言与项目领域模型之上:
- 先调用 `codebase-design` skill,取得架构词汇(**module**、**interface**、**depth**、**seam**、**adapter**、**leverage**、**locality**)与原则(Deletion Test、"接口即测试面"、"单 adapter 假想 / 双 adapter 为真")。全程严格使用这些词。
- 若项目存在 `GLOSSARY.md` 和 `docs/adr/`,先读取:词汇表提供好 seam 的命名,ADR 记录已拍板的约束。

## 流程

### 1. 热点定界与探索

**先定范围再扫描(YAGNI)。** 加深模块的回报来自让*未来改动*更轻松,优先聚焦近期高频演进的区域:

- 用户指定了模块、子系统或痛点时,直接聚焦该范围;
- 未指定时,先查 `git log --oneline` 找近期反复改动的**热点区域**,优先扫描这些路径;若改动分散无明显热点,再放宽范围。

先读 `GLOSSARY.md` 与触碰区域的 `docs/adr/`。随后派一个**全新上下文窗口**的子代理探索代码库,有机地记录真实摩擦点:
- 理解一个概念需要在多个小文件间反复横跳;
- **浅模块**的接口几乎和实现一样复杂;
- 为测而抽的纯函数导致真实 bug 藏在调用胶水里(缺乏 **locality**);
- 紧耦合模块跨 seam 泄漏细节;
- 关键路径难通过现有接口测试。

对每个疑似浅模块套用 **Deletion Test**:删掉它是把复杂度集中收拢,还是只是搬家?只有"集中收拢"的信号才留为候选。

完成判据:已定界热点范围、已读词汇表/相关 ADR,并拿到子代理返回的带 Deletion Test 依据的候选清单。

### 2. 生成可视化 HTML 报告

在系统临时目录写出一个自包含 HTML 文件(不污染项目仓库):
- 路径:`<tmpdir>/architecture-review-<timestamp>.html`(Windows 取 `$env:TEMP`,macOS/Linux 取 `$TMPDIR` 或 `/tmp`)。
- 用默认浏览器打开(Windows 用 `Start-Process <path>`,macOS 用 `open <path>`,Linux 用 `xdg-open <path>`),并把绝对路径报给用户。

报告使用 Tailwind CDN 排版,用 Mermaid CDN 画依赖/调用图,并结合手写 CSS/SVG 画结构图(如横截面图、体量对比图),每张候选卡必须包含 **Before / After 对比图**、**Files**、**Problem**、**Solution**、**Benefits(用 leverage/locality/测试改善表述)**、**Recommendation strength(`Strong` / `Worth exploring` / `Speculative`)**,结尾附 **Top recommendation**。详细脚手架与图示模式见 [HTML-REPORT.md](HTML-REPORT.md)。

- 领域概念用 `GLOSSARY.md` 词汇,架构概念用 `codebase-design` 词汇。
- **ADR 冲突**:仅当某候选面对的真实摩擦足以重审既有 ADR 时才浮现,并在卡片中以醒目警告标出(如 *"与 ADR-0007 冲突,但值得重审,因为……"*)。

**此时暂不设计具体接口。** 写完并打开报告后问用户:"你想深入探索哪一个候选?"

完成判据:HTML 报告已写入系统临时目录、已尝试打开并报出绝对路径,已询问用户选择哪个候选。

### 3. 选中后质询与收敛

用户选定候选后,同时调用 `grilling` 与 `domain-modeling`,逐轮敲定约束、依赖分类、深模块形态、seam 背后的内容与保留的测试。过程中即时落地副作用:

- **新命名的深模块引入了 `GLOSSARY.md` 没有的领域概念** → 当场写入 `GLOSSARY.md`(无文件时懒创建)。
- **对话中厘清了模糊术语** → 即时更新 `GLOSSARY.md`。
- **用户带着长期成立的硬理由否决了某候选** → 提议记入 `docs/adr/`,防止未来的架构扫描再次提出同一重构(跳过临时理由如"现在没空")。
- **需要横向对比多套接口方案** → 调用 `codebase-design` 的 [DESIGN-IT-TWICE.md](../codebase-design/DESIGN-IT-TWICE.md) 并行子代理模式(重大重构需真代码多候选打擂对比时,建议用户运行 `/arena`)。

质询收敛、方案拍板后,若用户决定排期实施,引导进入构建链:`feature-manager`(登记) → `/to-spec` → `/to-tickets` → `/implement` 或 `/implement-spec`。

完成判据:选中候选的设计约束与接口方向已敲定,对应的 `GLOSSARY.md`/ADR 变更已落盘,且已给出后续实施入口(或用户决定暂不实施)。

## 与其他 skill 的关系

- `codebase-design`:提供深模块词汇表、`DEEPENING.md` 依赖分类与 `DESIGN-IT-TWICE.md` 并行接口设计。
- `grilling` + `domain-modeling`:第 3 步并行调用,敲定重构方案并同步维护词汇表与 ADR。
- `feature-manager` / `to-spec`:架构重构拍板后,接入标准构建链落地。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — improve-codebase-architecture skill.
