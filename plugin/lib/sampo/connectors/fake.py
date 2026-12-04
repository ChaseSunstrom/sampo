"""T-10529: the fake connector kind. It keeps everything in memory and records each call in CALLS, so a test of the
permissions, the gateway or the outbox runs against it and never against a service. read looks a key up, act sets one,
send records a message that reaches nobody."""
from sampo.connectors import registry
from sampo.connectors.registry import Action

CALLS = []  # one dict per call: action, args, cfg, env
MEMORY = {}  # what act set, by key


def reset():
    CALLS.clear()
    MEMORY.clear()


class Fake(registry.Kind):
    name = "fake"
    actions = {"read": Action("read", ("key",)), "act": Action("act", ("key", "value")),
               "send": Action("send", ("to", "text"))}

    def call(self, action, args, cfg, env):
        CALLS.append({"action": action, "args": dict(args), "cfg": dict(cfg), "env": dict(env)})
        if action == "act":
            MEMORY[str(args.get("key"))] = args.get("value")
            return {"ok": True}
        if action == "send":
            return {"ok": True, "sent": {"to": args.get("to"), "text": args.get("text")}}
        return {"ok": True, "value": MEMORY.get(str(args.get("key")))}


registry.register(Fake())
