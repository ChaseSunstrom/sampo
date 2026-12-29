"""Select among saved answers with public contract checks, then grade the selection.

These hand-written examples come from the requests. No model sees these probes. This is an
exploratory replay, separate from the original public-only and held-out scores.
"""
import argparse
import json
from pathlib import Path
import textwrap

import smith_large as large
import smith_patch as patch
import smith_sample as sample
import smith_tasks as tasks
from smith_results import read, require, summary

# "names" asks for an API without specifying a name or a return type. Do not impose either.
PROBES = {
    "alignment": """
        import datetime, warnings
        from ledger import invoice, report, text
        doc = invoice.Invoice("R", "City", datetime.date(2024, 2, 1), [invoice.Line("x", 1, 1)])
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            invoice.render(doc)
            report.render_summary([doc])
        for old in ("left", "center", "right"):
            new = getattr(text, old.upper())
            for width in (2, 7):
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always", DeprecationWarning)
                    result = text.pad("abc", width, old)
                    self.assertEqual(text.pad("abc", width, new), result)
                self.assertEqual(len(caught), 1)
                self.assertEqual(caught[0].category, DeprecationWarning)
                self.assertEqual(caught[0].filename, __file__)
        with self.assertRaises(ValueError):
            text.pad("abc", 6, "bad")
    """,
    "interval": """
        from ledger.interval import Interval as I
        from fractions import Fraction as F
        from operator import add, sub, mul, truediv
        for a, b in [(-3, F(-1, 2)), (1, 3), (F(5, 3), 7)]:
            span = I(a, b)
            for q in (F(-1, 3), 2):
                for op in (add, sub, mul, truediv):
                    for reflect in (True, False):
                        def apply(x):
                            return op(q, x) if reflect else op(x, q)
                        ends = [apply(F(x)) for x in (a, b)]
                        out = apply(span)
                        self.assertEqual((out.lo, out.hi), (min(ends), max(ends)))
                        for v in (out.lo, out.hi):
                            self.assertIs(type(v), int if v.denominator == 1 else F)
            self.assertEqual(a & span, I(a))
            self.assertEqual((a-1) | span, I(a-1, b))
            self.assertEqual(hash(span), hash(I(F(a), F(b))))
        with self.assertRaises(ZeroDivisionError):
            1 / I(-1, 0)
        with self.assertRaises(TypeError):
            I(1) + 0.25
    """,
    "wrap": r"""
        from ledger.text import wrap
        for width in range(3, 10):
            with self.assertRaises(ValueError):
                wrap("", width, " " * width)
            for length in range(1, width * 3):
                word = "a" * length
                lines = wrap("\n" + word + "\n \n\n" + word, width, "..", ">")
                chunks = [">" + word[:width-1]]
                chunks.extend(".." + word[i:i+width-2] for i in range(width-1, length, width-2))
                self.assertEqual(lines, chunks + [""] + chunks)
    """,
    "numbering": r"""
        from ledger.numbering import next_number
        seen = set()
        for i in range(5000):
            prefix = "Q" if i % 3 else "QQ"
            number = next_number(prefix)
            self.assertRegex(number, "^" + prefix + "-[0-9]{4,}$")
            self.assertNotIn(number, seen)
            seen.add(number)
    """,
    "filenames": """
        from ledger import invoice, export, customers
        import datetime
        for client, expected in [("a&b+c@d", "a-and-b-plus-c-at-d"), ("!", "customer"),
                                 ("e" * 29 + " dog", "e" * 29)]:
            doc = invoice.Invoice("Q-03", client, datetime.date(2025, 1, 1))
            self.assertEqual(export.filename(doc), expected + "-q-03.csv")
        self.assertEqual(customers.key("a&b+c@d"), "a-b-c-d")
    """,
    "grouping": """
        from ledger import invoice, money
        import datetime
        for value in (100000, 1020304050607):
            doc = invoice.Invoice("Q", "Z", datetime.date(2025, 1, 1), [invoice.Line("z", 1, value)])
            self.assertGreaterEqual(invoice.render(doc).count(f"{value//100:,}.{value%100:02}"), 4)
            self.assertNotIn(",", money.format_amount(value))
    """,
    "taxround": """
        from ledger import invoice
        from fractions import Fraction
        for cents in range(-50, 51):
            for rate in (5, 25, 50):
                line = invoice.Line("a", 1, cents, str(rate))
                self.assertEqual(invoice.line_tax(line), round(Fraction(cents*rate, 100)))
        self.assertEqual(invoice.line_net(invoice.Line("a", 1, 50, "0", "5")), 47)
    """,
    "prices": """
        from ledger.invoice import parse_line
        for mark in ("", "$", "£", "€"):
            for price in ("1234", "1,234"):
                for tail, cents in (("", 0), (".3", 30), (".03", 3)):
                    line = parse_line("1 x Bag @ " + mark + price + tail)
                    self.assertEqual(line.unit_price, 123400 + cents)
        for bad in ("1,23", "1.", "4.234", "£ 5", "-8", "１２"):
            with self.assertRaises(ValueError):
                parse_line("1 x Bag @ " + bad)
    """,
    "ini": r"""
        from ledger.ini import parse
        result = parse("[A]\na = x#y\n ;comment\n  z ; cut\n\n B=t\n[Z]")
        self.assertEqual(result, {"A": {"a": "x#y z", "b": "t"}, "Z": {}})
        with self.assertRaisesRegex(ValueError, "line 3"):
            parse("[A]\nk=v\n[A]")
    """,
    "lexer": r"""
        from ledger.lexer import tokenize
        for code, value in zip("nt'\"\\", "\n\t'\"\\"):
            text = "x**'a\\" + code + "b'"
            self.assertEqual(tokenize(text), [("name", "x", 0), ("op", "**", 1), ("string", "a"+value+"b", 3)])
        for bad in ("25e", "4.", "6_0", "é", "'x\\p'", "'x\ny'"):
            with self.assertRaisesRegex(ValueError, "position 2"):
                tokenize("3+" + bad)
    """,
}


def checks(name):
    if name not in PROBES:
        return {}
    code = "import unittest\n\nclass Contract(unittest.TestCase):\n    def test_properties(self):\n"
    return {"tests/test_properties.py": code + textwrap.indent(textwrap.dedent(PROBES[name]).strip(), "        ") + "\n"}


def controls():
    for task in tasks.queue_suite.TASKS:
        name = task["name"]
        if name not in PROBES:
            continue
        base, _, _ = sample.inputs(task, "request")
        reference = large.extra.edited(base, task["files"])
        suite = checks(name)
        require(not tasks.check(base, suite), "original passed " + name)
        ok, detail = tasks.verify(reference, suite)
        require(ok, f"{name} reference failed {detail}")
        print(name, "ok")


def choose(base, tests, items):
    """Choose only by public checks, or decline both. Never examine a held-out grade here."""
    for number, item in enumerate(items, 1):
        if item["reason"] == "length":
            continue
        try:
            source, _ = patch.decode(base, item["reply"])
        except ValueError:
            continue
        if source != base and tasks.check(source, tests):
            return number, source
    return 0, None


def compare(original, fresh):
    cfg = read(fresh / "plan.json")
    require(cfg == sample.settings(cfg["local_id"]), "sampling plan changed")
    require(read(original / "plan.json") == large.plan(sample.MODEL, cfg["local_id"]), "original run changed")
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    rows = []
    for i, (name, mode) in enumerate(cfg["cases"], 1):
        task = lookup[name]
        base, tests, messages = sample.inputs(task, mode)
        visible = {**tests, **checks(name)}
        if mode == "example":
            visible["tests/test_contract.py"] = tasks.example(name)
        answers = []
        for root in (original, fresh):
            folder = root / f"{i:02d}-{name}"
            with (folder / "events.jsonl").open() as log:
                require(json.loads(next(log)) == dict(event="request", messages=messages), "prompt changed")
                answer = json.loads(next(log))
            require(answer["event"] == "answer" and read(folder / "score.json")["elapsed_seconds"] < tasks.SECONDS,
                    "two complete in-budget generations required")
            answers.append(answer)
        selected, source = choose(base, visible, answers)
        passed = bool(selected and large.grade(task, tests, source, base, "verified")["passed"])
        usage = {k: sum(a[k] for a in answers) for k in ("input_tokens", "output_tokens")}
        rows.append(dict(task=name, mode=mode, selected=selected, calls=2, **usage,
                         terminal="verified" if selected else "abstain", passed=passed))
    return {key: dict(summary=summary(group), attempts=group) for key, group in (("six", rows[:6]), ("eight", rows[6:]))}


def prior(args):
    """Audit previously accepted candidates without changing the historical scores."""
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    groups = {}
    cases = large.plan(sample.MODEL, "unused")["cases"]
    for key in ("repair", "qwen", "mimo", "single", "original"):
        root = getattr(args, key)
        subset = cases if key == "original" else (cases[:6] if key == "repair" else cases[6:])
        rows = []
        for i, (name, mode) in enumerate(subset, 1):
            folder = root / f"{i:02d}-{name}"
            task = lookup[name]
            base, tests, messages = sample.inputs(task, mode)
            if mode == "example":
                tests["tests/test_contract.py"] = tasks.example(name)
            if key == "repair":
                if read(folder / "score.json")["terminal"] != "verified":
                    continue
                source = read(folder / "candidate.json")
                # Reapply the same package boundaries to the cached candidate.
                require(set(source) >= set(base), "files missing")
                text = "\n".join(f"@@ file {p}\n{v}@@ end" for p, v in source.items() if base.get(p) != v)
                require(large.compact.apply(base, text) == source, "invalid candidate")
            else:
                with (folder / "events.jsonl").open() as log:
                    query, answer = json.loads(next(log)), json.loads(next(log))
                require(query["event"] == "request" and query["messages"] == messages, "prompt changed")
                if answer["event"] != "answer" or answer["reason"] == "length":
                    continue
                require(answer.get("seconds", 0) < tasks.SECONDS, "expired reply")
                try:
                    source = (patch.decode(base, answer["reply"])[0] if key == "original"
                              else large.repair.parse(base, answer["reply"]))
                except ValueError:
                    continue
            if not tasks.check(source, tests):
                continue
            probe = tasks.check(source, checks(name)) if name in PROBES else None
            held = tasks.check(source, {task["hidden"]: task["tests"]})
            rows.append(dict(index=i, task=name, probe=probe, held_out=held))
        groups[key] = rows
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path)
    parser.add_argument("--fresh", type=Path)
    parser.add_argument("--self-test", action="store_true")
    for cohort in ("repair", "qwen", "mimo", "single"):
        parser.add_argument("--" + cohort, type=Path)
    args = parser.parse_args()
    if args.self_test:
        controls()
    elif all((args.original, args.repair, args.qwen, args.mimo, args.single)):
        print(json.dumps(prior(args), indent=2))
    elif args.original and args.fresh:
        print(json.dumps(compare(args.original, args.fresh), indent=2))
    else:
        parser.error("use --self-test or supply --original and --fresh")
