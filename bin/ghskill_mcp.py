#!/usr/bin/env python3
"""
ghskill_mcp.py: Minimal stdio JSON-RPC / MCP wrapper for ghskill (P4)
Exposes: ghskill_route, ghskill_policy, ghskill_eval, ghskill_telemetry
Zero external dependencies; safe read-only execution with bounded timeouts.
"""

import json
import subprocess
import sys

TOOLS = [
    {"name": "ghskill_route", "description": "Route a task to matching infra-skills-mesh hubs", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "ghskill_policy", "description": "Check risk tier and human-approval requirement", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "ghskill_eval", "description": "Run registry & golden routing eval suite", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "ghskill_telemetry", "description": "Return routing hit-rate and latency telemetry", "inputSchema": {"type": "object", "properties": {}}},
]


def call_cli(args):
    r = subprocess.run(["/usr/local/bin/ghskill", *args], capture_output=True, text=True, timeout=30)
    return r.stdout if r.returncode == 0 else (r.stdout + "\n" + r.stderr)


def handle(req):
    mid = req.get("id")
    method = req.get("method")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": "2024-11-05", "serverInfo": {"name": "ghskill-mcp", "version": "1.0.0"}, "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params", {})
        name = p.get("name")
        a = p.get("arguments") or {}
        if name == "ghskill_route":
            txt = call_cli(["route", a["query"]])
        elif name == "ghskill_policy":
            txt = call_cli(["policy", a["query"]])
        elif name == "ghskill_eval":
            txt = call_cli(["eval"])
        elif name == "ghskill_telemetry":
            txt = call_cli(["telemetry"])
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": txt}]}}
    return {"jsonrpc": "2.0", "id": mid, "result": {}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle(json.loads(line))
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
