"""T-10539 (c7 of T-10492): a local mail and calendar service for the mail and calendar connectors' tests. start() runs it on
127.0.0.1 in a thread and returns (server, base_url); stop(server) ends it. Every request is recorded in REQUESTS (method, path,
headers, body). It answers only with the bearer token TOKEN; any other answer is 401. Its state is in the module lists, which
reset() clears: MESSAGES (seeded), DRAFTS (saved, never sent), SENT (drafts a person sent), EVENTS (seeded and created).
Routes: GET /messages?q= searches subjects and bodies; GET /messages/ID reads one; POST /drafts saves a draft; POST
/drafts/ID/send sends one; GET /events?start=&end= lists events that overlap the window; POST /events creates one."""
import http.server
import itertools
import json
import threading
import urllib.parse

TOKEN = "fake-mail-token-0123456789"  # pragma: allowlist secret
REQUESTS = []
MESSAGES = {}
DRAFTS = {}
SENT = []
EVENTS = []
_ids = itertools.count(1)


def reset():
    REQUESTS.clear()
    MESSAGES.clear()
    MESSAGES.update({
        "m1": {"id": "m1", "from": "ana@example.test", "subject": "Lunch on Friday", "body": "Noon at the usual place?"},
        "m2": {"id": "m2", "from": "bo@example.test", "subject": "Budget review", "body": "Lunch is not needed; the budget is."},
    })
    DRAFTS.clear()
    SENT.clear()
    EVENTS.clear()
    EVENTS.append({"id": "e1", "title": "Standup", "start": "2026-12-11T09:00:00Z", "end": "2026-12-11T09:15:00Z"})
    EVENTS.append({"id": "e2", "title": "Offsite", "start": "2026-12-20T09:00:00Z", "end": "2026-12-22T17:00:00Z"})


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # the tests read REQUESTS; the console stays quiet
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _serve(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode("utf-8", "replace") if n else ""
        REQUESTS.append({"method": self.command, "path": self.path, "headers": dict(self.headers), "body": raw})
        if self.headers.get("Authorization") != f"Bearer {TOKEN}":
            return self._send(401, {"error": "unauthorized"})
        url = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(url.query)
        parts = [p for p in url.path.split("/") if p]
        if self.command == "GET" and parts == ["messages"]:
            q = (query.get("q") or [""])[0].lower()
            hits = [m for m in MESSAGES.values() if q in (m["subject"] + " " + m["body"]).lower()]
            return self._send(200, {"messages": [{"id": m["id"], "subject": m["subject"]} for m in hits]})
        if self.command == "GET" and len(parts) == 2 and parts[0] == "messages":
            m = MESSAGES.get(parts[1])
            return self._send(200, m) if m else self._send(404, {"error": "no such message"})
        if self.command == "POST" and parts == ["drafts"]:
            data = json.loads(raw or "{}")
            did = f"d{next(_ids)}"
            DRAFTS[did] = {"id": did, **data}
            return self._send(201, {"id": did})
        if self.command == "POST" and len(parts) == 3 and parts[0] == "drafts" and parts[2] == "send":
            draft = DRAFTS.pop(parts[1], None)
            if draft is None:
                return self._send(404, {"error": "no such draft"})
            SENT.append(draft)
            return self._send(200, {"sent": parts[1]})
        if self.command == "GET" and parts == ["events"]:
            start = (query.get("start") or [""])[0]
            end = (query.get("end") or [""])[0]
            hits = [e for e in EVENTS if e["end"] > start and e["start"] < end]
            return self._send(200, {"events": hits})
        if self.command == "POST" and parts == ["events"]:
            data = json.loads(raw or "{}")
            eid = f"e{next(_ids)}"
            EVENTS.append({"id": eid, **data})
            return self._send(201, {"id": eid})
        return self._send(404, {"error": "no such route"})

    do_GET = _serve
    do_POST = _serve


def start():
    """The service on a free loopback port: (server, base_url). Stop it with stop(server)."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def stop(server):
    server.shutdown()
    server.server_close()
