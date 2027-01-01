// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Layer 1 zero-network unit tests for the CodingSkills eval harness.
 * Run: node --test benchmark/harness/harness.test.ts
 */

import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { after, describe, it } from 'node:test';
import {
  buildAnthropicRequestBody,
  buildOpenAIRequestBody,
  parseAnthropicResponse,
  parseOpenAIResponse,
  type CallOptions,
} from './client.ts';
import {
  packSuite,
  prepareSuite,
  runSuite,
  runWithProviderConcurrency,
  summarizeSuite,
  type EvalSuiteConfig,
  type ReviewFile,
} from './runner.ts';
import { getConcurrencyPolicy, resolveTarget } from './targets.ts';

const tmpDirs: string[] = [];

async function makeTempDir(prefix: string): Promise<string> {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), prefix));
  tmpDirs.push(dir);
  return dir;
}

after(async () => {
  await Promise.all(tmpDirs.map((d) => fs.rm(d, { recursive: true, force: true })));
});

describe('targets & concurrency policy', () => {
  it('resolves known aliases and enforces provider vs model lanes', () => {
    const qwen = resolveTarget('local/qwen4-35b');
    assert.equal(qwen.protocol, 'openai');
    assert.deepEqual(getConcurrencyPolicy(qwen), {
      provider: 'local-tokenhub',
      lane: 'local-tokenhub',
      providerLimit: 1,
    });

    const arkFlash = resolveTarget('ark/v4flash');
    const arkPro = resolveTarget('ark/v4pro');
    assert.equal(getConcurrencyPolicy(arkFlash).providerLimit, 3);
    assert.notEqual(
      getConcurrencyPolicy(arkFlash).lane,
      getConcurrencyPolicy(arkPro).lane,
    );
  });

  it('serializes same-provider calls while allowing distinct providers in parallel', async () => {
    let zhipuInFlight = 0;
    let zhipuPeak = 0;
    let totalInFlight = 0;
    let totalPeak = 0;

    const z1 = resolveTarget('zhipu/glm53flash');
    const z2 = resolveTarget('zhipu/glm54');
    const k1 = resolveTarget('kimi');

    const makeTask = (target: typeof z1, trackZhipu: boolean) => ({
      target,
      run: async () => {
        totalInFlight++;
        totalPeak = Math.max(totalPeak, totalInFlight);
        if (trackZhipu) {
          zhipuInFlight++;
          zhipuPeak = Math.max(zhipuPeak, zhipuInFlight);
        }
        await new Promise((r) => setTimeout(r, 25));
        if (trackZhipu) zhipuInFlight--;
        totalInFlight--;
        return target.alias;
      },
    });

    const results = await runWithProviderConcurrency([
      makeTask(z1, true),
      makeTask(z2, true),
      makeTask(k1, false),
    ]);

    assert.deepEqual(results, ['zhipu/glm53flash', 'zhipu/glm54', 'kimi']);
    assert.equal(zhipuPeak, 1, 'same provider must never exceed 1 concurrent call');
    assert.equal(totalPeak, 2, 'distinct providers should run in parallel');
  });
});

describe('wire client serialization & parsing', () => {
  const sampleOpts: CallOptions = {
    systemPrompt: 'sys',
    messages: [
      { role: 'user', text: 'run tests' },
      {
        role: 'assistant',
        text: 'running',
        toolCalls: [{ id: 'tc_1', name: 'run_command', input: { command: 'node --test', timeoutMs: 30000 } }],
      },
      {
        role: 'tool_results',
        results: [{ toolCallId: 'tc_1', toolName: 'run_command', content: 'TIMED OUT', isError: true }],
      },
    ],
    tools: [
      {
        name: 'run_command',
        description: 'Run shell command',
        inputSchema: { type: 'object', properties: { command: { type: 'string' } } },
      },
    ],
    maxOutputTokens: 8192,
    timeoutMs: 30_000,
  };

  it('serializes OpenAI multi-turn tool calls and captures malformed JSON args safely', () => {
    const body = buildOpenAIRequestBody(resolveTarget('local/qwen4-35b'), sampleOpts);
    assert.equal(body.model, 'qwen4-35b-a3b');
    assert.equal(body.reasoning_effort, 'low');
    assert.equal((body.messages as unknown[]).length, 4);

    const parsed = parseOpenAIResponse(
      {
        choices: [
          {
            finish_reason: 'tool_calls',
            message: {
              content: '',
              reasoning_content: 'thinking...',
              tool_calls: [
                { id: 'c1', type: 'function', function: { name: 'run_command', arguments: '{bad json' } },
              ],
            },
          },
        ],
        usage: { prompt_tokens: 100, completion_tokens: 20 },
      },
      12,
    );
    assert.equal(parsed.toolCalls.length, 1);
    assert.ok(parsed.toolCalls[0].parseError);
    assert.equal(parsed.usage?.inputTokens, 100);
  });

  it('serializes Anthropic multi-turn tool_use/tool_result and sums cached input tokens', () => {
    const body = buildAnthropicRequestBody(resolveTarget('zhipu/glm54'), sampleOpts);
    assert.equal(body.system, 'sys');
    assert.equal((body.messages as unknown[]).length, 3);

    const parsed = parseAnthropicResponse(
      {
        stop_reason: 'tool_use',
        content: [
          { type: 'thinking', thinking: 'let me inspect' },
          { type: 'tool_use', id: 'tu_1', name: 'run_command', input: { command: 'node --test', timeoutMs: 30000 } },
        ],
        usage: {
          input_tokens: 50,
          cache_read_input_tokens: 200,
          cache_creation_input_tokens: 10,
          output_tokens: 30,
        },
      },
      15,
    );
    assert.equal(parsed.toolCalls[0].name, 'run_command');
    assert.equal(parsed.usage?.inputTokens, 260);
    assert.equal(parsed.usage?.cacheReadTokens, 200);
  });
});

describe('runner lifecycle: prepare -> run -> pack (blind) -> summary', () => {
  it('enforces distinct arms, runs Layer 3 choreographed turns, blinds without leakage, and unblinds via review.json', async () => {
    const rootDir = await makeTempDir('codingskills-harness-test-');
    let llmCalls = 0;

    const suite: EvalSuiteConfig = {
      name: 'unit-smoke',
      revision: 'v1',
      description: 'smoke',
      whyNotLayer1: 'test',
      rootDir,
      limits: { maxCalls: 20, maxOutputTokens: 8192, maxTotalTokens: 100_000, timeoutMs: 30_000 },
      arms: [
        { id: 'baseline', label: 'base', skillBytes: 'skill text v0' },
        { id: 'cand-min', label: 'min', skillBytes: 'skill text v1 with timeout' },
      ],
      cases: [
        {
          id: 'L-multi',
          kind: 'lift',
          layer: 3,
          maxTurns: 2,
          summary: '2-turn test',
          rubric: 'prefer timeout',
          tools: [],
          buildSystemPrompt: (arm) => arm.skillBytes,
          initialMessages: [{ role: 'user', text: 'Run test' }],
          nextTurn: (turnIndex) =>
            turnIndex === 0 ? [{ role: 'user', text: 'Injected timeout' }] : null,
          evaluateMetrics: (turns) => ({ turns: turns.length, mentionedTimeout: turns[0].text.includes('timeout') }),
        },
      ],
      callTurnImpl: async (_spec, opts) => {
        llmCalls++;
        const hasTimeoutGuidance = opts.systemPrompt.includes('with timeout');
        return {
          text: hasTimeoutGuidance ? 'Using timeout 30s' : 'Running without timeout',
          toolCalls: [],
          stopReason: 'end_turn',
          usage: { inputTokens: 10, outputTokens: 5 },
          durationMs: 1,
        };
      },
    };

    const manifest = await prepareSuite(suite);
    assert.equal(manifest.arms[1].deltaCharsVsBaseline, ' with timeout'.length);

    const run1 = await runSuite(suite, 'local/qwen4-35b', 1);
    assert.equal(run1.executedCalls, 4); // 2 arms x 2 turns
    assert.equal(run1.skippedCached, 0);

    // Re-running should hit 100% cache with zero extra calls.
    const run2 = await runSuite(suite, 'local/qwen4-35b', 1);
    assert.equal(run2.executedCalls, 0);
    assert.equal(run2.skippedCached, 2);
    assert.equal(llmCalls, 4);

    // Blind pack must not leak arm IDs.
    const { blindPack, mapping } = await packSuite(suite, () => 0);
    const blindJson = JSON.stringify(blindPack);
    assert.equal(blindJson.includes('baseline'), false, 'raw.blind.json must not leak baseline arm id');
    assert.equal(blindJson.includes('cand-min'), false, 'raw.blind.json must not leak cand-min arm id');
    assert.equal(blindPack.groups.length, 1);

    const group = blindPack.groups[0];
    const winningOption = group.options.find((o) => o.turns[0].text.includes('timeout'))!;
    assert.ok(winningOption);

    // Write blind review.json and unblind.
    const review: ReviewFile = {
      inputHash: blindPack.inputHash,
      reviewer: 'unit-test',
      reviewedAt: new Date().toISOString(),
      decisions: [
        {
          groupId: group.groupId,
          winners: [winningOption.label],
          grades: Object.fromEntries(
            group.options.map((o) => [o.label, o.label === winningOption.label ? 'pass' : 'fail']),
          ),
          rationale: 'Used timeout',
        },
      ],
    };
    await fs.writeFile(path.join(rootDir, 'review.json'), JSON.stringify(review, null, 2));

    const summary = await summarizeSuite(suite);
    assert.equal(summary.armSoleWins['cand-min'], 1);
    assert.equal(summary.armSoleWins['baseline'], 0);
    assert.equal(mapping.groups[group.groupId][winningOption.label], 'cand-min');
  });

  it('rejects duplicate arm bytes during prepare', async () => {
    const rootDir = await makeTempDir('codingskills-dup-test-');
    await assert.rejects(
      () =>
        prepareSuite({
          name: 'dup',
          revision: 'v1',
          description: 'dup',
          whyNotLayer1: 'test',
          rootDir,
          limits: { maxCalls: 5, maxOutputTokens: 8192, maxTotalTokens: 10_000, timeoutMs: 10_000 },
          arms: [
            { id: 'a', label: 'a', skillBytes: 'same' },
            { id: 'b', label: 'b', skillBytes: 'same' },
          ],
          cases: [],
        }),
      /identical bytes/,
    );
  });
});
