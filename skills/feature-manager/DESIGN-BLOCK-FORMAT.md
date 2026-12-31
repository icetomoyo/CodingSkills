# 设计块格式

本文件是 `feature-manager` 的披露参考，定义设计文档的结构规范。`to-spec`、`to-tickets`、`implement`、`implement-spec` 均引用本文件作为**单一事实源**。

## 文件路径

```
docs/features/
├── v1.0.0.md         # v1.0.0 版本所有 feature 设计
├── v1.1.0.md         # v1.1.0 版本所有 feature 设计
└── unplanned.md      # 未确定版本的设计草案
```

## 双层结构

`docs/features/v{VERSION}.md` 采用双层结构，两层必须同时存在：

### Part A - 版本级叙事（可选但常见）

描述“这个版本整体要做什么”：版本目标、本版本范围、MVP 主流程、验收标准、前端/架构基线等。很多项目习惯先手写这部分。

### Part B - Per-Feature 设计块（必须）

每个 feature 一个独立的 `## FEATURE_{ID}: {Title}` 块，与 `to-spec` 1:1 对齐，含 6 节（老项目既有旧 6 节设计块仍照常兼容读取，新写统一采用本结构）：

1. **问题与方案**（Problem Statement + Solution）— 从用户视角描述痛点与解决方向
2. **用户故事**（User Stories）— 编号可独立验收的行为场景
3. **实现决策**（Implementation Decisions）— 模块边界、接口契约、架构/schema 取舍（只记决策，不提前写死易过期的文件路径与大段代码；`/arena` 选定的底座与嫁接结论可直接落于此）
4. **测试与验收**（Testing Decisions）— 前置确认的测试 seam、测试先例与验收标准
5. **范围之外**（Out of Scope）— 明确不做的事项，防止 scope creep
6. **实现步骤**（Tickets / Slices）— 可执行的垂直切片票或 `/arena` 分期切片（由 `to-tickets` 或 `/arena` 填充）

### 为什么两层都要有

仅有 Part A 的“纯版本级叙事”格式会导致：
- `FEATURE_LIST.md` 中 `docs/features/v{VERSION}.md#{ID}` 锚点不存在；
- 实施时 coding agent 只能从散落叙事里推测单个 feature 的意图；
- 不同 feature 边界模糊、共享版本级叙事 → **实现明显偏离**。

## 自动抽取机制（Start Next Feature 用）

当 Start Next Feature 发现目标 feature 缺少 Part B 设计块（Case C）时：

1. 读整份 `docs/features/v{VERSION}.md`
2. 识别与本 feature 相关的内容碎片
3. 起草上述 6 节内容（**不发明、不越界、可归因**）：
   - 问题与方案 / 用户故事：从版本范围、feature 标题与点名段落得出
   - 实现决策 / 测试与验收 / 范围之外：有就抽，没有就写 `_待 Plan 阶段细化_`
   - 实现步骤：通常留 `_待 Plan 阶段细化_`
4. 展示草案给用户（附归因章节列表），Y 采纳 / n 终止 / edit 编辑
5. 采纳后追加到文档末尾（按 ID 排序插入），**不修改原版本级叙事**
6. 更新 `FEATURE_LIST.md` 中 Design 链接确保锚点对应

Add Feature 向“纯版本级叙事”格式的文档追加新 feature 时，会发出一次性警告，提示同版本已有 feature 将在 Start Next Feature 时被按需抽取。
