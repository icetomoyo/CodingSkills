# CodingSkills Eval Guidelines

> **目的**：为 `CodingSkills` 的 skill 修改提供低成本、生产字节对齐、结论可审计的实证评测规范；在“加一句是不是 no-op / 会不会过度限制 LLM”产生分歧时，用实验数据裁决，不靠主观辩论。
>
> 方法论继承自 KodaX `EVAL_GUIDELINES.md`，并针对纯 Markdown Skill 仓库与 `writing-for-agents` 原则裁剪。

---

## 1. 核心原则

1. **一次 LLM 请求 = 一次可复核成果**
   - 固定输入（直接读取生产 `skills/<name>/SKILL.md` 精确字节）+ 明确可观测决策（tool call 参数 / 结构化动作 / 回复内容）+ 单轮或固定编排（≤3 轮）。
   - **禁止**跑自由多轮端到端 agent loop 看最终 `exit 0` 做 skill A/B——多轮随机噪声会淹没 prompt 差异且成本失控。
2. **先证必要性，尽量少加字（No-op 最小化原则）**
   - 对照 `writing-for-agents` 的 **no-op 测试**：优先将“极简版（几个字 / 1 句因果）”与“展开版”同台对比；只要极简版在弱/强模型上已达标，就**不合入多余字数**。
3. **Eval 交付分析与建议，不交付僵硬数字门槛**
   - 每次实验必须回答 4 件事：① **实验是否有效**（无效标 `eval-invalid`，先修题目/mock）；② **哪里提升、哪里回退**（分模型/用例/失败模式，不只报均值）；③ **回退归因**（`eval-design` / `provider-noise` / `prompt-regression` / `inconclusive`）；④ **工程建议**（`recommend-ship` / `recommend-iterate` / `recommend-revert` / `eval-invalid`），最终决策归 owner。
   - **主会话盲评优先**：由主会话读取盲化配对原文写出 `review.json` 后再揭盲统计；机械规则指标仅作辅助诊断与防漂移。
4. **只重跑真正变化的最小集合**
   - 改题目或场景时升 `REVISION`（如 `v1` → `v2`），保留旧 raw 作诊断；仅改评分标准时重读已落盘 raw，不重烧 token。

---

## 2. 三类 Skill 评测与实验金字塔

### 2.1 Skill 评测类型
- **Type A · 触发/指针评测**：测 model-invoked skill 的 `description` 是否在目标分支触发、近义干扰时不误触。
- **Type B · 遵循与护栏评测**：测加载 `SKILL.md` 后的关键决策行为（如编排器派发、子代理测试超时处理），必须配对 **Lift（收益）+ Guardrail（护栏）** 用例。
- **Type C · 精修等价评测（Hygiene Parity）**：测按 `writing-for-agents` 删字/重构后是否保持零退化（小样本 2–3 模型确认即可）。

### 2.2 四层实验金字塔（优先上层）

| 层级 | 方式 | 单次成本 | 适用场景 | 强制要求 |
|---|---|---|---|---|
| **Layer 1** | 读文件 + 静态单测（`node --test`） | \$0 | Harness 逻辑、fixture 字节差异、盲化无泄露、skill 结构校验 | **每个 LLM eval 必须先说明为何 Layer 1 无法回答** |
| **Layer 2** | Single-turn Decision Probe | \$0.01–0.10 | 工具参数选择（如超时/非交互）、brief 构造、路由触发、单步编排决策 | 只捕下一轮 toolCalls/text，不展开 loop |
| **Layer 3** | 编排式多轮（Choreographed，≤3 轮） | \$0.1–2 | 单轮测不到的跨轮恢复（如首次超时后的第 2 轮排查 vs 正常 TDD 迭代） | 每轮工具返回由 harness 确定性注入，禁自由 loop |
| **Layer 3.5** | 真实仓库端到端 Smoke | 较高 | 发布前抽检（N≤3） | **严禁用于 prompt A/B 比较** |

---

## 3. 分级模型漏斗

**强模型通过 ≠ 全模型可发布**；探索期也不要直接打满强模型池。按三段漏斗推进：

1. **Stage 0 · 本地免费底线试跑（\$0，快速验题）**
   - 先用 `local/qwen4-35b` 跑 `n=2~3`：确认题目有区分度、无 Floor/Ceiling 饱和（全部 0/N 或 N/N）、无工具调用协议错误，并快速迭代候选措辞。
2. **Stage 1 · 弱/轻量模型档（防“利强伤弱”）**
   - 扩至轻量模型（如 `zhipu/glm53flash`、`mmx/m31flash`、`kimi`、`ark/v4flash`），重点暴露弱模型漏设超时、误判超时为绿灯、过度停顿等退化。
3. **Stage 2 · 强模型主力档（防“按葫芦起瓢”）**
   - 扩至强推理模型（如 `zhipu/glm54`、`mmx/m4`、`ds/flash`、`ark/v4pro`），重点暴露强模型对细则/例外条款过度推演导致的反向回退（如提前放弃正常 TDD 迭代）。
4. **单模型异常补跑（`n=4` 消方差）**
   - 若 `n=2` 时仅单个模型回退，**只给该模型补跑到 `n=4`**（复用缓存样本 0–1）区分随机抖动与真实回归。

---

## 4. Prompt 修改经验红线

1. **讲清因果或最小锚词，不堆砌细则与禁止句**：现代 LLM 理解力已足够强，硬编码数字阈值（如 60s/3次）和否定清单极易同时伤弱模型（犹豫）和强模型（过度推演）。
2. **最小改动面**：改单个 skill 时尽量不连带扰动邻近 skill（如 `tdd`），控制 A/B 因果变量。
3. **Lift + Guardrail + 次生机制三线并测**：
   - **Lift**：尽量来自真实踩坑场景（例如未关 DB/本地回环句柄导致 `node --test` 退出挂起）。
   - **Guardrail**：验证新增引导**不会**导致过度保守、提前放弃正常迭代、或破坏原有纪律（如指针稀疏性、主会话不亲自下场调试）。
   - **次生机制**：同步记录 prompt 字符增量、工具协议错误率、作弊绿灯率（如强杀掩盖泄漏/标完成）。

---

## 5. 硬性工程约束

- **零重依赖，原生 Node 22 运行**：本目录直接用 `node benchmark/<name>.eval.ts <cmd>` 与 `node --test`，不引入外部仓库依赖或庞大的 `node_modules`。
- **生产字节对齐**：`baseline` 必须实时从 `skills/<name>/SKILL.md` 读取原始字节，并在 `prepare` 阶段写入 SHA-256 与字符差校验（确保各 arm 确有差异）。
- **Raw 落盘在 OS tmpdir**：固定路径 `<os.tmpdir()>/codingskills-eval-dumps/<eval-name>/<revision>/`，**严禁写入仓库工作树**。
- **盲审先于揭盲**：`pack` 生成 `raw.blind.json`（随机标签 `A/B/...`）与独立 `raw.mapping.json`；**主会话必须先只读 `raw.blind.json` 完成盲评并落盘 `review.json`（含 `inputHash`），再运行 `summary` 揭盲汇总**。
- **并发与预算护栏**：默认同 provider 最多 1 并发，不同 provider 并行（`ark-coding` 允许按不同 model lane 最多 3 并发）；每个 eval 顶部冻结 `maxCalls`、`maxOutputTokens`（≥8192，避免截断思考模型导致空 tool call）、`maxTotalTokens`、`timeoutMs`。
- **数据缺口单列**：HTTP 错误、timeout、空 tool call、缺 usage 单独统计，绝不混入胜率或宣称 token 收益。

---

## 6. 现役模型池（别名真源：`benchmark/harness/targets.ts`）

| 档位 | Alias | Provider · Model | Key 环境变量 |
|---|---|---|---|
| **Stage 0 本地免费** | `local/qwen4-35b` | `http://10.10.20.246:8078/v1` · `qwen4-35b-a3b` | `HAIZHI_TOKENHUB_API_KEY` |
| **Stage 1 弱/轻量** | `zhipu/glm53flash` | `zhipu-coding` · `glm-5.3-flash` | `ZHIPU_CODING_API_KEY` |
| **Stage 1 弱/轻量** | `mmx/m31flash` | `minimax-coding` · `MiniMax-M3.1-Flash` | `MINIMAX_CODING_API_KEY` |
| **Stage 1 弱/轻量** | `kimi` | `kimi-code` · `kimi-for-coding` | `KIMI_CODE_API_KEY` |
| **Stage 1 弱/轻量** | `ark/v4flash` | `ark-coding` · `deepseek-v4-flash` | `ARK_CODING_API_KEY` |
| **Stage 2 强模型** | `zhipu/glm54` | `zhipu-coding` · `glm-5.4` | `ZHIPU_CODING_API_KEY` |
| **Stage 2 强模型** | `mmx/m4` | `minimax-coding` · `MiniMax-M4` | `MINIMAX_CODING_API_KEY` |
| **Stage 2 强模型** | `ds/flash` | `deepseek` · `deepseek-flash` | `DEEPSEEK_API_KEY` |
| **Stage 2 强模型** | `ark/v4pro` | `ark-coding` · `deepseek-v4-pro` | `ARK_CODING_API_KEY` |
| **Stage 2 强模型** | `kimi/k31pro` | `kimi-code` · `k3.1-pro` | `KIMI_CODE_API_KEY` |

---

## 7. 标准四段式工作流

```bash
# 1. 零网络准备：冻结生产字节 fixture.json + SHA-256，校验各 arm 字节不同
node benchmark/<name>.eval.ts prepare

# 2. 分阶段运行（断点续跑、provider 并发限流、预算止损）
node benchmark/<name>.eval.ts run local/qwen4-35b 3
node benchmark/<name>.eval.ts run zhipu/glm53flash,mmx/m31flash,kimi 2
node benchmark/<name>.eval.ts run zhipu/glm54,mmx/m4,ds/flash 2

# 3. 盲化配对打包 → 主会话只读 raw.blind.json 写 review.json
node benchmark/<name>.eval.ts pack

# 4. 校验 review.json inputHash 并揭盲输出最终汇总
node benchmark/<name>.eval.ts summary
```

**实验前 Checklist**：
```text
[ ] 为何 Layer 1（静态审计/单测）无法回答？落在 Layer 2 还是 Layer 3？
[ ] Baseline 是否 100% 读取生产 SKILL.md 精确字节？各 arm 差异是否最小化？
[ ] 是否同时包含 Lift（真实场景）与 Guardrail（护栏）用例？
[ ] 机械观测指标 + 主会话盲评 rubric 是否在跑前冻结？
[ ] 模型漏斗计划与硬预算（maxCalls / maxOutputTokens≥8192 / timeoutMs）是否已冻结？
[ ] 所有产物是否落盘在 os.tmpdir()/codingskills-eval-dumps/<name>/<rev>/（不入仓）？
```
