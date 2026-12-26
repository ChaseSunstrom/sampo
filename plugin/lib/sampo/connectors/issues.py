"""T-10538 (c9 of T-10492): the issue tracker connector kind. An issues connector sets the url, hosts and other http settings of its
tracker (the http kind's config). Actions: list (read) lists the issues, read (read) reads one, create (act) opens one with a
title and a body, comment (act) adds a comment to one. create and comment change the tracker, so the gateway holds them for a
yes in the default mode. Each action is a thin call of the http kind at a path under the url (through the chat kind's shared
helpers); an issue number is percent-encoded, and a dot segment is refused, so no argument can change the path."""
from sampo.connectors import chat, registry
from sampo.connectors.registry import Action, ConnectorError


class Issues(registry.Kind):
    name = "issues"
    actions = {
        "list": Action("read"),
        "read": Action("read", ("id",)),
        "create": Action("act", ("title", "body")),
        "comment": Action("act", ("id", "body")),
    }

    def call(self, action, args, cfg, env):
        if action == "list":
            return chat.call_http("get", "/issues", None, cfg, env)
        if action == "read":
            return chat.call_http("get", f"/issues/{chat.segment(args, 'id')}", None, cfg, env)
        if action == "create":
            title, body = args.get("title"), args.get("body")
            if not isinstance(title, str) or not title.strip():
                raise ConnectorError("an issue needs a title: a non-empty string")
            if not isinstance(body, str) or not body.strip():
                raise ConnectorError("an issue needs a body: a non-empty string")
            return chat.call_http("post", "/issues", {"title": title, "body": body}, cfg, env)
        if action != "comment":
            raise ConnectorError("unknown issue action")
        number, body = chat.segment(args, "id"), args.get("body")
        if not isinstance(body, str) or not body.strip():
            raise ConnectorError("a comment needs its body, a non-empty string")
        return chat.call_http("post", f"/issues/{number}/comments", {"body": body}, cfg, env)


registry.register(Issues())
