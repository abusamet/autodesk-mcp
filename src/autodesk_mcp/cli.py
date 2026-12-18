# SPDX-License-Identifier: MIT
"""CLI demo. Author: Abu Samet Ibna Haque."""
import argparse, json
from .tools import TOOLS, call_tool
def main():
    p = argparse.ArgumentParser(prog="autodesk-mcp")
    p.add_argument("--list", action="store_true", help="list tools")
    p.add_argument("--call", help="tool name")
    p.add_argument("--args", default="{}", help="JSON arguments")
    p.add_argument("--serve", action="store_true", help="run MCP stdio server")
    a = p.parse_args()
    if a.serve:
        from .server import main as serve; serve(); return
    if a.list or not a.call:
        print(f"{len(TOOLS)} tools:"); [print(" -", t["name"]) for t in TOOLS]; return
    print(json.dumps(call_tool(a.call, json.loads(a.args)), indent=2, ensure_ascii=False)[:4000])
if __name__ == "__main__":
    main()
