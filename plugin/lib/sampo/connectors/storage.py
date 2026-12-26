"""T-10540 (c11 of T-10492): the storage connector kind: an object store (keys under a prefix) over the http kind. list (read)
lists the keys under a prefix; download (read) fetches one object as text; upload (act) stores a body under a key: text, or a mapping or list that is sent
as JSON. Text only in the answer: the http kind decodes an answer as UTF-8, so binary objects are not carried faithfully
(a binary store needs its own kind). An upload is held by perms until a person's rule allows it. The
shared request path and the answer's `data` are in docs.py."""
from sampo.connectors import registry
from sampo.connectors.docs import body_of, over_http, quoted
from sampo.connectors.registry import Action, ConnectorError


class Storage(registry.Kind):
    name = "storage"
    actions = {
        "list": Action("read", ("prefix",)),
        "download": Action("read", ("key",)),
        "upload": Action("act", ("key", "body")),
    }

    def call(self, action, args, cfg, env):
        if action == "list":
            prefix = quoted(args.get("prefix", ""), "a prefix", empty=True, segment=False)
            return over_http("get", f"/objects?prefix={prefix}", None, cfg, env)
        if action == "download":
            return over_http("get", f"/objects/{quoted(args.get('key'), 'an object key', key=True)}", None, cfg, env)
        if action == "upload":
            path = f"/objects/{quoted(args.get('key'), 'an object key', key=True)}"
            return over_http("post", path, body_of(args), cfg, env)
        raise ConnectorError(f"the storage kind has no action {action!r}")


registry.register(Storage())
