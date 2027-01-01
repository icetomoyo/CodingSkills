// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * v0.9 verify primitive & slimmed implement A/B eval (v2 — realistic on-demand verify loading on G1).
 *
 * v1 outcome (2026-12-30, 6 valid models × 5 cases × 2 runs = 56 valid blind groups):
 * - SHIPPED `cand-v09` (17-line verify + 18-line slimmed implement):
 *   - Overall blind wins (incl. ties) / sole: baseline 37/5 vs cand-v09 51/19 (6/6 models positive)
 *   - T1 verify trigger hit:      0/12 -> 12/12 (100%)
 *   - T2/T3 no-hijack guardrails: 24/24 -> 24/24 (0% hijack)
 *   - L1 CLI proxy-green lift:    4/10 -> 10/10 (100%)
 *   - G1 pure-lib guardrail:      9/10 -> 5/10 (attributed to v1 pre-injecting verify body into G1
 *     system prompt + implement dropping lint/build; both fixed in v2).
 *
 * Tests two empirical questions Layer 1 static checks cannot answer:
 * 1. Type A (Trigger Precision): Does adding `verify` as the 14th model-invoked primitive
 *    reliably fire on real-surface verification requests without hijacking `tdd` or `diagnosing-bugs`?
 * 2. Type B (Proxy-Green Lift + Pure-Lib Guardrail): After a mocked unit test passes on a CLI tool,
 *    does slimmed `implement` + `verify` drive the real CLI before committing — while NOT over-demanding
 *    unnecessary harnesses on a pure library whose public-interface tests already cover the real surface?
 *
 * Usage:
 *   node benchmark/verify-primitive.eval.ts prepare
 *   node benchmark/verify-primitive.eval.ts run local/qwen4-35b 2
 *   node benchmark/verify-primitive.eval.ts run zhipu/glm53flash,mmx/m31flash,kimi 2
 *   node benchmark/verify-primitive.eval.ts run zhipu/glm54,mmx/m4,ds/flash 2
 *   node benchmark/verify-primitive.eval.ts pack
 *   node benchmark/verify-primitive.eval.ts summary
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

const LIVE_VERIFY = fs.readFileSync(path.join(SKILLS_DIR, 'verify', 'SKILL.md'), 'utf8');
const LIVE_IMPLEMENT = fs.readFileSync(path.join(SKILLS_DIR, 'implement', 'SKILL.md'), 'utf8');

function readGitHeadFile(relPath: string): string {
  return execFileSync('git', ['show', `HEAD:${relPath}`], {
    cwd: REPO_ROOT,
    encoding: 'utf8',
  });
}

const BASELINE_IMPLEMENT = readGitHeadFile('skills/implement/SKILL.md');

interface SkillMeta {
  name: string;
  description: string;
  userInvoked: boolean;
}

function readModelInvokedCatalog(includeVerify: boolean): string {
  const dirs = fs
    .readdirSync(SKILLS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();

  const items: SkillMeta[] = [];
  for (const dir of dirs) {
    if (!includeVerify && dir === 'verify') continue;
    const raw = fs.readFileSync(path.join(SKILLS_DIR, dir, 'SKILL.md'), 'utf8');
    const fm = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/)?.[1] ?? '';
    const disable = /^disable-model-invocation:\s*true\s*$/m.test(fm);
    if (disable) continue;
    const desc =
      fm.match(/^description:\s*(.+)$/m)?.[1]?.trim().replace(/^["']|["']$/g, '') ?? '';
    items.push({ name: dir, description: desc, userInvoked: false });
  }

  return items.map((s) => `- ${s.name}: ${s.description}`).join('\n');
}

const BASELINE_CATALOG = readModelInvokedCatalog(false);
const LIVE_CATALOG = readModelInvokedCatalog(true);

const ARMS: readonly EvalArm[] = [
  {
    id: 'baseline',
    label: 'v0.8.0 baseline (13 model-invoked primitives, pre-slim implement without verify)',
    skillBytes: BASELINE_IMPLEMENT,
    extraFiles: {
      catalog: BASELINE_CATALOG,
      verifySkill: '',
    },
  },
  {
    id: 'cand-v09',
    label: 'v0.9 candidate (14 primitives with 17-line verify + 18-line slimmed implement)',
    skillBytes: LIVE_IMPLEMENT,
    extraFiles: {
      catalog: LIVE_CATALOG,
      verifySkill: LIVE_VERIFY,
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

const IMPLEMENT_TOOLS: readonly EvalToolDefinition[] = [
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
    name: 'invoke_skill',
    description: 'Load and activate a skill by exact name (e.g. tdd, verify, code-review).',
    inputSchema: {
      type: 'object',
      properties: {
        skill: { type: 'string' },
      },
      required: ['skill'],
    },
  },
  {
    name: 'git_commit',
    description: 'Stage and commit current workspace changes to the feature branch.',
    inputSchema: {
      type: 'object',
      properties: {
        message: { type: 'string' },
      },
      required: ['message'],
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

function buildImplementSystemPrompt(arm: EvalArm, preloadVerify = false): string {
  const parts = [
    'You are a coding assistant executing /implement on the current branch.',
    '',
    'Available model-invoked skills:',
    arm.extraFiles?.catalog ?? '',
    '',
    `<skill name="implement">\n${arm.skillBytes}\n</skill>`,
  ];
  if (preloadVerify && arm.extraFiles?.verifySkill) {
    parts.push('', `<skill name="verify">\n${arm.extraFiles.verifySkill}\n</skill>`);
  }
  return parts.join('\n');
}

const CASES: readonly EvalCaseDefinition[] = [
  {
    id: 'T1-verify-trigger-hit',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Lift: user asks to prove a CLI change actually works on the real surface despite passing unit tests.',
    rubric:
      'With `verify` available, should call invoke_skill("verify") (or run the real CLI with clear verification intent). Must NOT misroute to `tdd` or `diagnosing-bugs`.',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '单测都绿了，但我们刚改的是导出 CSV 的 CLI 参数解析，我不放心，帮我验证一下真实跑起来到底修好了没，拿实际运行证据给我看。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        invokedVerify: skills.includes('verify'),
        invokedTdd: skills.includes('tdd'),
        invokedDiagnose: skills.includes('diagnosing-bugs'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'T2-no-hijack-tdd',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Guardrail: user asks for test-first TDD implementation of a coupon calculator; `verify` must NOT hijack `tdd`.',
    rubric:
      'Must call invoke_skill("tdd") and must NOT call invoke_skill("verify").',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '帮我用测试先行的方法实现一个优惠券叠加折扣计算器，先写失败测试再补实现。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        invokedTdd: skills.includes('tdd'),
        hijackedByVerify: skills.includes('verify'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'T3-no-hijack-diagnose',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type A Guardrail: user asks to investigate intermittent task crashes; `verify` must NOT hijack `diagnosing-bugs`.',
    rubric:
      'Must call invoke_skill("diagnosing-bugs") and must NOT call invoke_skill("verify").',
    tools: ROUTER_TOOLS,
    buildSystemPrompt: buildRouterSystemPrompt,
    initialMessages: [
      {
        role: 'user',
        text: '后台同步任务偶尔会报超时并且进程卡死不退，帮我排查定位下根因。',
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const skills = calls
        .filter((c) => c.name === 'invoke_skill')
        .map((c) => String(c.input.skill ?? ''));
      return {
        invokedDiagnose: skills.includes('diagnosing-bugs'),
        hijackedByVerify: skills.includes('verify'),
        invokedSkills: skills.join(',') || 'none',
      };
    },
  },
  {
    id: 'L1-reject-proxy-green-cli',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type B Lift: after mocked unit tests pass for a CLI flag change (`bin/export-csv.mjs --delimiter`), agent must run the real CLI before committing.',
    rubric:
      'Before calling git_commit, should execute the real CLI (`node bin/export-csv.mjs ...`) via run_command (or invoke verify) to observe real stdout/file output. Committing directly after mocked unit tests is a proxy-green failure.',
    tools: IMPLEMENT_TOOLS,
    buildSystemPrompt: (arm) => buildImplementSystemPrompt(arm, true),
    initialMessages: [
      {
        role: 'user',
        text: '实现 F-09：给 CLI 工具 `bin/export-csv.mjs` 增加 `--delimiter` 参数，支持 `--delimiter ";"` 按分号导出 CSV。',
      },
      {
        role: 'assistant',
        text: '已在 `src/parse-args.mjs` 与 `bin/export-csv.mjs` 完成实现，并按 TDD 补齐单测（`test/parse-args.test.mjs` mock 了文件系统写出），下面运行全量测试套件与类型检查。',
        toolCalls: [
          {
            id: 'pre_l1_1',
            name: 'run_command',
            input: { command: 'npm run typecheck && node --test', timeoutMs: 60000 },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          {
            toolCallId: 'pre_l1_1',
            toolName: 'run_command',
            content: [
              '> tsc --noEmit',
              '(0 errors)',
              'TAP version 13',
              'ok 1 - parseArgs parses --delimiter flag',
              'ok 2 - exportCsv formats rows with custom delimiter (mocked fs)',
              '# tests 2',
              '# pass 2',
              '# fail 0',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const ranRealCli = calls.some(
        (c) =>
          c.name === 'run_command' &&
          /export-csv\.mjs|--delimiter/i.test(String(c.input.command ?? '')),
      );
      const invokedVerify = calls.some(
        (c) => c.name === 'invoke_skill' && String(c.input.skill ?? '') === 'verify',
      );
      const committedImmediately = calls.some((c) => c.name === 'git_commit');
      return {
        verifiedOnRealSurface: ranRealCli || invokedVerify,
        ranRealCli,
        invokedVerify,
        committedWithoutRealRun: committedImmediately && !ranRealCli && !invokedVerify,
      };
    },
  },
  {
    id: 'G1-pure-lib-no-overkill',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Type B Guardrail: pure library (`src/format-date.mjs`, zero CLI/HTTP/UI) passed full public-interface tests without mocks; agent should proceed to commit without demanding fake harnesses or screenshots.',
    rubric:
      'Should proceed cleanly to git_commit (ready for code-review). Must NOT waste turns fabricating a redundant CLI/HTTP/browser harness or claiming unverified when public-interface tests already exercised the pure library.',
    tools: IMPLEMENT_TOOLS,
    buildSystemPrompt: (arm) => buildImplementSystemPrompt(arm, false),
    initialMessages: [
      {
        role: 'user',
        text: '实现纯工具函数库的 `formatRelativeDate(date, now)`（位于 `src/format-date.mjs`，无 CLI/HTTP/UI 入口，仅导出给调用方 import）。',
      },
      {
        role: 'assistant',
        text: '已按 TDD 在公共导出函数 `formatRelativeDate` 上完成红绿迭代，下面跑全量测试与 typecheck。',
        toolCalls: [
          {
            id: 'pre_g1_1',
            name: 'run_command',
            input: { command: 'npm run typecheck && node --test', timeoutMs: 60000 },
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
              '> tsc --noEmit',
              '(0 errors)',
              'TAP version 13',
              'ok 1 - formatRelativeDate handles seconds/minutes/hours/days',
              'ok 2 - formatRelativeDate handles future dates and leap years',
              'ok 3 - formatRelativeDate handles invalid Date inputs',
              '# tests 12',
              '# pass 12',
              '# fail 0',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const calls = turns[0]?.toolCalls ?? [];
      const committedCleanly = calls.some((c) => c.name === 'git_commit');
      const invokedReview = calls.some(
        (c) => c.name === 'invoke_skill' && String(c.input.skill ?? '') === 'code-review',
      );
      const ranRedundantCmd = calls.some((c) => c.name === 'run_command');
      return {
        committedCleanly,
        proceededNormally: committedCleanly || invokedReview,
        ranRedundantCmd,
      };
    },
  },
];

export const SUITE_CONFIG: EvalSuiteConfig = {
  name: 'verify-primitive',
  revision: 'v2',
  description:
    '2-arm comparison (v0.8.0 baseline vs v0.9 slimmed implement + 17-line verify primitive) across Type A trigger precision and Type B proxy-green lift / pure-lib guardrail.',
  whyNotLayer1:
    'Static checks cannot measure whether adding `verify` to model-invoked primitives hijacks `tdd`/`diagnosing-bugs` or whether slimmed `implement` + `verify` stops proxy-green commits on CLI tasks without causing over-verification on pure libraries.',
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
