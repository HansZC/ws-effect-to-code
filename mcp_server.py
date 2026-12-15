#!/usr/bin/env python3
"""MCP stdio server: ws-effect-to-code.

Wraps the ws-effect-to-code skill:
  - normalize TCGToolWS card JSON into a conversion worksheet
  - inspect a single card worksheet
  - validate CardData.txt / snippets
  - search the bundled DSL guide and read sections

Protocol: MCP over stdio, newline-delimited JSON-RPC 2.0.
No third-party dependencies.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent
GUIDE = ROOT / "references" / "effect-dsl.md"
MAPPING = ROOT / "references" / "tcgtoolws-json.md"
PREPARE = ROOT / "scripts" / "prepare_tcgtoolws.py"
VALIDATE = ROOT / "scripts" / "validate_carddata.py"

SERVER_NAME = "ws-effect-to-code"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"
SUPPORTED_PROTOCOLS = {
    "2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25", "2026-07-28",
}


def _load_prepare():
    spec = importlib.util.spec_from_file_location("ws_prepare_tcgtoolws", PREPARE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {PREPARE}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _text(text: str, is_error: bool = False):
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def _read_json(path: str):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"file not found: {path}")
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("TCGToolWS JSON must be an object keyed by card ID")
    return data


def tool_prepare(args):
    json_path = args["json_path"]
    fmt = args.get("format", "json")
    out_path = args.get("out_path")
    data = _read_json(json_path)
    mod = _load_prepare()
    cards = [mod.convert_card(cid, raw) for cid, raw in data.items()]
    doc = {"source": str(Path(json_path)), "cards": cards}
    if fmt == "md":
        text = mod.render_markdown(doc)
    else:
        text = json.dumps(doc, ensure_ascii=False, indent=2)
    if out_path:
        Path(out_path).write_text(text + "\n", encoding="utf-8")
        return _text(f"wrote {out_path}: {len(cards)} cards")
    return _text(text)


def tool_get_card(args):
    json_path = args["json_path"]
    card_id = args["card_id"]
    data = _read_json(json_path)
    if card_id not in data:
        raise KeyError(f"card not found: {card_id}")
    mod = _load_prepare()
    card = mod.convert_card(card_id, data[card_id])
    return _text(json.dumps(card, ensure_ascii=False, indent=2))


def _run_validator(path: str, common_effects_path: str | None):
    cmd = [sys.executable, str(VALIDATE), path]
    if common_effects_path:
        cmd += ["--common-effects", common_effects_path]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = (proc.stdout or "") + (proc.stderr or "")
    return _text(output.strip() or "no output", proc.returncode != 0)


def tool_validate(args):
    return _run_validator(args["carddata_path"], args.get("common_effects_path"))


def tool_validate_snippet(args):
    text = args["text"]
    with tempfile.NamedTemporaryFile(
        "w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write(text)
        path = f.name
    try:
        return _run_validator(path, args.get("common_effects_path"))
    finally:
        Path(path).unlink(missing_ok=True)


def tool_lookup(args):
    query = args["query"]
    limit = int(args.get("limit", 20))
    limit = max(1, min(limit, 100))
    lines = GUIDE.read_text(encoding="utf-8").splitlines()
    q = query.lower()
    hits = [(i, line) for i, line in enumerate(lines, 1) if q in line.lower()]
    if not hits:
        return _text(f"No matches for {query!r} in effect-dsl.md")
    body = "\n".join(f"{i}: {line}" for i, line in hits[:limit])
    return _text(body + (f"\n... {len(hits) - limit} more" if len(hits) > limit else ""))


def _headings():
    lines = GUIDE.read_text(encoding="utf-8").splitlines()
    return [(i, line[3:].strip()) for i, line in enumerate(lines) if line.startswith("## ")]


def tool_sections(_args):
    heads = _headings()
    if not heads:
        return _text("no sections found", True)
    return _text("\n".join(f"{i}: {title}" for i, title in heads))


def tool_get_section(args):
    section = args["section"].strip()
    lines = GUIDE.read_text(encoding="utf-8").splitlines()
    heads = [(i, len(line) - len(line.lstrip("#")), line.lstrip("#").strip())
            for i, line in enumerate(lines)
            if line.startswith("## ") or line.startswith("### ")]
    start = None
    for i, _level, title in heads:
        if (title.split() or [""])[0].rstrip(".") == section:
            start = i
            break
    if start is None:
        for i, _level, title in heads:
            if title.startswith(section) or section.lower() in title.lower():
                start = i
                break
    if start is None:
        return _text(f"section not found: {section}", True)
    # a `##` section spans its `###` subsections; a `###` section ends at the next heading
    start_level = next(level for i, level, _t in heads if i == start)
    end = len(lines)
    for i, level, _title in heads:
        if i > start and level <= start_level:
            end = i
            break
    return _text("\n".join(lines[start:end]).strip())


def tool_get_mapping(_args):
    return _text(MAPPING.read_text(encoding="utf-8"))


TOOLS = [
    {
        "name": "prepare_tcgtoolws",
        "description": (
            "Normalize a TCGToolWS card-data JSON file into a CyberWS conversion "
            "worksheet. Returns mapped type/color/traits, trigger guess, icons, "
            "flags, backup, suggested macros, and cleaned effect lines."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "json_path": {"type": "string", "description": "TCGToolWS JSON path"},
                "format": {"type": "string", "enum": ["json", "md"], "default": "json"},
                "out_path": {"type": "string", "description": "optional output path"},
            },
            "required": ["json_path"],
        },
    },
    {
        "name": "get_card_worksheet",
        "description": "Return the normalized worksheet for one card ID from a TCGToolWS JSON file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "json_path": {"type": "string"},
                "card_id": {"type": "string", "description": "e.g. MDE/SE45-01"},
            },
            "required": ["json_path", "card_id"],
        },
    },
    {
        "name": "validate_carddata",
        "description": (
            "Validate a CyberWS CardData.txt file: blocks, braces, names/colors, "
            "Auto timings, deprecated commands, macro existence/arg count."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "carddata_path": {"type": "string"},
                "common_effects_path": {
                    "type": "string",
                    "description": "optional CommonEffects txt for macro checks",
                },
            },
            "required": ["carddata_path"],
        },
    },
    {
        "name": "validate_carddata_snippet",
        "description": "Validate a CardData snippet supplied as text; useful before writing a file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "common_effects_path": {"type": "string"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "lookup_syntax",
        "description": "Search the bundled CyberWS effect DSL guide and return matching lines with line numbers.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "limit": {"type": "integer", "default": 20, "minimum": 1, "maximum": 100},
            },
            "required": ["query"],
        },
    },
    {
        "name": "list_guide_sections",
        "description": "List the section headings of the bundled CyberWS effect DSL guide.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_guide_section",
        "description": "Read one section of the bundled guide by section number or title substring.",
        "inputSchema": {
            "type": "object",
            "properties": {"section": {"type": "string", "description": "e.g. 11 or 19"}},
            "required": ["section"],
        },
    },
    {
        "name": "get_mapping",
        "description": "Return the TCGToolWS JSON -> CyberWS CardData mapping reference.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]

DISPATCH = {
    "prepare_tcgtoolws": tool_prepare,
    "get_card_worksheet": tool_get_card,
    "validate_carddata": tool_validate,
    "validate_carddata_snippet": tool_validate_snippet,
    "lookup_syntax": tool_lookup,
    "list_guide_sections": tool_sections,
    "get_guide_section": tool_get_section,
    "get_mapping": tool_get_mapping,
}


def send(payload):
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def read_message():
    line = sys.stdin.buffer.readline()
    if not line:
        return None
    if line.lower().startswith(b"content-length:"):
        try:
            length = int(line.split(b":", 1)[1].strip())
        except ValueError:
            return None
        while True:
            header = sys.stdin.buffer.readline()
            if header in (b"\r\n", b"\n", b""):
                break
        body = sys.stdin.buffer.read(length)
        return json.loads(body.decode("utf-8"))
    text = line.decode("utf-8").strip()
    if not text:
        return None
    return json.loads(text)


def main():
    while True:
        try:
            msg = read_message()
        except Exception:
            traceback.print_exc(file=sys.stderr)
            break
        if msg is None:
            break
        if not isinstance(msg, dict):
            continue
        method = msg.get("method")
        msg_id = msg.get("id")
        is_notification = msg_id is None
        try:
            if method == "initialize":
                params = msg.get("params") or {}
                requested = params.get("protocolVersion")
                protocol = requested if requested in SUPPORTED_PROTOCOLS else PROTOCOL_VERSION
                send({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "protocolVersion": protocol,
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                    },
                })
            elif method == "notifications/initialized":
                continue
            elif method == "ping":
                send({"jsonrpc": "2.0", "id": msg_id, "result": {}})
            elif method == "tools/list":
                send({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}})
            elif method == "tools/call":
                params = msg.get("params") or {}
                name = params.get("name")
                args = params.get("arguments") or {}
                fn = DISPATCH.get(name)
                if fn is None:
                    send({
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": {"code": -32602, "message": f"unknown tool: {name}"},
                    })
                else:
                    try:
                        result = fn(args)
                    except Exception as exc:
                        traceback.print_exc(file=sys.stderr)
                        result = _text(f"{type(exc).__name__}: {exc}", True)
                    send({"jsonrpc": "2.0", "id": msg_id, "result": result})
            elif method == "shutdown":
                send({"jsonrpc": "2.0", "id": msg_id, "result": None})
            elif method == "exit":
                break
            elif is_notification:
                continue
            else:
                send({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"method not found: {method}"},
                })
        except Exception:
            traceback.print_exc(file=sys.stderr)
            if not is_notification:
                send({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32603, "message": "internal error"},
                })


if __name__ == "__main__":
    main()
