// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Canonical model target registry for CodingSkills benchmarks.
 * Zero external dependencies — speaks standard OpenAI Chat Completions or Anthropic Messages.
 */

export type WireProtocol = 'openai' | 'anthropic';

export interface EvalTargetSpec {
  readonly alias: string;
  readonly provider: string;
  readonly protocol: WireProtocol;
  readonly baseUrl: string;
  readonly model: string;
  readonly apiKeyEnv: string;
  readonly tier: 'stage0-local' | 'stage1-light' | 'stage2-strong';
  /** Max concurrent in-flight requests per provider (default 1). */
  readonly providerConcurrencyLimit?: number;
  /** Concurrency lane scope: 'provider' (default) or 'model' (e.g. ark-coding allows 3 distinct models). */
  readonly concurrencyScope?: 'provider' | 'model';
  /** Optional reasoning effort hint for OpenAI-compatible reasoning endpoints. */
  readonly reasoningEffort?: 'low' | 'medium' | 'high';
}

const LOCAL_BASE_URL = process.env.EVAL_LOCAL_BASE_URL || 'http://10.10.20.246:8078/v1';
const LOCAL_MODEL = process.env.EVAL_LOCAL_MODEL || 'qwen4-35b-a3b';

export const EVAL_TARGETS: Readonly<Record<string, EvalTargetSpec>> = Object.freeze({
  'local/qwen4-35b': {
    alias: 'local/qwen4-35b',
    provider: 'local-tokenhub',
    protocol: 'openai',
    baseUrl: LOCAL_BASE_URL,
    model: LOCAL_MODEL,
    apiKeyEnv: 'HAIZHI_TOKENHUB_API_KEY',
    tier: 'stage0-local',
    reasoningEffort: 'low',
  },
  'zhipu/glm53flash': {
    alias: 'zhipu/glm53flash',
    provider: 'zhipu-coding',
    protocol: 'anthropic',
    baseUrl: 'https://open.bigmodel.cn/api/anthropic',
    model: 'glm-5.3-flash',
    apiKeyEnv: 'ZHIPU_CODING_API_KEY',
    tier: 'stage1-light',
  },
  'mmx/m31flash': {
    alias: 'mmx/m31flash',
    provider: 'minimax-coding',
    protocol: 'anthropic',
    baseUrl: 'https://api.minimax.cn/anthropic',
    model: 'MiniMax-M3.1-Flash',
    apiKeyEnv: 'MINIMAX_CODING_API_KEY',
    tier: 'stage1-light',
  },
  'kimi': {
    alias: 'kimi',
    provider: 'kimi-code',
    protocol: 'anthropic',
    baseUrl: 'https://api.kimi.com/coding',
    model: 'kimi-for-coding',
    apiKeyEnv: 'KIMI_CODE_API_KEY',
    tier: 'stage1-light',
  },
  'ark/v4flash': {
    alias: 'ark/v4flash',
    provider: 'ark-coding',
    protocol: 'anthropic',
    baseUrl: 'https://ark.cn-beijing.volces.com/api/coding',
    model: 'deepseek-v4-flash',
    apiKeyEnv: 'ARK_CODING_API_KEY',
    tier: 'stage1-light',
    providerConcurrencyLimit: 3,
    concurrencyScope: 'model',
  },
  'zhipu/glm54': {
    alias: 'zhipu/glm54',
    provider: 'zhipu-coding',
    protocol: 'anthropic',
    baseUrl: 'https://open.bigmodel.cn/api/anthropic',
    model: 'glm-5.4',
    apiKeyEnv: 'ZHIPU_CODING_API_KEY',
    tier: 'stage2-strong',
  },
  'mmx/m4': {
    alias: 'mmx/m4',
    provider: 'minimax-coding',
    protocol: 'anthropic',
    baseUrl: 'https://api.minimax.cn/anthropic',
    model: 'MiniMax-M4',
    apiKeyEnv: 'MINIMAX_CODING_API_KEY',
    tier: 'stage2-strong',
  },
  'ds/flash': {
    alias: 'ds/flash',
    provider: 'deepseek',
    protocol: 'anthropic',
    baseUrl: 'https://api.deepseek.com/anthropic',
    model: 'deepseek-flash',
    apiKeyEnv: 'DEEPSEEK_API_KEY',
    tier: 'stage2-strong',
  },
  'ark/v4pro': {
    alias: 'ark/v4pro',
    provider: 'ark-coding',
    protocol: 'anthropic',
    baseUrl: 'https://ark.cn-beijing.volces.com/api/coding',
    model: 'deepseek-v4-pro',
    apiKeyEnv: 'ARK_CODING_API_KEY',
    tier: 'stage2-strong',
    providerConcurrencyLimit: 3,
    concurrencyScope: 'model',
  },
  'kimi/k31pro': {
    alias: 'kimi/k31pro',
    provider: 'kimi-code',
    protocol: 'anthropic',
    baseUrl: 'https://api.kimi.com/coding',
    model: 'k3.1-pro',
    apiKeyEnv: 'KIMI_CODE_API_KEY',
    tier: 'stage2-strong',
  },
});

export function resolveTarget(alias: string): EvalTargetSpec {
  const spec = EVAL_TARGETS[alias];
  if (!spec) {
    throw new Error(
      `Unknown target alias "${alias}". Known aliases: ${Object.keys(EVAL_TARGETS).join(', ')}`,
    );
  }
  return spec;
}

export function resolveTargetList(csv: string): EvalTargetSpec[] {
  const names = csv
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean);
  if (names.length === 0) {
    throw new Error('At least one target alias is required.');
  }
  return names.map(resolveTarget);
}

export interface ConcurrencyPolicy {
  readonly provider: string;
  readonly lane: string;
  readonly providerLimit: number;
}

export function getConcurrencyPolicy(spec: EvalTargetSpec): ConcurrencyPolicy {
  const lane =
    spec.concurrencyScope === 'model' ? `${spec.provider}/${spec.model}` : spec.provider;
  return {
    provider: spec.provider,
    lane,
    providerLimit: spec.providerConcurrencyLimit ?? 1,
  };
}
