---
name: uvicorn
title: uvicorn (Python)
area: python
tags: [python, asgi, server, uvicorn, web]
detect: [dep:uvicorn]
related: [fastapi, starlette, pytest]
---
uvicorn: an ASGI server for Python web apps, run from the command line or started from code with uvicorn.run.

## Verify
- `python -m uvicorn --help`: confirms the server is installed and lists its options for the version in use.
- `python -m pytest -q`: the application tests pass against the ASGI app.
- `curl -sf http://127.0.0.1:8000/health`: a running app answers its health route (adjust host and port to the project).

## Test first
Start the app in a test client and check its health route, so a broken app import fails the test before a server runs.
```python
def test_health_route_answers():
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app)
    assert client.get("/health").status_code == 200
```
The import path and route belong to the project; the test must fail when the app does not import.

## Do
- Give the app as `module:attribute`, and keep the module import free of side effects.
- Set `--host` and `--port` explicitly; the defaults bind to all interfaces in some setups.
- Use `--workers` for CPU-bound apps and one worker with async I/O for most web apps.
- Turn on `--proxy-headers` only behind a proxy you control, and set `--forwarded-allow-ips` to that proxy.
- Set `--timeout-keep-alive` and a request body limit at the proxy, since uvicorn keeps the defaults.
- Use `--reload` only in development; it watches files and restarts the process.

## Avoid
- Running `--reload` in production: it adds a file watcher and restarts on any change. Use a plain run.
- Trusting forwarded headers from any client: `--proxy-headers` with a wide allow list lets a client spoof its address. Name the proxy.
- Binding to 0.0.0.0 by habit: the service becomes reachable from the network. Bind to what you need.
- Starting several workers with a shared in-memory cache: each worker has its own copy and the state diverges. Use a shared store.
- Blocking the event loop in async handlers: one blocking call stalls every request on the worker. Use threads or async I/O.
- Ignoring the lifespan events: startup code that never runs leaves connections or caches unset. Use the lifespan hooks.

## Review
- [ ] The app import has no side effects.
- [ ] Host, port and proxy trust are set explicitly.
- [ ] Reload is off in production.
- [ ] Blocking work is off the event loop.
