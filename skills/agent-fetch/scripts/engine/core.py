# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Core data contracts, error codes, and Channel/Action abstractions for agent-fetch."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

# ── Unified Error Codes (aligned with Agent-Reach state machine) ──

NEED_SETUP = "NEED_SETUP"
NEED_LOGIN = "NEED_LOGIN"
PLATFORM_BLOCKED = "PLATFORM_BLOCKED"
RATE_LIMITED = "RATE_LIMITED"
UPSTREAM_BROKEN = "UPSTREAM_BROKEN"
TIMEOUT = "TIMEOUT"
NOT_FOUND = "NOT_FOUND"
BAD_INPUT = "BAD_INPUT"

#: Terminal errors that must stop immediately without falling back or retrying.
FINAL_CODES = frozenset({
    BAD_INPUT,
    NOT_FOUND,
    NEED_LOGIN,
    PLATFORM_BLOCKED,
    RATE_LIMITED,
})

#: Transient errors that trigger temporary backend pause and allow fallback.
RETRYABLE_CODES = frozenset({
    UPSTREAM_BROKEN,
    TIMEOUT,
    NEED_SETUP,
})

# ── Completeness Levels ──
COMPLETENESS_FULL = "full"
COMPLETENESS_PARTIAL = "partial"
COMPLETENESS_SUMMARY = "summary"
COMPLETENESS_SHELL = "shell"


class FetchError(Exception):
    """Structured error carrying a unified error code and actionable hint."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        hint: Optional[str] = None,
        retry_after_seconds: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = clean_text(message)[:500]
        self.hint = clean_text(hint)[:400] if hint else None
        self.retry_after_seconds = retry_after_seconds

    def to_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"code": self.code, "message": self.message}
        if self.hint:
            out["hint"] = self.hint
        if self.retry_after_seconds is not None:
            out["retry_after_seconds"] = self.retry_after_seconds
        return out


def clean_text(value: Any) -> str:
    """Collapse control characters while keeping readable whitespace."""
    if value is None:
        return ""
    s = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return s.strip()


def unix_to_iso(ts: Any) -> Optional[str]:
    """Convert Unix seconds or milliseconds to ISO-8601 UTC string."""
    if ts is None or isinstance(ts, bool):
        return None
    try:
        num = float(ts)
    except (TypeError, ValueError):
        return None
    if num <= 0:
        return None
    if num > 1e12:  # milliseconds
        num /= 1000.0
    try:
        return datetime.fromtimestamp(num, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OverflowError, OSError, ValueError):
        return None


def make_item(
    *,
    title: Optional[str] = None,
    url: Optional[str] = None,
    author: Optional[str] = None,
    published_at: Optional[str] = None,
    text: Optional[str] = None,
    completeness: str = COMPLETENESS_FULL,
    raw: Any = None,
) -> Dict[str, Any]:
    """Build a unified content item with explicit completeness metadata."""
    item: Dict[str, Any] = {
        "title": clean_text(title) or None,
        "url": clean_text(url) or None,
        "author": clean_text(author) or None,
        "published_at": clean_text(published_at) or None,
        "text": clean_text(text) or None,
        "completeness": completeness,
    }
    if raw is not None:
        item["raw"] = raw
    return item


def make_envelope(
    *,
    channel: str,
    action: str,
    backend: Optional[str] = None,
    items: Optional[List[Dict[str, Any]]] = None,
    error: Optional[FetchError] = None,
    elapsed_ms: int = 0,
    attempts: Optional[List[Dict[str, Any]]] = None,
    access: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build the unified single-line JSON response envelope."""
    ok = error is None
    meta: Dict[str, Any] = {
        "elapsed_ms": elapsed_ms,
        "attempts": attempts or [],
    }
    if access:
        meta["access"] = access
    env: Dict[str, Any] = {
        "ok": ok,
        "channel": channel,
        "action": action,
        "backend": backend if ok else None,
        "items": items if ok and items is not None else [],
        "meta": meta,
    }
    if error is not None:
        env["error"] = error.to_dict()
    return env


def classify_exception(exc: BaseException) -> FetchError:
    """Convert raw Python/network/subprocess exceptions into unified FetchError."""
    if isinstance(exc, FetchError):
        return exc
    if isinstance(exc, TimeoutError):
        return FetchError(TIMEOUT, str(exc) or "Request timed out")
    msg = str(exc) or exc.__class__.__name__
    low = msg.lower()
    if "timed out" in low or "timeout" in low:
        return FetchError(TIMEOUT, msg)
    if "429" in low or "too many requests" in low or "rate limit" in low:
        return FetchError(RATE_LIMITED, msg)
    return FetchError(UPSTREAM_BROKEN, msg)


@dataclass(frozen=True)
class Param:
    """One named argument of a channel action."""

    name: str
    help: str
    required: bool = True
    type: type = str
    default: Any = None


@dataclass(frozen=True)
class Action:
    """One action exposed by a channel, with ordered fallback backends."""

    name: str
    help: str
    params: Tuple[Param, ...]
    backends: Tuple[Tuple[str, str], ...]
    live_test: Optional[Dict[str, Any]] = None
    timeout: Optional[float] = None
    #: Domain/path scopes eligible for public-web fallback (e.g. ("zhihu.com/question/",)).
    public_web: Tuple[str, ...] = ()


class Channel(ABC):
    """Abstract base class for all agent-fetch channels."""

    name: str = ""
    description: str = ""
    region: str = "cn"  # "cn" | "global" | "universal"
    tier: str = "direct"  # "direct" (no login) | "hybrid" (public + optional browser) | "browser" (mainly OpenCLI)
    actions: Tuple[Action, ...] = ()
    domains: Tuple[str, ...] = ()
    optional_tools: Tuple[str, ...] = ()

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Return True if this channel should handle `url` in `read <url>`."""
        ...

    def validate_params(self, action: str, params: Dict[str, Any]) -> None:
        """Optional channel-specific parameter validation."""
        return None
