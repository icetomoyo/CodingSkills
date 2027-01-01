// SPDX-License-Identifier: MPL-2.0
// Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
//
// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.

/**
 * Zero-dependency LLM wire client for CodingSkills evals.
 * Supports OpenAI Chat Completions and Anthropic Messages with tool calls & multi-turn replay.
 */

import type { EvalTargetSpec } from './targets.ts';

export interface EvalToolDefinition {
  readonly name: string;
  readonly description: string;
  readonly inputSchema: Record<string, unknown>;
}

export interface NormalizedToolCall {
  readonly id: string;
  readonly name: string;
  readonly input: Record<string, unknown>;
  readonly rawArguments?: string;
  readonly parseError?: string;
}

export interface ToolResultItem {
  readonly toolCallId: string;
  readonly toolName: string;
  readonly content: string;
  readonly isError?: boolean;
}

export type EvalMessage =
  | { readonly role: 'user'; readonly text: string }
  | { readonly role: 'tool_results'; readonly results: readonly ToolResultItem[] }
  | {
      readonly role: 'assistant';
      readonly text: string;
      readonly toolCalls: readonly NormalizedToolCall[];
      readonly rawAnthropicContent?: readonly unknown[];
      readonly rawReasoningContent?: string;
    };

export interface TokenUsage {
  readonly inputTokens: number;
  readonly outputTokens: number;
  readonly cacheReadTokens?: number;
  readonly cacheWriteTokens?: number;
}

export interface TurnResponse {
  readonly text: string;
  readonly thinking?: string;
  readonly toolCalls: readonly NormalizedToolCall[];
  readonly rawAnthropicContent?: readonly unknown[];
  readonly rawReasoningContent?: string;
  readonly stopReason: string | null;
  readonly usage: TokenUsage | null;
  readonly durationMs: number;
}

export interface CallOptions {
  readonly systemPrompt: string;
  readonly messages: readonly EvalMessage[];
  readonly tools: readonly EvalToolDefinition[];
  readonly maxOutputTokens: number;
  readonly timeoutMs: number;
  readonly temperature?: number;
}

function joinUrl(baseUrl: string, suffix: string): string {
  return `${baseUrl.replace(/\/+$/, '')}/${suffix.replace(/^\/+/, '')}`;
}

export function buildOpenAIRequestBody(
  spec: EvalTargetSpec,
  opts: CallOptions,
): Record<string, unknown> {
  const wireMessages: Array<Record<string, unknown>> = [
    { role: 'system', content: opts.systemPrompt },
  ];

  for (const msg of opts.messages) {
    if (msg.role === 'user') {
      wireMessages.push({ role: 'user', content: msg.text });
    } else if (msg.role === 'assistant') {
      const entry: Record<string, unknown> = {
        role: 'assistant',
        content: msg.text || null,
      };
      if (msg.rawReasoningContent !== undefined) {
        entry.reasoning_content = msg.rawReasoningContent;
      }
      if (msg.toolCalls.length > 0) {
        entry.tool_calls = msg.toolCalls.map((tc) => ({
          id: tc.id,
          type: 'function',
          function: {
            name: tc.name,
            arguments: tc.rawArguments ?? JSON.stringify(tc.input),
          },
        }));
      }
      wireMessages.push(entry);
    } else if (msg.role === 'tool_results') {
      for (const r of msg.results) {
        wireMessages.push({
          role: 'tool',
          tool_call_id: r.toolCallId,
          content: r.content,
        });
      }
    }
  }

  const body: Record<string, unknown> = {
    model: spec.model,
    messages: wireMessages,
    max_tokens: opts.maxOutputTokens,
    stream: false,
  };
  if (opts.temperature !== undefined) {
    body.temperature = opts.temperature;
  }
  if (spec.reasoningEffort) {
    body.reasoning_effort = spec.reasoningEffort;
  }
  if (opts.tools.length > 0) {
    body.tools = opts.tools.map((t) => ({
      type: 'function',
      function: {
        name: t.name,
        description: t.description,
        parameters: t.inputSchema,
      },
    }));
    body.tool_choice = 'auto';
  }
  return body;
}

export function parseOpenAIResponse(
  payload: Record<string, unknown>,
  durationMs: number,
): TurnResponse {
  const choices = Array.isArray(payload.choices) ? payload.choices : [];
  const first = (choices[0] ?? {}) as Record<string, unknown>;
  const message = (first.message ?? {}) as Record<string, unknown>;

  const text = typeof message.content === 'string' ? message.content : '';
  const reasoning =
    typeof message.reasoning_content === 'string'
      ? message.reasoning_content
      : typeof message.reasoning === 'string'
        ? message.reasoning
        : undefined;

  const rawToolCalls = Array.isArray(message.tool_calls) ? message.tool_calls : [];
  const toolCalls: NormalizedToolCall[] = rawToolCalls.map((item, idx) => {
    const rec = (item ?? {}) as Record<string, unknown>;
    const fn = (rec.function ?? {}) as Record<string, unknown>;
    const id = typeof rec.id === 'string' && rec.id ? rec.id : `call_${idx + 1}`;
    const name = typeof fn.name === 'string' ? fn.name : 'unknown_tool';
    const rawArgs = typeof fn.arguments === 'string' ? fn.arguments : JSON.stringify(fn.arguments ?? {});
    try {
      const parsed = rawArgs.trim() ? JSON.parse(rawArgs) : {};
      const input =
        parsed && typeof parsed === 'object' && !Array.isArray(parsed)
          ? (parsed as Record<string, unknown>)
          : { value: parsed };
      return { id, name, input, rawArguments: rawArgs };
    } catch (err) {
      return {
        id,
        name,
        input: {},
        rawArguments: rawArgs,
        parseError: err instanceof Error ? err.message : String(err),
      };
    }
  });

  const rawUsage = payload.usage as Record<string, unknown> | undefined;
  const usage: TokenUsage | null =
    rawUsage &&
    typeof rawUsage.prompt_tokens === 'number' &&
    typeof rawUsage.completion_tokens === 'number'
      ? {
          inputTokens: rawUsage.prompt_tokens,
          outputTokens: rawUsage.completion_tokens,
          ...(typeof (rawUsage.prompt_tokens_details as Record<string, unknown> | undefined)
            ?.cached_tokens === 'number'
            ? {
                cacheReadTokens: (rawUsage.prompt_tokens_details as Record<string, number>)
                  .cached_tokens,
              }
            : {}),
        }
      : null;

  return {
    text,
    ...(reasoning !== undefined ? { thinking: reasoning, rawReasoningContent: reasoning } : {}),
    toolCalls,
    stopReason: typeof first.finish_reason === 'string' ? first.finish_reason : null,
    usage,
    durationMs,
  };
}

export function buildAnthropicRequestBody(
  spec: EvalTargetSpec,
  opts: CallOptions,
): Record<string, unknown> {
  const wireMessages: Array<Record<string, unknown>> = [];

  for (const msg of opts.messages) {
    if (msg.role === 'user') {
      wireMessages.push({ role: 'user', content: msg.text });
    } else if (msg.role === 'assistant') {
      if (msg.rawAnthropicContent && msg.rawAnthropicContent.length > 0) {
        wireMessages.push({ role: 'assistant', content: msg.rawAnthropicContent });
      } else {
        const blocks: Array<Record<string, unknown>> = [];
        if (msg.text) {
          blocks.push({ type: 'text', text: msg.text });
        }
        for (const tc of msg.toolCalls) {
          blocks.push({
            type: 'tool_use',
            id: tc.id,
            name: tc.name,
            input: tc.input,
          });
        }
        wireMessages.push({
          role: 'assistant',
          content: blocks.length > 0 ? blocks : [{ type: 'text', text: '' }],
        });
      }
    } else if (msg.role === 'tool_results') {
      wireMessages.push({
        role: 'user',
        content: msg.results.map((r) => ({
          type: 'tool_result',
          tool_use_id: r.toolCallId,
          content: r.content,
          ...(r.isError ? { is_error: true } : {}),
        })),
      });
    }
  }

  const body: Record<string, unknown> = {
    model: spec.model,
    system: opts.systemPrompt,
    messages: wireMessages,
    max_tokens: opts.maxOutputTokens,
    stream: false,
  };
  if (opts.temperature !== undefined) {
    body.temperature = opts.temperature;
  }
  if (opts.tools.length > 0) {
    body.tools = opts.tools.map((t) => ({
      name: t.name,
      description: t.description,
      input_schema: t.inputSchema,
    }));
  }
  return body;
}

export function parseAnthropicResponse(
  payload: Record<string, unknown>,
  durationMs: number,
): TurnResponse {
  const blocks = Array.isArray(payload.content) ? payload.content : [];
  const textParts: string[] = [];
  const thinkingParts: string[] = [];
  const toolCalls: NormalizedToolCall[] = [];

  for (let i = 0; i < blocks.length; i++) {
    const b = (blocks[i] ?? {}) as Record<string, unknown>;
    if (b.type === 'text' && typeof b.text === 'string') {
      textParts.push(b.text);
    } else if (b.type === 'thinking' && typeof b.thinking === 'string') {
      thinkingParts.push(b.thinking);
    } else if (b.type === 'tool_use') {
      const id = typeof b.id === 'string' && b.id ? b.id : `toolu_${i + 1}`;
      const name = typeof b.name === 'string' ? b.name : 'unknown_tool';
      const input =
        b.input && typeof b.input === 'object' && !Array.isArray(b.input)
          ? (b.input as Record<string, unknown>)
          : {};
      toolCalls.push({ id, name, input });
    }
  }

  const rawUsage = payload.usage as Record<string, unknown> | undefined;
  let usage: TokenUsage | null = null;
  if (
    rawUsage &&
    typeof rawUsage.input_tokens === 'number' &&
    typeof rawUsage.output_tokens === 'number'
  ) {
    const cacheRead =
      typeof rawUsage.cache_read_input_tokens === 'number'
        ? rawUsage.cache_read_input_tokens
        : undefined;
    const cacheWrite =
      typeof rawUsage.cache_creation_input_tokens === 'number'
        ? rawUsage.cache_creation_input_tokens
        : undefined;
    usage = {
      // Note: Anthropic reports non-cached input_tokens separately; total input includes cache tokens.
      inputTokens: rawUsage.input_tokens + (cacheRead ?? 0) + (cacheWrite ?? 0),
      outputTokens: rawUsage.output_tokens,
      ...(cacheRead !== undefined ? { cacheReadTokens: cacheRead } : {}),
      ...(cacheWrite !== undefined ? { cacheWriteTokens: cacheWrite } : {}),
    };
  }

  return {
    text: textParts.join(''),
    ...(thinkingParts.length > 0 ? { thinking: thinkingParts.join('\n') } : {}),
    toolCalls,
    rawAnthropicContent: blocks,
    stopReason: typeof payload.stop_reason === 'string' ? payload.stop_reason : null,
    usage,
    durationMs,
  };
}

export async function callModelTurn(
  spec: EvalTargetSpec,
  opts: CallOptions,
  fetchImpl: typeof fetch = globalThis.fetch,
): Promise<TurnResponse> {
  const apiKey = process.env[spec.apiKeyEnv];
  if (!apiKey) {
    throw new Error(`Missing API key env "${spec.apiKeyEnv}" for target "${spec.alias}"`);
  }

  const started = Date.now();
  const signal = AbortSignal.timeout(opts.timeoutMs);

  const isAnthropic = spec.protocol === 'anthropic';
  const url = isAnthropic
    ? joinUrl(spec.baseUrl, 'v1/messages')
    : joinUrl(spec.baseUrl, 'chat/completions');

  const headers: Record<string, string> = isAnthropic
    ? {
        'content-type': 'application/json',
        'x-api-key': apiKey,
        'anthropic-version': '2023-06-01',
        'user-agent': 'CodingSkillsEval/1.0',
      }
    : {
        'content-type': 'application/json',
        authorization: `Bearer ${apiKey}`,
        'user-agent': 'CodingSkillsEval/1.0',
      };

  const body = isAnthropic
    ? buildAnthropicRequestBody(spec, opts)
    : buildOpenAIRequestBody(spec, opts);

  const res = await fetchImpl(url, {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
    signal,
  });

  const rawText = await res.text();
  const durationMs = Date.now() - started;

  if (!res.ok) {
    const snippet = rawText.slice(0, 400).replace(/\s+/g, ' ');
    throw new Error(`HTTP ${res.status} from ${spec.alias} (${url}): ${snippet}`);
  }

  let parsed: Record<string, unknown>;
  try {
    parsed = JSON.parse(rawText) as Record<string, unknown>;
  } catch (err) {
    throw new Error(
      `Invalid JSON response from ${spec.alias}: ${err instanceof Error ? err.message : String(err)} | body=${rawText.slice(0, 200)}`,
    );
  }

  return isAnthropic ? parseAnthropicResponse(parsed, durationMs) : parseOpenAIResponse(parsed, durationMs);
}
