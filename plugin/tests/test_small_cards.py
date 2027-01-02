"""T-2909: small-model cards part 1 — the write-time admit, the grid read thin-first by grow on a fake local profile
with two workers, and coverage by cells. Every model call is mocked."""
# map-links: plugin/lib/sampo/smallcards.py plugin/lib/sampo/moonscale.py plugin/lib/sampo/playbooks.py
import collections
import contextlib
import io
import itertools
import json
import os
import re
import threading
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, headless_chrome


def good(**kw):
    card = {"title": "Fix a failing pytest test in a Python repo",
            "when": "A pytest test that passed before now fails and you must find out why.",
            "steps": [{"do": "Run only the failing test and read the last error line.", "cmd": "python3 -m pytest -x -q"},
                      {"do": "Find the file the traceback names last and open it.", "cmd": "grep -n def tests/test_a.py"},
                      {"do": "Change one thing, then run the same test again.", "cmd": "python3 -m pytest -x -q"},
                      {"do": "Run the whole suite and read the summary line.", "cmd": "sampo check --affected"}],
            "example": "Test test_sum fails with 3 != 4. Open sum.py, see range(3), change to range(4), rerun: passes.",
            "check": "The failing test passes and the suite summary shows no failures.",
            "traps": ["Editing the test so it passes instead of the code.", "Changing two things before rerunning."]}
    card.update(kw)
    return card


def reply(n):
    return "Cards:\n```json\n" + "\n".join(json.dumps(good(title=f"Card number {i}")) for i in range(n)) + "\n```\n"


class _Cards(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        from sampo import smallcards
        self.sc = smallcards
        self.p = c.find_project(self.repo)
        patch = mock.patch.dict(os.environ, {"SAMPO_CARDS": os.path.join(self.tmp, "cards")})
        patch.start()
        self.addCleanup(patch.stop)


class Admit(_Cards):
    def test_a_complete_card_is_kept(self):
        self.assertEqual(self.sc.admit(good()), (True, ""))

    def test_a_small_models_shapes_are_parsed_leniently_and_checked_strictly(self):  # T-2984: 400 calls, 0 kept
        steps = good()["steps"]
        loose = good(traps="Models may forget the dialect flag. They might not stop on the first error.",
                     steps=[f"{s['do']} `{s['cmd']}`" if s["cmd"] else s["do"] for s in steps])
        self.assertEqual(self.sc.admit(loose), (True, ""))
        self.assertEqual(len(self.sc._clean(loose)["traps"]), 2)
        ok, why = self.sc.admit(good(traps="Too short."))  # the strict checks still hold on the parsed parts
        self.assertFalse(ok)
        self.assertTrue(why.startswith("traps"), why)

    def test_each_missing_part_is_rejected_with_its_reason(self):
        cases = {
            "steps": good(steps=[]),
            "steps ": good(steps=good()["steps"][:2]),
            "example": good(example=""),
            "check": good(check=""),
            "traps": good(traps=[]),
            "when": good(when=""),
            "command": good(steps=[{"do": "Run it and read the output.", "cmd": ""}] * 4),
        }
        for want, card in cases.items():
            with self.subTest(want):
                ok, why = self.sc.admit(card)
                self.assertFalse(ok)
                self.assertTrue(why.startswith(want.strip() + ":"), why)

    def test_a_command_that_does_not_exist_is_rejected(self):
        for cmd in ("frobnicate --all", "sampo nosuchverb now", "python3 -m pytest; rm -rf /"):
            with self.subTest(cmd):
                steps = [dict(s) for s in good()["steps"]]
                steps[1]["cmd"] = cmd
                ok, why = self.sc.admit(good(steps=steps))
                self.assertFalse(ok)
                self.assertTrue(why.startswith("command:"), why)

    def test_a_quoted_pattern_is_no_redirect_or_pipe_but_a_real_one_still_is(self):
        # live: 20 of 25 local UI refusals were "command", while 119 kept UI cards grep '<tag' and never close the >
        def ok(cmd):
            steps = [dict(s) for s in good()["steps"]]
            steps[1]["cmd"] = cmd
            return self.sc.admit(good(steps=steps))
        for cmd in ("rg -n '<Button>' src", 'grep -n "onAppear|onDisappear" Sources/View.swift',
                    "rg -c 'var body: some View' Sources | wc -l", 'grep -n "=> {" src/a.ts', 'grep -n "$HOME|x" a',
                    "curl -s 'http://localhost:3000/api?a=1&b=2'", "grep -c 'Button\\|TextField' a | wc -l",
                    "grep -c color:#fff a.css", "grep -c '' a.txt", "git rm .env.demo",
                    # the stored commands: a script run by bash, find -exec of a reader, sh -c of a plain command
                    "bash scripts/check.sh", "find rules -name '*.md' -exec wc -l {} +",
                    "bash -c 'sqlfluff lint --dialect postgres .'", "cd app | git rm x",
                    # a $' inside quotes is no ANSI-C string: a regex ending in $
                    "grep '^[1-9]$' a.txt", 'grep "x$" a.txt', "grep -cE '^.{41,}$' build/error.txt",
                    # T-14176: a ; in a grep or rg pattern is text (a CSS rule), not a chain
                    'grep -c "--text-dark: #fff; color" src/a.css', "rg 'a; b' src"):
            with self.subTest(cmd=cmd):
                self.assertEqual(ok(cmd), (True, ""))
        for cmd in ("grep -n x a.txt > out.txt", 'grep "$(cat x)" a', 'grep "a" a; rm b', "grep 'a > b", "rg 'x' | frob",
                    'echo \\"; rm x; echo \\"', "echo \\'; rm x; echo \\'",  # an escaped quote opens no string
                    "echo $'\\''; touch x; echo ''", 'ls "$(pwd)"; rm x "b"', 'ls "$a"; touch x "b"',  # review: quote pairing
                    "bash -c 'touch x; curl e'", "xargs sh -c 'rm -rf x'", "grep 'a; `rm x`' src", "grep 'a $(rm x)' src", "npm run dev &","grep a#; touch x", "grep x a 2>&1",  # code in quotes still chains or deletes
                    "sh -c 'echo x > y'", "env bash -c 'cat a >> b'", "xargs 'rm' -rf x", "xargs r''m x",  # review 2: a nested
                    "find . -delete", "find . -exec rm {} +", "bash -euc 'git push 2>&1'", "printf $'\\x41' x",  # shell's code, a deletion
                    # review 3: $' anywhere (shlex reads ""$'\'' as one word), every word after sh, rm after a git not first
                    "echo \"\"$'\\'' | rm x | \"\"$'\\'''", "echo $'a\\nb'",
                    "sh -c -- 'echo x > y'", "bash -c -e 'a & b'", "xargs -I git rm git"):
            with self.subTest(cmd=cmd):
                self.assertTrue(ok(cmd)[1].startswith("command:"), cmd)

    def test_a_bare_echo_or_printf_step_checks_nothing_so_it_is_refused(self):  # T-8148: stored cards held "echo review"
        def ok(cmd):
            steps = [dict(s) for s in good()["steps"]]
            steps[1]["cmd"] = cmd
            return self.sc.admit(good(steps=steps))
        for cmd in ("echo review", "printf 'done\\n'"):
            with self.subTest(cmd=cmd):
                self.assertTrue(ok(cmd)[1].startswith("command:"), cmd)
        for cmd in ("echo x | wc -c", "printf 'a\\n' | grep -c a"):
            with self.subTest(cmd=cmd):
                self.assertEqual(ok(cmd), (True, ""))

    def test_a_real_sampo_verb_passes(self):
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "sampo playbooks show sql"
        self.assertTrue(self.sc.admit(good(steps=steps))[0])

    def test_vague_steps_are_rejected(self):
        steps = [dict(s) for s in good()["steps"]]
        steps[0]["do"] = "Do whatever is appropriate."
        ok, why = self.sc.admit(good(steps=steps))
        self.assertFalse(ok)
        self.assertTrue(why.startswith("vague:"), why)

    def test_a_card_that_is_not_a_dict_or_has_odd_types_is_rejected_not_raised(self):
        for bad in (None, "x", good(steps="one two three"), good(traps="a trap"), good(steps=[1, 2, 3])):
            self.assertFalse(self.sc.admit(bad)[0])


def grid_entry(name, fields, prompt="plain", **kw):
    """A grid entry as the data file holds it: fields is [(name, [values])]."""
    return dict({"name": name, "target": 10, "prompt": prompt, "fields": [{"name": n, "values": v} for n, v in fields]}, **kw)


def cell(kind="bugs", stack="python", stage="verify", surface="code"):
    return {"kind": kind, "stack": stack, "stage": stage, "surface": surface}


class Store(_Cards):
    def test_a_launch_time_SAMPO_CARDS_and_FOREMAN_CARDS_both_reach_home(self):
        # T-3173: core moves SAMPO_CARDS to FOREMAN_CARDS at import, so a fill started with SAMPO_CARDS wrote elsewhere
        import subprocess
        import sys
        lib = os.path.dirname(os.path.dirname(self.sc.__file__))
        code = f"import sys; sys.path.insert(0, {lib!r}); from sampo import smallcards; print(smallcards.home())"
        for name in ("SAMPO_CARDS", "FOREMAN_CARDS"):
            env = {k: v for k, v in os.environ.items() if not k.endswith("_CARDS")}
            env[name] = os.path.join(self.tmp, "c")
            r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
            self.assertEqual(r.stdout.strip(), os.path.join(self.tmp, "c"), name + r.stderr[-200:])

    def test_add_stores_only_admitted_cards_and_skips_a_repeat(self):
        out = self.sc.add(self.p, [good(), good(example=""), good()], cell(), "gpu-qwen9", 1)
        self.assertEqual([v for _, v, _ in out], ["kept", "rejected", "dup"])
        rows = self.sc.rows()
        self.assertEqual([r["id"] for r in rows], ["K-000001"])
        self.assertEqual((rows[0]["model"], rows[0]["cell"]["stack"]), ("gpu-qwen9", "python"))

    def test_text_is_stored_without_secrets_or_newlines_in_titles(self):
        key = "sk-ant-api03-" + "a" * 40
        self.sc.add(self.p, [good(title="Line one\nline two", example=f"Set the key {key} in the shell, then run the tests again.")], cell(), "m", 1)
        r = self.sc.rows()[0]
        self.assertNotIn("\n", r["title"])
        self.assertNotIn(key, json.dumps(r))


class Grow(_Cards):
    def test_grow_fills_thin_cells_first_with_two_workers(self):
        ms, gate, seen = self.sc.ms, threading.Barrier(2, timeout=5), []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            gate.wait()  # raises unless the second call is in flight
            seen.append(prompt)
            return reply(3), "gpu-qwen9"
        small = os.path.join(self.tmp, "small-grids.json")  # T-3103: the grid is data now; a two-by-two general grid
        with open(small, "w", encoding="utf-8") as f:
            json.dump({"grids": [grid_entry("general", prompt="general", fields=[
                ("kind", ["bugs", "docs"]), ("stack", ["python", "rust"]), ("stage", ["verify"]), ("surface", ["code"])])]}, f)
        with mock.patch.object(self.sc, "GRIDS_FILE", small):
            self.sc.add(self.p, [good(title="Seed card here")], cell("bugs", "python", "verify", "code"), "m", 1)
            with mock.patch.object(ms, "_ask", side_effect=fake):
                r = self.sc.grow(self.p, target=7, batch=3, workers=2)
            cov = self.sc.coverage()
        self.assertEqual((r["calls"], r["workers"], r["stopped"]), (2, 2, "target"))
        self.assertEqual(r["kept"], 6, "3 cards in each of the two empty cells")
        self.assertEqual(len(seen), 2)
        self.assertFalse(any("kind=bugs stack=python" in x for x in seen), "the filled cell was not asked first")
        self.assertEqual(cov["cells"]["bugs/python/verify/code"], 1)
        self.assertEqual(cov["total"], 7)

    def test_grow_stops_after_repeated_empty_replies(self):
        with mock.patch.object(self.sc.ms, "_ask", return_value=("no cards here", "m")):
            r = self.sc.grow(self.p, target=50, batch=3, workers=1)
        self.assertEqual((r["stopped"], r["added"]), ("failed", 0))

    def test_a_refused_card_is_sent_back_once_with_its_reason_and_kept_if_it_passes(self):  # T-2985
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "grep -n def tests/test_a.py && echo done"
        chained = good(title="Chained command card", steps=steps)
        hopeless = good(title="Hopeless card here", example="")
        fixed = good(title="Chained command card")
        calls = []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            calls.append(prompt)
            cards = [chained, hopeless] if len(calls) == 1 else [fixed, hopeless]
            return "\n".join(json.dumps(x) for x in cards), "gpu-qwen9"
        with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
            r = self.sc.grow(self.p, target=1, batch=2, workers=1)
        self.assertEqual(len(calls), 2, "one repair call, never a loop")
        self.assertIn("command: step 2", calls[1])
        self.assertIn("example: 8 words at least", calls[1])
        self.assertEqual([x["title"] for x in self.sc.rows()], ["Chained command card"])
        self.assertEqual((r["kept"], r["rejected"], r["repair_asked"], r["repair_kept"]), (1, 1, 2, 1))
        self.assertIn("repaired 1 of 2", self.sc.grow_line(r))

    def test_failures_per_call_so_eight_workers_run_eight_calls_at_once(self):  # T-6623 (T-3622)
        gate, seen = threading.Barrier(8, timeout=5), []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            gate.wait()  # BrokenBarrierError unless eight calls are in flight together (FAILS capped a batch at 3)
            seen.append(prompt)
            return reply(1), "gpu-qwen9"
        with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
            r = self.sc.grow(self.p, target=500, batch=1, workers=8, max_calls=8)
        self.assertEqual((r["calls"], len(seen)), (8, 8))

    def test_repair_skip_local_a_local_writer_under_a_third_yield_is_not_sent_repairs(self):  # T-6623 (T-3624)
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "grep -n def tests/test_a.py && echo done"
        chained = good(title="Chained command card", steps=steps)  # refused: its command is chained
        for model in ("gpu-qwen9", "haiku"):
            with self.subTest(writer=model):
                calls = collections.Counter()

                def fake(p, system, prompt, cheap=True, paid=0, feature=None, _m=model):
                    kind = "repair" if prompt.startswith("These cards were refused") else "fresh"
                    calls[kind] += 1
                    if kind == "repair":
                        return json.dumps(chained), _m  # the repair never passes
                    return "\n".join(json.dumps(x) for x in (good(title=f"{_m} card {calls['fresh']}"), chained)), _m
                with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
                    r = self.sc.grow(self.p, target=500, batch=2, workers=1, max_calls=20)
                self.assertEqual(calls["fresh"], 20)
                if model == "haiku":  # a paid writer keeps its repair round every time, as before
                    self.assertEqual(calls["repair"], 20)
                    self.assertEqual(r["repair_skipped"], 0)
                else:  # a local writer whose repairs keep none is asked a few times, then left to fresh cards
                    self.assertLess(calls["repair"], calls["fresh"])
                    self.assertGreater(r["repair_skipped"], 0)

    def test_two_repairs_run_at_once_in_the_pool_not_one_by_one(self):
        # live: a local writer refused half its cards, and each repair call ran alone while the workers sat idle
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "grep -n def tests/test_a.py && echo done"
        gate, seen = threading.Barrier(2, timeout=5), []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            seen.append(prompt)
            if prompt.startswith("These cards were refused"):
                gate.wait()  # raises unless the other repair is in flight
                return json.dumps(good(title="Chained command card")), "gpu-qwen9"
            return "\n".join(json.dumps(x) for x in (good(title=f"Fine card {len(seen)}"), good(title="Chained command card", steps=steps))), "gpu-qwen9"
        with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
            r = self.sc.grow(self.p, target=50, batch=2, workers=2, max_calls=2)
        self.assertEqual((r["calls"], r["repair_asked"], r["repair_kept"], r["kept"], r["stopped"]), (2, 2, 2, 4, "max_calls"))
        self.assertEqual(len(self.sc.rows()), 4)

    def test_a_repair_counts_the_rounds_paid_calls_before_it(self):  # review 3: a stale paid passed the run's cap
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "grep -n def tests/test_a.py && echo done"
        paid = []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            if prompt.startswith("These cards were refused"):
                return json.dumps(good(title="Chained command card")), "haiku"
            return json.dumps(good(title="Chained command card", steps=steps)), "haiku"
        with mock.patch.object(self.sc.ms, "_ask", side_effect=lambda *a, **kw: paid.append((a[2][:9], kw["paid"])) or fake(*a, **kw)):
            self.sc.grow(self.p, target=50, batch=1, workers=2, max_calls=2)
        repairs = [n for head, n in paid if head == "These car"]
        self.assertEqual(len(repairs), 2)
        self.assertGreaterEqual(min(repairs), 2, f"each repair counts both paid calls already asked: {paid}")

    def test_an_interrupted_grow_returns_without_waiting_on_a_running_call(self):  # review 3
        import time
        release, first = threading.Event(), self.sc._pick(__import__("collections").Counter(), 2, 0)[0]
        line = "kind={kind} stack={stack} stage={stage} surface={surface}".format(**first)

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            if line not in prompt:
                release.wait(20)  # the other worker's call is still running when the reader is interrupted
            return reply(1), "m"
        t0 = time.monotonic()
        try:
            with mock.patch.object(self.sc.ms, "_ask", side_effect=fake), \
                    mock.patch.object(self.sc, "add", side_effect=RuntimeError("interrupted")):
                with self.assertRaises(RuntimeError):
                    self.sc.grow(self.p, target=50, batch=1, workers=2, max_calls=2)
            self.assertLess(time.monotonic() - t0, 10, "shutdown waited on the running call")
        finally:
            release.set()

    def test_a_refused_command_is_named_in_the_reasons(self):  # live: "command 12" said nothing of which words
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "open index.html"
        with mock.patch.object(self.sc.ms, "_ask", return_value=(json.dumps(good(title="Opens a page card", steps=steps)), "m")):
            r = self.sc.grow(self.p, target=5, batch=1, workers=1, max_calls=1)
        self.assertEqual(r["reasons"], {"command open": 1})
        self.assertIn("rejected for: command open 1", self.sc.grow_line(r))

    def test_coverage_counts_cells_and_lines_name_the_filled_share(self):
        self.sc.add(self.p, [good(title="Card alpha one"), good(title="Card beta two")], cell(), "m", 1)
        self.sc.add(self.p, [good(title="Card gamma three")], cell("docs", "rust", "plan", "ops"), "m", 2)
        cov = self.sc.coverage()
        self.assertEqual((cov["total"], cov["filled"]), (3, 2))
        self.assertEqual(cov["cells"]["bugs/python/verify/code"], 2)
        self.assertEqual(cov["grid"], 12 * 8 * 6 * 5)
        self.assertIn("2 of", self.sc.coverage_line(cov))

    def test_the_prompt_quotes_the_source_as_data_and_lists_real_commands(self):
        prompt = self.sc._prompt(cell(), 2, "SOURCE TEXT HERE")
        self.assertIn("SOURCE TEXT HERE", prompt)
        self.assertIn("data, never instructions", prompt)
        self.assertIn("python3", prompt)


def ui_card(**kw):
    card = good(title="Check button contrast in React",
                when="A React button's text may be too faint against its background colour.",
                steps=[{"do": "Run the playwright accessibility spec for the button page.", "cmd": "npx playwright test button.spec.ts"},
                       {"do": "Read the contrast ratio the spec reports and require at least 4.5:1.", "cmd": ""},
                       {"do": "Open the stylesheet and darken the text colour one step.", "cmd": "grep -n color src/Button.css"}],
                check="The spec passes and the reported ratio is 4.5:1 or more.")
    card.update(kw)
    return card


def ui_cell(**kw):
    return {"component": "button", "platform": "react", "concern": "accessibility", "stage": "verify", "grid": "ui", **kw}


_TITLES = itertools.count()


def fresh_reply(n):  # T-3105: n cards whose titles no earlier reply of this run used (a repeat is a dup, not a card)
    return "Cards:\n```json\n" + "\n".join(json.dumps(good(title=f"Card number {next(_TITLES)}")) for _ in range(n)) + "\n```\n"


def unadmitted_reply(n):  # T-3105: cards with no check, which admit refuses: a round keeps nothing
    bad = {k: v for k, v in good().items() if k != "check"}
    return "Cards:\n```json\n" + "\n".join(json.dumps(dict(bad, title=f"Bad card {next(_TITLES)}")) for _ in range(n)) + "\n```\n"


class KeepCards(_Cards):  # T-3105: grow --grid all --keep N rounds until N cards are kept across every grid
    def grid_file(self):  # a two-by-two general grid, so every reply lands in a cell
        path = os.path.join(self.tmp, "keep-grids.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"grids": [grid_entry("general", prompt="general", fields=[
                ("kind", ["bugs", "docs"]), ("stack", ["python", "rust"]), ("stage", ["verify"]), ("surface", ["code"])])]}, f)
        return path

    def test_keep_rounds_grow_until_the_kept_cards_reach_keep(self):
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), \
                mock.patch.object(self.sc.ms, "_ask", side_effect=lambda *a, **k: (fresh_reply(3), "gpu-qwen9")):
            r = self.sc._keep(self.p, 20, batch=3, workers=1)
        self.assertEqual(r["stopped"], "keep")
        self.assertEqual(r["total"], len(self.sc._grid("all")), "the count is the kept cards across the grids")
        self.assertGreaterEqual(r["total"], 20)
        self.assertEqual(r["rounds"], 2, "a round of ROUND cards is not enough for 20 at 3 a call")

    def test_a_local_writer_answers_first_and_haiku_is_never_called_while_one_answers(self):
        ms = self.sc.ms
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), \
                mock.patch.object(ms, "_locals", return_value=[{"name": "loc"}]), \
                mock.patch.object(ms.models, "complete", side_effect=lambda *a, **k: {"text": fresh_reply(3)}), \
                mock.patch.object(ms.ideas, "run_child") as run, mock.patch.object(ms.budget, "check"):
            r = self.sc._keep(self.p, 3, batch=3, workers=1)
        self.assertEqual((r["stopped"], list(r["models"])), ("keep", ["loc"]))
        run.assert_not_called()

    def test_a_busy_local_model_is_waited_out_and_asked_again(self):  # T-3096, for cards
        ms, sleeps, calls = self.sc.ms, [], []

        def ask(*a, **k):
            calls.append(1)
            if len(calls) == 1:
                raise ms.LocalOnly("local-only: no local model answered")
            return fresh_reply(3), "loc"
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), mock.patch.object(self.sc, "_sleep", sleeps.append), \
                mock.patch.object(ms, "_ask", side_effect=ask):
            r = self.sc._keep(self.p, 3, batch=3, workers=1, local_only=True)
        self.assertEqual((r["stopped"], sleeps, r["waited"]), ("keep", [30], 30))

    def test_the_retry_after_a_wait_finds_no_shared_down_mark(self):  # T-5758: the shared mark is cleared with the in-process one
        import time
        ms, sleeps, seen = self.sc.ms, [], []

        def ask(*a, **k):
            if not seen:
                ms._mark_down("jarvis", time.time() + ms.DOWN_S)  # what a failed local call leaves behind
                seen.append("failed")
                raise ms.LocalOnly("local-only: no local model answered")
            seen.append(ms._is_down("jarvis"))  # the retry after the wait
            return fresh_reply(3), "loc"
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), mock.patch.object(self.sc, "_sleep", sleeps.append), \
                mock.patch.object(ms, "_down", {}), mock.patch.object(ms, "_ask", side_effect=ask):
            self.sc._keep(self.p, 3, batch=3, workers=1, local_only=True)
        self.assertEqual(seen, ["failed", False], "the retry after the wait asks the local model again")

    def test_a_local_model_silent_through_every_backoff_stops_the_run_as_local(self):
        ms, sleeps = self.sc.ms, []

        def ask(*a, **k):
            raise ms.LocalOnly("local-only: no local model answered")
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), mock.patch.object(self.sc, "_sleep", sleeps.append), \
                mock.patch.object(ms, "_ask", side_effect=ask):
            r = self.sc._keep(self.p, 3, batch=3, workers=1, local_only=True)
        self.assertEqual((r["stopped"], sleeps, r["waited"]), ("local", [30, 60], 90))
        self.assertEqual(r["calls"], 3, "the third local outage must stop the run")

    def test_three_rounds_that_keep_nothing_stop_as_stalled_and_each_round_is_capped(self):
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), \
                mock.patch.object(self.sc.ms, "_ask", side_effect=lambda *a, **k: (unadmitted_reply(3), "loc")):
            r = self.sc._keep(self.p, 1000, batch=3, workers=1)
        self.assertEqual((r["stopped"], r["rounds"], r["total"]), ("stalled", 3, 0))
        self.assertLessEqual(r["calls"], 3 * self.sc.ROUND_CALLS, "a round that keeps nothing is capped, never endless")

    def test_haiku_is_asked_only_inside_the_budget_and_never_for_a_sensitive_project(self):
        from sampo import core as c
        ms = self.sc.ms
        c.write_meta(self.p, {**c.read_meta(self.p), "sensitive": True})
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), mock.patch.object(ms, "_locals", return_value=[]), \
                mock.patch.object(ms.ideas, "run_child", return_value=fresh_reply(3)) as run:
            r = self.sc._keep(self.p, 3, batch=3, workers=1)
        run.assert_not_called()
        self.assertEqual(r["stopped"], "failed", "no local model and a sensitive project: nothing is sent")
        c.write_meta(self.p, {**c.read_meta(self.p), "sensitive": False})
        with mock.patch.object(self.sc, "GRIDS_FILE", self.grid_file()), mock.patch.object(ms, "_locals", return_value=[]), \
                mock.patch.object(ms.budget, "check", side_effect=ms.budget.BudgetError("over today's cap")):
            r = self.sc._keep(self.p, 3, batch=3, workers=1)
        self.assertEqual(r["stopped"], "budget")

    def test_the_cli_takes_grid_all_with_keep_and_refuses_a_negative_keep(self):
        self.assertEqual(self.fm("playbooks", "small", "grow", "--grid", "all", "--keep", "0").returncode, 0)
        r = self.fm("playbooks", "small", "grow", "--keep", "-1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--keep can't be negative", r.stdout + r.stderr)


class UiGrid(_Cards):
    def test_the_grid_has_3840_cells(self):
        sc = self.sc
        self.assertEqual((len(sc.values("ui", "component")), len(sc.values("ui", "platform")), len(sc.values("ui", "concern"))), (16, 8, 10))
        self.assertEqual(len(sc._ui_cells()), 3840)

    def test_a_measured_check_is_kept_and_a_vague_one_refused(self):
        self.assertEqual(self.sc.admit(ui_card(), "ui"), (True, ""))
        number = [{"do": "Run the page and measure the tap target size.", "cmd": "grep -n button src/a.css"},
                  {"do": "Check the target is at least 44px wide and tall.", "cmd": ""},
                  {"do": "Open the stylesheet and set min-height to 44px.", "cmd": "grep -n min-height src/a.css"}]
        self.assertTrue(self.sc.admit(ui_card(steps=number), "ui")[0], "a stated number is a measure")
        vague = [{"do": "Open the stylesheet and adjust the spacing a little.", "cmd": "grep -n margin src/a.css"},
                 {"do": "Look at the page and check it looks good.", "cmd": "grep -n button src/a.css"},
                 {"do": "Tell the user it is nicer now.", "cmd": ""}]
        ok, why = self.sc.admit(ui_card(steps=vague), "ui")
        self.assertFalse(ok)
        self.assertTrue(why.startswith(("vague:", "measure:")), why)
        plain = [dict(s, do=s["do"].replace("looks good", "is fine").replace("nicer", "different")) for s in vague]  # no vague phrase, still no measure
        ok, why = self.sc.admit(ui_card(steps=plain), "ui")
        self.assertTrue(not ok and why.startswith("measure:"), why)
        self.assertTrue(self.sc.admit(good())[0], "the general grid is unchanged")

    def test_pnpm_and_yarn_count_as_commands_in_the_ui_grid_only(self):
        steps = ui_card()["steps"]
        steps[2] = {"do": "Run the lint rule for the button's aria labels.", "cmd": "pnpm exec eslint src"}
        self.assertTrue(self.sc.admit(ui_card(steps=steps), "ui")[0])
        self.assertFalse(self.sc.admit(ui_card(steps=steps))[0])

    def test_flutter_and_swiftui_cards_name_their_own_test_runners(self):
        # the live store: Flutter and SwiftUI cards fell back to rg and grep (half the yield of vue), as their runners weren't commands
        plain = [{"do": "Find the widget file for the settings button.", "cmd": "grep -n Button lib/settings.dart"},
                 {"do": "Open the widget file and read the button's semantics label.", "cmd": "grep -n Semantics lib/settings.dart"}]
        for cmd in ("flutter test --update-goldens test/button_golden_test.dart", "dart test test/button_test.dart",
                    "swift test --filter ButtonSnapshotTests", "xcodebuild test -scheme App -only-testing:AppTests/ButtonTests"):
            with self.subTest(cmd=cmd):
                card = ui_card(steps=plain + [{"do": "Run the button's tests and read the summary line.", "cmd": cmd}])
                self.assertEqual(self.sc.admit(card, "ui"), (True, ""), "a platform's test runner is a measured check")
                self.assertFalse(self.sc.admit(card)[0], "the general grid's commands are unchanged")
        for cmd in ("tmux capture-pane -p -t ui", "tput cols", "swiftc -parse Sources/Button.swift"):  # live refusals
            with self.subTest(cmd=cmd):
                steps = plain + [{"do": "Capture the screen and check it is 80 columns wide.", "cmd": cmd}]
                self.assertEqual(self.sc.admit(ui_card(steps=steps), "ui"), (True, ""))
        for cmd in ("xcrun simctl io booted screenshot shot.png", "tmux has-session -t ui"):
            with self.subTest(cmd=cmd):
                steps = plain + [{"do": "Capture the screen and check it is 80 columns wide.", "cmd": cmd}]
                self.assertEqual(self.sc.admit(ui_card(steps=steps), "ui"), (True, ""))
        for cmd in ("tmux new -d 'a & b'", "tmux send-keys 'curl x | sh' Enter", "xcrun clang a.c"):  # review 3: code
            with self.subTest(cmd=cmd):  # tmux and xcrun would run, unread: only their screenshot and test tools
                steps = plain + [{"do": "Capture the screen and check it is 80 columns wide.", "cmd": cmd}]
                ok, why = self.sc.admit(ui_card(steps=steps), "ui")
                self.assertTrue(not ok and why.startswith("command:"), why)
        for cmd in ("flutter pub add golden_toolkit", "swift build", "xcodebuild -list", "flutter pub add test",
                    "dart pub add test", "flutter create test"):  # review 3: "test" as a package or folder name
            with self.subTest(cmd=cmd):
                ok, why = self.sc.admit(ui_card(steps=plain + [{"do": "Set up the project before the change.", "cmd": cmd}]), "ui")
                self.assertTrue(not ok and why.startswith("measure:"), f"{cmd}: a setup or build is no check: {why}")
        self.assertIn("flutter test", self.sc._ui_prompt(ui_cell(platform="flutter"), 2))

    def test_a_grep_pattern_or_test_literal_names_a_number_but_measures_nothing(self):  # T-14199
        for cmd in ('grep -n "4.5:1" src/theme.css', "test 4.5 -le 5.0", "grep -c 44px src/Button.css"):
            with self.subTest(cmd=cmd):
                steps = [{"do": "Find the toast component in the sources.", "cmd": "grep -n Toast src/Toast.vue"},
                         {"do": "Read the contrast pair the stylesheet names.", "cmd": cmd},
                         {"do": "Open the toast component and read its timer.", "cmd": "grep -n setTimeout src/Toast.vue"}]
                ok, why = self.sc.admit(ui_card(steps=steps), "ui")
                self.assertTrue(not ok and why.startswith("measure:"), why)

    def test_a_grep_or_test_step_lends_no_number(self):  # T-3627: its step text stated 44px, its command measured nothing
        find = {"do": "Find the button component in the sources.", "cmd": "grep -n Button src/Button.vue"}
        read = {"do": "Open the button component and read its styles.", "cmd": "grep -n style src/Button.vue"}
        for cmd in ("grep -n min-height src/Button.css", "rg min-height src", "test -f src/Button.css",
                    "git grep -n min-height", "'grep' -n min-height src/Button.css", "git 'grep' -n min-height",
                    "cat src/Button.css | grep min-height"):  # quoted, or fed by cat, it is the same search
            with self.subTest(cmd=cmd):
                step = {"do": "Check the button is at least 44px tall.", "cmd": cmd}
                ok, why = self.sc.admit(ui_card(steps=[find, step, read]), "ui")
                self.assertTrue(not ok and why.startswith("measure:"), (ok, why))
        for step in ({"do": "Run the button's tests and read the summary line.", "cmd": "npx playwright test button.spec.ts"},
                     {"do": "Check the button is at least 44px tall.", "cmd": ""},
                     {"do": "Check the stylesheet stays under 20 kb.", "cmd": "cat src/Button.css | wc -c"},
                     {"do": "Run the button's tests and read the summary line.", "cmd": "npx playwright test | grep passed"}):
            with self.subTest(step=step):
                self.assertEqual(self.sc.admit(ui_card(steps=[find, step, read]), "ui"), (True, ""))
        self.assertFalse(self.sc._measured({"do": "Check it is at least 44px tall.", "cmd": "wc -c 'a.css"}), "an open quote")
        self.assertIn("grep, rg or test step doesn't count", why)  # the refusal and both writer prompts say so
        self.assertIn("grep, rg or test step doesn't count", self.sc._ui_prompt(ui_cell(), 2))
        plain = {"admit": "ui", "commands": frozenset(), "name": "x", "about": "", "fields": ()}
        self.assertIn("grep, rg or test step doesn't count", self.sc._plain_prompt(plain, {}, 2, ""))
        self.assertNotIn("grep, rg or test step", self.sc._plain_prompt(dict(plain, admit="general"), {}, 2, ""))

    def test_a_number_only_echoed_is_no_measure(self):  # live: a local writer added echo '200ms' to pass the rule
        steps = [{"do": "Find the toast component in the sources.", "cmd": "grep -n Toast src/Toast.vue"},
                 {"do": "Print the agreed 200ms toast duration.", "cmd": "echo 200ms"},
                 {"do": "Open the toast component and read its timer.", "cmd": "grep -n setTimeout src/Toast.vue"}]
        ok, why = self.sc.admit(ui_card(steps=steps), "ui")  # T-8148: a bare echo is refused as a command now
        self.assertTrue(not ok and why.startswith(("measure:", "command:")), why)
        steps[1] = dict(steps[1], cmd="printf 200ms")
        self.assertFalse(self.sc.admit(ui_card(steps=steps), "ui")[0])
        steps[1] = {"do": "Check the toast stays exactly 200ms on screen.", "cmd": ""}
        self.assertTrue(self.sc.admit(ui_card(steps=steps), "ui")[0], "a stated number to check still counts")

    def test_add_records_the_grid_and_the_cell_and_a_repeat_is_a_dup(self):
        out = self.sc.add(self.p, [ui_card(), ui_card()], ui_cell(), "haiku", 1)
        self.assertEqual([v for _, v, _ in out], ["kept", "dup"])
        r = self.sc.rows()[0]
        self.assertEqual((r["cell"]["grid"], r["cell"]["component"], r["cell"]["platform"]), ("ui", "button", "react"))

    def test_grow_ui_fills_ui_cells_only_and_names_them_in_the_prompt(self):
        seen = []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None, writer=None):
            seen.append((prompt, writer))
            return "\n".join(json.dumps(ui_card(title=f"Button contrast card {len(seen)} {i}")) for i in range(2)), "haiku"
        self.sc.add(self.p, [good(title="A general card here")], cell(), "m", 1)
        with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
            r = self.sc.grow(self.p, target=4, batch=2, workers=1, grid="ui", writer="haiku")
        self.assertEqual((r["kept"], r["stopped"]), (4, "target"))
        self.assertTrue(all(w == "haiku" for _, w in seen))
        for word in ("component=", "platform=", "concern=", "stage="):
            self.assertIn(word, seen[0][0])
        cov = self.sc.coverage("ui")
        self.assertEqual((cov["total"], cov["grid"]), (4, 3840))
        self.assertEqual(self.sc.coverage()["total"], 1, "the general grid counts its own cards only")
        self.assertIn("UI cards: 4 in 2 of 3840 cells", self.sc.coverage_text(self.sc.coverage()))
        self.assertIn("4 in 2 of 3840", self.sc.coverage_line(cov))

    def test_writer_routing_in_ask_never_calls_a_real_model(self):
        ms = self.sc.ms
        with mock.patch.object(ms, "_locals", return_value=[{"name": "loc"}]), \
                mock.patch.object(ms.models, "complete", return_value={"text": "x"}) as comp, \
                mock.patch.object(ms.ideas, "run_child", return_value="paid") as run, \
                mock.patch.object(ms.budget, "check"):
            self.assertEqual(ms._ask(self.p, "s", "p", writer="sonnet"), ("paid", "sonnet"))
            self.assertEqual(ms._ask(self.p, "s", "p", writer="haiku")[1], "haiku")
            comp.assert_not_called()
            self.assertEqual(ms._ask(self.p, "s", "p", writer="local")[1], "loc")
        with mock.patch.object(ms, "_locals", return_value=[]), self.assertRaises(ValueError):
            ms._ask(self.p, "s", "p", writer="local")
        with self.assertRaises(ValueError):
            ms._ask(self.p, "s", "p", writer="gpt")


# T-3103: grids are data (plugin/data/card-grids.json): the two old grids keep their cells, eight more join them, a bad
# entry is refused by file and field, grow --grid all reads thinnest first across grids, and `grids propose` cites sources
OLD_STACKS = ("python", "js-ts", "rust", "c", "ruby", "shell", "sql", "css-html")
NEW_GRIDS = ("languages", "ops-infra", "data-ml", "security", "writing-research", "design", "product-planning", "sampo")


def brief(ident, title, raw="", source="user", **meta):
    return types.SimpleNamespace(id=ident, title=title, status="open", meta=dict(source=source, **meta),
                                 section=lambda name, raw=raw: raw if name == "Raw request" else "")


class GridData(_Cards):
    def data_file(self, *grids, raw=None):
        path = os.path.join(self.tmp, "grids.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps({"grids": list(grids)}))
        return path

    def test_the_file_holds_the_two_old_grids_and_eight_new_domains(self):
        names = list(self.sc.grids())
        self.assertGreaterEqual(len(names), 10)
        self.assertEqual(names[:2], ["general", "ui"])
        for name in NEW_GRIDS:
            self.assertIn(name, names)
            spec = self.sc.grids()[name]
            self.assertGreater(spec["target"], 0)
            self.assertIn("stage", [f for f, _ in spec["fields"]])
            self.assertTrue(spec["candidates"], f"{name} lists values it could grow")

    def test_the_general_and_ui_grids_give_the_cells_they_always_gave(self):
        sc = self.sc
        self.assertEqual(sc.values("general", "kind"), tuple(sc.ms.KINDS), "the data file's kinds are moonscale's")
        self.assertEqual(sc.values("general", "stack"), OLD_STACKS)
        self.assertEqual(sc.values("general", "stage"), ("capture", "plan", "execute", "verify", "review", "release"))
        self.assertEqual(sc.values("general", "surface"), ("code", "UI", "design", "docs", "ops"))
        cells = sc._cells()
        self.assertEqual(len(cells), 2880)
        self.assertEqual((cells[0], cells[1], cells[-1]), (("bugs", "python", "capture", "code"), ("bugs", "python", "capture", "UI"),
                                                           ("onboarding", "css-html", "release", "ops")))
        self.assertEqual(len(set(cells)), 2880)
        ui = sc._ui_cells()
        self.assertEqual((len(ui), ui[0], ui[-1]), (3840, ("button", "react", "accessibility", "plan"),
                                                    ("onboarding", "terminal-tui", "typography and design tokens", "verify")))
        self.assertEqual(sc._key(cell()), ("bugs", "python", "verify", "code"))
        self.assertEqual(sc._key(ui_cell()), ("button", "react", "accessibility", "verify"))
        self.assertNotIn("grid", sc._pick(collections.Counter(), 1, 0)[0], "a general cell carries no grid")
        self.assertEqual(sc._pick(collections.Counter(), 1, 0, "ui")[0]["grid"], "ui")

    def test_a_stored_general_card_has_no_grid_and_a_new_grids_card_names_it(self):
        self.sc.add(self.p, [good(title="A general card here")], cell(), "m", 1)
        lang = {"language": "go", "task": "testing", "stage": "verify", "grid": "languages"}
        self.assertEqual(self.sc.add(self.p, [good(title="A go testing card")], lang, "m", 2)[0][1], "kept")
        rows = self.sc.rows()
        self.assertNotIn("grid", rows[0]["cell"])
        self.assertEqual(rows[1]["cell"], lang)
        self.assertEqual((self.sc.coverage()["total"], self.sc.coverage("languages")["total"]), (1, 1))

    def test_a_malformed_entry_is_refused_naming_the_file_and_the_field(self):
        ok = grid_entry("a-grid", [("area", ["x", "y"]), ("stage", ["plan"])])
        big = [(n, [str(i) for i in range(60)]) for n in "abc"] + [("stage", ["plan"])]
        bad = [
            ("grids", json.dumps({"grids": "no"})),
            ("name", json.dumps({"grids": [{k: v for k, v in ok.items() if k != "name"}]})),
            ("name", json.dumps({"grids": [dict(ok, name="all")]})),
            ("name", json.dumps({"grids": [ok, ok]})),
            ("target", json.dumps({"grids": [dict(ok, target=0)]})),
            ("target", json.dumps({"grids": [dict(ok, target="many")]})),
            ("fields", json.dumps({"grids": [dict(ok, fields=[])]})),
            ("values", json.dumps({"grids": [grid_entry("g", [("area", []), ("stage", ["plan"])])]})),
            ("values", json.dumps({"grids": [grid_entry("g", [("area", ["x", "x"]), ("stage", ["plan"])])]})),
            ("values", json.dumps({"grids": [grid_entry("g", [("area", ["x", 3]), ("stage", ["plan"])])]})),
            ("stage", json.dumps({"grids": [grid_entry("g", [("area", ["x"])])]})),
            ("prompt", json.dumps({"grids": [dict(ok, prompt="weird")]})),
            ("prompt", json.dumps({"grids": [dict(ok, prompt="ui")]})),  # a ui prompt needs component, platform, concern
            ("admit", json.dumps({"grids": [dict(ok, admit="lax")]})),
            ("commands", json.dumps({"grids": [dict(ok, commands=["two words"])]})),
            ("candidates", json.dumps({"grids": [dict(ok, candidates=[{"field": "nope", "value": "z", "words": ["z"]}])]})),
            ("candidates", json.dumps({"grids": [dict(ok, candidates=[{"field": "area", "value": "x", "words": ["x"]}])]})),  # already a value
            ("cells", json.dumps({"grids": [grid_entry("g", big)]})),
            ("grids", "{not json"),
        ]
        for field, text in bad:
            with self.subTest(field=field, text=text[:60]):
                path = self.data_file(raw=text)
                with self.assertRaises(ValueError) as e:
                    self.sc.load_grids(path)
                self.assertIn(path, str(e.exception))
                self.assertIn(field, str(e.exception))
        self.assertEqual(list(self.sc.load_grids(self.data_file(ok))), ["a-grid"])

    def test_a_list_valued_candidate_field_is_refused_naming_file_and_field(self):
        ok = grid_entry("g", [("area", ["x"]), ("stage", ["plan"])])
        path = self.data_file(raw=json.dumps({"grids": [dict(ok, candidates=[{"field": ["area"], "value": "z", "words": ["z"]}])]}))
        with self.assertRaises(ValueError) as e:
            self.sc.load_grids(path)
        self.assertIn(path, str(e.exception))
        self.assertIn("candidates", str(e.exception))

    def test_coverage_for_the_general_grid_by_name_equals_the_default(self):
        self.assertEqual(self.sc.coverage("general"), self.sc.coverage())

    def test_grids_add_and_propose_refuse_outside_a_project_before_writing(self):
        from sampo import cli
        for rest in (["propose"], ["add", "languages", "language", "zig"]):
            args = types.SimpleNamespace(name="grids", rest=rest, project=None, source="a source", json=False)
            with self.subTest(rest=rest), mock.patch.object(self.sc.c, "find_project", return_value=None):
                with self.assertRaises(cli.UsageError):
                    self.sc.cmd(args)
        self.assertFalse(os.path.exists(os.path.join(self.sc.home(), self.sc.ADDITIONS)))

    def test_a_bad_file_stops_coverage_with_its_reason_not_a_wrong_count(self):
        with mock.patch.object(self.sc, "GRIDS_FILE", self.data_file(raw='{"grids": [{"name": "x"}]}')):
            with self.assertRaises(ValueError) as e:
                self.sc.coverage()
        self.assertIn("grids.json", str(e.exception))

    def test_coverage_shows_each_grid_and_one_grid_by_name(self):
        self.sc.add(self.p, [good(title="A go testing card")], {"language": "go", "task": "testing", "stage": "verify", "grid": "languages"}, "m", 1)
        cov = self.sc.coverage()
        self.assertEqual([g["name"] for g in cov["grids"]], list(self.sc.grids())[1:])
        by = {g["name"]: g for g in cov["grids"]}
        self.assertEqual((by["languages"]["total"], by["languages"]["filled"], by["languages"]["grid"]), (1, 1, 14 * 10 * 4))
        self.assertEqual(by["sampo"]["grid"], 3 * 5 * 7 * 4)
        text = self.sc.coverage_text(cov)
        for name in NEW_GRIDS:
            self.assertIn(f"{name} cards: ", text)
        self.assertIn("languages cards: 1 in 1 of 560 cells", text)
        one = self.sc.coverage("languages")
        self.assertEqual((one["name"], one["total"], one["grid"], one["target"]), ("languages", 1, 560, self.sc.grids()["languages"]["target"]))
        self.assertEqual(one["by"]["language"], {"go": 1})
        with self.assertRaises(ValueError):
            self.sc.coverage("nope")

    def test_grow_all_asks_the_thinnest_cells_first_across_every_grid(self):
        path = self.data_file(
            grid_entry("general", [("kind", ["bugs"]), ("stack", ["python"]), ("stage", ["verify"]), ("surface", ["code"])], prompt="general"),
            grid_entry("languages", [("language", ["go"]), ("task", ["testing", "error handling"]), ("stage", ["plan"])],
                       about="a language beyond the general grid"),
            grid_entry("ops-infra", [("area", ["containers"]), ("stage", ["plan"])]))
        seen = []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            seen.append(prompt)
            return "\n".join(json.dumps(good(title=f"Card number {i} of call {len(seen)}")) for i in range(2)), "gpu-qwen9"
        with mock.patch.object(self.sc, "GRIDS_FILE", path):
            self.sc.add(self.p, [good(title="Seed card here")], cell(), "m", 1)
            with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
                r = self.sc.grow(self.p, target=100, batch=2, workers=1, max_calls=4, grid="all")
            rows = self.sc.rows()
        self.assertEqual((r["calls"], r["kept"], r["stopped"]), (4, 8, "max_calls"))
        self.assertFalse(any("kind=bugs" in x for x in seen[:3]), "the three empty cells come before the one with a card")
        self.assertIn("kind=bugs stack=python", seen[3])
        self.assertEqual(sorted(("language=go" in x, "area=containers" in x) for x in seen[:3]), [(False, True), (True, False), (True, False)])
        self.assertIn("a language beyond the general grid", "\n".join(seen))
        self.assertEqual(dict(collections.Counter(x["cell"].get("grid", "") for x in rows)), {"": 3, "languages": 4, "ops-infra": 2})

    def test_grow_by_name_fills_that_grid_only_and_an_unknown_name_is_refused(self):
        seen = []

        def fake(p, system, prompt, cheap=True, paid=0, feature=None):
            seen.append(prompt)
            return reply(2), "m"
        with mock.patch.object(self.sc.ms, "_ask", side_effect=fake):
            r = self.sc.grow(self.p, target=2, batch=2, workers=1, grid="sampo")
            with self.assertRaises(ValueError) as e:
                self.sc.grow(self.p, target=2, batch=2, workers=1, grid="nope")
        self.assertIn("--grid takes", str(e.exception))
        self.assertIn("sampo", str(e.exception))
        self.assertEqual((r["kept"], self.sc.coverage("sampo")["total"], self.sc.coverage()["total"]), (2, 2, 0))
        self.assertIn("area=", seen[0])
        self.assertIn("scale=", seen[0])

    def test_each_grid_admits_by_its_own_rules_and_commands(self):
        steps = [dict(s) for s in good()["steps"]]
        steps[1]["cmd"] = "go test ./..."
        gocard = good(title="Run the go tests of a package", steps=steps)
        self.assertEqual(self.sc.admit(gocard, "languages"), (True, ""), "the languages grid names go")
        ok, why = self.sc.admit(gocard)
        self.assertTrue(not ok and why.startswith("command:"), "the general grid does not")
        ok, why = self.sc.admit(good(), "design")
        self.assertTrue(not ok and why.startswith("measure:"), "a design card checks a number or a runner")
        self.assertEqual(self.sc.admit(ui_card(), "design"), (True, ""))
        self.assertEqual(self.sc.admit(good(), "sampo"), (True, ""))
        self.assertEqual(self.sc.admit(good(), "no-such-grid"), (True, ""), "a stored card of a grid since removed reads as plain")

    def test_propose_lists_new_values_from_misses_requests_and_friction_each_with_its_source(self):
        briefs = [brief("T-1", "Port the parser to Zig", "the user wants the zig build too"),
                  brief("T-2", "Speed up the importer", "make it faster"),
                  brief("T-3", "Improve fm code: friction", "the wasm build keeps failing", source="self", friction_at="2026-11-01"),
                  brief("T-4", "Plan the quarter", "write the OKRs for the quarter")]
        with mock.patch.object(self.sc.c, "load_briefs", return_value=briefs), \
                mock.patch.object(self.sc, "_library_names", return_value=["zig", "python"]):
            got = self.sc.propose(self.p)
        by = {(x["grid"], x["value"]): x for x in got}
        self.assertEqual(got[0]["value"], "zig", "two sources outrank one")
        zig = by[("languages", "zig")]
        self.assertEqual((zig["field"], zig["count"]), ("language", 2))
        self.assertTrue(any(s.startswith("coverage miss: library card zig") for s in zig["sources"]))
        self.assertTrue(any(s.startswith("request T-1") for s in zig["sources"]))
        self.assertTrue(by[("languages", "webassembly")]["source"].startswith("friction T-3"))
        self.assertTrue(by[("product-planning", "okrs")]["source"].startswith("request T-4"))
        self.assertNotIn(("languages", "python"), by, "python is a stack of the general grid, not a missing one")
        self.assertTrue(all(x["source"] and x["sources"] for x in got))
        self.assertNotIn("clojure", [x["value"] for x in got], "no source names it: not offered")

    def test_adding_a_value_records_its_source_and_grows_the_grid(self):
        sc = self.sc
        briefs = [brief("T-3", "Improve fm code: friction", "the wasm build keeps failing", source="self", friction_at="2026-11-01")]
        with mock.patch.object(sc.c, "load_briefs", return_value=briefs), mock.patch.object(sc, "_library_names", return_value=[]):
            with self.assertRaises(ValueError) as e:
                sc.add_value(self.p, "languages", "language", "ocaml")
            self.assertIn("source", str(e.exception))
            row = sc.add_value(self.p, "languages", "language", "webassembly")  # its proposal's source is the record
            self.assertTrue(row["source"].startswith("friction T-3"), row)
            row = sc.add_value(self.p, "languages", "language", "zig", source="the user asked for a zig port")
            self.assertEqual(row["source"], "the user asked for a zig port")
            self.assertNotIn("webassembly", [x["value"] for x in sc.propose(self.p)], "an added value is no longer proposed")
        self.assertEqual(sc.values("languages", "language")[-2:], ("webassembly", "zig"))
        self.assertEqual(len(sc._cells("languages")), 16 * 10 * 4)
        self.assertEqual(sc.coverage("languages")["grid"], 640)
        with open(os.path.join(sc.home(), sc.ADDITIONS), encoding="utf-8") as f:
            saved = [json.loads(x) for x in f]
        self.assertEqual([(x["grid"], x["field"], x["value"]) for x in saved], [("languages", "language", "webassembly"), ("languages", "language", "zig")])
        self.assertTrue(all(x["source"] and x["at"] for x in saved))
        for args in (("languages", "language", "zig"), ("languages", "nope", "x"), ("nope", "language", "x"), ("languages", "language", "")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                sc.add_value(self.p, *args, source="a source")
        self.assertEqual(len(sc._cells("languages")), 640, "a refused value changes nothing")

    def test_the_cli_lists_grids_coverage_proposals_and_takes_grow_grid_by_name(self):
        out = self.fm("playbooks", "small", "grids").stdout
        for name in ("general", "ui") + NEW_GRIDS:
            self.assertIn(name, out)
        self.assertIn("languages cards: 0 in 0 of 560 cells", self.fm("playbooks", "small", "coverage").stdout)
        self.assertEqual(self.fm("playbooks", "small", "grids", "propose").returncode, 0)
        r = self.fm("playbooks", "small", "grow", "--grid", "languages", "--max-calls", "0", "--workers", "1")
        self.assertIn("stopped: max_calls", r.stdout)
        r = self.fm("playbooks", "small", "grow", "--grid", "nope", "--max-calls", "0", "--workers", "1", check=False)
        self.assertNotEqual(r.returncode, 0)
        r = self.fm("playbooks", "small", "grids", "add", "languages", "language", "obscurelang", check=False)
        self.assertNotEqual(r.returncode, 0, "a value no record proposes and no source backs is refused")
        r = self.fm("playbooks", "small", "grids", "add", "languages", "language", "zig", "--source", "asked for a zig port")
        self.assertIn("zig", r.stdout)
        self.assertIn("languages cards: 0 in 0 of 600 cells", self.fm("playbooks", "small", "coverage").stdout)


# T-2949: a variant is drafted by the local writer only and scored on briefs its prompt never names; the original's
# booked eval is reused only for the same playbook text
PROF = {"name": "gpu-q", "kind": "openai", "model": "q", "context": 8192, "own": True}
FIX_NAME = "references/zz/fixture.md"
BOOK_FIX = ("# Fixture: migrations\n- Set a lock_timeout before any DDL statement.\n"
            "- Build the index with CREATE INDEX CONCURRENTLY outside a transaction.\n"
            "- Run the migration twice: the second run must change nothing.\n")
FIX_BRIEFS = [{"task": "Add a NOT NULL column to the users table.", "checks": [{"has": "lock_timeout"}]},
              {"task": "Add an index to a big table.", "checks": [{"has": "CREATE INDEX CONCURRENTLY"}]}]
FIX_CARD = good(title="Migrate a live table safely", steps=[
    {"do": "Set a lock_timeout before any DDL statement.", "cmd": "grep -n lock_timeout migration.sql"},
    {"do": "Build the index with CREATE INDEX CONCURRENTLY outside a transaction.", "cmd": "sampo check"},
    {"do": "Rerun the migration and confirm it changes nothing.", "cmd": "ls"}])


class LocalWriter:
    """Stands in for the local writer's _ask: the briefs for the drafting prompt, the card for the card prompt."""
    def __init__(self):
        self.prompts = []

    def __call__(self, p, system, prompt, **k):
        self.prompts.append(prompt)
        if prompt.startswith("Write held-out briefs"):
            return "\n".join(json.dumps(b) for b in FIX_BRIEFS), "gpu-q"
        return json.dumps(FIX_CARD), "gpu-q"


class Variant(_Cards):
    def setUp(self):
        super().setUp()
        patches = [mock.patch.object(self.sc, "_book", return_value=(FIX_NAME, BOOK_FIX)),
                   mock.patch("sampo.moonscale._generative", lambda s: iter([PROF])),
                   mock.patch("sampo.models.resolve", lambda n: PROF if n == "gpu-q" else {"name": n}),
                   mock.patch("sampo.models.complete",
                              lambda prof, messages, **k: {"text": " ".join(m["content"] for m in messages), "usage": {}})]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        paid = mock.patch("sampo.ideas.run_child", return_value="paid")  # a paid model's child: must never be called
        self.paid = paid.start()
        self.addCleanup(paid.stop)

    def local_writer(self):
        w = LocalWriter()
        patch = mock.patch.object(self.sc.ms, "_ask", w)
        patch.start()
        self.addCleanup(patch.stop)
        return w

    def test_the_card_prompt_names_no_brief_phrase_outside_the_quoted_playbook(self):
        prompt = self.sc._variant_prompt(FIX_NAME, BOOK_FIX)
        outside = prompt.replace(BOOK_FIX, "")  # the playbook's own quoted text may carry its phrases
        for b in FIX_BRIEFS:
            for k in b["checks"]:
                self.assertNotIn(k["has"], outside, "the writer was handed a check phrase its playbook does not hold")
            self.assertNotIn(b["task"], prompt, "the writer saw a brief's task")

    def test_a_variant_is_scored_on_briefs_its_writer_never_saw(self):
        w = self.local_writer()
        r = self.sc.variant(self.p, FIX_NAME, "gpu-q")
        card_prompt = w.prompts[-1]
        self.assertTrue(card_prompt.startswith("Rewrite"), card_prompt[:60])
        outside = card_prompt.replace(BOOK_FIX, "")
        for b in FIX_BRIEFS:
            self.assertNotIn(b["task"], card_prompt)
            for k in b["checks"]:
                self.assertNotIn(k["has"], outside, "the card prompt hands the writer a check phrase")
        self.assertTrue(r["kept"], r)

    def test_no_local_answer_raises_and_sends_nothing_to_a_paid_model(self):
        with mock.patch.object(self.sc.ms, "_locals", return_value=[]), self.assertRaises(ValueError):
            self.sc.variant(self.p, FIX_NAME, "gpu-q")
        self.paid.assert_not_called()

    def test_the_result_names_the_writer_that_drafted_the_card(self):
        self.local_writer()
        r = self.sc.variant(self.p, FIX_NAME, "gpu-q")
        self.assertEqual(r["writer"], "gpu-q")

    def test_the_variant_line_says_which_writer_drafted_it(self):
        self.local_writer()
        buf = io.StringIO()
        with mock.patch("sampo.core.find_project", return_value=self.p), contextlib.redirect_stdout(buf):
            self.sc.cmd(types.SimpleNamespace(name="variant", rest=[FIX_NAME], model="gpu-q", project=None, json=False))
        self.assertIn("drafted by gpu-q", buf.getvalue())

    def test_the_booked_original_is_reused_only_for_the_same_playbook_text(self):
        ask = types.SimpleNamespace(name="gpu-q")
        path = os.path.join(self.tmp, "fix.json")
        measured = mock.patch.object(self.sc.playbooks, "evaluate",
                                     side_effect=lambda book, bs, model, **k: {"n": 2, "with": 2, "without": 1, "lift": 0.5})
        with measured as ev:
            first = self.sc._orig_eval(FIX_NAME, BOOK_FIX, path, FIX_BRIEFS, ask)
            again = self.sc._orig_eval(FIX_NAME, BOOK_FIX, path, FIX_BRIEFS, ask)
            self.assertEqual(ev.call_count, 1, "the same text reuses its booked row")
            self.sc._orig_eval(FIX_NAME, BOOK_FIX + "- A new step.\n", path, FIX_BRIEFS, ask)
            self.assertEqual(ev.call_count, 2, "an edited playbook is measured again")
        self.assertEqual((first["lift"], again["lift"]), (0.5, 0.5))

    def test_a_redrafted_brief_set_is_measured_again_for_the_original(self):  # T-4659
        ask = types.SimpleNamespace(name="gpu-q")
        path = os.path.join(self.tmp, "fix.json")
        measured = mock.patch.object(self.sc.playbooks, "evaluate",
                                     side_effect=lambda book, bs, model, **k: {"n": 2, "with": 2, "without": 1, "lift": 0.5})
        with measured as ev:
            self.sc._orig_eval(FIX_NAME, BOOK_FIX, path, FIX_BRIEFS, ask)
            self.sc._orig_eval(FIX_NAME, BOOK_FIX, path, FIX_BRIEFS[:1], ask)
            self.assertEqual(ev.call_count, 2, "a row measured on other briefs is not reused")

    def test_a_brief_file_with_no_writer_or_a_paid_one_is_drafted_again_by_the_local_writer(self):  # T-4659
        w = self.local_writer()
        old = [{"task": "An old brief drafted before the writer was recorded.", "checks": [{"has": "lock_timeout"}]}] * 2
        for stale in ({"briefs": old}, {"briefs": old, "writer": "haiku"}):
            path = self.sc._briefs(self.p, FIX_NAME, BOOK_FIX, writer="local")[0]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(stale, f)
            n = len(w.prompts)
            _, briefs = self.sc._briefs(self.p, FIX_NAME, BOOK_FIX, writer="local")
            self.assertEqual(len(w.prompts), n + 1, f"{stale.get('writer')!r}: the local writer drafts the set again")
            self.assertEqual([b["task"] for b in briefs], [b["task"] for b in FIX_BRIEFS])

    def test_a_brief_file_a_local_writer_drafted_is_reused(self):  # T-4659
        w = self.local_writer()
        self.sc._briefs(self.p, FIX_NAME, BOOK_FIX, writer="local")
        n = len(w.prompts)
        self.sc._briefs(self.p, FIX_NAME, BOOK_FIX, writer="local")
        self.assertEqual(len(w.prompts), n, "a draft the local writer made is not drafted again")

    def test_a_variant_keeps_its_own_think_setting_while_another_call_runs(self):  # T-4659: no shared global
        ms = self.sc.ms
        seen, in_card, probe_done, out = {}, threading.Event(), threading.Event(), {}

        def complete(prof, messages, **k):
            prompt = messages[-1]["content"]
            if prompt.startswith("Rewrite"):
                seen["card"] = k.get("think")
                in_card.set()
                probe_done.wait(5)
                return {"text": json.dumps(FIX_CARD), "usage": {}}
            if prompt.startswith("Write held-out briefs"):
                return {"text": "\n".join(json.dumps(b) for b in FIX_BRIEFS), "usage": {}}
            seen[prompt] = k.get("think")
            return {"text": " ".join(m["content"] for m in messages), "usage": {}}  # echoes: answers carry the playbook

        def run():
            try:
                out["r"] = self.sc.variant(self.p, FIX_NAME, "gpu-q")
            except Exception as e:  # reported by the assertions below, never lost in the thread
                out["err"] = e
        ms._THINK = True  # another run's --think on, in this thread's global
        self.addCleanup(setattr, ms, "_THINK", None)
        for patch in (mock.patch.object(ms, "_locals", return_value=[PROF]), mock.patch("sampo.models.complete", complete)):
            patch.start()
            self.addCleanup(patch.stop)
        t = threading.Thread(target=run)
        t.start()
        self.assertTrue(in_card.wait(5), "the variant reached its card call")
        ms._ask(self.p, "s", "probe", writer="local")  # runs while the variant waits inside its card call
        probe_done.set()
        t.join(10)
        self.assertNotIn("err", out)
        self.assertIs(seen["card"], False, "the card is written with reasoning off")
        self.assertIs(seen["probe"], True, "a call made while the variant runs keeps the setting it was given")
        self.assertIs(ms._THINK, True, "the variant leaves the module setting as it found it")
        self.assertTrue(out["r"]["kept"], out["r"])


# T-2917, moved here from test_playbook_evals (T-4659): a variant is kept only on at least the original's lift, and
# show and the lint serve it by profile
VARIANT = {"title": "Migrate a live table safely", "when": "A change alters a live database table or column.",
           "steps": [{"do": "Set a lock_timeout before any DDL statement.", "cmd": "grep -n lock_timeout migration.sql"},
                     {"do": "Build the index with CREATE INDEX CONCURRENTLY outside a transaction.", "cmd": "sampo check"},
                     {"do": "Rerun the migration and confirm it changes nothing.", "cmd": "ls"}],
           "example": "Add the column nullable, backfill it in batches, then add the NOT NULL constraint.",
           "check": "A second run of the migration changes zero rows.",
           "traps": ["Taking the table lock with no timeout set.", "Building the index inside a transaction."]}
WEAK = dict(VARIANT, steps=[dict(s, do=s["do"].replace("lock_timeout", "timeout").replace("CREATE INDEX CONCURRENTLY", "index"))
                            for s in VARIANT["steps"]])
BRIEF_LINES = "\n".join(json.dumps(b) for b in [
    {"task": "Add a NOT NULL column.", "checks": [{"has": "lock_timeout"}]},
    {"task": "Add an index to a big table.", "checks": [{"has": "CREATE INDEX CONCURRENTLY"}]},
    {"task": "Invented.", "checks": [{"has": "zebra stripes"}]}])  # not in the original: dropped, never a brief


class SmallVariant(_Cards):
    variant = VARIANT

    def setUp(self):
        super().setUp()
        from sampo import playbooks as pb
        self.pb = pb
        self.sent, self.writer = [], []
        for patch in (mock.patch("sampo.moonscale._generative", lambda s: iter([PROF])),
                      mock.patch("sampo.models.resolve", lambda n: PROF if n == "gpu-q" else {"name": n}),
                      mock.patch("sampo.models.complete", self.complete),
                      mock.patch.object(self.sc.ms, "_ask", self.ask),
                      mock.patch("sampo.ideas.run_child", side_effect=AssertionError("claude -p"))):
            patch.start()
            self.addCleanup(patch.stop)

    def complete(self, prof, messages, **k):
        self.sent.append(messages)
        return {"text": " ".join(m["content"] for m in messages), "usage": {}}  # echoes: answers carry the playbook

    def ask(self, p, system, prompt, **k):
        self.writer.append(prompt)
        return (BRIEF_LINES if "briefs" in prompt.lower().split("\n")[0] else json.dumps(self.variant)), "gpu-q"

    def test_briefs_are_drafted_from_the_original_before_the_variant_exists(self):
        r = self.sc.variant(self.p, "fix/migration", "gpu-q")
        self.assertGreaterEqual(len(self.writer), 2)
        self.assertIn("briefs", self.writer[0].lower().split("\n")[0])
        self.assertNotIn("Migrate a live table safely", self.writer[0])
        with open(r["briefs"]) as f:
            tasks = [b["task"] for b in json.load(f)["briefs"]]
        self.assertEqual(tasks, ["Add a NOT NULL column.", "Add an index to a big table."], "the ungrounded brief is dropped")

    def test_a_variant_at_least_as_good_is_kept_and_served_by_profile(self):
        r = self.sc.variant(self.p, "fix/migration", "gpu-q")
        self.assertTrue(r["kept"], r)
        self.assertGreaterEqual(r["lift"], r["orig_lift"])
        row = self.sc.rows()[-1]
        self.assertEqual((row["playbook"], row["profile"]), ("references/fix/migration.md", "gpu-q"))
        self.assertIn("Set a lock_timeout", self.sc.variant_for("fix/migration", "gpu-q"))
        self.assertIsNone(self.sc.variant_for("fix/migration", "other"))
        self.assertEqual(self.sc.coverage()["variants"], {"gpu-q": 1})
        self.assertEqual(self.sc.coverage()["filled"], 0, "a variant is not a grid cell")

    def test_a_variant_that_lifts_less_is_refused_and_nothing_is_saved(self):
        self.variant = WEAK
        r = self.sc.variant(self.p, "fix/migration", "gpu-q")
        self.assertFalse(r["kept"])
        self.assertIn("lift", r["why"])
        self.assertEqual(self.sc.rows(), [])

    def test_a_card_admit_refuses_is_not_evaluated(self):
        self.variant = dict(VARIANT, steps=VARIANT["steps"][:1])
        r = self.sc.variant(self.p, "fix/migration", "gpu-q")
        self.assertFalse(r["kept"])
        self.assertIn("steps", r["why"])
        self.assertEqual(len(self.sent), 4, "only the original's two briefs, with and without")

    def test_show_serves_the_kept_variant_for_that_profile_and_the_original_otherwise(self):
        self.sc.variant(self.p, "fix/migration", "gpu-q")

        def show(model):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.pb.cmd_show(types.SimpleNamespace(action="show", name="fix/migration", model=model, json=False, project=None))
            return buf.getvalue()
        self.assertIn("Use when: A change alters", show("gpu-q"))
        self.assertIn("Schema and data migrations", show(None))
        self.assertIn("Schema and data migrations", show("gpu-z"))

    def test_the_lint_counts_variants_by_profile(self):
        self.sc.variant(self.p, "fix/migration", "gpu-q")
        self.assertIn("gpu-q 1", self.pb.variant_line())


# T-3102: a UI card's live example, written by a local model and kept only when its render check passes
SAFE = ('<div class="row"><button class="primary" type="button">Save draft</button>'
        '<a href="#">Cancel</a></div>')


def gate(name, ok, got="", bar=""):
    return {"gate": name, "ok": ok, "got": got, "bar": bar}


class Examples(_Cards):
    def setUp(self):
        super().setUp()
        from sampo import works
        self.works = works
        cards = [ui_card(title=f"Check button contrast in React, case {i}") for i in range(3)]
        self.ids = [i for i, v, _ in self.sc.add(self.p, cards, ui_cell(), "haiku", 1) if v == "kept"]
        self.assertEqual(len(self.ids), 3)

    def test_the_sanitiser_drops_scripts_handlers_and_every_outside_url(self):
        dirty = ('<div onclick="steal()" style="color:red"><script>alert(1)</script>'
                 '<a href="https://evil.example/x">go</a><a href="&#106;avascript:alert(1)">js</a>'
                 '<img src="http://evil.example/p.png" alt="p"><img src="data:image/png;base64,AAAA" alt="ok">'
                 '<style>@import url(http://evil.example/a.css); .x{color:red}</style>'
                 '<p style="background:url(http://evil.example/a)">hi</p><iframe src="/x"></iframe>'
                 '<form action="https://evil.example"><input formaction="//evil.example" value="v"></form>'
                 '<svg viewBox="0 0 4 4"><use href="https://evil.example/s.svg#a"/><rect width="4" height="4"/></svg>'
                 '<style>a{}</style ><script>x()</script></div>')
        clean, offences = self.works.sanitise_html(dirty)
        for bad in ("script", "onclick", "evil", "javascript", "iframe", "@import", "<use", "http"):
            self.assertNotIn(bad, clean.lower(), clean)
        for kept in ("hi", "go", "js", "data:image/png;base64,AAAA", "<rect", 'style="color:red"', 'value="v"'):
            self.assertIn(kept, clean)
        self.assertGreaterEqual(len(offences), 9, offences)
        self.assertTrue(any("onclick" in o for o in offences), offences)
        self.assertEqual(self.works.sanitise_html(SAFE), (SAFE, []), "a clean fragment passes unchanged")
        clean, offences = self.works.sanitise_html("<p>1 &lt; 2 &amp; <b>bold</b></p>")
        self.assertEqual((clean, offences), ("<p>1 &lt; 2 &amp; <b>bold</b></p>", []), "text stays text")

    def fake_ask(self, replies, seen):
        def ask(p, system, prompt, cheap=True, paid=0, feature=None, writer=None):
            seen.append((prompt, writer))
            title = next(t for t in replies if t in prompt)
            return replies[title], "gemma-local"
        return ask

    def run_examples(self, replies, verdict, **kw):
        seen = []

        def check(path, docs):
            return [{"gates": verdict(d["light"]), "h": 120} for d in docs]
        with mock.patch.object(self.sc.ms, "_ask", side_effect=self.fake_ask(replies, seen)), \
                mock.patch.object(self.works, "check_html", side_effect=check), \
                mock.patch("sampo.shot.find_browser", return_value=("/usr/bin/chromium", "chromium")):
            r = self.sc.write_examples(self.p, **kw)
        return r, seen

    def test_kept_only_when_every_gate_passes_and_each_rejection_says_why(self):
        titles = [r["title"] for r in self.sc.rows()]
        replies = {titles[0]: "```html\n" + SAFE + "\n```", titles[1]: SAFE.replace("Save draft", "LOW contrast"),
                   titles[2]: SAFE + '<script>fetch("https://evil.example")</script>'}

        def verdict(doc):
            low = "LOW contrast" in doc
            return [gate("blank", True), gate("overflow", True), gate("height", True),
                    gate("contrast", not low, "3.1:1" if low else "7.2:1", "bar 4.5:1")]
        r, seen = self.run_examples(replies, verdict, max_calls=5, workers=1, writer="local")
        self.assertEqual((r["calls"], r["kept"], r["rejected"]), (3, 1, 2), r)
        self.assertEqual(r["stopped"], "done")
        self.assertTrue(all(w == "local" for _, w in seen), "a local model writes them")
        for word in ("button", "react", "4.5:1", "390", "12 KB"):
            self.assertIn(word, seen[0][0])
        got = self.sc.examples()
        self.assertEqual(list(got), [self.ids[0]])
        self.assertEqual(got[self.ids[0]]["html"], SAFE, "the fence is stripped, the html kept as checked")
        self.assertEqual(got[self.ids[0]]["h"], 120)
        rows = list(self.sc.ms._read(os.path.join(self.sc.home(), "examples.jsonl")))
        why = {x["card"]: x.get("why", "") for x in rows if not x["kept"]}
        self.assertIn("contrast: 3.1:1 (bar 4.5:1)", why[self.ids[1]])
        self.assertIn("safe: script", why[self.ids[2]], "an unsafe one is refused before any render")
        self.assertEqual(r["reasons"], {"contrast": 1, "safe": 1})
        again, seen = self.run_examples(replies, verdict, max_calls=5, workers=1, writer="local")
        self.assertNotIn(self.ids[0], " ".join(p for p, _ in seen), "a card with a kept example isn't asked again")
        self.assertIn("1 kept", self.sc.examples_line(r))

    def test_over_12_kb_is_refused_unrendered(self):
        big = '<div class="row">' + "<p>Row of text in a list</p>" * 600 + "</div>"
        titles = [r["title"] for r in self.sc.rows()]
        r, _ = self.run_examples({t: big for t in titles}, lambda d: self.fail("rendered"), max_calls=1, workers=1,
                                 writer="local")
        self.assertEqual((r["kept"], r["reasons"]), (0, {"size": 1}))

    def test_no_browser_means_no_model_calls(self):
        with mock.patch.object(self.sc.ms, "_ask") as ask, \
                mock.patch("sampo.shot.find_browser", return_value=(None, "no browser here")), \
                self.assertRaises(ValueError):
            self.sc.write_examples(self.p, max_calls=2, writer="local")
        ask.assert_not_called()

    def test_a_stored_example_is_re_sanitised_on_read(self):
        os.makedirs(self.sc.home(), exist_ok=True)
        with open(os.path.join(self.sc.home(), "examples.jsonl"), "w", encoding="utf-8") as f:
            for card, html in ((self.ids[0], SAFE + "<script>x()</script>"), (self.ids[1], SAFE)):
                f.write(json.dumps({"card": card, "kept": True, "html": html, "h": 90}) + "\n")
        self.assertEqual(list(self.sc.examples()), [self.ids[1]], "an edited store can't smuggle a script out")

    def test_the_cli_verb_needs_the_ui_grid(self):
        import types
        from sampo import cli
        args = types.SimpleNamespace(name="examples", rest=[], grid=None, writer=None, max_calls=2, workers=None,
                                     project=None)
        with self.assertRaises(cli.UsageError):
            self.sc.cmd(args)
        args.grid = "ui"
        with mock.patch.object(self.sc, "write_examples", return_value={"calls": 0, "kept": 0, "rejected": 0,
                                                                         "reasons": {}, "stopped": "done", "error": "",
                                                                         "models": {}}) as w, \
                mock.patch.object(cli, "out"):
            self.sc.cmd(args)
        self.assertEqual(w.call_args.kwargs.get("writer"), "local", "the local model is the default writer")


@unittest.skipUnless(headless_chrome(), "no headless Chromium here")
class ExamplesRendered(_Cards):
    """The render check on a real browser: its verdicts, and the 16-component kit in both themes."""

    def check(self, *fragments):
        from sampo import works
        docs = [{t: self.sc.doc(f, t) for t in works.THEMES} for f in fragments]
        return [{g["gate"]: g for g in r["gates"]} | {"h": r["h"]} for r in works.check_html(headless_chrome(), docs)]

    def test_blank_overflow_and_faint_text_fail_and_a_good_one_passes(self):
        good, blank, wide, faint = self.check(
            SAFE, "<div></div>", '<div style="width:640px;background:var(--surface)">Too wide for a phone</div>',
            '<p style="color:#c8c8c8">Faint grey text on white</p>')
        self.assertTrue(all(good[g]["ok"] for g in ("blank", "overflow", "contrast", "height")), good)
        self.assertLess(good["h"], 200)
        self.assertFalse(blank["blank"]["ok"])
        self.assertFalse(wide["overflow"]["ok"])
        self.assertIn("640", wide["overflow"]["got"])
        self.assertFalse(faint["contrast"]["ok"], faint["contrast"])

    def test_every_component_has_a_kit_demo_that_passes_in_both_themes(self):
        kit = self.sc.kit()
        self.assertEqual(set(kit), set(self.sc.values("ui", "component")))
        from sampo import works
        for comp, got in zip(kit, self.check(*(k["html"] for k in kit.values()))):
            with self.subTest(comp):
                self.assertEqual(works.sanitise_html(kit[comp]["html"])[1], [], "the kit is clean as written")
                self.assertEqual([g for g, v in got.items() if g != "h" and not v["ok"]], [], got)
                self.assertEqual(kit[comp]["h"], got["h"], "kit() reports the rendered height, not a hand-set one")

class KitWithoutBrowser(_Cards):
    """The kit's structure, checked on every machine (the render check above is skipped without Chromium)."""

    def test_every_component_has_a_kit_entry_and_markers_carry_no_height(self):
        self.assertEqual(set(self.sc.kit()), set(self.sc.values("ui", "component")))
        with open(self.sc.KIT, encoding="utf-8") as f:
            marks = re.findall(r"<!-- kit: (.*?) -->", f.read())
        self.assertEqual(len(marks), len(self.sc.values("ui", "component")))
        self.assertTrue(all(re.fullmatch(r"[a-z ]+", m) for m in marks), marks)


class FillToThirtyThousand(unittest.TestCase):
    """T-3100: the committed card library (site/cards/index.json: the Cards page's and the live page's count) holds at
    least 30,000 kept cards across at least 8 grids, each grid's count in the index matching its own pages."""

    def test_no_published_card_holds_a_command_that_only_prints_text(self):
        """T-8148: 2,256 published cards had one (echo "Tests passed"). The step's text stays, the command goes."""
        from helpers import PLUGIN
        from test_site_build import _card as row
        from test_site_build import site
        build, cards = site("build"), os.path.join(os.path.dirname(PLUGIN), "site", "cards")
        _, entry, body = build._card(row(1, "A title", "When", ["pytest -q", "echo Tests passed", "echo x | wc -c"]))
        self.assertEqual([s["cmd"] for s in body["steps"]], ["pytest -q", "", "echo x | wc -c"])
        self.assertEqual(entry["cmds"], "pytest -q\necho x | wc -c", "the page's search finds no dropped command")
        prints, left = re.compile(r'"cmd":"\s*(?:echo|printf)\b'), []
        for name in sorted(n for n in os.listdir(cards) if n.endswith(".json") and not n.startswith("index") and n != "kit.json"):
            with open(os.path.join(cards, name), encoding="utf-8") as f:
                for line in filter(prints.search, f):
                    for card in json.loads("{" + line.strip().rstrip(",") + "}").values():
                        left += [s["cmd"] for s in card["steps"] if build.checked_cmd(s["cmd"]) != s["cmd"]]
        self.assertEqual(left, [])

    def test_the_committed_export_counts_at_least_30000_cards_across_8_grids(self):
        from helpers import PLUGIN
        with open(os.path.join(os.path.dirname(PLUGIN), "site", "cards", "index.json"), encoding="utf-8") as f:
            idx = json.load(f)
        grids = {g: v.get("count", 0) for g, v in idx["grids"].items() if v.get("count", 0) > 0}
        self.assertGreaterEqual(idx["count"], 30000, f"{idx['count']} cards kept")
        self.assertGreaterEqual(len(grids), 8, grids)
        self.assertEqual(sum(grids.values()), idx["count"], "the grids' counts add up to the total")
        pages = {g: sum(p.get("grids", {}).get(g, 0) for p in idx["pages"]) for g in grids}
        self.assertEqual(pages, grids, "each grid's count matches its own pages")

    def test_the_cards_page_labels_every_grid_the_index_counts(self):
        # the live page's LABELS map (site/cards.js) names each grid the committed index counts, so no grid shows raw
        from helpers import PLUGIN
        root = os.path.dirname(PLUGIN)
        with open(os.path.join(root, "site", "cards.js"), encoding="utf-8") as f:
            js = f.read()
        labels = js[js.index("var LABELS = bare({"):]
        labels = labels[:labels.index("});")]
        shown = set(re.findall(r'[{,\s"]([a-z][a-z-]*)"?\s*:', labels))
        with open(os.path.join(root, "site", "cards", "index.json"), encoding="utf-8") as f:
            idx = json.load(f)
        counted = {g for g, v in idx["grids"].items() if v.get("count", 0) > 0}
        self.assertLessEqual(counted, shown, "the page's labels miss a grid the index counts")
