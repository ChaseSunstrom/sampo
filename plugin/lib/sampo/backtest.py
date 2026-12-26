"""T-1058: fm backtest: where a changed rule, known fix or card would have fired on recorded sessions, and how those
calls went. Read-only; it reads the session logs fm replay reads and writes nothing."""
import re

from sampo import replay


def _hand(name, card):
    """T-5612: a calling card's hand patterns (its "hand_patterns" list of regexes, the by-hand Bash runs it would replace),
    compiled by callcards.hand_patterns with the loader's checks, or UsageError naming what's missing."""
    from sampo import callcards
    from sampo import cli
    try:
        pats = callcards.hand_patterns(card)
    except ValueError as e:
        raise cli.UsageError(f"card {name}: {e}")
    if not pats:
        raise cli.UsageError(f'card {name} has no hand patterns: add "hand_patterns": [regex, ...] to its card.json')
    return pats


def cmd_backtest(args):
    from sampo import callcards
    from sampo import cli
    from sampo import lib
    if sum(bool(x) for x in (args.rule, args.fix, args.card)) != 1:
        raise cli.UsageError("fm backtest takes one of --rule REGEX, --fix SIGNATURE, --card NAME")
    card = None  # T-5612: set when NAME is a calling card, whose result bytes are counted too
    if args.rule:
        try:
            rx = re.compile(args.rule)
        except re.error as e:
            raise cli.UsageError(f"--rule is not a regex: {e}")
        hit, what = (lambda ev: bool(rx.search(ev["text"]))), f"rule /{args.rule}/"
    elif args.fix:
        sig = args.fix.lower()  # a fix fires on the failure text, so only on calls that failed
        hit, what = (lambda ev: ev["errored"] and sig in ev["result"].lower()), f"fix `{args.fix}`"
    elif any(x["stem"] == args.card for x in lib.cards()):  # the stack library wins a name both shelves hold
        rx = re.compile(r"(?<![\w-])" + r"[-\s]".join(map(re.escape, args.card.split("-"))) + r"(?![\w-])", re.I)
        hit, what = (lambda ev: bool(rx.search(ev["text"]))), f"card {args.card}"
    else:
        # the cards `sampo card list` shows from this repo, so a name here is one the lead can call
        found, broken = callcards.cards(callcards._root(args), explain_names=True)
        card = found.get(args.card)
        if card is None and args.card in broken:  # a card that fails its load says why (its hand patterns, say)
            raise cli.UsageError(f"card {args.card} is refused at load: {broken[args.card]}")
        if card is None:
            raise cli.UsageError(f"no card named {args.card!r} (fm lib list, or sampo card list for calling cards)")
        pats = _hand(args.card, card)
        # the hook's gate: a Bash call's command line only (a description or other input never matches), cut at
        # callcards.HAND_CHARS; the same words in a Read or an Edit are not a by-hand run
        hit = lambda ev: ev["matched"]  # noqa: E731
        what = f"card {args.card}"
    n = fires = errored = result_bytes = 0
    scanned, fired = set(), set()
    events = (replay.events(args.days, hand_match=lambda cmd: callcards.hand_matches(pats, cmd))
              if card is not None else replay.events(args.days))
    for ev in events:
        n += 1
        scanned.add(ev["session"])
        if not hit(ev):
            continue
        fires += 1
        fired.add(ev["session"])
        errored += bool(ev["errored"])
        if card is not None:
            result_bytes += ev["result_bytes"]
    d = {"fires": fires, "sessions": len(fired), "errored": errored, "calls": n, "scanned_sessions": len(scanned)}
    if card is not None:  # gross: every matching call's output, errored or not, no once-per-session limit
        d["result_bytes"] = result_bytes
        d["tokens_read_est"] = result_bytes // 4
    if not n:
        text = f"no recent session logs in the last {args.days} days: nothing to backtest {what} on"
    else:
        text = (f"{what} would have fired {d['fires']} times in {d['sessions']} session(s) "
                f"of {d['scanned_sessions']} scanned ({d['calls']} calls); {d['errored']} followed by an error")
        if card is not None:
            text += (f"; reading {result_bytes} bytes (about {d['tokens_read_est']} tokens, gross) across the matching "
                     "calls, errored or not, each call counted (no once-per-session limit)")
    return cli.out(args, d, text)
