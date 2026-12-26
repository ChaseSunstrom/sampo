"""T-10539 (c7 of T-10492): the calendar connector kind, over the http kind (T-10533) and the mail kind's request path (mail.py).
A connector sets the same config as an http connector and its token in the first secret ref. The service speaks JSON:
GET /events?start=&end= lists the events that overlap a window (list, read), and POST /events creates one (create, act).
A create is an act, and the gateway's default mode for an act is ask: the event is made only after a person says yes.
Times are ISO 8601 with a time and an offset (or Z); they are sent in UTC, so the service compares one form. An end
that is not after its start is refused before anything is sent."""
import datetime
import re
import urllib.parse

from sampo.connectors import registry
from sampo.connectors.mail import answer, via_http
from sampo.connectors.registry import Action, ConnectorError

WHEN = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d{1,6})?)?(Z|[+-]\d{2}:?\d{2})")
MAX_TITLE = 300


def _when(args, key):
    """An ISO 8601 time with an offset or Z, as UTC: a naive time is refused (its zone is a guess)."""
    value = args.get(key)
    if not isinstance(value, str) or not WHEN.fullmatch(value):
        raise ConnectorError(f"a calendar {key} is an ISO 8601 time with an offset or Z, not {registry._shown(value)}")
    if not value.endswith("Z") and int(value[-2:]) > 59:
        raise ConnectorError("a calendar time needs a valid ISO 8601 offset")
    try:
        when = datetime.datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
        return when.astimezone(datetime.timezone.utc)
    except (ValueError, OverflowError):
        raise ConnectorError(f"a calendar {key} is an ISO 8601 time with an offset or Z, not {registry._shown(value)}") from None


def _window(args):
    start, end = _when(args, "start"), _when(args, "end")
    if end <= start:
        raise ConnectorError("a calendar window's end is after its start")
    return start, end


def _utc(when):
    return when.isoformat().replace("+00:00", "Z")


class Calendar(registry.Kind):
    name = "calendar"
    actions = {"list": Action("read", ("start", "end")), "create": Action("act", ("title", "start", "end"))}

    def call(self, action, args, cfg, env):
        if action == "list":
            start, end = _window(args)
            query = urllib.parse.urlencode({"start": _utc(start), "end": _utc(end)})
            return answer(via_http("get", {"path": f"/events?{query}"}, cfg, env))
        if action == "create":
            title = args.get("title")
            if not isinstance(title, str) or not title.strip() or len(title) > MAX_TITLE:
                raise ConnectorError(f"an event title is text of 1 to {MAX_TITLE} characters")
            start, end = _window(args)
            body = {"title": title, "start": _utc(start), "end": _utc(end)}
            return answer(via_http("post", {"path": "/events", "body": body}, cfg, env))
        raise ConnectorError(f"the calendar kind has no action {registry._shown(action)}")


registry.register(Calendar())
