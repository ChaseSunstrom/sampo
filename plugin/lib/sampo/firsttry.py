"""T-10460: a class's measured Haiku first-try rate, read-only. The escalation gate (lanes.escalation) reads these rates; this
module only computes them, so the rate can be looked at before any gate uses it."""
import collections
from fractions import Fraction

RATE_BAND = Fraction(1, 2)  # a class whose Haiku lanes' first finish held under this rate escalates ...
RATE_MIN = 5  # ... once it has this many Haiku lanes; under RATE_MIN lanes the rate is not read


def first_try_rates(rows):
    """T-10460: {class: (rate, n)} over the Haiku builder lanes in rows, each {"class", "model", "passed"}: rate is the
    fraction whose first finish held (exact), n the lanes counted. Lanes built on another model are no Haiku sample."""
    n, ok = collections.Counter(), collections.Counter()
    for r in rows:
        if r.get("model") == "haiku":
            n[r["class"]] += 1
            ok[r["class"]] += bool(r["passed"])
    return {k: (Fraction(ok[k], n[k]), n[k]) for k in n}
