# SPDX-License-Identifier: MIT
"""MCP stdio server (JSON-RPC 2.0, newline-delimited). Author: Abu Samet Ibna Haque."""
from __future__ import annotations
import json, sys
from .tools import TOOLS, call_tool

PROTOCOL = "2024-11-05"

def handle(msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    params = msg.get("params") or {}
    def ok(result): return {"jsonrpc":"2.0","id":mid,"result":result}
    def err(code, message): return {"jsonrpc":"2.0","id":mid,"error":{"code":code,"message":message}}
    if method == "initialize":
        return ok({"protocolVersion":PROTOCOL,"capabilities":{"tools":{}},
                   "serverInfo":{"name":"autodesk-mcp","version":"0.1.0"}})
    if method in ("notifications/initialized","notifications/cancelled"):
        return None
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools":[{"name":t["name"],"description":t["description"],"inputSchema":t["inputSchema"]} for t in TOOLS]})
    if method == "tools/call":
        name = params.get("name",""); args = params.get("arguments") or {}
        try:
            result = call_tool(name, args)
            return ok({"content":[{"type":"text","text":json.dumps(result,ensure_ascii=False)}],"isError":False})
        except Exception as exc:  # tool error, not protocol error
            return ok({"content":[{"type":"text","text":f"Error: {exc}"}],"isError":True})
    return err(-32601, f"Method not found: {method}")

def main() -> None:
    for line in sys.stdin:
        line=line.strip()
        if not line: continue
        try: msg=json.loads(line)
        except json.JSONDecodeError: continue
        resp=handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp,ensure_ascii=False)+"\n"); sys.stdout.flush()

if __name__ == "__main__":
    main()
