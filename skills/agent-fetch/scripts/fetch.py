#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MPL-2.0
# Copyright (c) 2026-2027 Wei Zhang (张伟) / KodaX-AI
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""agent-fetch: Zero-install read-only multi-platform fetcher for AI agents.

Usage:
    python fetch.py read <url> [--format json|md] [--backend <name>]
    python fetch.py batch <url1> <url2> ... [--format json|md]
    python fetch.py <channel> <action> [args...] [--limit N] [--format json|md]
    python fetch.py channels [--region cn|global|all]
    python fetch.py doctor
    python fetch.py check <channel>
    python fetch.py config <get|set|unset> <key> [value]
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Ensure scripts/ is on sys.path regardless of CWD
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from channels import ALL_CHANNELS, detect_channel, get_channel  # noqa: E402
from engine import backends, state  # noqa: E402
from engine.core import BAD_INPUT, FetchError, make_envelope  # noqa: E402
from engine.dispatch import find_action, run_action  # noqa: E402


def _ensure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def _render_markdown(env: Dict[str, Any]) -> str:
    if not env.get("ok"):
        err = env.get("error") or {}
        lines = [f"**Error ({err.get('code', 'UNKNOWN')})**: {err.get('message', '')}"]
        if err.get("hint"):
            lines.append(f"**Hint**: {err['hint']}")
        return "\n".join(lines)

    out: List[str] = []
    meta_line = f"> channel: `{env.get('channel')}` | action: `{env.get('action')}` | backend: `{env.get('backend')}` | items: {len(env.get('items') or [])}"
    access = (env.get("meta") or {}).get("access") or {}
    if access.get("note"):
        meta_line += f" | note: {access['note']}"
    out.append(meta_line)

    for idx, item in enumerate(env.get("items") or [], 1):
        title = item.get("title") or f"Item {idx}"
        out.append(f"\n## {idx}. {title}")
        attrs = []
        if item.get("author"):
            attrs.append(f"Author: {item['author']}")
        if item.get("published_at"):
            attrs.append(f"Date: {item['published_at']}")
        if item.get("completeness"):
            attrs.append(f"Completeness: `{item['completeness']}`")
        if item.get("url"):
            attrs.append(f"URL: {item['url']}")
        if attrs:
            out.append(" | ".join(attrs))
        if item.get("text"):
            out.append("\n" + str(item["text"]))
    return "\n".join(out).strip()


def _emit(payload: Any, fmt: str) -> None:
    if fmt == "md":
        if isinstance(payload, dict) and "ok" in payload:
            print(_render_markdown(payload))
        elif isinstance(payload, list):
            print("\n\n---\n\n".join(_render_markdown(e) for e in payload))
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(payload, ensure_ascii=False))


def _extract_global_flags(argv: List[str]) -> Tuple[List[str], Dict[str, Any]]:
    rest: List[str] = []
    opts: Dict[str, Any] = {
        "format": "json",
        "backend": None,
        "timeout": None,
        "no_cache": False,
    }
    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok in ("--format", "-f") and i + 1 < len(argv):
            opts["format"] = argv[i + 1].lower()
            i += 2
        elif tok == "--backend" and i + 1 < len(argv):
            opts["backend"] = argv[i + 1]
            i += 2
        elif tok == "--timeout" and i + 1 < len(argv):
            opts["timeout"] = float(argv[i + 1])
            i += 2
        elif tok == "--no-cache":
            opts["no_cache"] = True
            i += 1
        else:
            rest.append(tok)
            i += 1
    return rest, opts


def _parse_action_params(action, tokens: List[str]) -> Dict[str, Any]:
    params: Dict[str, Any] = {}
    positional: List[str] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.startswith("--"):
            key = tok[2:].replace("-", "_")
            if i + 1 < len(tokens) and not tokens[i + 1].startswith("--"):
                params[key] = tokens[i + 1]
                i += 2
            else:
                params[key] = "true"
                i += 1
        else:
            positional.append(tok)
            i += 1

    # Assign positional args to unset parameters in declaration order
    for p in action.params:
        if p.name not in params and positional:
            params[p.name] = positional.pop(0)
    if positional:
        # Join trailing positional words into the first string parameter if single query
        first_str = next((p.name for p in action.params if p.type is str), None)
        if first_str and first_str in params:
            params[first_str] = str(params[first_str]) + " " + " ".join(positional)
    return params


def _cmd_channels(args: List[str], fmt: str) -> int:
    region_filter = "all"
    if "--region" in args:
        idx = args.index("--region")
        if idx + 1 < len(args):
            region_filter = args[idx + 1].lower()

    rows = []
    for ch in ALL_CHANNELS:
        if region_filter != "all" and ch.region != region_filter:
            continue
        rows.append({
            "channel": ch.name,
            "region": ch.region,
            "tier": ch.tier,
            "description": ch.description,
            "domains": list(ch.domains),
            "optional_tools": list(ch.optional_tools),
            "actions": [
                {
                    "name": a.name,
                    "help": a.help,
                    "params": [
                        {"name": p.name, "required": p.required, "default": p.default, "help": p.help}
                        for p in a.params
                    ],
                    "backends": [b[0] for b in a.backends],
                    "public_web": bool(a.public_web),
                }
                for a in ch.actions
            ],
        })

    if fmt == "md":
        print("| 渠道 | 区域 | 层级 | 动作 | 说明 |")
        print("|---|---|---|---|---|")
        for r in rows:
            acts = ", ".join(a["name"] for a in r["actions"])
            print(f"| `{r['channel']}` | {r['region']} | {r['tier']} | {acts} | {r['description']} |")
    else:
        print(json.dumps({"ok": True, "count": len(rows), "channels": rows}, ensure_ascii=False))
    return 0


def _cmd_doctor(fmt: str) -> int:
    tools = {
        name: backends.find_tool(name)
        for name in ("opencli", "gh", "yt-dlp", "bili", "ffmpeg", "curl", "node", "uv")
    }
    cfg = state.load_config()
    saved = state.load_state()
    summary = {
        "ok": True,
        "python": sys.version.split()[0],
        "state_dir": str(state.state_root()),
        "channel_count": len(ALL_CHANNELS),
        "cn_channels": sum(1 for c in ALL_CHANNELS if c.region == "cn"),
        "global_channels": sum(1 for c in ALL_CHANNELS if c.region == "global"),
        "optional_tools": {k: {"installed": bool(v), "path": v} for k, v in tools.items()},
        "configured_keys": sorted(k for k, v in cfg.items() if v),
        "active_cooldowns": list((saved.get("cooldowns") or {}).keys()),
    }
    if fmt == "md":
        print(f"# agent-fetch doctor\n- Python: `{summary['python']}`\n- Channels: {summary['channel_count']} (CN: {summary['cn_channels']}, Global: {summary['global_channels']}, Universal: 1)")
        print("\n## Optional Tools")
        for k, info in summary["optional_tools"].items():
            mark = "OK" if info["installed"] else "not installed"
            print(f"- `{k}`: {mark}" + (f" (`{info['path']}`)" if info["path"] else ""))
    else:
        print(json.dumps(summary, ensure_ascii=False))
    return 0


def _cmd_check(args: List[str], opts: Dict[str, Any]) -> int:
    if not args:
        _emit(make_envelope(channel="system", action="check", error=FetchError(BAD_INPUT, "Usage: fetch.py check <channel>")), opts["format"])
        return 1
    ch = get_channel(args[0])
    if ch is None:
        _emit(make_envelope(channel=args[0], action="check", error=FetchError(BAD_INPUT, f"Unknown channel '{args[0]}'")), opts["format"])
        return 1
    results = []
    for a in ch.actions:
        if a.live_test is not None:
            results.append(run_action(ch, a.name, dict(a.live_test), timeout=opts["timeout"], bypass_cache=True))
    if not results:
        print(json.dumps({"ok": True, "channel": ch.name, "note": "No live_test declared for this channel"}, ensure_ascii=False))
        return 0
    all_ok = all(r.get("ok") for r in results)
    print(json.dumps({"ok": all_ok, "channel": ch.name, "results": results}, ensure_ascii=False))
    return 0 if all_ok else 1


def _cmd_config(args: List[str]) -> int:
    if len(args) < 2:
        print(json.dumps({"ok": False, "error": {"code": BAD_INPUT, "message": "Usage: fetch.py config <get|set|unset> <key> [value]"}}, ensure_ascii=False))
        return 1
    op, key = args[0].lower(), args[1]
    allowed = {"proxy", "github_token", "groq_api_key"}
    if key not in allowed:
        print(json.dumps({"ok": False, "error": {"code": BAD_INPUT, "message": f"Allowed keys: {', '.join(sorted(allowed))}"}}, ensure_ascii=False))
        return 1
    if op == "get":
        val = state.get_config(key)
        masked = (val[:4] + "***") if val and key != "proxy" else val
        print(json.dumps({"ok": True, "key": key, "configured": bool(val), "value": masked}, ensure_ascii=False))
        return 0
    if op == "set" and len(args) >= 3:
        state.set_config(key, args[2])
        print(json.dumps({"ok": True, "key": key, "configured": True}, ensure_ascii=False))
        return 0
    if op == "unset":
        state.set_config(key, "")
        print(json.dumps({"ok": True, "key": key, "configured": False}, ensure_ascii=False))
        return 0
    print(json.dumps({"ok": False, "error": {"code": BAD_INPUT, "message": "Invalid config subcommand"}}, ensure_ascii=False))
    return 1


def _cmd_read(url: str, opts: Dict[str, Any]) -> Dict[str, Any]:
    ch = detect_channel(url)
    action_name = "read" if find_action(ch, "read") else "read"
    return run_action(
        ch,
        action_name,
        {"target": url},
        timeout=opts["timeout"],
        only_backend=opts["backend"],
        bypass_cache=opts["no_cache"],
    )


def main(argv: Optional[List[str]] = None) -> int:
    _ensure_utf8_stdio()
    raw_args = list(sys.argv[1:] if argv is None else argv)
    args, opts = _extract_global_flags(raw_args)

    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0

    cmd = args[0].lower()
    if cmd == "channels":
        return _cmd_channels(args[1:], opts["format"])
    if cmd == "doctor":
        return _cmd_doctor(opts["format"])
    if cmd == "check":
        return _cmd_check(args[1:], opts)
    if cmd == "config":
        return _cmd_config(args[1:])
    if cmd == "read":
        if len(args) < 2:
            _emit(make_envelope(channel="web", action="read", error=FetchError(BAD_INPUT, "Usage: fetch.py read <url>")), opts["format"])
            return 1
        env = _cmd_read(args[1], opts)
        _emit(env, opts["format"])
        return 0 if env.get("ok") else 1
    if cmd == "batch":
        urls = args[1:]
        if not urls:
            _emit(make_envelope(channel="web", action="batch", error=FetchError(BAD_INPUT, "Usage: fetch.py batch <url1> <url2> ...")), opts["format"])
            return 1
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, len(urls))) as pool:
            envs = list(pool.map(lambda u: _cmd_read(u, opts), urls))
        _emit(envs, opts["format"])
        return 0 if any(e.get("ok") for e in envs) else 1

    # Otherwise: <channel> <action> [args...]
    ch = get_channel(cmd)
    if ch is None:
        _emit(
            make_envelope(
                channel=cmd,
                action="unknown",
                error=FetchError(BAD_INPUT, f"Unknown channel '{cmd}'. Run `fetch.py channels` to list all channels."),
            ),
            opts["format"],
        )
        return 1
    if len(args) < 2:
        valid = ", ".join(a.name for a in ch.actions)
        _emit(
            make_envelope(
                channel=ch.name,
                action="unknown",
                error=FetchError(BAD_INPUT, f"Missing action for '{ch.name}'. Valid actions: {valid}"),
            ),
            opts["format"],
        )
        return 1

    action_name = args[1].lower()
    action = find_action(ch, action_name)
    if action is None:
        valid = ", ".join(a.name for a in ch.actions)
        _emit(
            make_envelope(
                channel=ch.name,
                action=action_name,
                error=FetchError(BAD_INPUT, f"Unknown action '{action_name}' for '{ch.name}'. Valid: {valid}"),
            ),
            opts["format"],
        )
        return 1

    params = _parse_action_params(action, args[2:])
    env = run_action(
        ch,
        action_name,
        params,
        timeout=opts["timeout"],
        only_backend=opts["backend"],
        bypass_cache=opts["no_cache"],
    )
    _emit(env, opts["format"])
    return 0 if env.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
