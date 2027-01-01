# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Unified action dispatcher with validation, fallback, circuit breaker, and cooldowns."""

from __future__ import annotations

import math
import time
from typing import Any, Dict, List, Optional, Tuple

from . import backends, state
from .core import (
    BAD_INPUT,
    FINAL_CODES,
    NEED_SETUP,
    RATE_LIMITED,
    TIMEOUT,
    UPSTREAM_BROKEN,
    Action,
    Channel,
    FetchError,
    classify_exception,
    make_envelope,
)

DEFAULT_TIMEOUT = 25.0
BACKEND_PAUSE_SECONDS = {TIMEOUT: 60, UPSTREAM_BROKEN: 120, NEED_SETUP: 60}
CHANNEL_COOLDOWN_SECONDS = 300


def find_action(channel: Channel, action_name: str) -> Optional[Action]:
    return next((a for a in channel.actions if a.name == action_name), None)


def validate_action(
    channel: Channel,
    action_name: str,
    params: Dict[str, Any],
    *,
    timeout: float = DEFAULT_TIMEOUT,
) -> Tuple[Action, Dict[str, Any]]:
    action = find_action(channel, action_name)
    if action is None:
        valid = ", ".join(a.name for a in channel.actions) or "none"
        raise FetchError(BAD_INPUT, f"Unknown action '{action_name}' for {channel.name}; valid: {valid}")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise FetchError(BAD_INPUT, "timeout must be a positive finite number")

    clean: Dict[str, Any] = {}
    for p in action.params:
        val = params.get(p.name)
        if isinstance(val, str):
            val = val.strip()
        if val is None or val == "":
            if p.required:
                raise FetchError(BAD_INPUT, f"Missing required parameter: {p.name}")
            val = p.default
        elif p.type is int:
            if isinstance(val, bool):
                raise FetchError(BAD_INPUT, f"{p.name} must be an integer")
            try:
                val = int(val)
            except (TypeError, ValueError):
                raise FetchError(BAD_INPUT, f"{p.name} must be an integer") from None
            if p.name in ("limit", "page") and val < 1:
                raise FetchError(BAD_INPUT, f"{p.name} must be >= 1")
        elif p.type is str and not isinstance(val, str):
            val = str(val)
        clean[p.name] = val

    unknown = set(params) - {p.name for p in action.params}
    if unknown:
        raise FetchError(BAD_INPUT, f"Unknown parameter(s): {', '.join(sorted(unknown))}")

    channel.validate_params(action_name, clean)
    return action, clean


def _check_cooldown(channel_name: str) -> Optional[FetchError]:
    saved = state.load_state()
    cd = saved.get("cooldowns", {}).get(channel_name)
    if not isinstance(cd, dict):
        return None
    ttl = int(cd.get("ttl") or CHANNEL_COOLDOWN_SECONDS)
    left = ttl - state.age_seconds(cd.get("at"))
    if left > 0:
        return FetchError(
            RATE_LIMITED,
            cd.get("message") or f"{channel_name} is in rate-limit cooldown",
            hint=f"Wait {int(left)}s before retrying {channel_name}.",
            retry_after_seconds=max(1, int(left)),
        )
    return None


def _check_backend_pause(channel_name: str, action_name: str, backend_name: str) -> Optional[Dict[str, Any]]:
    saved = state.load_state()
    entry = saved.get("backend_health", {}).get(channel_name, {}).get(action_name, {}).get(backend_name)
    if not isinstance(entry, dict):
        return None
    ttl = BACKEND_PAUSE_SECONDS.get(entry.get("code"), 0)
    left = ttl - state.age_seconds(entry.get("at"))
    if left <= 0:
        return None
    return {
        "code": entry["code"],
        "retry_after_seconds": max(1, int(left)),
        "message": f"{backend_name} paused after {entry['code']} ({int(left)}s remaining)",
    }


def _record_health(channel_name: str, action_name: str, backend_name: str, err: Optional[FetchError]) -> None:
    now = state.now_ts()

    def _update(saved: Dict[str, Any]) -> None:
        health = saved.setdefault("backend_health", {}).setdefault(channel_name, {}).setdefault(action_name, {})
        if err is None:
            health.pop(backend_name, None)
        elif err.code in BACKEND_PAUSE_SECONDS:
            health[backend_name] = {"code": err.code, "at": now}
        if err is not None and err.code == RATE_LIMITED:
            saved.setdefault("cooldowns", {})[channel_name] = {
                "code": RATE_LIMITED,
                "message": err.message,
                "at": now,
                "ttl": err.retry_after_seconds or CHANNEL_COOLDOWN_SECONDS,
            }

    state.mutate_state(_update)


def _public_web_fallback(
    channel: Channel,
    action: Action,
    clean: Dict[str, Any],
    timeout: float,
) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    if not action.public_web:
        return None
    if action.name in ("search", "jobs"):
        query = " ".join(str(clean[k]) for k in ("query", "city", "location") if clean.get(k))
        items = backends.public_site_search(query, action.public_web, limit=int(clean.get("limit") or 5), timeout=timeout)
        return "public-web/search", items
    if action.name == "read" and clean.get("target"):
        target = str(clean["target"])
        if target.startswith(("http://", "https://")):
            try:
                return "public-web/jina", [backends.jina_read(target, timeout=timeout)]
            except FetchError:
                return "public-web/exa", [backends.exa_read(target, timeout=timeout)]
    return None


def run_action(
    channel: Channel,
    action_name: str,
    params: Dict[str, Any],
    *,
    timeout: Optional[float] = None,
    only_backend: Optional[str] = None,
    bypass_cache: bool = False,
) -> Dict[str, Any]:
    """Execute one channel action with fallback, circuit breaker, and unified envelope."""
    started = time.monotonic()

    def elapsed_ms() -> int:
        return int((time.monotonic() - started) * 1000)

    action = find_action(channel, action_name)
    effective_timeout = timeout or (action.timeout if action and action.timeout else DEFAULT_TIMEOUT)

    try:
        action, clean = validate_action(channel, action_name, params, timeout=effective_timeout)
    except FetchError as err:
        return make_envelope(channel=channel.name, action=action_name, elapsed_ms=elapsed_ms(), error=err)

    if not bypass_cache:
        cd_err = _check_cooldown(channel.name)
        if cd_err is not None:
            return make_envelope(channel=channel.name, action=action_name, elapsed_ms=elapsed_ms(), error=cd_err)

    attempts: List[Dict[str, Any]] = []
    errors: List[FetchError] = []

    if only_backend == "public-web":
        try:
            res = _public_web_fallback(channel, action, clean, effective_timeout)
            if res is None:
                raise FetchError(BAD_INPUT, f"{channel.name}.{action.name} has no public-web route")
            label, items = res
            attempts.append({"backend": label, "result": "ok"})
            return make_envelope(
                channel=channel.name,
                action=action.name,
                backend=label,
                items=items,
                elapsed_ms=elapsed_ms(),
                attempts=attempts,
                access={"mode": "public-web", "completeness_verified": False},
            )
        except BaseException as exc:  # noqa: BLE001
            err = classify_exception(exc)
            attempts.append({"backend": "public-web", "result": err.code, "message": err.message})
            return make_envelope(
                channel=channel.name,
                action=action.name,
                elapsed_ms=elapsed_ms(),
                attempts=attempts,
                error=err,
            )

    selected = [b for b in action.backends if only_backend in (None, b[0])]
    if not selected:
        return make_envelope(
            channel=channel.name,
            action=action.name,
            elapsed_ms=elapsed_ms(),
            error=FetchError(BAD_INPUT, f"No backend named '{only_backend}' for {channel.name}.{action.name}"),
        )

    for label, method_name in selected:
        if not only_backend and not bypass_cache:
            paused = _check_backend_pause(channel.name, action.name, label)
            if paused:
                attempts.append({"backend": label, "result": paused["code"], "skipped": True, "message": paused["message"]})
                errors.append(FetchError(paused["code"], paused["message"]))
                continue

        remaining = effective_timeout - (time.monotonic() - started)
        if remaining <= 0.5:
            err = FetchError(TIMEOUT, f"Budget exhausted ({effective_timeout:.0f}s) before trying {label}")
            attempts.append({"backend": label, "result": err.code, "message": err.message})
            errors.append(err)
            break

        fn = getattr(channel, method_name)
        try:
            items = fn(timeout=remaining, **clean)
        except BaseException as exc:  # noqa: BLE001
            err = classify_exception(exc)
            attempts.append({"backend": label, "result": err.code, "message": err.message})
            errors.append(err)
            _record_health(channel.name, action.name, label, err)
            if err.code in FINAL_CODES:
                break
            continue

        attempts.append({"backend": label, "result": "ok"})
        _record_health(channel.name, action.name, label, None)
        return make_envelope(
            channel=channel.name,
            action=action.name,
            backend=label,
            items=list(items or []),
            elapsed_ms=elapsed_ms(),
            attempts=attempts,
            access={"mode": "browser" if label == "opencli" else "direct"},
        )

    # Public-web fallback when site backends fail with non-terminal errors (or NEED_SETUP for OpenCLI)
    if (
        only_backend is None
        and action.public_web
        and errors
        and not any(e.code in FINAL_CODES for e in errors)
    ):
        remaining = max(8.0, effective_timeout - (time.monotonic() - started))
        try:
            res = _public_web_fallback(channel, action, clean, remaining)
            if res is not None:
                label, items = res
                attempts.append({"backend": label, "result": "ok"})
                return make_envelope(
                    channel=channel.name,
                    action=action.name,
                    backend=label,
                    items=items,
                    elapsed_ms=elapsed_ms(),
                    attempts=attempts,
                    access={
                        "mode": "public-web",
                        "completeness_verified": False,
                        "note": "公开网页降级结果；不保证站内全文、排序或完整评论。",
                    },
                )
        except BaseException as exc:  # noqa: BLE001
            err = classify_exception(exc)
            attempts.append({"backend": "public-web", "result": err.code, "message": err.message})
            errors.append(err)

    # Pick the most informative error (terminal > real upstream error > NEED_SETUP)
    final = next((e for e in errors if e.code in FINAL_CODES), None)
    if final is None:
        final = next((e for e in errors if e.code != NEED_SETUP), None)
    if final is None:
        final = errors[0] if errors else FetchError(UPSTREAM_BROKEN, "No backend succeeded")
    return make_envelope(
        channel=channel.name,
        action=action.name,
        elapsed_ms=elapsed_ms(),
        attempts=attempts,
        error=final,
    )
