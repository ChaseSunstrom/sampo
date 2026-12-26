"""The clock (T-11018, step 1): clock() is aware UTC now, FOREMAN_NOW pins it for a test (core.now() is that time as
Sampo's ISO text). Stdlib only (see __init__.py).
"""
import datetime
import os


def clock():
    """T-2645: aware UTC now; FOREMAN_NOW (ISO 8601, Z or an offset) pins it so a test can stand on a window's edge.
    A malformed value is ignored."""
    v = os.environ.get("FOREMAN_NOW")
    if v:
        try:
            t = datetime.datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
            return t.astimezone(datetime.timezone.utc) if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            pass
    return datetime.datetime.now(datetime.timezone.utc)


# now() stays in core.py: it reads clock, which tests patch on core (a patch follows the reader)
