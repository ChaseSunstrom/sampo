"""T-10540 (c11 of T-10492): a local fake for the docs, storage and CI connector kinds. start() runs it on 127.0.0.1 in a thread
and returns (server, base_url); stop(server) ends it. Every request is recorded in REQUESTS (method, path, headers, body).
Its paths:
  GET  /pages/<id>            a docs page as JSON
  GET  /search?q=...          the pages whose title holds q
  POST /pages/<id>            writes a docs page (answers 200 with the length it stored)
  GET  /objects?prefix=...    the storage keys under a prefix
  GET  /objects/<key>         a stored object's bytes
  POST /objects/<key>         stores the body under the key
  GET  /runs                  the CI runs
  GET  /runs/<id>             one CI run's status
  POST /pipelines/<name>/runs starts a run of a pipeline (answers 202 with the new run)
"""
import http.server
import json
import threading
import urllib.parse

REQUESTS = []
OBJECTS = {}
SEED = {"hello.txt": b"hello"}


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # the tests read REQUESTS; the console stays quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, code, obj):
        self._send(code, json.dumps(obj).encode("utf-8"))

    def _serve(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        REQUESTS.append({"method": self.command, "path": self.path, "headers": dict(self.headers),
                         "body": raw.decode("utf-8", "replace")})
        parts = urllib.parse.urlsplit(self.path)
        seg = [urllib.parse.unquote(s) for s in parts.path.split("/") if s]
        query = urllib.parse.parse_qs(parts.query)
        get, post = self.command == "GET", self.command == "POST"
        if get and seg == ["search"]:
            q = query.get("q", [""])[0]
            return self._json(200, {"results": [{"id": "p1", "title": f"page about {q}"}]})
        if get and len(seg) == 2 and seg[0] == "pages":
            return self._json(200, {"id": seg[1], "title": f"Page {seg[1]}", "body": "text"})
        if post and len(seg) == 2 and seg[0] == "pages":
            return self._json(200, {"id": seg[1], "stored": len(raw)})
        if get and seg == ["objects"]:
            prefix = query.get("prefix", [""])[0]
            keys = sorted(k for k in OBJECTS if k.startswith(prefix))
            return self._json(200, {"objects": [{"key": k, "size": len(OBJECTS[k])} for k in keys]})
        if get and len(seg) == 2 and seg[0] == "objects":
            if seg[1] not in OBJECTS:
                return self._json(404, {"error": "no such object"})
            return self._send(200, OBJECTS[seg[1]], "application/octet-stream")
        if post and len(seg) == 2 and seg[0] == "objects":
            OBJECTS[seg[1]] = raw
            return self._json(200, {"key": seg[1], "stored": len(raw)})
        if get and seg == ["runs"]:
            return self._json(200, {"runs": [{"id": "r1", "status": "success"}]})
        if get and len(seg) == 2 and seg[0] == "runs":
            return self._json(200, {"id": seg[1], "status": "success"})
        if post and len(seg) == 3 and seg[0] == "pipelines" and seg[2] == "runs":
            return self._json(202, {"id": "r2", "pipeline": seg[1], "status": "queued"})
        return self._json(404, {"error": "no such path"})

    do_GET = _serve
    do_POST = _serve


def start():
    """The service on a free loopback port: (server, base_url). Stop it with stop(server). Each start resets the objects
    to SEED, so one test's upload is never another's state."""
    OBJECTS.clear()
    OBJECTS.update(SEED)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def stop(server):
    server.shutdown()
    server.server_close()
