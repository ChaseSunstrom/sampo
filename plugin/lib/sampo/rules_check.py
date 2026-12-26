"""T-14952: the helpers a `RULE:` criterion runs with. A rule states a property over every input of a kind, or over every
interleaving of a small state machine, and its verify command is a test that runs it (`sampo task new ... --ac "RULE: For
every ..., ... :: python3 -m unittest MODULE.CLASS.TEST"`). Standard library only: no Hypothesis, no runner of its own.

explore(): breadth-first search over the states one bounded model reaches. The first state that breaks the invariant is
reported with the shortest trace of steps that reach it; a space over MAX_STATES raises instead of being cut short.
check_rule(): a seeded generator run for a property. The first failing input is shrunk greedily with the shrinker the
caller gives (shrink_list, shrink_text, shrink_int cover the common shapes). The report gives the last failing input
and flags incomplete shrinking. A property returns None when it holds, or the reason it does
not; an exception counts as a failure. Reports are capped at TRACE_CHARS so a hook or a brief can carry them."""
import random
from collections import deque

MAX_STATES = 100_000  # a model over more distinct states than this is too big to search in a test: narrow it
TRACE_CHARS = 2000  # a trace or a shrunk input is cut here: the brief and the hook context take about 2 KB
SHRINK_TRIES = 2000  # candidate limit per failure, including any repeats


class StateSpaceTooLarge(RuntimeError):
    """The model reached more than max_states distinct states: its bounds are wrong, not its rule."""


def explore(initial, step, invariant, *, max_states=MAX_STATES):
    """None when every state reachable from initial satisfies invariant, else {"message", "trace", "state", "states"}.

    step(state) yields (label, next_state) pairs; states must be hashable. invariant(state) returns None when the state is
    fine, else the reason it is not. trace is the labels of the shortest path from initial to the failing state, in order.
    states is how many distinct states were reached before the search ended (it counts the failing one)."""
    if max_states < 1:
        raise StateSpaceTooLarge(f"the initial state alone exceeds max_states={max_states}")
    parent = {initial: None}  # state -> (previous state, label that led here); the initial state has none
    queue = deque([initial])
    while queue:
        state = queue.popleft()
        message = invariant(state)
        if message is not None:
            return {"message": str(message), "trace": _path(parent, state), "state": state, "states": len(parent)}
        for label, nxt in step(state):
            if nxt in parent:
                continue
            if len(parent) >= max_states:
                raise StateSpaceTooLarge(f"more than {max_states} states: narrow the model's bounds (its rule is not at fault)")
            parent[nxt] = (state, label)
            queue.append(nxt)
    return None


def _path(parent, state):
    labels = []
    while parent[state] is not None:
        state, label = parent[state]
        labels.append(label)
    return labels[::-1]


def format_trace(result):
    """The report a builder reads: the reason, then one numbered step per line, capped at TRACE_CHARS."""
    if result is None:
        return "holds"
    lines = [result["message"]] + [f"{i}. {label}" for i, label in enumerate(result["trace"], 1)]
    return _cap("\n".join(lines))


def _fails(prop, value):
    """prop's reason for value, or None when it holds. An exception is a failure with its own text."""
    try:
        reason = prop(value)
    except Exception as e:  # a crash on a generated input is a finding, not an error of the harness
        return f"raised {type(e).__name__}: {e}"
    return None if reason is None else str(reason)


def check_rule(prop, gen, shrink, *, runs=200, seed=0):
    """None when prop holds for runs inputs from gen(rng), else {"input", "message", "run", "seed", "shrinks"} for the
    last failing input shrink() reaches. An extra "shrink_stopped" gives the reason if shrinking was incomplete.
    rng is random.Random(seed): the same seed draws the same inputs."""
    draws = range(runs)
    if not draws:
        raise ValueError("runs must be positive")
    rng = random.Random(seed)
    for run in draws:
        value = gen(rng)
        message = _fails(prop, value)
        if message is None:
            continue
        value, message, shrinks, stopped = _shrink(prop, shrink, value, message)
        result = {"input": value, "message": message, "run": run, "seed": seed, "shrinks": shrinks}
        if stopped:
            result["shrink_stopped"] = stopped
        return result
    return None


def _same_input(a, b):
    if a is b:
        return True
    try:
        return type(a) is type(b) and bool(a == b)
    except Exception:  # generated values need not support comparison
        return False


def _shrink(prop, shrink, value, message):
    """Greedy. Skip self-loops and reversals without retaining every input. Longer cycles still hit the budget."""
    tries, taken = 0, 0
    previous = value
    while True:
        stopped = None
        for cand in shrink(value):
            if tries >= SHRINK_TRIES:
                return value, message, taken, "budget exhausted"
            tries += 1
            if _same_input(cand, value) or _same_input(cand, previous):
                stopped = "cycle"
                continue
            reason = _fails(prop, cand)
            if reason is not None:
                previous, value, message, taken = value, cand, reason, taken + 1
                break
        else:
            return value, message, taken, stopped


def format_failure(result):
    """The report for a check_rule failure: the input and the reason, capped at TRACE_CHARS."""
    if result is None:
        return "holds"
    warning = f"shrink incomplete ({result['shrink_stopped']}): " if result.get("shrink_stopped") else ""
    text = (f"{warning}rule fails on input {result['input']!r} (run {result['run']}, seed {result['seed']}, "
            f"after {result['shrinks']} shrink step(s)): {result['message']}")
    return _cap(text)


def _cap(text):
    return text if len(text) <= TRACE_CHARS else text[:TRACE_CHARS - 3] + "..."


# generators: each takes the rng first and returns one input
def gen_int(rng, lo=0, hi=100):
    return rng.randint(lo, hi)


def gen_text(rng, alphabet, max_len=12):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(0, max_len)))


def gen_list(rng, elem, max_len=8):
    return [elem(rng) for _ in range(rng.randint(0, max_len))]


def gen_choice(rng, options):
    return rng.choice(list(options))


# shrinkers: each yields smaller candidates, smallest-first where it can
def shrink_int(n):
    if n == 0:
        return
    yield 0
    if n < 0:
        yield -n
    half = n // 2 if n > 0 else -((-n) // 2)  # truncate toward zero without converting through float
    if half not in (0, n):
        yield half
    step = n - 1 if n > 0 else n + 1
    if step != n:
        yield step


def shrink_list(xs):
    if not xs:
        return
    yield []
    if len(xs) > 1:
        yield xs[:len(xs) // 2]
        yield xs[len(xs) // 2:]
    for i in range(len(xs)):
        yield xs[:i] + xs[i + 1:]


def shrink_text(s):
    if not s:
        return
    yield ""
    if len(s) > 1:
        yield s[:len(s) // 2]
        yield s[len(s) // 2:]
    for i in range(len(s)):
        yield s[:i] + s[i + 1:]
