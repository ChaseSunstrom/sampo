"""T-10535: a fake stdio MCP server for test_connectors_mcpclient. It speaks newline-delimited JSON-RPC 2.0 the way an MCP
server does: initialize, notifications/initialized, tools/list and tools/call. Its tools: echo (returns its arguments as
text), pid (returns this process's id), hang (writes its id to the file named by the `pidfile` argument, then never
answers) and fail (an error result). Nothing here talks to a real service."""
import json
import os
import sys
import time

TOOLS = [
    {"name": "echo", "description": "Return the arguments as text",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}}},
    {"name": "pid", "description": "Return this server's process id", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "hang", "description": "Never answer", "inputSchema": {"type": "object", "properties": {"pidfile": {"type": "string"}}}},
    {"name": "fail", "description": "Answer with an error result", "inputSchema": {"type": "object", "properties": {}}},
]


def reply(rid, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": rid}
    if error is not None:
        msg["error"] = error
    else:
        msg["result"] = result
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def text(s, is_error=False):
    return {"content": [{"type": "text", "text": s}], "isError": is_error}


def main():
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        rid, method = msg.get("id"), msg.get("method")
        if rid is None:  # a notification (notifications/initialized) gets no reply
            continue
        if method == "initialize":
            reply(rid, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                        "serverInfo": {"name": "fake", "version": "1"}})
            if "--stall" in sys.argv:  # a server that answers its handshake and then never reads its input again
                time.sleep(3600)
        elif method == "tools/list":
            reply(rid, {"tools": TOOLS})
        elif method == "tools/call":
            params = msg.get("params") or {}
            name, args = params.get("name"), params.get("arguments") or {}
            if name == "echo":
                reply(rid, text(json.dumps(args, sort_keys=True)))
            elif name == "pid":
                reply(rid, text(str(os.getpid())))
            elif name == "hang":
                with open(args["pidfile"], "w", encoding="utf-8") as f:
                    f.write(str(os.getpid()))
                time.sleep(3600)
            elif name == "fail":
                reply(rid, text("boom", is_error=True))
            else:
                reply(rid, error={"code": -32602, "message": f"unknown tool {name}"})
        else:
            reply(rid, error={"code": -32601, "message": f"no method {method}"})


if __name__ == "__main__":
    main()
