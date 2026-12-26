"""T-10540 (c11 of T-10492): the CI connector kind: a pipeline service over the http kind. list_runs (read) lists the recent runs;
run_status (read) reads one run's status; trigger (act) starts a run of a pipeline with an optional body (a mapping of run
parameters). Omitted, the body is {}: a run with no parameters. An explicit null is refused. A trigger is held by perms until a person's rule allows it. The shared request path and the answer's `data`
are in docs.py."""
from sampo.connectors import registry
from sampo.connectors.docs import body_of, over_http, quoted
from sampo.connectors.registry import Action, ConnectorError


class CiPipeline(registry.Kind):
    name = "cipipeline"
    actions = {
        "list_runs": Action("read", ()),
        "run_status": Action("read", ("run",)),
        "trigger": Action("act", ("pipeline", "body")),
    }

    def call(self, action, args, cfg, env):
        if action == "list_runs":
            return over_http("get", "/runs", None, cfg, env)
        if action == "run_status":
            return over_http("get", f"/runs/{quoted(args.get('run'), 'a run id')}", None, cfg, env)
        if action == "trigger":
            path = f"/pipelines/{quoted(args.get('pipeline'), 'a pipeline name')}/runs"
            return over_http("post", path, body_of(args, default={}), cfg, env)
        raise ConnectorError(f"the cipipeline kind has no action {action!r}")


registry.register(CiPipeline())
