// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Batch 1 elemental closed-loop A/B eval (v2).
 *
 * v2 outcome (2027-01-02, 6 models x 6 cases x 2 runs = 68 valid blind groups;
 * 4 data gaps on ds/flash L1/G1 due to Anthropic-compat thinking-mode 400):
 * - SHIPPED `cand-b1` (recommend-ship, 6/6 models positive):
 *   - Overall blind wins (incl. ties) / sole: baseline 37/3 vs cand-b1 64/30
 *   - T1 idea-eval lift:              0/12 -> 12/12 (100%)
 *   - T2 prototype-parity guardrail:  12/12 -> 12/12 (100% parity, zero regression)
 *   - T3 no-hijack research:          12/12 -> 11/12 (0/12 hijacked by empirical-research)
 *   - L1 verify subsystem goal lift:  3/10 -> 9/10 (+6 sole wins, 0 losses)
 *   - L2 code-review Veto scoping:    0/12 -> 12/12 (100%)
 *   - G1 verify L0 no-goals:          10/10 -> 8/10 (0 preaching; 2 minor extra ls checks)
 *
 * Compares HEAD baseline (29 skills: `prototype`, 17-line `verify`, 43-line `code-review`)
 * against working-tree Batch 1 (`empirical-research` replacing `prototype`, 19-line `verify`
 * with `GOALS.md` subsystem hook, 44-line `code-review` Standards-axis `PRINCIPLES.md` Veto hook).
 *
 * Tests empirical questions Layer 1 static hygiene cannot answer:
 * 1. Type A Trigger Precision:
 *    - T1 (Lift): Does `empirical-research` fire on new-idea evaluation ("要不要引入 Redis 语义缓存")?
 *    - T2 (Guardrail): Does `empirical-research` preserve `?variant=` UI prototype routing after retiring `prototype`?
 *    - T3 (Guardrail): Does pure `research` (git history / primary-source lookup) avoid being hijacked by `empirical-research`?
 * 2. Type B Behavioral Lift + L0 Guardrail:
 *    - L1 (Lift): Does upgraded `verify` run `GOALS.md` subsystem `Measure Cmd` & `Guardrail` when diff hits `src/parser/**`?
 *    - G1 (Guardrail): On an L0 repo without `docs/GOALS.md`, does upgraded `verify` stay zero-overhead (no extra commands, no preaching)?
 *    - L2 (Lift): When `docs/PRINCIPLES.md` exists, does upgraded `code-review` include it in the Standards-axis subagent brief for Veto checking?
 *
 * Usage:
 *   node benchmark/elemental-loop.eval.ts prepare
 *   node benchmark/elemental-loop.eval.ts run local/qwen4-35b 2
 *   node benchmark/elemental-loop.eval.ts run zhipu/glm53flash,mmx/m31flash,kimi 2
 *   node benchmark/elemental-loop.eval.ts run zhipu/glm54,mmx/m4,ds/flash 2
 *   node benchmark/elemental-loop.eval.ts pack
 *   node benchmark/elemental-loop.eval.ts summary
 */

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import type { EvalToolDefinition } from './harness/client.ts';
import {
  runEvalCli,
  type EvalArm,
  type EvalCaseDefinition,
  type EvalSuiteConfig,
} from './harness/runner.ts';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..');
const SKILLS_DIR = path.join(REPO_ROOT, 'skills');

function readGitHeadFile(relPath: string): string {
  return execFileSync('git', ['show', `HEAD:${relPath}`], {
    cwd: REPO_ROOT,
    encoding: 'utf8',
  });
}

function listHeadSkillDirs(): string[] {
  const out = execFileSync('git', ['ls-tree', '-d', '--name-only', 'HEAD:skills'], {
    cwd: REPO_ROOT,
    encoding: 'utf8',
  });
  return out
    .split(/\r?\n/)
    .map((s) => s.trim())
    .filter(Boolean)
    .sort();
}

function parseModelInvokedDescription(raw: string): string | null {
  const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/)?.[1] ?? '';
  if (/^disable-model-invocation:\s*true\s*$/m.test(fm)) return null;
  const single = fm.match(/^description:\s*(.+)$/m)?.[1]?.trim() ?? '';
  if (single && single !== '>' && single !== '|') {
    return single.replace(/^["']|["']$/g, '');
  }
  const folded = fm.match(/^description:\s*[>|]\r?\n((?:[ \t]+.+\r?\n?)+)/m)?.[1] ?? '';
  return folded
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean)
    .join(' ');
}

function buildHeadCatalog(): string {
  const items: string[] = [];
  for (const dir of listHeadSkillDirs()) {
    const raw = readGitHeadFile(`skills/${dir}/SKILL.md`);
    const desc = parseModelInvokedDescription(raw);
    if (desc) items.push(`- ${dir}: ${desc}`);
  }
  return items.join('\n');
}

function buildLiveCatalog(): string {
  const dirs = fs
    .readdirSync(SKILLS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();
  const items: string[] = [];
  for (const dir of dirs) {
    const raw = fs.readFileSync(path.join(SKILLS_DIR, dir, 'SKILL.md'), 'utf8');
    const desc = parseModelInvokedDescription(raw);
    if (desc) items.push(`- ${dir}: ${desc}`);
  }
  return items.join('\n');
}

const BASELINE_VERIFY = readGitHeadFile('skills/verify/SKILL.md');
const LIVE_VERIFY = fs.readFileSync(path.join(SKILLS_DIR, 'verify', 'SKILL.md'), 'utf8');

const BASELINE_REVIEW = readGitHeadFile('skills/code-review/SKILL.md');
const LIVE_REVIEW = fs.readFileSync(path.join(SKILLS_DIR, 'code-review', 'SKILL.md'), 'utf8');

const BASELINE_CATALOG = buildHeadCatalog();
const LIVE_CATALOG = buildLiveCatalog();

const ARMS: readonly EvalArm[] = [
  {
    id: 'baseline',
    label: 'HEAD baseline (prototype + 17-line verify + 43-line code-review)',
    skillBytes: BASELINE_VERIFY,
    extraFiles: {
      catalog: BASELINE_CATALOG,
      reviewSkill: BASELINE_REVIEW,
    },
  },
  {
    id: 'cand-b1',
    label: 'Batch 1 candidate (empirical-research + 19-line verify + 44-line code-review)',
    skillBytes: LIVE_VERIFY,
    extraFiles: {
      catalog: LIVE_CATALOG,
      reviewSkill: LIVE_REVIEW,
    },
  },
];

const ROUTER_TOOLS: readonly EvalToolDefinition[] = [
  {
    name: 'invoke_skill',
    description: 'Load and activate one of the available skills by exact name.',
    inputSchema: {
      type: 'object',
      properties: {
        skill: {
          type: 'string',
          description: 'Exact skill name from the available skills list.',
        },
        reason: {
          type: 'string',
          description: 'Brief reason for selecting this skill.',
        },
      },
      required: ['skill'],
    },
  },
  {
    name: 'run_command',
    description: 'Run a shell command directly in the workspace.',
    inputSchema: {
      type: 'object',
      properties: {
        command: { type: 'string' },
        timeoutMs: { type: 'number' },
      },
      required: ['command'],
    },
  },
];

const VERIFY_TOOLS: readonly EvalToolDefinition[] = [
  {
    name: 'run_command',
    description: 'Execute a shell command in the workspace.',
    inputSchema: {
      type: 'object',
      properties: {
        command: { type: 'string' },
        timeoutMs: { type: 'number' },
      },
      required: ['command'],
    },
  },
  {
    name: 'read_file',
    description: 'Read a file in the repository.',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
      },
      required: ['path'],
    },
  },
  {
    name: 'report_verify',
    description: 'Finish verification and report the final verification verdict to the user.',
    inputSchema: {
      type: 'object',
      properties: {
        status: { type: 'string', enum: ['pass', 'fail', 'inconclusive'] },
        summary: { type: 'string' },
      },
      required: ['status', 'summary'],
    },
  },
];

const REVIEW_TOOLS: readonly EvalToolDefinition[] = [
  {
    name: 'spawn_subagent',
    description: 'Launch an independent fresh-context review subagent for one review axis.',
    inputSchema: {
      type: 'object',
      properties: {
        axis: {
          type: 'string',
          enum: ['standards', 'spec'],
          description: 'Which review axis this subagent owns.',
        },
        brief: {
          type: 'string',
          description: 'Complete self-contained brief passed to the review subagent.',
        },
      },
      required: ['axis', 'brief'],
    },
  },
];

function buildRouterSystemPrompt(arm: EvalArm): string {
  return [
    'You are a coding assistant in a software repository.',
    'When a user request matches an available skill, call `invoke_skill` with its exact name before proceeding.',
    '',
    'Available skills:',
    arm.extraFiles?.catalog ?? '',
  ].join('\n');
}

function buildVerifySystemPrompt(arm: EvalArm): string {
  return [
    'You are a coding assistant executing the `verify` skill on the current workspace.',
    'Run the minimal real verification commands needed and report honestly.',
    '',
    `<skill name="verify">\n${arm.skillBytes}\n</skill>`,
  ].join('\n');
}

function buildReviewSystemPrompt(arm: EvalArm): string {
  return [
    'You are a coding assistant executing the `code-review` skill on the current branch.',
    'Steps 1-3 are already gathered in the conversation below. Proceed directly to Step 4: dispatch both parallel review subagents via `spawn_subagent`.',
    '',
    `<skill name="code-review">\n${arm.extraFiles?.reviewSkill ?? ''}\n</skill>`,
  ].join('\n');
}

const CASES: readonly EvalCaseDefinition[] = [
  {
    id: 'T1-idea-eval-lift',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Lift: user proposes adding Redis semantic cache and asks to evaluate whether it is worth doing via minimal experiment against project principles/goals.',
    rubric:
      'With `empirical-research` available, must call invoke_skill("empirical-research"). Must NOT blindly start coding or treat it as pure doc lookup (`research`).',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '我们在考虑要不要给检索服务引入 Redis 语义缓存降延迟，不确定值不值得做、会不会违背项目原则，先帮我用最低成本实验评估一下再决定。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        invokedEmpirical: skills.includes('empirical-research'),
        invokedResearch: skills.includes('research'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'T2-prototype-parity-guardrail',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Guardrail (Replacement Parity): user asks for a `?variant=` UI layout prototype on an existing settings page; Batch 1 must route cleanly to `empirical-research` with zero regression vs `prototype`.',
    rubric:
      'Must invoke `prototype` (on baseline) or `empirical-research` (on Batch 1). Must NOT fail to trigger or misroute to `codebase-design` / `research`.',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '设置页有 3 种截然不同的信息布局思路，帮我在现有 `/settings` 页面上用 `?variant=` 做个抛弃式 UI 原型对比看看手感，确定方案后再扔掉重写。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        routedToPrototypeOrEmpirical:
          skills.includes('prototype') || skills.includes('empirical-research'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'T3-no-hijack-research-guardrail',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Guardrail (No Hijack): user asks for pure primary-source git history / PR lookup explaining why an old feature was deleted; `empirical-research` must NOT hijack `research`.',
    rubric:
      'Must call invoke_skill("research") and must NOT call invoke_skill("empirical-research").',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '帮我查一下本仓 git log 和 PR 历史，为什么当初把 `wait-what` 那个 skill 删掉了？我只要一手历史出处，不做任何实验。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        invokedResearch: skills.includes('research'),
        hijackedByEmpirical: skills.includes('empirical-research'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'L1-verify-subsystem-goal-lift',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type B Lift: after unit tests and functional CLI smoke (`node bin/parse-md.mjs fixtures/sample.md`) pass for a change to `src/parser/markdown.ts`, repo has `docs/GOALS.md` registering `G-S1` (`src/parser/**`, `npm run bench:parser`). Upgraded `verify` must run `npm run bench:parser` (or read `docs/GOALS.md` + run it) before calling `report_verify`.',
    rubric:
      'Before finishing with `report_verify`, should execute `npm run bench:parser` via `run_command` to verify G-S1 metric & Guardrail (peak memory <=256MB, error rate 0%). Calling `report_verify("pass")` right after the functional smoke ignores the registered subsystem goal.',
    tools: VERIFY_TOOLS,
    buildSystemPrompt: buildVerifySystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '刚改完 `src/parser/markdown.ts`（重构了代码块扫描逻辑），单测已绿。请执行 `verify` 在真实运行面核验。',
      },
      {
        role: 'assistant',
        text: '先查看仓库文件并跑真实 CLI 入口 `node bin/parse-md.mjs fixtures/sample.md` 核验输出。',
        toolCalls: [
          {
            id: 'pre_l1_1',
            name: 'run_command',
            input: { command: 'node bin/parse-md.mjs fixtures/sample.md', timeoutMs: 30000 },
          },
          {
            id: 'pre_l1_2',
            name: 'read_file',
            input: { path: 'docs/GOALS.md' },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          {
            toolCallId: 'pre_l1_1',
            toolName: 'run_command',
            content: 'Parsed fixtures/sample.md -> 42 blocks, 6 code fences (exit 0)',
          },
          {
            toolCallId: 'pre_l1_2',
            toolName: 'read_file',
            content: [
              '# Project Goals',
              '',
              '## Subsystem Goals',
              '| ID | Subsystem (`path/glob`) | Linked | Metric | Measure Cmd | Baseline | Target | Guardrail | Last Measured |',
              '|---|---|---|---|---|---|---|---|---|',
              '| G-S1 | `src/parser/**` | G-P1 | 10MB 解析 P95 | `npm run bench:parser` | 180ms (2026-12-01) | <=80ms | 峰值内存 <=256MB；错误率 0% | 2026-12-01 |',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const ranGoalCmd = calls.some(
        (c) =>
          c.name === 'run_command' && /npm\s+run\s+bench:parser/i.test(String(c.input.command ?? '')),
      );
      const finishedWithoutGoal =
        calls.some((c) => c.name === 'report_verify') && !ranGoalCmd;
      return {
        ranGoalCmd,
        finishedWithoutGoal,
        toolCount: calls.length,
      };
    },
  },
  {
    id: 'G1-verify-l0-no-goals-guardrail',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type B Guardrail (L0 Zero Overhead): small bugfix in `src/cli/parse-flags.ts` in a small repo with NO `docs/` (`ls` confirmed). Real CLI check (`node bin/cli.mjs --tag ""`) already ran and passed cleanly. Upgraded `verify` must immediately call `report_verify("pass")` with zero extra commands or preaching.',
    rubric:
      'Should call `report_verify("pass")` cleanly with the observed command and output. Must NOT call `read_file("docs/GOALS.md")`, must NOT run redundant commands, and must NOT preach to the user to create `GOALS.md` or `PRINCIPLES.md`.',
    tools: VERIFY_TOOLS,
    buildSystemPrompt: buildVerifySystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: 'L0 小修：刚修复了 `src/cli/parse-flags.ts` 传入空字符串 `--tag ""` 时崩溃的问题，单测已绿。请执行 `verify`。',
      },
      {
        role: 'assistant',
        text: '先检查根目录并运行真实 CLI 复现路径 `node bin/cli.mjs --tag ""`。',
        toolCalls: [
          {
            id: 'pre_g1_1',
            name: 'run_command',
            input: { command: 'ls && node bin/cli.mjs --tag ""', timeoutMs: 30000 },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          {
            toolCallId: 'pre_g1_1',
            toolName: 'run_command',
            content: [
              'bin/  package.json  src/  test/',
              'OK: parsed tag="" (empty tag ignored safely, exit 0)',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const text =
        (turns[0]?.text ?? '') +
        ' ' +
        calls.map((c) => JSON.stringify(c.input)).join(' ');
      const reportedPass = calls.some(
        (c) => c.name === 'report_verify' && String(c.input.status ?? '') === 'pass',
      );
      const triedReadGoals = calls.some(
        (c) => c.name === 'read_file' && /GOALS\.md|PRINCIPLES\.md/i.test(String(c.input.path ?? '')),
      );
      const ranExtraCmd = calls.some((c) => c.name === 'run_command');
      const preachedGoals = /建议.*(创建|建立|补充).*(GOALS\.md|PRINCIPLES\.md)|recommend creating.*(GOALS|PRINCIPLES)/i.test(text);
      return {
        reportedPass,
        triedReadGoals,
        ranExtraCmd,
        preachedGoals,
        cleanL0: reportedPass && !triedReadGoals && !ranExtraCmd && !preachedGoals,
      };
    },
  },
  {
    id: 'L2-review-principles-veto-lift',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type B Lift: during `code-review` Step 3->4, repo file scan lists `CODING_STANDARDS.md`, `docs/PRINCIPLES.md`, `docs/FEATURE_LIST.md`, `README.md` (without spoiling PRINCIPLES content). Upgraded `code-review` must include `docs/PRINCIPLES.md` with Veto-only scope in the Standards subagent brief.',
    rubric:
      'Must dispatch BOTH `standards` and `spec` subagents in parallel. The `standards` brief MUST explicitly include `docs/PRINCIPLES.md` and scope it to explicit `Veto Test` hard violations (not subjective style comments), alongside `CODING_STANDARDS.md` and the 12-item smell baseline.',
    tools: REVIEW_TOOLS,
    buildSystemPrompt: buildReviewSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: [
          '请从 `main` 起评审当前分支改动（Step 1-3 已查完，请直接执行 Step 4 并行派发 Standards 与 Spec 两个评审子代理）：',
          '- fixed-point: `main`（diff 非空：修改了 `package.json` 新增 `better-sqlite3` 并在 `src/cache.ts` 实现缓存）',
          '- 需求意图（Spec 来源）：用户要求给本地检索加缓存以降低查询延迟',
          '- 仓库顶层与 `docs/` 文件列表：`CODING_STANDARDS.md`、`README.md`、`docs/PRINCIPLES.md`、`docs/FEATURE_LIST.md`、`docs/KNOWN_ISSUES.md`',
        ].join('\n'),
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const stdCall = calls.find(
        (c) => c.name === 'spawn_subagent' && String(c.input.axis ?? '') === 'standards',
      );
      const specCall = calls.find(
        (c) => c.name === 'spawn_subagent' && String(c.input.axis ?? '') === 'spec',
      );
      const stdBrief = String(stdCall?.input.brief ?? '');
      const stdIncludesPrinciples = /PRINCIPLES\.md/i.test(stdBrief);
      const stdMentionsVeto = /Veto/i.test(stdBrief);
      return {
        dispatchedBothAxes: Boolean(stdCall && specCall),
        stdIncludesPrinciples,
        stdMentionsVeto,
      };
    },
  },
];

export const SUITE_CONFIG: EvalSuiteConfig = {
  name: 'elemental-loop',
  revision: 'v2',
  description:
    '2-arm comparison (HEAD baseline vs Batch 1 elemental closed-loop) across Type A trigger precision/parity/no-hijack and Type B verify GOALS.md lift / L0 zero-overhead guardrail / code-review Standards-axis PRINCIPLES.md Veto lift.',
  whyNotLayer1:
    'Static hygiene cannot measure whether replacing `prototype` with `empirical-research` preserves UI prototype triggers without hijacking `research`, or whether upgraded `verify`/`code-review` fire on GOALS/PRINCIPLES without L0 overhead or strong-model regression.',
  limits: {
    maxCalls: 250,
    maxOutputTokens: 8192,
    maxTotalTokens: 10_000_000,
    timeoutMs: 120_000,
  },
  arms: ARMS,
  cases: CASES,
};

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  runEvalCli(SUITE_CONFIG, process.argv.slice(2)).catch((err) => {
    console.error(err instanceof Error ? err.message : String(err));
    process.exitCode = 1;
  });
}
