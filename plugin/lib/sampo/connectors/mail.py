"""T-10539. Mail over HTTP. Replies are saved as service drafts.
Only the outbox delivers a saved draft after a person confirms its ID.
"""
import json
import re
import urllib.parse

from sampo.connectors import http, registry
from sampo.connectors.registry import Action, ConnectorError

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")  # a path segment: no slash, no query mark, no dot-dot
ADDRESS = re.compile(r"[^\s@<>,;\"']+@[^\s@<>,;\"']+")
MAX_QUERY = 500
MAX_SUBJECT = 998  # RFC 5322's line length
MAX_BODY = 200_000


def check_id(value, what):
    """An id that is one path segment, refused by name when it is anything else."""
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ConnectorError(f"{what} is 1 to 128 letters, digits, . _ or -, not {registry._shown(value)}")
    return value


def _text(args, key, cap, required=True):
    value = args.get(key, "" if not required else None)
    if not isinstance(value, str) or (required and not value.strip()):
        raise ConnectorError(f"a mail {key} is text{' (not empty)' if required else ''}")
    if key == "subject" and ("\r" in value or "\n" in value):
        raise ConnectorError("a mail subject must be one line")
    if len(value) > cap:
        raise ConnectorError(f"a mail {key} is at most {cap} characters, not {len(value)}")
    return value


def _recipients(value):
    """One address or a list of them: each an address, with no header break or list separator in it."""
    items = [value] if isinstance(value, str) else value
    if not isinstance(items, list) or not items or len(items) > 100:
        raise ConnectorError("a mail to is an address or a list of up to 100 addresses")
    for addr in items:
        if not isinstance(addr, str) or "\r" in addr or "\n" in addr or not ADDRESS.fullmatch(addr.strip()):
            raise ConnectorError(f"a mail recipient is an address (name@host), not {registry._shown(addr)}")
    return [a.strip() for a in items]


def via_http(action, args, cfg, env):
    """One request through the http kind: `action` is get or post, args its path and body."""
    return registry.kind("http").call(action, args, cfg, env)


def answer(out):
    """The http answer, with its JSON body parsed into data when the body arrived whole and is JSON; else data is None."""
    data = None
    if out.get("ok") and not out.get("truncated"):
        try:
            data = json.loads(out["body"])
        except (ValueError, RecursionError):
            data = None
    refused = isinstance(data, dict) and (data.get("ok", True) is not True or data.get("error"))
    return {**out, "data": data, "ok": out.get("ok") is True and not refused}


class Mail(registry.Kind):
    name = "mail"
    send_modes = ("draft", "ask", "off")
    actions = {"search": Action("read", ("query",)), "read": Action("read", ("id",)),
               "draft": Action("act", ("to", "subject", "body", "in_reply_to")), "send": Action("send", ("draft_id",))}

    def call(self, action, args, cfg, env):
        if action == "search":
            query = _text(args, "query", MAX_QUERY)
            path = "/messages?" + urllib.parse.urlencode({"q": query})
            return answer(via_http("get", {"path": path}, cfg, env))
        if action == "read":
            mid = check_id(args.get("id"), "a mail id")
            return answer(via_http("get", {"path": f"/messages/{mid}"}, cfg, env))
        if action == "draft":
            body = {"to": _recipients(args.get("to")), "subject": _text(args, "subject", MAX_SUBJECT, required=False),
                    "body": _text(args, "body", MAX_BODY)}
            if args.get("in_reply_to") not in (None, ""):
                body["in_reply_to"] = check_id(args.get("in_reply_to"), "a mail id (in_reply_to)")
            return answer(via_http("post", {"path": "/drafts", "body": body}, cfg, env))
        if action == "send":
            self.validate_send(action, args)
            raise ConnectorError("use the gateway to queue a saved mail draft for a person to send")
        raise ConnectorError(f"the mail kind has no action {registry._shown(action)}")

    @staticmethod
    def validate_send(action, args):
        if action != "send" or set(args) != {"draft_id"}:
            raise ConnectorError("a mail send takes only a draft id")
        return check_id(args.get("draft_id"), "a draft id")

    def deliver(self, action, args, cfg, env):
        did = self.validate_send(action, args)
        out = answer(via_http("post", {"path": f"/drafts/{did}/send", "body": {}}, cfg, env))
        data = out["data"]
        # HTTP acceptance alone cannot prove which saved draft the service sent.
        if (out["status"] != 200 or not isinstance(data, dict) or data.get("sent") != did
                or not registry.delivery_confirmed({"ok": True, **data}, expected=did)):
            out["ok"] = False
        return out


registry.register(Mail())
