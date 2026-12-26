"""T-10533 (c4 of T-10492): a local HTTP service for the http connector's tests. start() runs it on 127.0.0.1 in a thread and
returns (server, base_url); every request is recorded in REQUESTS (method, path, headers, body). Its paths:
/echo returns the request's method, path, headers and body as JSON; /big returns BIG_BYTES of text; /fail answers 500 with
the request's headers as its body; /redirect-same 302s to /echo on the same host; /redirect-other 302s to /echo on
localhost, which is another host name for the same server; /loop 302s to itself; /trickle sends a long body one byte at a
time, slowly."""
import http.server
import json
import threading
import time

BIG_BYTES = 1_000_000
REQUESTS = []


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # the tests read REQUESTS; the console stays quiet
        pass

    def _send(self, code, body, headers=()):
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):  # a client that stops reading past its cap is not a server error
            pass

    def _serve(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace") if n else ""
        REQUESTS.append({"method": self.command, "path": self.path, "headers": dict(self.headers), "body": body})
        path = self.path.split("?", 1)[0]
        port = self.server.server_address[1]
        if path == "/redirect-same":
            return self._send(302, b"", [("Location", "/echo")])
        if path == "/redirect-other":
            return self._send(302, b"", [("Location", f"http://localhost:{port}/echo")])
        if path == "/loop":
            return self._send(302, b"", [("Location", "/loop")])
        if path == "/trickle":
            self.send_response(200)
            self.send_header("Content-Length", "100000")
            self.end_headers()
            try:
                for _ in range(200):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.05)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return None
        if path == "/trickle-headers":  # the status line, then a header line that never ends, one byte at a time
            self.wfile.write(b"HTTP/1.0 200 OK\r\nX-Slow: ")
            try:
                for _ in range(200):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.05)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return None
        if path == "/big":
            return self._send(200, b"x" * BIG_BYTES, [("Content-Type", "text/plain")])
        if path == "/fail":
            return self._send(500, json.dumps(dict(self.headers)).encode(), [("Content-Type", "application/json")])
        reply = {"method": self.command, "path": self.path, "headers": dict(self.headers), "body": body}
        return self._send(200, json.dumps(reply).encode(), [("Content-Type", "application/json")])

    do_GET = _serve
    do_POST = _serve


def start():
    """The service on a free loopback port: (server, base_url). Stop it with stop(server)."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def stop(server):
    server.shutdown()
    server.server_close()
