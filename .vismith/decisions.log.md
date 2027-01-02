# 设计决策记录

| 日期 | 决策 | 理由 | 替代方案 |
|---|---|---|---|
| 2026-12-31 | 初始化 contract（product-type marketing-site / palette warm-studio (温润浅石工作区)） | Vismith init | 从零建立 |
| 2026-12-31 | 选定方向 #3《建筑制图总平面》（`warm-studio` 浅石纸面 `#F7F6F3` + 深松绿 `#0F5C4D`）构建 `docs/playbook.html` | key `f469c1ce81e77df1`；命中知识 `cjk-typography` / `archetypes-modern-ui` / `craft-floor-visual` / `playbook-marketing-site`；换名测试通过（绑定 CodingSkills 14+16 二分、L0–L3 风险路由、7/7 与 6/6 实证数据）；两轮看图巡检清零 `V-01~V-12` 全部 error/warning | `builds.json` key `f469c1ce81e77df1`（含模型首选 #1 铜版工程档案手册与其余 4 套候选、套路槽与第一联想） |
| 2027-01-01 | `docs/playbook.html` light refine：在四条铁律第 2 条与 L2 风险路由器起手命令/步骤 1 中突出 `/council` | 与精修后的 README 及三组示意图对齐，消除复杂决策场景下 `/council` 不够醒目的问题；遵守 minimal diff 红线，不改样式变量与 invariants，`checks.mjs --strict` 0 error | 仅改 README 不改 playbook（会导致文档与交互手册口径不一致） |
| 2027-01-02 | `docs/playbook.html` & `.vismith/contract.json` refine：同步 31 技能（14+17）、三元闭环实证数据，消除 `/implement(-spec)` 等缩写并精简搜索框 placeholder 防截断 | 满足 `INV-001`（与仓库真实状态及精确技能名 100% 一致）；`checks.mjs` 0 error、`capture.mjs` 0 error/0 warning，切片看图巡检确认无截断或布局错位 | 保留旧缩写（易让读者误以为存在对应命令） |
| 2027-01-02 | `docs/playbook.html` refine（方案 C + 心智精修 + 无 `/` 蓝绿配色统一）：首屏路由器增第 5 档「提案 · 验新想法」，新增 `#lifecycle` 三层节奏与自动路由罗盘；全页去掉技能名前缀 `/`，改用 `contract.json` 蓝 (`#1D4ED8`) / 绿 (`#0F5C4D`) 区分零负载手动命令与自动原语并附颜色图例；同时修复罗盘按钮共享 `.filter-btn` 误触目录筛选的问题 | 消除 `/` 误导与“动手前 5 选 1 菜单焦虑”，与 8 张示意图及中英文 README 100% 口径一致；`checks.mjs --strict` 0 error、`capture.mjs --strict`（1280×800 & 390×844）0 error / 0 warning，看图巡检无截断或孤儿换行 | 用 `/` 前缀区分调用方式（容易误以为不带 `/` 的技能不能手动敲 `/name`） |
