"""T-10540 (c11 of T-10492): the docs connector kind, and the helpers the storage and CI kinds (storage.py, cipipeline.py) share.
Each of the three is a service definition over the http kind: its actions are paths and bodies under the connector's url,
and every request goes through http.Http.call, so the allowlist, the private-address check, the token, the caps and the
timeout all apply to it unchanged. The kind's access classes are the action table below: a page read or a search is read,
a page write is act. perms holds every act until a person's rule allows it, so nothing is written without that yes.

Each answer is the http kind's answer ({ok, status, body, truncated}) plus `data`: the body parsed as JSON, or None when
the body is not JSON (or is cut short by the cap). A name in a path (a page, an object key, a run) is quoted, so a name
cannot add a path segment or a query of its own. A write's body is always given: a missing or null body is refused, never
sent as a GET or as an empty write."""
import json
import urllib.parse

from sampo.connectors import http, registry  # noqa: F401 - http registers the kind over_http calls
from sampo.connectors.registry import Action, ConnectorError

MAX_NAME = 200
REQUIRED = object()  # body_of's default when a body must be given


def quoted(value, what, empty=False, segment=True, key=False):
    """A name as a path segment (segment=True) or a query value (segment=False): text of 1 to MAX_NAME characters (0 when
    empty is allowed), quoted so a slash or a question mark in it stays inside it. A path segment of only dots ("." or
    "..") is refused: quote leaves dots alone, and a server that normalises dot segments would resolve it out of its
    collection. A query value has no such path, so a dot there is fine. A page or run name holds no slash or backslash:
    quote sends them as %2F and %5C, and whether a server decodes those back into a path cannot be known here, so the
    answer would depend on the server. An object key (key=True) keeps its slashes, where they are legitimate."""
    low = 0 if empty else 1
    if not isinstance(value, str) or not low <= len(value) <= MAX_NAME or (not empty and not value.strip()):
        raise ConnectorError(f"{what} is a name of {low} to {MAX_NAME} characters")
    if segment and value in (".", ".."):
        raise ConnectorError(f"{what} may not be a dot segment (a name of only dots)")
    if segment and not key and ("/" in value or "\\" in value):
        raise ConnectorError(f"{what} may not hold a slash or a backslash (a name, not a path)")
    return urllib.parse.quote(value, safe="")


def body_of(args, default=REQUIRED):
    """The body an act sends: args["body"], given as a mapping, a list or text. Omitted, it is `default` when one is named
    and refused otherwise; an explicit null is always refused (it would not be a body). An empty text "" is a body: an
    approved write of "" writes an empty page or object, on purpose."""
    if "body" not in args:
        if default is REQUIRED:
            raise ConnectorError("a write needs a body: a mapping, a list or text")
        return default
    body = args["body"]
    if not isinstance(body, (dict, list, str)):
        raise ConnectorError("a body is a mapping, a list or text (not null)")
    return body


def over_http(method, path, body, cfg, env):
    """One call through the http kind: method "get" (no body) or "post" (a body: a mapping, a list or text). The answer is
    the http answer plus `data`, the body parsed as JSON (None when it is not)."""
    if method == "get":
        out = registry.kind("http").call("get", {"path": path}, cfg, env)
    else:
        out = registry.kind("http").call("post", {"path": path, "body": body}, cfg, env)
    data = None
    text = out.get("body") or ""
    if not out.get("truncated") and text.lstrip()[:1] in ("{", "["):
        try:
            data = json.loads(text)
        except (ValueError, RecursionError):  # a body cut short by the cap, not JSON after all, or nested too deep to parse
            data = None
    # A stored document may itself contain an error field. Only a write returns an action receipt.
    refused = method == "post" and isinstance(data, dict) and (data.get("ok", True) is not True or data.get("error"))
    return {**out, "data": data, "ok": out.get("ok") is True and not refused}


class Docs(registry.Kind):
    name = "docs"
    actions = {
        "get_page": Action("read", ("page",)),
        "search": Action("read", ("query",)),
        "write_page": Action("act", ("page", "body")),
    }

    def call(self, action, args, cfg, env):
        if action == "get_page":
            return over_http("get", f"/pages/{quoted(args.get('page'), 'a page')}", None, cfg, env)
        if action == "search":
            query = quoted(args.get("query"), "a search query", segment=False)
            return over_http("get", f"/search?q={query}", None, cfg, env)
        if action == "write_page":
            path = f"/pages/{quoted(args.get('page'), 'a page')}"
            return over_http("post", path, body_of(args), cfg, env)
        raise ConnectorError(f"the docs kind has no action {action!r}")


registry.register(Docs())
