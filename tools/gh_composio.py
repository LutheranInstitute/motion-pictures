#!/usr/bin/env python3
"""Run one Composio GitHub tool through the Composio MCP endpoint (the identity gateway adds the credential).
Usage: gh_composio.py SLUG '{json args}'  |  gh_composio.py SLUG '{"@file":"args.json"}'  -> prints the tool's response JSON.
Env: COMPOSIO_MCP_URL (default https://connect.composio.dev/mcp). Outside the Hark sandbox you must supply your own auth.
SPDX-License-Identifier: MIT"""
import json, os, subprocess, sys, tempfile
slug, args = sys.argv[1], json.loads(sys.argv[2] if len(sys.argv) > 2 else "{}")
if args.get("@file"): args = json.load(open(args["@file"]))
body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "COMPOSIO_MULTI_EXECUTE_TOOL",
        "arguments": {"tools": [{"tool_slug": slug, "arguments": args}], "sync_response_to_workbench": False}}}
fd, bf = tempfile.mkstemp(suffix=".json"); os.write(fd, json.dumps(body).encode()); os.close(fd)
url = os.environ.get("COMPOSIO_MCP_URL", "https://connect.composio.dev/mcp")
out = subprocess.run(["curl", "-sS", "-m", "115", "-X", "POST", url, "-H", "content-type: application/json",
                      "-H", "accept: application/json, text/event-stream", "--data-binary", "@" + bf], capture_output=True, text=True)
os.unlink(bf)
for line in out.stdout.splitlines():
    if line.startswith("data: "):
        msg = json.loads(line[6:])
        if "result" in msg:
            for c in msg["result"].get("content", []):
                t = c.get("text", "")
                try: r = json.loads(t)["data"]["results"][0]; print(json.dumps(r.get("response", r), ensure_ascii=False))
                except Exception: print(t)
        else: print(json.dumps(msg))
if out.returncode: print(out.stderr, file=sys.stderr); sys.exit(1)
