"""T-5069 (T-4313 c1): the thinking arm of a local model, picked from the local-runs A/B rows.

A local model runs a task under one of two thinking arms, "off" or "native" (the exam's pair, louhi.THINK_ARMS). The
local-runs rows say which tasks each arm finished: pick_arm reads them and names the arm that finished more of that
model's tasks, or "" when the rows do not say.

The rule: only a measured task counts (a row with a task name, the model, an arm and a verdict that is a real bool); a
task run twice under one arm is one measured task, its newest row (by ts; the later row on a tie or no ts). Each arm needs
MIN_TASKS measured tasks of its own, and the arm with more finished ones (passed is True) wins; a tie, or an arm short of
MIN_TASKS, gives "" (no pick: the caller's own default applies). Criteria counts never decide. A row that is no dict, names no task, names
another model or an arm of neither kind, or carries no bool verdict is skipped, never an error.

Pure: it reads no file and calls no model and does not change the rows; the caller reads local-runs.jsonl from the state
dir. A row's model is "name+arm" (the last "+" splits, so a name may hold one), or {"name", "arm"}, or a name beside an
"arm" key. Models advise, proof decides: the pick is a default for a call's thinking, and gates no close or merge."""
import math

ARMS = ("off", "native")  # the same pair as louhi.THINK_ARMS; kept here so this module imports nothing
MIN_TASKS = 2  # measured tasks each arm needs before the rows choose between them


def split_model(row):
    """(name, arm) a row's model says; ("", "") when it names no arm of the two."""
    model = row.get("model")
    name, arm = "", row.get("arm")
    if isinstance(model, dict):
        name, arm = model.get("name"), model.get("arm") or arm
    elif isinstance(model, str):
        head, sep, tail = model.rpartition("+")
        if sep and tail in ARMS:
            name, arm = head, tail
        else:
            name = model
    if isinstance(name, str) and name and arm in ARMS:
        return name, arm
    return "", ""


def _when(ts):
    """A sort key for a row's ts: text, an integer or a finite float; a row with none of these sorts before any that has
    one. An int is compared as an int: math.isfinite would raise OverflowError on one too big for a float."""
    if isinstance(ts, str):
        return ("s", ts)
    if isinstance(ts, bool):
        return ("", 0)
    if isinstance(ts, int):
        return ("n", ts)
    if isinstance(ts, float) and math.isfinite(ts):
        return ("n", ts)
    return ("", 0)


def pick_arm(rows, model):
    """"native", "off" or "" for this model's thinking arm, from local-runs rows (see the module's rule)."""
    if not isinstance(model, str) or not model or isinstance(rows, (str, bytes, dict)):
        return ""
    try:
        it = iter(rows)
    except TypeError:
        return ""
    newest = {}  # (arm, task) -> (when, passed)
    for r in it:
        if not isinstance(r, dict):
            continue
        name, arm = split_model(r)
        task, passed = r.get("task"), r.get("passed")
        if name != model or not isinstance(task, str) or not task or not isinstance(passed, bool):
            continue
        got = (_when(r.get("ts")), passed)
        old = newest.get((arm, task))
        if old is None or got[0] >= old[0]:
            newest[(arm, task)] = got
    measured = {arm: 0 for arm in ARMS}  # each arm's own measured tasks
    finished = {arm: 0 for arm in ARMS}
    for (arm, _task), (_when_, passed) in newest.items():
        measured[arm] += 1
        if passed:
            finished[arm] += 1
    if any(measured[arm] < MIN_TASKS for arm in ARMS):
        return ""
    if finished["native"] == finished["off"]:
        return ""
    return "native" if finished["native"] > finished["off"] else "off"
