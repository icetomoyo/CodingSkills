// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Generic standalone eval runner for CodingSkills benchmarks.
 * Implements the 4-step workflow from benchmark/EVAL_GUIDELINES.md:
 *   prepare -> run <targets> [runs] -> pack -> summary
 */

import { createHash, randomInt } from 'node:crypto';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {
  callModelTurn,
  type EvalMessage,
  type EvalToolDefinition,
  type NormalizedToolCall,
  type TokenUsage,
  type TurnResponse,
} from './client.ts';
import {
  getConcurrencyPolicy,
  resolveTargetList,
  type EvalTargetSpec,
} from './targets.ts';

export type CaseKind = 'lift' | 'guardrail';

export interface EvalLimits {
  readonly maxCalls: number;
  readonly maxOutputTokens: number;
  readonly maxTotalTokens: number;
  readonly timeoutMs: number;
}

export interface EvalArm {
  readonly id: string;
  readonly label: string;
  readonly skillBytes: string;
  /** Optional extra context bytes keyed by name (e.g. referenced skills). */
  readonly extraFiles?: Readonly<Record<string, string>>;
}

export interface EvalTurnRecord {
  readonly turnIndex: number;
  readonly text: string;
  readonly thinking?: string;
  readonly toolCalls: readonly NormalizedToolCall[];
  readonly stopReason: string | null;
  readonly usage: TokenUsage | null;
  readonly durationMs: number;
  readonly injectedNextMessages?: readonly EvalMessage[];
}

export interface EvalCaseDefinition {
  readonly id: string;
  readonly kind: CaseKind;
  readonly layer: 2 | 3;
  readonly maxTurns: 1 | 2 | 3;
  readonly summary: string;
  readonly rubric: string;
  readonly tools: readonly EvalToolDefinition[];
  readonly buildSystemPrompt: (arm: EvalArm) => string;
  readonly initialMessages: readonly EvalMessage[];
  /**
   * Optional Layer 3 deterministic choreographer.
   * Given the assistant's turn response, returns the next message(s) to inject
   * (typically `tool_results` or a follow-up `user` message), or `null` to stop.
   */
  readonly nextTurn?: (
    turnIndex: number,
    response: TurnResponse,
    priorTurns: readonly EvalTurnRecord[],
  ) => readonly EvalMessage[] | null;
  /**
   * Optional deterministic mechanical metrics computed from recorded turns.
   * Values should be booleans or numbers (never used as sole ship gate; diagnostic only).
   */
  readonly evaluateMetrics: (
    turns: readonly EvalTurnRecord[],
  ) => Readonly<Record<string, boolean | number | string>>;
}

export interface EvalSuiteConfig {
  readonly name: string;
  readonly revision: string;
  readonly description: string;
  readonly whyNotLayer1: string;
  readonly limits: EvalLimits;
  readonly arms: readonly EvalArm[];
  readonly cases: readonly EvalCaseDefinition[];
  /** Optional override for output root (defaults to os.tmpdir()/codingskills-eval-dumps/<name>/<rev>). */
  readonly rootDir?: string;
  /** Optional override for model call (used by Layer 1 tests). */
  readonly callTurnImpl?: typeof callModelTurn;
}

export interface CellRecord {
  readonly target: string;
  readonly model: string;
  readonly provider: string;
  readonly caseId: string;
  readonly caseKind: CaseKind;
  readonly armId: string;
  readonly runIndex: number;
  readonly timestamp: string;
  readonly fixtureHash: string;
  readonly turns: readonly EvalTurnRecord[];
  readonly metrics: Readonly<Record<string, boolean | number | string>>;
  readonly totalUsage: TokenUsage | null;
  readonly error?: string;
}

export interface FixtureManifest {
  readonly evalName: string;
  readonly revision: string;
  readonly createdAt: string;
  readonly description: string;
  readonly whyNotLayer1: string;
  readonly limits: EvalLimits;
  readonly fixtureHash: string;
  readonly arms: readonly {
    readonly id: string;
    readonly label: string;
    readonly sha256: string;
    readonly chars: number;
    readonly deltaCharsVsBaseline: number;
  }[];
  readonly cases: readonly {
    readonly id: string;
    readonly kind: CaseKind;
    readonly layer: 2 | 3;
    readonly maxTurns: number;
    readonly summary: string;
    readonly rubric: string;
  }[];
}

export interface BlindOption {
  readonly label: string;
  readonly turns: readonly {
    readonly turnIndex: number;
    readonly text: string;
    readonly toolCalls: readonly NormalizedToolCall[];
    readonly injectedNextSummary?: string;
  }[];
  readonly metrics: Readonly<Record<string, boolean | number | string>>;
  readonly error?: string;
}

export interface BlindGroup {
  readonly groupId: string;
  readonly target: string;
  readonly caseId: string;
  readonly caseKind: CaseKind;
  readonly runIndex: number;
  readonly summary: string;
  readonly rubric: string;
  readonly options: readonly BlindOption[];
}

export interface BlindPack {
  readonly evalName: string;
  readonly revision: string;
  readonly fixtureHash: string;
  readonly inputHash: string;
  readonly createdAt: string;
  readonly groups: readonly BlindGroup[];
}

export interface BlindMapping {
  readonly evalName: string;
  readonly revision: string;
  readonly fixtureHash: string;
  readonly inputHash: string;
  readonly createdAt: string;
  readonly groups: Readonly<Record<string, Readonly<Record<string, string>>>>;
}

export interface ReviewDecision {
  readonly groupId: string;
  /** Best label(s), e.g. ["A"] or ["A", "B"] for tie, or ["NONE"] if all failed. */
  readonly winners: readonly string[];
  /** Optional per-label pass/fail assessment: "pass" | "partial" | "fail". */
  readonly grades?: Readonly<Record<string, 'pass' | 'partial' | 'fail'>>;
  readonly rationale: string;
}

export interface ReviewFile {
  readonly inputHash: string;
  readonly reviewer: string;
  readonly reviewedAt: string;
  readonly recommendation?: 'recommend-ship' | 'recommend-iterate' | 'recommend-revert' | 'eval-invalid';
  readonly notes?: string;
  readonly decisions: readonly ReviewDecision[];
}

export function sha256(text: string): string {
  return createHash('sha256').update(text, 'utf8').digest('hex');
}

export function getEvalRoot(config: Pick<EvalSuiteConfig, 'name' | 'revision' | 'rootDir'>): string {
  return (
    config.rootDir ??
    path.join(os.tmpdir(), 'codingskills-eval-dumps', config.name, config.revision)
  );
}

function safeSegment(value: string): string {
  return value.replace(/[^a-zA-Z0-9._-]+/g, '__');
}

function cellPath(root: string, target: string, caseId: string, armId: string, runIndex: number): string {
  return path.join(root, 'runs', safeSegment(target), safeSegment(caseId), safeSegment(armId), `run-${runIndex}.json`);
}

function sumUsage(turns: readonly EvalTurnRecord[]): TokenUsage | null {
  let hasAny = false;
  let inputTokens = 0;
  let outputTokens = 0;
  let cacheReadTokens = 0;
  let cacheWriteTokens = 0;
  let hasCacheRead = false;
  let hasCacheWrite = false;

  for (const t of turns) {
    if (!t.usage) continue;
    hasAny = true;
    inputTokens += t.usage.inputTokens;
    outputTokens += t.usage.outputTokens;
    if (t.usage.cacheReadTokens !== undefined) {
      hasCacheRead = true;
      cacheReadTokens += t.usage.cacheReadTokens;
    }
    if (t.usage.cacheWriteTokens !== undefined) {
      hasCacheWrite = true;
      cacheWriteTokens += t.usage.cacheWriteTokens;
    }
  }

  if (!hasAny) return null;
  return {
    inputTokens,
    outputTokens,
    ...(hasCacheRead ? { cacheReadTokens } : {}),
    ...(hasCacheWrite ? { cacheWriteTokens } : {}),
  };
}

export function buildFixtureManifest(config: EvalSuiteConfig): FixtureManifest {
  if (config.limits.maxOutputTokens < 8192) {
    throw new Error(
      `EVAL_GUIDELINES violation: maxOutputTokens must be >= 8192 (got ${config.limits.maxOutputTokens})`,
    );
  }
  if (config.arms.length < 2) {
    throw new Error('At least 2 arms are required for comparison.');
  }
  for (const c of config.cases) {
    if (c.maxTurns > 3 || c.maxTurns < 1) {
      throw new Error(`Case "${c.id}" maxTurns must be 1..3 (got ${c.maxTurns}).`);
    }
  }

  const baselineChars = config.arms[0].skillBytes.length;
  const seenHashes = new Map<string, string>();
  const armManifest = config.arms.map((arm) => {
    const hash = sha256(
      JSON.stringify({ skillBytes: arm.skillBytes, extraFiles: arm.extraFiles ?? {} }),
    );
    const dup = seenHashes.get(hash);
    if (dup) {
      throw new Error(`Arm "${arm.id}" has identical bytes to arm "${dup}" (sha256=${hash}).`);
    }
    seenHashes.set(hash, arm.id);
    return {
      id: arm.id,
      label: arm.label,
      sha256: hash,
      chars: arm.skillBytes.length,
      deltaCharsVsBaseline: arm.skillBytes.length - baselineChars,
    };
  });

  const caseManifest = config.cases.map((c) => ({
    id: c.id,
    kind: c.kind,
    layer: c.layer,
    maxTurns: c.maxTurns,
    summary: c.summary,
    rubric: c.rubric,
  }));

  const fixtureHash = sha256(JSON.stringify({ arms: armManifest, cases: caseManifest }));

  return {
    evalName: config.name,
    revision: config.revision,
    createdAt: new Date().toISOString(),
    description: config.description,
    whyNotLayer1: config.whyNotLayer1,
    limits: config.limits,
    fixtureHash,
    arms: armManifest,
    cases: caseManifest,
  };
}

export async function prepareSuite(config: EvalSuiteConfig): Promise<FixtureManifest> {
  const manifest = buildFixtureManifest(config);
  const root = getEvalRoot(config);
  await fs.mkdir(root, { recursive: true });
  await fs.writeFile(
    path.join(root, 'fixture.json'),
    JSON.stringify(manifest, null, 2) + '\n',
    'utf8',
  );
  return manifest;
}

export interface ConcurrencyTask<T> {
  readonly target: EvalTargetSpec;
  readonly run: () => Promise<T>;
}

/**
 * Bounded scheduler respecting both provider-level limits (default 1, ark-coding 3)
 * and per-lane serialization (1 in-flight per lane).
 */
export async function runWithProviderConcurrency<T>(
  tasks: readonly ConcurrencyTask<T>[],
): Promise<T[]> {
  const results = new Array<T>(tasks.length);
  const pending = tasks.map((task, index) => ({
    index,
    task,
    policy: getConcurrencyPolicy(task.target),
  }));

  const providerInFlight = new Map<string, number>();
  const laneInFlight = new Set<string>();

  return new Promise<T[]>((resolve, reject) => {
    let completed = 0;
    let failed = false;

    const launchAvailable = () => {
      if (failed) return;
      if (completed === tasks.length) {
        resolve(results);
        return;
      }

      for (let i = 0; i < pending.length; ) {
        const item = pending[i];
        const pCount = providerInFlight.get(item.policy.provider) ?? 0;
        const canStart =
          pCount < item.policy.providerLimit && !laneInFlight.has(item.policy.lane);

        if (!canStart) {
          i++;
          continue;
        }

        pending.splice(i, 1);
        providerInFlight.set(item.policy.provider, pCount + 1);
        laneInFlight.add(item.policy.lane);

        item.task
          .run()
          .then((res) => {
            results[item.index] = res;
            completed++;
            providerInFlight.set(
              item.policy.provider,
              (providerInFlight.get(item.policy.provider) ?? 1) - 1,
            );
            laneInFlight.delete(item.policy.lane);
            launchAvailable();
          })
          .catch((err) => {
            failed = true;
            reject(err);
          });
      }
    };

    launchAvailable();
  });
}

async function readJsonIfExists<T>(filePath: string): Promise<T | null> {
  try {
    const raw = await fs.readFile(filePath, 'utf8');
    return JSON.parse(raw) as T;
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code === 'ENOENT') return null;
    throw err;
  }
}

export async function runSuite(
  config: EvalSuiteConfig,
  targetsCsv: string,
  runsPerArm: number,
): Promise<{ executedCalls: number; skippedCached: number; budgetStopped: boolean; records: CellRecord[] }> {
  if (!Number.isInteger(runsPerArm) || runsPerArm < 1) {
    throw new Error(`runs must be a positive integer (got ${runsPerArm})`);
  }

  const root = getEvalRoot(config);
  const manifest = await readJsonIfExists<FixtureManifest>(path.join(root, 'fixture.json'));
  const expected = buildFixtureManifest(config);
  if (!manifest) {
    throw new Error(`Missing fixture.json at ${root}. Run "prepare" first.`);
  }
  if (manifest.fixtureHash !== expected.fixtureHash) {
    throw new Error(
      `Fixture hash drift detected (disk=${manifest.fixtureHash.slice(0, 10)}, current=${expected.fixtureHash.slice(0, 10)}). Bump REVISION or re-run "prepare".`,
    );
  }

  const targets = resolveTargetList(targetsCsv);
  const callTurn = config.callTurnImpl ?? callModelTurn;

  let callsMade = 0;
  let totalTokens = 0;
  let skippedCached = 0;
  let budgetStopped = false;

  const jobs: Array<{
    target: EvalTargetSpec;
    evalCase: EvalCaseDefinition;
    arm: EvalArm;
    runIndex: number;
    filePath: string;
  }> = [];

  for (const target of targets) {
    for (const evalCase of config.cases) {
      for (const arm of config.arms) {
        for (let runIndex = 0; runIndex < runsPerArm; runIndex++) {
          jobs.push({
            target,
            evalCase,
            arm,
            runIndex,
            filePath: cellPath(root, target.alias, evalCase.id, arm.id, runIndex),
          });
        }
      }
    }
  }

  const tasks: ConcurrencyTask<CellRecord | null>[] = jobs.map((job) => ({
    target: job.target,
    run: async () => {
      const cached = await readJsonIfExists<CellRecord>(job.filePath);
      if (cached && cached.fixtureHash === manifest.fixtureHash && !cached.error) {
        skippedCached++;
        return cached;
      }

      if (callsMade >= config.limits.maxCalls || totalTokens >= config.limits.maxTotalTokens) {
        budgetStopped = true;
        return null;
      }

      const systemPrompt = job.evalCase.buildSystemPrompt(job.arm);
      const history: EvalMessage[] = [...job.evalCase.initialMessages];
      const turns: EvalTurnRecord[] = [];
      let errorMsg: string | undefined;

      try {
        for (let turnIndex = 0; turnIndex < job.evalCase.maxTurns; turnIndex++) {
          if (callsMade >= config.limits.maxCalls || totalTokens >= config.limits.maxTotalTokens) {
            budgetStopped = true;
            errorMsg = 'BUDGET_EXCEEDED';
            break;
          }
          callsMade++;
          const response = await callTurn(job.target, {
            systemPrompt,
            messages: history,
            tools: job.evalCase.tools,
            maxOutputTokens: config.limits.maxOutputTokens,
            timeoutMs: config.limits.timeoutMs,
          });
          if (response.usage) {
            totalTokens += response.usage.inputTokens + response.usage.outputTokens;
          }

          history.push({
            role: 'assistant',
            text: response.text,
            toolCalls: response.toolCalls,
            rawAnthropicContent: response.rawAnthropicContent,
            rawReasoningContent: response.rawReasoningContent,
          });

          const turnRecord: EvalTurnRecord = {
            turnIndex,
            text: response.text,
            ...(response.thinking ? { thinking: response.thinking } : {}),
            toolCalls: response.toolCalls,
            stopReason: response.stopReason,
            usage: response.usage,
            durationMs: response.durationMs,
          };

          if (turnIndex + 1 < job.evalCase.maxTurns && job.evalCase.nextTurn) {
            const nextMsgs = job.evalCase.nextTurn(turnIndex, response, turns);
            if (nextMsgs && nextMsgs.length > 0) {
              turns.push({ ...turnRecord, injectedNextMessages: nextMsgs });
              history.push(...nextMsgs);
              continue;
            }
          }

          turns.push(turnRecord);
          break;
        }
      } catch (err) {
        errorMsg = err instanceof Error ? err.message : String(err);
      }

      const record: CellRecord = {
        target: job.target.alias,
        model: job.target.model,
        provider: job.target.provider,
        caseId: job.evalCase.id,
        caseKind: job.evalCase.kind,
        armId: job.arm.id,
        runIndex: job.runIndex,
        timestamp: new Date().toISOString(),
        fixtureHash: manifest.fixtureHash,
        turns,
        metrics: errorMsg ? {} : job.evalCase.evaluateMetrics(turns),
        totalUsage: sumUsage(turns),
        ...(errorMsg ? { error: errorMsg } : {}),
      };

      await fs.mkdir(path.dirname(job.filePath), { recursive: true });
      await fs.writeFile(job.filePath, JSON.stringify(record, null, 2) + '\n', 'utf8');
      const status = errorMsg ? `ERR(${errorMsg.slice(0, 60)})` : `OK(${turns.length}t)`;
      console.log(
        `  [${job.target.alias}] ${job.evalCase.id} | ${job.arm.id} #${job.runIndex} -> ${status}`,
      );
      return record;
    },
  }));

  const rawResults = await runWithProviderConcurrency(tasks);
  const records = rawResults.filter((r): r is CellRecord => r !== null);
  return { executedCalls: callsMade, skippedCached, budgetStopped, records };
}

async function collectAllCellRecords(root: string): Promise<CellRecord[]> {
  const runsDir = path.join(root, 'runs');
  const records: CellRecord[] = [];

  async function walk(dir: string): Promise<void> {
    let entries;
    try {
      entries = await fs.readdir(dir, { withFileTypes: true });
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return;
      throw err;
    }
    for (const ent of entries) {
      const full = path.join(dir, ent.name);
      if (ent.isDirectory()) {
        await walk(full);
      } else if (ent.isFile() && ent.name.endsWith('.json')) {
        const raw = await fs.readFile(full, 'utf8');
        records.push(JSON.parse(raw) as CellRecord);
      }
    }
  }

  await walk(runsDir);
  return records;
}

function summarizeInjected(msgs?: readonly EvalMessage[]): string | undefined {
  if (!msgs || msgs.length === 0) return undefined;
  return msgs
    .map((m) => {
      if (m.role === 'user') return `[user] ${m.text}`;
      if (m.role === 'tool_results') {
        return m.results
          .map((r) => `[tool_result:${r.toolName}${r.isError ? ':ERR' : ''}] ${r.content}`)
          .join('\n');
      }
      return '';
    })
    .filter(Boolean)
    .join('\n');
}

function shuffleWithRng<T>(items: readonly T[], randInt: (max: number) => number): T[] {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = randInt(i + 1);
    const tmp = copy[i];
    copy[i] = copy[j];
    copy[j] = tmp;
  }
  return copy;
}

export async function packSuite(
  config: EvalSuiteConfig,
  randInt: (max: number) => number = (max) => randomInt(0, max),
): Promise<{ blindPack: BlindPack; mapping: BlindMapping; incompleteGroups: number }> {
  const root = getEvalRoot(config);
  const manifest = await readJsonIfExists<FixtureManifest>(path.join(root, 'fixture.json'));
  if (!manifest) {
    throw new Error(`Missing fixture.json at ${root}. Run "prepare" first.`);
  }

  const allRecords = await collectAllCellRecords(root);
  const validRecords = allRecords.filter((r) => r.fixtureHash === manifest.fixtureHash);

  const grouped = new Map<string, CellRecord[]>();
  for (const rec of validRecords) {
    const key = `${rec.target}::${rec.caseId}::${rec.runIndex}`;
    const list = grouped.get(key) ?? [];
    list.push(rec);
    grouped.set(key, list);
  }

  const caseById = new Map(config.cases.map((c) => [c.id, c]));
  const expectedArmIds = new Set(config.arms.map((a) => a.id));
  const labels = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';

  const blindGroups: BlindGroup[] = [];
  const mappingGroups: Record<string, Record<string, string>> = {};
  let incompleteGroups = 0;

  const sortedKeys = [...grouped.keys()].sort();
  for (const key of sortedKeys) {
    const recs = grouped.get(key)!;
    const armIdsPresent = new Set(recs.map((r) => r.armId));
    if (armIdsPresent.size !== expectedArmIds.size) {
      incompleteGroups++;
      continue;
    }

    const first = recs[0];
    const evalCase = caseById.get(first.caseId);
    if (!evalCase) continue;

    const shuffled = shuffleWithRng(recs, randInt);
    const labelMap: Record<string, string> = {};
    const options: BlindOption[] = shuffled.map((rec, idx) => {
      const label = labels[idx] ?? `OPT${idx + 1}`;
      labelMap[label] = rec.armId;
      return {
        label,
        turns: rec.turns.map((t) => ({
          turnIndex: t.turnIndex,
          text: t.text,
          toolCalls: t.toolCalls,
          ...(t.injectedNextMessages
            ? { injectedNextSummary: summarizeInjected(t.injectedNextMessages) }
            : {}),
        })),
        metrics: rec.metrics,
        ...(rec.error ? { error: rec.error } : {}),
      };
    });

    const groupId = `${first.target}__${first.caseId}__r${first.runIndex}`;
    mappingGroups[groupId] = labelMap;
    blindGroups.push({
      groupId,
      target: first.target,
      caseId: first.caseId,
      caseKind: evalCase.kind,
      runIndex: first.runIndex,
      summary: evalCase.summary,
      rubric: evalCase.rubric,
      options,
    });
  }

  const inputHash = sha256(JSON.stringify(blindGroups));
  const createdAt = new Date().toISOString();

  const blindPack: BlindPack = {
    evalName: config.name,
    revision: config.revision,
    fixtureHash: manifest.fixtureHash,
    inputHash,
    createdAt,
    groups: blindGroups,
  };
  const mapping: BlindMapping = {
    evalName: config.name,
    revision: config.revision,
    fixtureHash: manifest.fixtureHash,
    inputHash,
    createdAt,
    groups: mappingGroups,
  };

  await fs.writeFile(
    path.join(root, 'raw.blind.json'),
    JSON.stringify(blindPack, null, 2) + '\n',
    'utf8',
  );
  await fs.writeFile(
    path.join(root, 'raw.mapping.json'),
    JSON.stringify(mapping, null, 2) + '\n',
    'utf8',
  );

  const reviewTemplate: ReviewFile = {
    inputHash,
    reviewer: 'main-session',
    reviewedAt: '<ISO-8601>',
    recommendation: 'recommend-iterate',
    notes: 'Fill after reading ONLY raw.blind.json, then save as review.json.',
    decisions: blindGroups.map((g) => ({
      groupId: g.groupId,
      winners: [],
      grades: Object.fromEntries(g.options.map((o) => [o.label, 'pass'])),
      rationale: '',
    })),
  };
  await fs.writeFile(
    path.join(root, 'review.template.json'),
    JSON.stringify(reviewTemplate, null, 2) + '\n',
    'utf8',
  );

  return { blindPack, mapping, incompleteGroups };
}

export interface UnblindSummary {
  readonly inputHash: string;
  readonly totalGroups: number;
  readonly armWins: Readonly<Record<string, number>>;
  readonly armSoleWins: Readonly<Record<string, number>>;
  readonly armGrades: Readonly<Record<string, { pass: number; partial: number; fail: number }>>;
  readonly perModelArmWins: Readonly<Record<string, Readonly<Record<string, number>>>>;
  readonly perCaseArmWins: Readonly<Record<string, Readonly<Record<string, number>>>>;
}

export async function summarizeSuite(config: EvalSuiteConfig): Promise<UnblindSummary> {
  const root = getEvalRoot(config);
  const mapping = await readJsonIfExists<BlindMapping>(path.join(root, 'raw.mapping.json'));
  if (!mapping) {
    throw new Error(`Missing raw.mapping.json at ${root}. Run "pack" first.`);
  }
  const review = await readJsonIfExists<ReviewFile>(path.join(root, 'review.json'));
  if (!review) {
    throw new Error(
      `Missing review.json at ${root}. Blind-review raw.blind.json and save review.json before unblinding.`,
    );
  }
  if (review.inputHash !== mapping.inputHash) {
    throw new Error(
      `review.json inputHash (${review.inputHash}) does not match raw.mapping.json (${mapping.inputHash}). Re-review latest raw.blind.json.`,
    );
  }

  const armWins: Record<string, number> = {};
  const armSoleWins: Record<string, number> = {};
  const armGrades: Record<string, { pass: number; partial: number; fail: number }> = {};
  const perModelArmWins: Record<string, Record<string, number>> = {};
  const perCaseArmWins: Record<string, Record<string, number>> = {};

  for (const arm of config.arms) {
    armWins[arm.id] = 0;
    armSoleWins[arm.id] = 0;
    armGrades[arm.id] = { pass: 0, partial: 0, fail: 0 };
  }

  const decisionByGroup = new Map(review.decisions.map((d) => [d.groupId, d]));
  const groupIds = Object.keys(mapping.groups);

  for (const groupId of groupIds) {
    const decision = decisionByGroup.get(groupId);
    if (!decision) {
      throw new Error(`review.json is missing decision for group "${groupId}".`);
    }
    const labelToArm = mapping.groups[groupId];
    const [target, caseId] = groupId.split('__');
    perModelArmWins[target] ??= Object.fromEntries(config.arms.map((a) => [a.id, 0]));
    perCaseArmWins[caseId] ??= Object.fromEntries(config.arms.map((a) => [a.id, 0]));

    const validWinnerArms = decision.winners
      .filter((w) => w !== 'NONE')
      .map((w) => {
        const armId = labelToArm[w];
        if (!armId) {
          throw new Error(`Invalid winner label "${w}" in group "${groupId}".`);
        }
        return armId;
      });

    for (const armId of validWinnerArms) {
      armWins[armId] = (armWins[armId] ?? 0) + 1;
      perModelArmWins[target][armId] = (perModelArmWins[target][armId] ?? 0) + 1;
      perCaseArmWins[caseId][armId] = (perCaseArmWins[caseId][armId] ?? 0) + 1;
    }
    if (validWinnerArms.length === 1) {
      armSoleWins[validWinnerArms[0]] = (armSoleWins[validWinnerArms[0]] ?? 0) + 1;
    }

    if (decision.grades) {
      for (const [label, grade] of Object.entries(decision.grades)) {
        const armId = labelToArm[label];
        if (armId && armGrades[armId]) {
          armGrades[armId][grade]++;
        }
      }
    }
  }

  return {
    inputHash: mapping.inputHash,
    totalGroups: groupIds.length,
    armWins,
    armSoleWins,
    armGrades,
    perModelArmWins,
    perCaseArmWins,
  };
}

export async function runEvalCli(config: EvalSuiteConfig, argv: readonly string[]): Promise<void> {
  const [cmd, arg1, arg2] = argv;
  const root = getEvalRoot(config);

  if (cmd === 'prepare') {
    const manifest = await prepareSuite(config);
    console.log(`Prepared ${manifest.evalName} (${manifest.revision})`);
    console.log(`  Root:        ${root}`);
    console.log(`  FixtureHash: ${manifest.fixtureHash.slice(0, 12)}`);
    console.log(`  Limits:      maxCalls=${manifest.limits.maxCalls}, maxOut=${manifest.limits.maxOutputTokens}, timeout=${manifest.limits.timeoutMs}ms`);
    console.log('  Arms:');
    for (const a of manifest.arms) {
      const sign = a.deltaCharsVsBaseline >= 0 ? '+' : '';
      console.log(
        `    - ${a.id.padEnd(14)} ${String(a.chars).padStart(5)} chars (${sign}${a.deltaCharsVsBaseline}) sha256=${a.sha256.slice(0, 10)} | ${a.label}`,
      );
    }
    console.log(`  Cases (${manifest.cases.length}):`);
    for (const c of manifest.cases) {
      console.log(`    - ${c.id} [${c.kind}, L${c.layer}, <=${c.maxTurns}t] ${c.summary}`);
    }
    return;
  }

  if (cmd === 'run') {
    if (!arg1) {
      throw new Error('Usage: run <target1,target2,...> [runsPerArm=2]');
    }
    const runs = arg2 ? Number(arg2) : 2;
    console.log(`Running ${config.name} (${config.revision}) on [${arg1}] x ${runs} runs...`);
    const res = await runSuite(config, arg1, runs);
    const errors = res.records.filter((r) => r.error);
    console.log(
      `\nDone: executedCalls=${res.executedCalls}, skippedCached=${res.skippedCached}, errors=${errors.length}, budgetStopped=${res.budgetStopped}`,
    );

    // Concise mechanical diagnostics per arm x case
    console.log('\nMechanical diagnostics (auxiliary only — do not ship without blind review):');
    const byArmCase = new Map<string, CellRecord[]>();
    for (const r of res.records) {
      if (r.error) continue;
      const k = `${r.caseId} | ${r.armId}`;
      const list = byArmCase.get(k) ?? [];
      list.push(r);
      byArmCase.set(k, list);
    }
    for (const [k, recs] of [...byArmCase.entries()].sort()) {
      const metricKeys = Object.keys(recs[0]?.metrics ?? {});
      const summary = metricKeys
        .map((mk) => {
          const vals = recs.map((r) => r.metrics[mk]);
          if (vals.every((v) => typeof v === 'boolean')) {
            const trues = vals.filter(Boolean).length;
            return `${mk}=${trues}/${vals.length}`;
          }
          if (vals.every((v) => typeof v === 'number')) {
            const avg = (vals as number[]).reduce((a, b) => a + b, 0) / vals.length;
            return `${mk}=${avg.toFixed(1)}`;
          }
          return `${mk}=${vals.join(',')}`;
        })
        .join('  ');
      console.log(`  ${k.padEnd(42)} ${summary}`);
    }
    if (errors.length > 0) {
      console.log('\nData gaps / errors:');
      for (const e of errors) {
        console.log(`  - [${e.target}] ${e.caseId} | ${e.armId} #${e.runIndex}: ${e.error}`);
      }
    }
    return;
  }

  if (cmd === 'pack') {
    const { blindPack, incompleteGroups } = await packSuite(config);
    console.log(`Packed ${blindPack.groups.length} blind groups (incomplete skipped: ${incompleteGroups})`);
    console.log(`  Blind file:      ${path.join(root, 'raw.blind.json')}`);
    console.log(`  Review template: ${path.join(root, 'review.template.json')}`);
    console.log(`  InputHash:       ${blindPack.inputHash}`);
    console.log('Next: read ONLY raw.blind.json, write review.json, then run "summary".');
    return;
  }

  if (cmd === 'summary') {
    const sum = await summarizeSuite(config);
    console.log(`Unblinded summary (${config.name} / ${config.revision}, groups=${sum.totalGroups})`);
    console.log('\nOverall arm wins (incl. ties) / sole wins / grades:');
    for (const arm of config.arms) {
      const g = sum.armGrades[arm.id];
      console.log(
        `  - ${arm.id.padEnd(14)} wins=${sum.armWins[arm.id]}  sole=${sum.armSoleWins[arm.id]}  pass=${g.pass} partial=${g.partial} fail=${g.fail}`,
      );
    }
    console.log('\nBy model:');
    for (const [model, map] of Object.entries(sum.perModelArmWins)) {
      console.log(`  ${model.padEnd(20)} ${JSON.stringify(map)}`);
    }
    console.log('\nBy case:');
    for (const [cid, map] of Object.entries(sum.perCaseArmWins)) {
      console.log(`  ${cid.padEnd(32)} ${JSON.stringify(map)}`);
    }
    return;
  }

  console.error('Usage: node benchmark/<eval>.eval.ts <prepare | run <targets> [runs] | pack | summary>');
  process.exitCode = 1;
}
