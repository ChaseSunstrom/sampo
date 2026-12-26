"""T-10538 (c9 of T-10492): a local chat and issue tracker service for the chat and issues kinds' tests. start() runs it on
127.0.0.1 in a thread and returns (server, base_url); every request is recorded in REQUESTS (method, path, headers, body).
Its paths: GET /channels lists the channels; GET /channels/<c>/messages reads one; POST /channels/<c>/messages posts one.
GET /issues lists the issues; GET /issues/<n> reads one; POST /issues creates one; POST /issues/<n>/comments comments on
one. A path segment is percent-decoded before it is matched, so an encoded slash is one name, as a real service reads it.
reset() empties the store, so each test starts with the same channels and issues."""
import http.server
import json
import threading
import urllib.parse

REQUESTS = []  # one dict per request: method, path, headers, body
CHANNELS = {}  # channel name -> list of messages
ISSUES = {}  # issue number -> {"number", "title", "body", "comments"}
_NEXT = {"message": 1, "issue": 1}


def reset():
    REQUESTS.clear()
    CHANNELS.clear()
    CHANNELS.update({"general": [{"id": 1, "text": "hello"}], "ops": []})
    ISSUES.clear()
    ISSUES[1] = {"number": 1, "title": "first", "body": "seed", "comments": []}
    _NEXT["message"], _NEXT["issue"] = 2, 2


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):  # the tests read REQUESTS, not stderr
        pass

    def _send(self, status, obj):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        REQUESTS[-1]["body"] = raw.decode("utf-8", "replace")
        try:
            return json.loads(raw) if raw else {}
        except ValueError:
            return {}

    def _serve(self):
        REQUESTS.append({"method": self.command, "path": self.path, "headers": dict(self.headers), "body": ""})
        body = self._body() if self.command == "POST" else {}
        parts = [urllib.parse.unquote(p) for p in self.path.split("?", 1)[0].split("/")[1:]]
        if parts == ["channels"] and self.command == "GET":
            return self._send(200, {"channels": sorted(CHANNELS)})
        if len(parts) == 3 and parts[0] == "channels" and parts[2] == "messages":
            name = parts[1]
            if name not in CHANNELS:
                return self._send(404, {"error": "no such channel"})
            if self.command == "GET":
                return self._send(200, {"messages": CHANNELS[name]})
            msg = {"id": _NEXT["message"], "text": str(body.get("text", ""))}
            _NEXT["message"] += 1
            CHANNELS[name].append(msg)
            return self._send(201, {"message": dict(msg, channel=name)})
        if parts == ["issues"] and self.command == "GET":
            return self._send(200, {"issues": [ISSUES[n] for n in sorted(ISSUES)]})
        if parts == ["issues"] and self.command == "POST":
            issue = {"number": _NEXT["issue"], "title": str(body.get("title", "")), "body": str(body.get("body", "")),
                     "comments": []}
            _NEXT["issue"] += 1
            ISSUES[issue["number"]] = issue
            return self._send(201, {"issue": issue})
        if len(parts) >= 2 and parts[0] == "issues" and parts[1].isdigit():
            number = int(parts[1])
            if number not in ISSUES:
                return self._send(404, {"error": "no such issue"})
            issue = ISSUES[number]
            if len(parts) == 2 and self.command == "GET":
                return self._send(200, {"issue": issue})
            if len(parts) == 3 and parts[2] == "comments" and self.command == "POST":
                issue["comments"].append(str(body.get("body", "")))
                return self._send(201, {"comment": {"issue": number, "body": issue["comments"][-1]}})
        return self._send(404, {"error": "no such path"})

    do_GET = _serve
    do_POST = _serve


def start():
    """The service on a free loopback port: (server, base_url). Stop it with stop(server)."""
    reset()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def stop(server):
    server.shutdown()
    server.server_close()
