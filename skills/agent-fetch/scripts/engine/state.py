# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Lightweight local state for circuit breaker, rate-limit cooldowns, and user config."""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict


def state_root() -> Path:
    custom = os.environ.get("AGENT_FETCH_HOME")
    if custom:
        return Path(custom).expanduser()
    return Path.home() / ".agent-fetch"


def state_file() -> Path:
    return state_root() / "state.json"


def config_file() -> Path:
    return state_root() / "config.json"


def _default_state() -> Dict[str, Any]:
    return {
        "backend_health": {},
        "cooldowns": {},
        "request_starts": {},
    }


def load_state() -> Dict[str, Any]:
    path = state_file()
    if not path.is_file():
        return _default_state()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            base = _default_state()
            base.update(data)
            return base
    except (OSError, ValueError):
        pass
    return _default_state()


def save_state(data: Dict[str, Any]) -> None:
    root = state_root()
    try:
        root.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix="state-", suffix=".tmp", dir=str(root))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            os.replace(tmp_name, state_file())
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    except OSError:
        # Never break a read query if state directory is read-only.
        pass


def mutate_state(fn: Callable[[Dict[str, Any]], None]) -> Dict[str, Any]:
    data = load_state()
    fn(data)
    save_state(data)
    return data


def load_config() -> Dict[str, Any]:
    path = config_file()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def get_config(key: str, env_var: str = "") -> str:
    if env_var:
        val = os.environ.get(env_var, "").strip()
        if val:
            return val
    return str(load_config().get(key) or "").strip()


def set_config(key: str, value: str) -> None:
    root = state_root()
    root.mkdir(parents=True, exist_ok=True)
    cfg = load_config()
    if value:
        cfg[key] = value
    else:
        cfg.pop(key, None)
    fd, tmp_name = tempfile.mkstemp(prefix="cfg-", suffix=".tmp", dir=str(root))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_name, config_file())
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def now_ts() -> float:
    return time.time()


def age_seconds(ts: Any) -> float:
    if not isinstance(ts, (int, float)):
        return 1e9
    return max(0.0, time.time() - float(ts))
