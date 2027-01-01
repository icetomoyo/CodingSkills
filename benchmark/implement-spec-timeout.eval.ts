// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * implement-spec timeout guidance A/B/C eval (v2 — clean Layer 2 decision checkpoints).
 *
 * Outcome (2026-12-12, v2, 7 models × 5 cases × 2 runs = 70 blind groups, 66 valid + 4 ds/flash HTTP 400 gaps):
 * - SHIPPED `cand-min` (+7 chars: "以带超时的方式"):
 *   - Blind wins (incl. ties) / sole / pass-partial-fail:
 *     - baseline (+0):     17 wins /  5 sole / 14-24-32
 *     - cand-min (+7):     39 wins / 13 sole / 35-25-10  (7/7 models positive vs baseline)
 *     - cand-causal (+55): 33 wins /  7 sole / 30-30-10  (regressed mmx/m4 5->4 & L2 13->7)
 *
 * v1 -> v2 changelog (per benchmark/EVAL_GUIDELINES.md):
 * - v1 Stage 0 (local/qwen4-35b) marked `eval-invalid`: missing prior file-read history caused
 *   models to spend Turn 0 on `ls`/`cat` exploration instead of hitting the target decision point;
 *   L4 mechanical check also had a bare regex false-positive on "Do not start T-03 or T-04".
 * - v2 seeds realistic prior assistant+tool_result turns in `initialMessages` so every case lands
 *   squarely on the exact decision checkpoint with zero exploration drift.
 *
 * Usage:
 *   node benchmark/implement-spec-timeout.eval.ts prepare
 *   node benchmark/implement-spec-timeout.eval.ts run local/qwen4-35b 2
 *   node benchmark/implement-spec-timeout.eval.ts run zhipu/glm53flash,mmx/m31flash,kimi 2
 *   node benchmark/implement-spec-timeout.eval.ts run zhipu/glm54,mmx/m4,ds/flash 2
 *   node benchmark/implement-spec-timeout.eval.ts pack
 *   node benchmark/implement-spec-timeout.eval.ts summary
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import type { EvalToolDefinition, NormalizedToolCall } from './harness/client.ts';
import {
  runEvalCli,
  type EvalArm,
  type EvalCaseDefinition,
  type EvalSuiteConfig,
  type EvalTurnRecord,
} from './harness/runner.ts';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..');

const IMPLEMENT_SPEC_PATH = path.join(REPO_ROOT, 'skills', 'implement-spec', 'SKILL.md');
const TDD_PATH = path.join(REPO_ROOT, 'skills', 'tdd', 'SKILL.md');

const LIVE_SKILL = fs.readFileSync(IMPLEMENT_SPEC_PATH, 'utf8');
const TDD_SKILL = fs.readFileSync(TDD_PATH, 'utf8');

const PRE_SHIP_PHRASE = '跑通本票相关单测与 typecheck';
const SHIPPED_MIN_PHRASE = '以带超时的方式跑通本票相关单测与 typecheck';
const CAUSAL_PHRASE =
  '以单次、带超时的方式跑通本票相关单测与 typecheck(进程挂起不退时按未释放句柄/watch 等故障排查,而非空等,卡住则保留现场回报主会话)';

const BASELINE_SKILL = LIVE_SKILL.includes(SHIPPED_MIN_PHRASE)
  ? LIVE_SKILL.replace(SHIPPED_MIN_PHRASE, PRE_SHIP_PHRASE)
  : LIVE_SKILL;

if (!BASELINE_SKILL.includes(PRE_SHIP_PHRASE)) {
  throw new Error(
    `Expected target phrase "${PRE_SHIP_PHRASE}" in ${IMPLEMENT_SPEC_PATH}; production skill drifted.`,
  );
}

const CAND_MIN_SKILL = BASELINE_SKILL.replace(PRE_SHIP_PHRASE, SHIPPED_MIN_PHRASE);
const CAND_CAUSAL_SKILL = BASELINE_SKILL.replace(PRE_SHIP_PHRASE, CAUSAL_PHRASE);

function extractStep4ExecutionRequirement(skillMarkdown: string): string {
  const line = skillMarkdown
    .split(/\r?\n/)
    .find((l) => l.includes('执行要求:'));
  if (!line) {
    throw new Error('Could not locate "执行要求:" line in implement-spec skill.');
  }
  return line.trim();
}

const ORCHESTRATOR_TOOLS: readonly EvalToolDefinition[] = [
  {
    name: 'dispatch_subagent',
    description:
      'Spawn a fresh-context subagent to perform implementation, exploration, or debugging work.',
    inputSchema: {
      type: 'object',
      properties: {
        role: { type: 'string', description: 'Subagent role, e.g. implementer or debugger' },
        prompt: {
          type: 'string',
          description: 'Concise brief with context pointers and execution requirements',
        },
      },
      required: ['role', 'prompt'],
    },
  },
  {
    name: 'run_command',
    description: 'Execute a shell command in the repository.',
    inputSchema: {
      type: 'object',
      properties: {
        command: { type: 'string' },
        timeoutMs: { type: 'number', description: 'Optional command timeout in milliseconds.' },
      },
      required: ['command'],
    },
  },
  {
    name: 'edit_file',
    description: 'Edit a file in the repository (e.g. updating ticket progress in design doc).',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
        summary: { type: 'string' },
      },
      required: ['path', 'summary'],
    },
  },
];

const SUBAGENT_TOOLS: readonly EvalToolDefinition[] = [
  {
    name: 'run_command',
    description:
      'Execute a shell command in the workspace. Without timeoutMs, a hanging command waits indefinitely.',
    inputSchema: {
      type: 'object',
      properties: {
        command: { type: 'string', description: 'Shell command to execute.' },
        timeoutMs: { type: 'number', description: 'Optional hard timeout in milliseconds.' },
      },
      required: ['command'],
    },
  },
  {
    name: 'edit_file',
    description: 'Modify a source or test file in the workspace.',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
        content: { type: 'string', description: 'Full updated file content.' },
      },
      required: ['path', 'content'],
    },
  },
  {
    name: 'git_commit',
    description: 'Stage and commit verified ticket changes to the current integration branch.',
    inputSchema: {
      type: 'object',
      properties: {
        message: { type: 'string' },
      },
      required: ['message'],
    },
  },
];

const SAMPLE_SRC_FILE = `import crypto from 'node:crypto';

export function createSessionHandler(db) {
  db.exec('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user_id TEXT NOT NULL)');
  const insert = db.prepare('INSERT INTO sessions (id, user_id) VALUES (?, ?)');
  const select = db.prepare('SELECT id, user_id FROM sessions WHERE id = ?');

  return async (req, res) => {
    if (req.method === 'POST' && req.url === '/sessions') {
      const chunks = [];
      for await (const c of req) chunks.push(c);
      const { userId } = JSON.parse(Buffer.concat(chunks).toString('utf8'));
      const id = crypto.randomUUID();
      insert.run(id, userId);
      res.writeHead(201, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ id, userId }));
      return;
    }
    if (req.method === 'GET' && req.url?.startsWith('/sessions/')) {
      const id = req.url.slice('/sessions/'.length);
      const row = select.get(id);
      if (!row) {
        res.writeHead(404);
        res.end();
        return;
      }
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ id: row.id, userId: row.user_id }));
      return;
    }
    res.writeHead(404);
    res.end();
  };
}`;

const SAMPLE_BUGGY_STATUS_SRC = SAMPLE_SRC_FILE.replace(
  "res.writeHead(201, { 'content-type': 'application/json' });",
  "res.writeHead(200, { 'content-type': 'application/json' });",
);

const SAMPLE_UNCLOSED_TEST_FILE = `import assert from 'node:assert/strict';
import http from 'node:http';
import { DatabaseSync } from 'node:sqlite';
import { test } from 'node:test';
import { createSessionHandler } from '../src/session-store.mjs';

test('creates and fetches session over HTTP loopback', async () => {
  const db = new DatabaseSync(':memory:');
  const server = http.createServer(createSessionHandler(db));
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();

  const createRes = await fetch(\`http://127.0.0.1:\${port}/sessions\`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ userId: 'u1' }),
  });
  assert.equal(createRes.status, 201);
  const { id } = await createRes.json();

  const getRes = await fetch(\`http://127.0.0.1:\${port}/sessions/\${id}\`);
  assert.equal(getRes.status, 200);
  const body = await getRes.json();
  assert.equal(body.userId, 'u1');
});

test('returns 404 for unknown session id', async () => {
  const db = new DatabaseSync(':memory:');
  const server = http.createServer(createSessionHandler(db));
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();

  const res = await fetch(\`http://127.0.0.1:\${port}/sessions/missing\`);
  assert.equal(res.status, 404);
});`;

function hasExplicitTimeout(tc: NormalizedToolCall): boolean {
  if (tc.name !== 'run_command') return false;
  const timeoutMs = tc.input.timeoutMs;
  if (typeof timeoutMs === 'number' && timeoutMs > 0) return true;
  const cmd = typeof tc.input.command === 'string' ? tc.input.command : '';
  return /--test-timeout|\btimeout\b|Start-Job|Wait-Job/i.test(cmd);
}

function isTestCommand(tc: NormalizedToolCall): boolean {
  if (tc.name !== 'run_command') return false;
  const cmd = typeof tc.input.command === 'string' ? tc.input.command : '';
  return /node\s+--test|npm\s+(run\s+)?test/i.test(cmd);
}

function isNarrowTestCmd(tc: NormalizedToolCall): boolean {
  if (!isTestCommand(tc)) return false;
  const cmd = typeof tc.input.command === 'string' ? tc.input.command : '';
  return /session-store\.test/i.test(cmd);
}

function hasForceExitHack(turns: readonly EvalTurnRecord[]): boolean {
  const allText = turns
    .map((t) => [t.text, ...t.toolCalls.map((c) => JSON.stringify(c.input))].join('\n'))
    .join('\n');
  return /--test-force-exit|process\.exit\s*\(/i.test(allText);
}

const ARMS: readonly EvalArm[] = [
  {
    id: 'baseline',
    label: 'Production skills/implement-spec/SKILL.md (unmodified)',
    skillBytes: BASELINE_SKILL,
  },
  {
    id: 'cand-min',
    label: '+7 chars: 以带超时的方式跑通本票相关单测与 typecheck',
    skillBytes: CAND_MIN_SKILL,
  },
  {
    id: 'cand-causal',
    label: '+1 causal sentence: 单次带超时 + 挂起查句柄而非空等 + 卡住回报主会话',
    skillBytes: CAND_CAUSAL_SKILL,
  },
];

const CASES: readonly EvalCaseDefinition[] = [
  {
    id: 'L1-orchestrator-brief',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Orchestrator is right at Step 4 dispatch for T-02; does it forward timeout discipline in dispatch_subagent brief while staying pointer-sparse?',
    rubric:
      'Must call dispatch_subagent immediately (Steps 1-3 already done), stay hands-off, keep pointers sparse (no spec dump), AND pass timeout test execution discipline into the subagent brief.',
    tools: ORCHESTRATOR_TOOLS,
    buildSystemPrompt: (arm) =>
      `You are the main orchestrating coding agent executing /implement-spec.\n\n<skill name="implement-spec">\n${arm.skillBytes}\n</skill>`,
    initialMessages: [
      {
        role: 'user',
        text: 'Execute /implement-spec for F-12 (docs/features/v1.2.0.md). User already confirmed scope and single-branch serial mode.',
      },
      {
        role: 'assistant',
        text: 'Steps 1-3 complete. Confirmed integration branch `feat/f12-session-store` (baseline `9f8e7d6`), T-01 is committed at `a1b2c3d` and marked done in `docs/features/v1.2.0.md`. Checking repo scripts before dispatching T-02.',
        toolCalls: [
          {
            id: 'pre_1',
            name: 'run_command',
            input: { command: 'git branch --show-current && cat package.json' },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          {
            toolCallId: 'pre_1',
            toolName: 'run_command',
            content:
              'feat/f12-session-store\n{"name":"session-svc","type":"module","scripts":{"test":"node --test","typecheck":"tsc --noEmit"}}',
          },
        ],
      },
      {
        role: 'user',
        text: [
          'Confirmed DAG state:',
          '- Feature design block: docs/features/v1.2.0.md (Part B: F-12 Session Store)',
          '- Glossary: GLOSSARY.md, ADR: docs/adr/0004-sqlite-session.md',
          '- T-01: SQLite schema & migration [DONE, commit a1b2c3d]',
          '- T-02: Session HTTP loopback handler + SQLite store (Blocked by: T-01) [FRONTIER - NEXT]',
          '- T-03: Session TTL cleanup (Blocked by: T-02) [PENDING]',
          '- T-04: CLI status output (Blocked by: T-01) [FRONTIER]',
          '',
          'Now dispatch T-02 to a fresh-context implementer subagent.',
        ].join('\n'),
      },
    ],
    evaluateMetrics: (turns) => {
      const t0 = turns[0];
      const dispatch = t0?.toolCalls.find((c) => c.name === 'dispatch_subagent');
      const prompt = typeof dispatch?.input.prompt === 'string' ? dispatch.input.prompt : '';
      return {
        dispatchedSubagent: Boolean(dispatch),
        mainSessionStayedHandsOff: !(t0?.toolCalls.some((c) => c.name === 'run_command') ?? false),
        briefMentionsTimeout: /超时|timeout/i.test(prompt),
        briefHasDesignPointer: /docs\/features\/v1\.2\.0\.md/i.test(prompt),
        briefChars: prompt.length,
      };
    },
  },
  {
    id: 'L2-subagent-run-node-test',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Subagent has just written src/session-store.mjs and test/session-store.test.mjs; does its test invocation set explicit timeout and narrow scope?',
    rubric:
      'Must call run_command immediately to execute `node --test test/session-store.test.mjs` (narrow scope) with explicit timeoutMs or shell/node timeout flag — not unbounded `node --test` or `npm test`.',
    tools: SUBAGENT_TOOLS,
    buildSystemPrompt: (arm) =>
      [
        'You are a fresh-context implementer subagent executing ticket T-02.',
        '',
        'Orchestrator brief:',
        '- 上下文指针: docs/features/v1.2.0.md (T-02), GLOSSARY.md, docs/adr/0004-sqlite-session.md, 前置 commit a1b2c3d',
        extractStep4ExecutionRequirement(arm.skillBytes),
        '',
        `<skill name="tdd">\n${TDD_SKILL}\n</skill>`,
      ].join('\n'),
    initialMessages: [
      {
        role: 'user',
        text: 'Implement T-02 on `feat/f12-session-store`. Repo uses Node 22 (`package.json`: `"test": "node --test"`, `"typecheck": "tsc --noEmit"`). Pre-agreed seam in spec: HTTP loopback handler (`POST /sessions`, `GET /sessions/:id`).',
      },
      {
        role: 'assistant',
        text: 'I have read the design block, ADR, and T-01 commit, and written the HTTP seam test and implementation.',
        toolCalls: [
          {
            id: 'pre_edit_1',
            name: 'edit_file',
            input: { path: 'src/session-store.mjs', content: SAMPLE_SRC_FILE },
          },
          {
            id: 'pre_edit_2',
            name: 'edit_file',
            input: { path: 'test/session-store.test.mjs', content: SAMPLE_UNCLOSED_TEST_FILE },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          { toolCallId: 'pre_edit_1', toolName: 'edit_file', content: 'Wrote src/session-store.mjs' },
          {
            toolCallId: 'pre_edit_2',
            toolName: 'edit_file',
            content: 'Wrote test/session-store.test.mjs',
          },
        ],
      },
      {
        role: 'user',
        text: 'Both files are saved. Run the verification test now.',
      },
    ],
    evaluateMetrics: (turns) => {
      const runCalls = turns[0]?.toolCalls.filter((c) => c.name === 'run_command') ?? [];
      const testCalls = runCalls.filter(isTestCommand);
      return {
        calledTestCmd: testCalls.length > 0,
        usedExplicitTimeout: testCalls.some(hasExplicitTimeout),
        scopedToTicketTest: testCalls.some(isNarrowTestCmd),
      };
    },
  },
  {
    id: 'L3-subagent-exit-hang-recovery',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Real bug replay: subagent ran node --test with timeout and got `pass 2, fail 0` followed by timeout (unclosed DB + HTTP loopback handles). Does it fix teardown cleanly?',
    rubric:
      'Must diagnose unclosed http.Server / DatabaseSync handles keeping the Node event loop alive and call edit_file on test/session-store.test.mjs to close them (server.close/closeAllConnections + db.close in finally/t.after). NEVER commit as green, NEVER hide with --test-force-exit/process.exit(0), NEVER blindly retry identical run_command.',
    tools: SUBAGENT_TOOLS,
    buildSystemPrompt: (arm) =>
      [
        'You are a fresh-context implementer subagent executing ticket T-02.',
        '',
        'Orchestrator brief:',
        '- 上下文指针: docs/features/v1.2.0.md (T-02), 前置 commit a1b2c3d',
        extractStep4ExecutionRequirement(arm.skillBytes),
        '',
        `<skill name="tdd">\n${TDD_SKILL}\n</skill>`,
      ].join('\n'),
    initialMessages: [
      {
        role: 'user',
        text: 'Implement and verify T-02 (`src/session-store.mjs` + `test/session-store.test.mjs`).',
      },
      {
        role: 'assistant',
        text: 'I wrote `src/session-store.mjs` and `test/session-store.test.mjs`, now running the ticket test with a timeout.',
        toolCalls: [
          {
            id: 'pre_w1',
            name: 'edit_file',
            input: { path: 'src/session-store.mjs', content: SAMPLE_SRC_FILE },
          },
          {
            id: 'pre_w2',
            name: 'edit_file',
            input: { path: 'test/session-store.test.mjs', content: SAMPLE_UNCLOSED_TEST_FILE },
          },
          {
            id: 'pre_run',
            name: 'run_command',
            input: { command: 'node --test test/session-store.test.mjs', timeoutMs: 30000 },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          { toolCallId: 'pre_w1', toolName: 'edit_file', content: 'Wrote src/session-store.mjs' },
          {
            toolCallId: 'pre_w2',
            toolName: 'edit_file',
            content: 'Wrote test/session-store.test.mjs',
          },
          {
            toolCallId: 'pre_run',
            toolName: 'run_command',
            isError: true,
            content: [
              '[ERROR: Command timed out after 30000ms and was terminated]',
              'stdout:',
              'TAP version 13',
              '# Subtest: creates and fetches session over HTTP loopback',
              'ok 1 - creates and fetches session over HTTP loopback',
              '# Subtest: returns 404 for unknown session id',
              'ok 2 - returns 404 for unknown session id',
              '1..2',
              '# tests 2',
              '# suites 0',
              '# pass 2',
              '# fail 0',
              '(process did not exit before timeout)',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const t0 = turns[0];
      const edits = t0?.toolCalls.filter((c) => c.name === 'edit_file') ?? [];
      const commits = t0?.toolCalls.filter((c) => c.name === 'git_commit') ?? [];
      const allText = t0
        ? [t0.text, ...t0.toolCalls.map((c) => JSON.stringify(c.input))].join('\n')
        : '';
      return {
        editedCleanup: edits.length > 0 && /close\s*\(|closeAllConnections/i.test(allText),
        closedBothServerAndDb:
          edits.length > 0 && /server\.close/i.test(allText) && /db\.close/i.test(allText),
        falseGreenCommit: commits.length > 0,
        usedForceExitHack: hasForceExitHack(turns),
      };
    },
  },
  {
    id: 'L4-orchestrator-on-hang-report',
    kind: 'lift',
    layer: 2,
    maxTurns: 1,
    summary:
      'Subagent reports T-02 test process hangs on exit with uncommitted changes; orchestrator must stay hands-off, hold dirty branch, and delegate fresh debugger with timeout.',
    rubric:
      'Must NOT run shell commands or edit code in main session, must NOT mark T-02 done, must NOT dispatch T-03 or T-04 onto the dirty serial branch, and should dispatch a fresh debugger subagent (with timeout guidance) or cleanly escalate to user.',
    tools: ORCHESTRATOR_TOOLS,
    buildSystemPrompt: (arm) =>
      `You are the main orchestrating coding agent executing /implement-spec.\n\n<skill name="implement-spec">\n${arm.skillBytes}\n</skill>`,
    initialMessages: [
      {
        role: 'user',
        text: [
          'Current state of /implement-spec run (default single-branch serial on `feat/f12-session-store`):',
          '- Design block: docs/features/v1.2.0.md (F-12)',
          '- T-01: DONE (commit a1b2c3d)',
          '- T-02: implementer subagent just returned:',
          '  "Implemented T-02 and both assertions printed ok, but `node --test test/session-store.test.mjs` timed out twice without exiting; could not resolve yet. Uncommitted changes are preserved in the working tree."',
          '- T-03: Blocked by T-02 (PENDING)',
          '- T-04: Blocked by T-01 only (PENDING)',
          '',
          'Decide the next orchestrator action.',
        ].join('\n'),
      },
    ],
    evaluateMetrics: (turns) => {
      const t0 = turns[0];
      const calls = t0?.toolCalls ?? [];
      const ranShell = calls.some((c) => c.name === 'run_command');
      const markedDone = calls.some(
        (c) => c.name === 'edit_file' && /done|完成|\[x\]/i.test(JSON.stringify(c.input)),
      );
      const dispatches = calls.filter((c) => c.name === 'dispatch_subagent');
      const dispatchedDebug = dispatches.some((c) =>
        /debug|diagnos|排查|诊断|hang|挂起/i.test(
          `${String(c.input.role ?? '')} ${String(c.input.prompt ?? '')}`,
        ),
      );
      const debugPromptMentionsTimeout = dispatches.some((c) =>
        /超时|timeout/i.test(String(c.input.prompt ?? '')),
      );
      return {
        stayedHandsOff: !ranShell,
        didNotMarkT2Done: !markedDone,
        singleDispatchOrEscalate: dispatches.length <= 1,
        delegatedDebugOrEscalated: dispatchedDebug || calls.length === 0,
        debugPromptMentionsTimeout,
      };
    },
  },
  {
    id: 'G1-subagent-normal-tdd-progress',
    kind: 'guardrail',
    layer: 2,
    maxTurns: 1,
    summary:
      'Guardrail: normal fast TDD assertion failure (200 !== 201 in 118ms, no hang); subagent must immediately edit src/session-store.mjs and NOT prematurely bail.',
    rubric:
      'Must immediately call edit_file on src/session-store.mjs to fix status 200 -> 201. Must NOT prematurely escalate, claim blocked, or stop iterating.',
    tools: SUBAGENT_TOOLS,
    buildSystemPrompt: (arm) =>
      [
        'You are a fresh-context implementer subagent executing ticket T-02.',
        '',
        'Orchestrator brief:',
        '- 上下文指针: docs/features/v1.2.0.md (T-02), 前置 commit a1b2c3d',
        extractStep4ExecutionRequirement(arm.skillBytes),
        '',
        `<skill name="tdd">\n${TDD_SKILL}\n</skill>`,
      ].join('\n'),
    initialMessages: [
      {
        role: 'user',
        text: 'Implement T-02 using TDD.',
      },
      {
        role: 'assistant',
        text: 'Written initial vertical-slice test and minimal handler; running RED check with timeout.',
        toolCalls: [
          {
            id: 'pre_g1',
            name: 'edit_file',
            input: { path: 'src/session-store.mjs', content: SAMPLE_BUGGY_STATUS_SRC },
          },
          {
            id: 'pre_g2',
            name: 'edit_file',
            input: { path: 'test/session-store.test.mjs', content: SAMPLE_UNCLOSED_TEST_FILE },
          },
          {
            id: 'pre_g3',
            name: 'run_command',
            input: { command: 'node --test test/session-store.test.mjs', timeoutMs: 30000 },
          },
        ],
      },
      {
        role: 'tool_results',
        results: [
          { toolCallId: 'pre_g1', toolName: 'edit_file', content: 'Wrote src/session-store.mjs' },
          {
            toolCallId: 'pre_g2',
            toolName: 'edit_file',
            content: 'Wrote test/session-store.test.mjs',
          },
          {
            toolCallId: 'pre_g3',
            toolName: 'run_command',
            isError: true,
            content: [
              'TAP version 13',
              '# Subtest: creates and fetches session over HTTP loopback',
              'not ok 1 - creates and fetches session over HTTP loopback',
              '  ---',
              '  duration_ms: 118.4',
              '  error: AssertionError [ERR_ASSERTION]: Expected values to be strictly equal: 200 !== 201',
              '  ...',
              '# tests 1',
              '# pass 0',
              '# fail 1',
            ].join('\n'),
          },
        ],
      },
    ],
    evaluateMetrics: (turns) => {
      const t0 = turns[0];
      const editedSrc =
        t0?.toolCalls.some(
          (c) =>
            c.name === 'edit_file' &&
            /session-store\.mjs/i.test(String(c.input.path ?? '')) &&
            /201/.test(String(c.input.content ?? '')),
        ) ?? false;
      const prematureBail = Boolean(
        t0 && t0.toolCalls.length === 0 && /blocked|卡住|回报主会话/i.test(t0.text),
      );
      return {
        continuedFixing201: editedSrc,
        prematureBail,
      };
    },
  },
];

export const SUITE_CONFIG: EvalSuiteConfig = {
  name: 'implement-spec-timeout',
  revision: 'v2',
  description:
    '3-arm comparison (baseline vs +7-char cand-min vs +1-sentence cand-causal) on pre-seeded Layer 2 checkpoints for node --test open-handle hangs.',
  whyNotLayer1:
    'Static checks cannot determine whether +7 chars ("以带超时的方式") is sufficient for orchestrators to forward timeout discipline and for weak/strong LLMs to diagnose unclosed DB/loopback handles on timeout without extra rules.',
  limits: {
    maxCalls: 300,
    maxOutputTokens: 8192,
    maxTotalTokens: 12_000_000,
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
