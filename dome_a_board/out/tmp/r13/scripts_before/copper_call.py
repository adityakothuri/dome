#!/usr/bin/env python3
"""Talk to the Copper KiCad MCP server over stdio, without an MCP client.

Used when a Claude Code session started before the Copper plugin was loaded,
and as a scriptable way to call Copper tools from verification scripts.

  copper_call.py list                      -> JSON list of every tool + schema
  copper_call.py call <tool> '<json args>' -> the tool result as JSON
  copper_call.py call <tool> @args.json    -> same, args read from a file

Run from the repo root (Copper resolves projects relative to its cwd).
"""
import json
import subprocess
import sys

SERVER = ["npx", "-y", "copper-kicad@1.1.1", "serve"]


class Copper:
    def __init__(self):
        self.p = subprocess.Popen(
            SERVER, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1,
            env={**__import__("os").environ, "PYTHONUTF8": "1"},
        )
        self.n = 0
        self.rpc("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "copper_call", "version": "1"},
        })
        self.notify("notifications/initialized")

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def rpc(self, method, params=None):
        self.n += 1
        msg = {"jsonrpc": "2.0", "id": self.n, "method": method}
        if params is not None:
            msg["params"] = params
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("Copper server closed the pipe")
            line = line.strip()
            if not line.startswith("{"):
                continue
            reply = json.loads(line)
            if reply.get("id") == self.n:
                if "error" in reply:
                    raise RuntimeError(json.dumps(reply["error"]))
                return reply["result"]

    def tools(self):
        out, cursor = [], None
        while True:
            res = self.rpc("tools/list", {"cursor": cursor} if cursor else {})
            out += res["tools"]
            cursor = res.get("nextCursor")
            if not cursor:
                return out

    def call(self, name, args):
        return self.rpc("tools/call", {"name": name, "arguments": args})

    def close(self):
        self.p.stdin.close()
        self.p.terminate()


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "call"):
        sys.exit(__doc__)
    c = Copper()
    try:
        if sys.argv[1] == "list":
            print(json.dumps(c.tools(), indent=1))
        else:
            raw = sys.argv[3] if len(sys.argv) > 3 else "{}"
            if raw.startswith("@"):
                raw = open(raw[1:]).read()
            print(json.dumps(c.call(sys.argv[2], json.loads(raw)), indent=1))
    finally:
        c.close()


if __name__ == "__main__":
    main()
