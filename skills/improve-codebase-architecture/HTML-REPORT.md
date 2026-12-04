# HTML Report Format(架构评审 HTML 报告格式)

架构评审渲染为系统临时目录下的单个自包含 HTML 文件。Tailwind 与 Mermaid 均通过 CDN 加载:Mermaid 负责图状结构(依赖图、调用链、时序图),手写 `<div>` 与内联 SVG 负责编辑型图示(体量对比图、层横截面、折叠图)——两者混用,避免整页千篇一律。

## 页面脚手架

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <title>Architecture Review — {{repo name}}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script type="module">
      import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
      mermaid.initialize({ startOnLoad: true, theme: "neutral", securityLevel: "loose" });
    </script>
    <style>
      .seam { stroke-dasharray: 4 4; }
      .leak { stroke: #dc2626; }
      .deep { background: linear-gradient(135deg, #0f172a, #1e293b); }
    </style>
  </head>
  <body class="bg-stone-50 text-slate-900 font-sans">
    <main class="max-w-5xl mx-auto px-6 py-12 space-y-12">
      <header>...</header>
      <section id="candidates" class="space-y-10">...</section>
      <section id="top-recommendation">...</section>
    </main>
  </body>
</html>
```

## 页头(Header)

只放三样:仓库名、日期、紧凑图例(实线框 = module,虚线 = seam,红箭头 = leakage,深色粗框 = deep module)。省略客套引言,直接进入候选列表。

## 候选卡片(Candidate Card)

由图示扛起表达重担,文字简练直接,沿用 `codebase-design` 词汇。每个候选为一个 `<article>`:

- **Title**:短句点名加深动作(如"收拢 Order 接入管道")。
- **Badge row**:推荐强度徽章(`Strong` 翠绿、`Worth exploring` 琥珀、`Speculative` 灰蓝)+ 依赖类别标签(`in-process`、`local-substitutable`、`ports & adapters`、`mock`)。
- **Files**:等宽字体列表(`font-mono text-sm`)。
- **Before / After diagram**:视觉核心,左右两栏并排。
- **Problem**:一句话说清痛点。
- **Solution**:一句话说清改动。
- **Wins**:要点列表,每条极短(如"测试只打一个 interface"、"计价逻辑停止跨 seam 泄漏"、"删掉 4 个浅 wrapper")。
- **ADR callout**(适用时):琥珀底单行警示框。

避免长段落解释——若图示需要整段文字才看得懂,重画图示。

## 五种图示模式(按候选混用)

1. **Mermaid 图(依赖/调用流主力)**:适合展示"A 调 B 调 C 且存在跨 seam 泄漏"或"Before 6 次往返 → After 1 次"。包在白底圆角卡片内,用 `classDef` 把泄漏边标红、深模块加深色。
2. **手写 Box-and-Arrow**:用带边框 `<div>` 画模块、绝对定位内联 SVG 画箭头,适合表现"粗边框 deep module 内藏淡色内部实现"(Mermaid 难以表达这种视觉权重)。
3. **横截面(Cross-section)**:用水平色带(`h-12 border-l-4`)展示调用穿越的层——Before 是 6 条几乎空转的薄带,After 是 1 条写明收敛职责的厚带。
4. **体量对比图(Mass diagram)**:每个模块画"接口面积"与"实现面积"两个矩形——Before 接口与实现几乎等高(shallow),After 接口短、实现高(deep)。
5. **调用树折叠(Call-graph collapse)**:Before 嵌套框展示分散调用树,After 折叠进单框并以淡色展示内部调用。

## 风格与措辞约束

- **气质**:克制的编辑排版(留白充足),不用花哨仪表盘;主色 1 种(翠绿或靛蓝)+ 红色标泄漏 + 琥珀标警示。
- **尺寸**:图示高度控制在约 320px,确保 Before/After 左右并排一屏可见。
- **纯静态**:除 Tailwind CDN 和 Mermaid ESM 外不加其他脚本。
- **术语纪律**:架构概念严格使用 `codebase-design` 的词汇(`module`、`interface`、`implementation`、`depth`、`deep`、`shallow`、`seam`、`adapter`、`leverage`、`locality`);收益要点直接用 `locality` / `leverage` / `interface` 落点说明,写具体收益而非"更好维护""更干净"。

## Top Recommendation 区域

一张稍大的收尾卡片:首推候选名称、一句话理由、跳回对应卡片的锚点链接。
