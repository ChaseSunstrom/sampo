"""T-10538. Chat uses the HTTP connector and the gateway's durable draft mode.
Only an explicit mode.send=auto or delivery of a reviewed outbox item posts to the service.
"""
import json
import urllib.parse

from sampo.connectors import http  # noqa: F401  registers the http kind every call here runs through
from sampo.connectors import registry
from sampo.connectors.registry import Action, ConnectorError


def segment(args, key):
    """A name or number for one path segment, percent-encoded. A dot segment is refused: a server would read it as a step up."""
    v = args.get(key)
    if isinstance(v, bool) or not isinstance(v, (str, int)) or not str(v).strip() or str(v) in (".", ".."):
        raise ConnectorError(f"a {key} is a name or a number, and not a dot segment")
    return urllib.parse.quote(str(v), safe="")


def call_http(action, path, body, cfg, env, *, delivery=False):
    """One call of the http kind, its answer read as the service's JSON: {ok, status, ...the JSON's keys}."""
    args = {"path": path} if body is None else {"path": path, "body": body}
    out = registry.kind("http").call(action, args, cfg, env)
    try:
        data = json.loads(out["body"]) if out["body"] else {}
    except (ValueError, RecursionError):
        data = {"body": out["body"]}
    if not isinstance(data, dict):
        data = {"body": data}
    # A service-level refusal must survive the merge with HTTP metadata.
    ok = out["ok"] and data.get("ok", True) is True and not data.get("error")
    if delivery:
        ok = ok and registry.delivery_confirmed({"ok": True, **data})
    return {**data, "ok": ok, "status": out["status"], "truncated": out["truncated"]}


class Chat(registry.Kind):
    name = "chat"
    send_modes = ("draft", "ask", "auto", "off")
    actions = {
        "channels": Action("read"),
        "messages": Action("read", ("channel",)),
        "send": Action("send", ("channel", "text")),
    }

    def call(self, action, args, cfg, env):
        if action == "channels":
            return call_http("get", "/channels", None, cfg, env)
        channel = segment(args, "channel")
        if action == "messages":
            return call_http("get", f"/channels/{channel}/messages", None, cfg, env)
        if action != "send":
            raise ConnectorError("unknown chat action")
        if cfg.get("mode.send") == "auto":
            return self.deliver(action, args, cfg, env)
        self.validate_send(action, args)
        raise ConnectorError("use the gateway to queue a chat draft")

    @staticmethod
    def validate_send(action, args):
        if action != "send" or set(args) != {"text", "channel"}:
            raise ConnectorError("a chat send takes a channel and text")
        segment(args, "channel")
        if not isinstance(args["text"], str) or not args["text"].strip():
            raise ConnectorError("a chat send needs non-empty text")

    def deliver(self, action, args, cfg, env):
        self.validate_send(action, args)
        channel = segment(args, "channel")
        out = call_http("post", f"/channels/{channel}/messages", {"text": args["text"]}, cfg, env, delivery=True)
        # The chat service acknowledges the created message, including its ID and channel.
        msg = out.get("message")
        if (out["status"] not in (200, 201) or out["truncated"] or not isinstance(msg, dict)
                or not msg.get("id") or isinstance(msg["id"], bool) or not isinstance(msg["id"], (str, int))
                or msg.get("channel") != str(args["channel"]) or msg.get("text") != args["text"]):
            out["ok"] = False
        return out


registry.register(Chat())
