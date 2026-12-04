"""T-2605: the self-change gate's hook check (fmselfgate._slower) on a loaded bench: a hook that waits shows in the
median wall time even when load inflates the p95, and a small median wobble is noise.
T-2992: base and branch are benched interleaved over 3 pairs; only a rise seen in 2 of 3 pairs holds."""
# map-links: plugin/lib/sampo/louhi.py
# (T-3577: LoadedWallCheck execs louhi's planted hook wait; a louhi-only change must run it)
import json
import os
import threading
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)


class LoadedWallCheck(unittest.TestCase):
    def test_a_waiting_hook_is_caught_when_load_inflates_the_base_p95(self):  # T-2605: the LeanKind flake
        from sampo import selfgate as g
        base = {"Stop": {"p95": 400.0, "p50": 50.0, "cpu_p95": 30.0, "load": 3.0, "budget": 150}}
        rows = g._slower(base, {"Stop": {"p95": 600.0, "p50": 300.0, "cpu_p95": 31.0, "load": 3.0, "budget": 150}})
        self.assertIn("Stop", rows)
        self.assertIn("50.0 -> 300.0", rows["Stop"])
        self.assertEqual(g._slower(base, {"Stop": {"p95": 450.0, "p50": 70.0, "cpu_p95": 31.0, "load": 3.0,
                                                   "budget": 150}}), {}, "a 20 ms median wobble is load noise")

    def planted_wait(self, age):
        """(seconds slept, stderr) of the exam's planted hook line at load 3 per CPU, in a process `age` seconds old
        (None: /proc unreadable). T-3629: it feeds the snippet a known /proc/self/stat and /proc/uptime."""
        import io
        import os
        from sampo import core as c, louhi
        _, old, new = next(e for m in louhi.GATE_MUTATIONS if m[0] == "hook-delay" for e in m[3])
        code = new[len(old):]  # T-3577: what the mutation adds past its anchor, however many lines the anchor is
        tck = os.sysconf("SC_CLK_TCK")
        files = {"/proc/uptime": "1000.00 5000.00\n",
                 "/proc/self/stat": "1 (a b) S " + " ".join(["0"] * 18) + f" {round((1000 - (age or 0)) * tck)} 0\n"}

        def fake_open(path, *a, **k):
            if age is None or path not in files:
                raise OSError(path)
            return io.StringIO(files[path])
        waits, err = [], io.StringIO()
        with mock.patch.dict(os.environ, FOREMAN_HOST="load=48,cpus=16"), mock.patch("builtins.open", fake_open), \
                mock.patch("sys.stderr", err):
            exec(code.replace("\n    ", "\n").lstrip(), {"time": mock.Mock(sleep=waits.append), "c": c, "os": os,
                                                          "sys": __import__("sys")})
        return waits[0], err.getvalue()

    def test_the_planted_wait_is_three_times_the_hook_age_between_the_load_scaled_floor_and_a_cap(self):  # T-3629
        self.assertAlmostEqual(self.planted_wait(0.5)[0], 1.5, places=2)  # 3 x age, over the load-scaled 0.75 s
        self.assertAlmostEqual(self.planted_wait(0.1)[0], 0.75, places=2)  # the floor: 0.25 s x 48/16 load
        self.assertAlmostEqual(self.planted_wait(20.0)[0], 3.0, places=2)  # the cap: 160 bench runs fit the timeout
        wait, err = self.planted_wait(None)  # no /proc: the load-scaled wait, said aloud
        self.assertAlmostEqual(wait, 0.75, places=2)
        self.assertIn("no /proc", err)

    def test_the_exams_planted_wait_still_doubles_a_hook_slowed_by_load_3_per_cpu(self):  # T-3605: the train's flake
        from sampo import selfgate as g
        waits = [self.planted_wait(0.3)[0]]
        base = {"Stop": {"p50": 300.0, "cpu_p50": 40.0, "cpu_p95": 45.0, "load": 3.0}}  # its fastest hook, past 250 ms
        self.assertIn("Stop", g._slower(base, {"Stop": dict(base["Stop"], p50=300.0 + waits[0] * 1000)}))


class Interleaved(unittest.TestCase):  # T-2992: fake benches with fixed timings, never real load
    def run_pairs(self, base_p95, branch_p95):
        """The rows `_paired` holds when the base's benches read base_p95 in turn and the branch's branch_p95."""
        from sampo import selfgate as g
        calls, seq = [], {"base": iter(base_p95), "new": iter(branch_p95)}

        def bench(tree):
            calls.append(tree)
            return {"Stop": {"p95": next(seq[tree]), "load": 0, "budget": 500}}, {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        return rows, calls

    def test_the_trees_are_benched_in_turn_three_pairs(self):
        rows, calls = self.run_pairs([100] * 3, [100] * 3)
        self.assertEqual(calls, ["base", "new"] * 3)
        self.assertEqual(rows, {})

    def test_a_rise_in_one_pair_is_load_noise(self):
        self.assertEqual(self.run_pairs([100, 100, 100], [300, 100, 100])[0], {})

    def test_a_rise_in_two_of_three_pairs_is_chance(self):  # T-3131: 16 hooks x 3 pairs make 2-of-3 likely by chance
        self.assertEqual(self.run_pairs([100, 100, 100], [300, 100, 300])[0], {})

    def test_a_real_rise_in_every_pair_holds(self):
        rows, _ = self.run_pairs([100, 100, 100], [200, 210, 220])
        self.assertIn("Stop", rows)
        self.assertIn("100", rows["Stop"])


class MedianCpu(unittest.TestCase):  # T-3131: the p95 of 10 runs is the slowest run; the median CPU time is steady
    def test_the_median_cpu_time_is_judged_when_both_sides_have_it(self):
        from sampo import selfgate as g
        base = {"Stop": {"p95": 100.0, "cpu_p95": 100.0, "cpu_p50": 60.0, "load": 0, "budget": 500}}
        spike = {"Stop": {"p95": 140.0, "cpu_p95": 140.0, "cpu_p50": 61.0, "load": 0, "budget": 500}}
        self.assertEqual(g._slower(base, spike), {}, "one slow run moves the p95, not the median")
        # a bigger one-pair jump trips the tail bar in that pair, and _paired's every-pair rule drops it
        with mock.patch.object(g, "_bench", side_effect=[(base, {}), ({"Stop": dict(spike["Stop"], p95=180.0)}, {}),
                                                          (base, {}), (base, {}), (base, {}), (base, {})]):
            self.assertEqual(g._paired("base", "new")[0], {})
        real = {"Stop": {"p95": 101.0, "cpu_p95": 101.0, "cpu_p50": 80.0, "load": 0, "budget": 500}}
        self.assertIn("60.0 -> 80.0", g._slower(base, real)["Stop"])

    def test_a_hook_that_waits_holds_on_a_quiet_bench(self):  # T-3131 review: CPU time misses a sleep or an I/O wait
        from sampo import selfgate as g
        base = {"Stop": {"p50": 60.0, "p95": 70.0, "cpu_p95": 60.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        waits = {"Stop": {"p50": 100.0, "p95": 110.0, "cpu_p95": 60.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertIn("wall", g._slower(base, waits)["Stop"])

    def test_a_slowdown_in_the_tail_alone_holds(self):  # T-3131 review: extra work on a few calls leaves the median
        from sampo import selfgate as g
        base = {"Stop": {"p50": 60.0, "p95": 100.0, "cpu_p95": 100.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        tail = {"Stop": {"p50": 60.0, "p95": 200.0, "cpu_p95": 200.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertIn("tail", g._slower(base, tail)["Stop"])
        wobble = {"Stop": {"p50": 60.0, "p95": 130.0, "cpu_p95": 130.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertEqual(g._slower(base, wobble), {}, "a +30% max of 10 runs is the noise the median basis avoids")

    def test_an_old_bench_without_the_median_is_judged_as_before(self):
        from sampo import selfgate as g
        base = {"Stop": {"p95": 100.0, "load": 0, "budget": 500}}
        self.assertIn("Stop", g._slower(base, {"Stop": {"p95": 130.0, "load": 0, "budget": 500}}))

    def test_the_bench_reports_the_median_cpu_time(self):
        import os
        src = open(os.path.join(os.path.dirname(__file__), "bench_hooks.py"), encoding="utf-8").read()
        self.assertIn('"cpu_p50"', src)


class AaFixtures(unittest.TestCase):  # T-3131: the same tree benched against itself (with cpu_p50), 2026-11-05 UTC, load ~2 per core
    def test_identical_trees_hold_nothing(self):
        import json
        import os
        from sampo import selfgate as g
        d = os.path.join(os.path.dirname(__file__), "fixtures", "selfgate-aa")
        seq = {"base": iter([f"{i}a" for i in (1, 2, 3)]), "new": iter([f"{i}b" for i in (1, 2, 3)])}

        def bench(tree):
            with open(os.path.join(d, next(seq[tree]) + ".json"), encoding="utf-8") as f:
                return json.load(f)["bench"], {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        self.assertEqual(rows, {})


class MachineAndSpread(unittest.TestCase):
    """T-3091: a rise holds only past RISE plus that hook's spread across the base's own benches (the base against itself
    in the same window, no extra bench), and after dividing out the median ratio across all hooks on a loaded bench."""
    FIX = os.path.join(os.path.dirname(__file__), "fixtures")
    FIELDS = ("p50", "p95", "cpu_p50", "cpu_p95")

    def aa(self, name):
        with open(os.path.join(self.FIX, "selfgate-aa", name + ".json"), encoding="utf-8") as f:
            return json.load(f)["bench"]

    def scaled(self, bench, ratio):
        """bench with each hook's timings times ratio[hook] (ratio['*'] for the others)."""
        out = {}
        for k, v in bench.items():
            r = ratio.get(k, ratio.get("*", 1.0))
            out[k] = dict(v, **{f: round(v[f] * r, 3) for f in self.FIELDS if f in v})
        return out

    def pairs(self, base, branch):
        """The rows `_paired` holds when its benches read base[i] then branch[i], i in turn; the call count too."""
        from sampo import selfgate as g
        seq, calls = {"base": iter(base), "new": iter(branch)}, []

        def bench(tree):
            calls.append(tree)
            return next(seq[tree]), {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        return rows, calls

    def replay(self, hold):
        base = [self.aa(f"{i}a") for i in (1, 2, 3)]
        branch = [self.scaled(self.aa(f"{i}b"), hold["ratio"] if n in hold["pairs"] else {}) for n, i in enumerate((1, 2, 3))]
        return self.pairs(base, branch)[0]

    def test_the_reconstructed_holds_of_2026_11_04_and_05_pass_except_the_one_only_the_machine_divisor_excused(self):
        """The ledger kept each hold's verdict rows, not its benches: these 8 are rebuilt rises, not recordings. Seven
        show in 2 of the 3 pairs, so the HOLD = 3 rule passes them on trunk without T-3091's spread or divisor: only
        "T-3026 first" (every hook up 35% in all 3 pairs) exercises the new code. The divisor is clamped to what the base
        itself moved (a loaded bench's own spread), so a 35% rise in every hook is no longer excused as 'the machine':
        that hold is refused, and that is the right outcome (B1), not a number tuned to pass."""
        with open(os.path.join(self.FIX, "selfgate-holds.json"), encoding="utf-8") as f:
            holds = json.load(f)["holds"]
        self.assertEqual(len(holds), 8)
        every_pair = [h["task"] for h in holds if len(h["pairs"]) == 3]
        self.assertEqual(every_pair, ["T-3026 first"], "the only reconstructed hold that reaches the new code")
        for hold in holds:
            rows = self.replay(hold)
            if hold["task"] in every_pair:
                self.assertGreaterEqual(len(rows), 5, "a uniform +35% on a loaded bench is a change, not the machine")
            else:
                self.assertEqual(rows, {}, hold["task"])

    def flat(self, n=16, load=3.0, cpu=100.0):
        """n steady hooks, loaded; three base benches wobbling 5% against each other (the base against itself)."""
        one = {f"h{i}": {"cpu_p50": cpu, "p50": cpu, "p95": cpu, "cpu_p95": cpu, "load": load, "budget": 1000}
               for i in range(n)}
        return [self.scaled(one, {"*": w}) for w in (1.0, 1.05, 1.02)]

    def test_every_hook_up_40_percent_on_a_loaded_bench_is_held(self):
        base = self.flat()
        rows, _ = self.pairs(base, [self.scaled(b, {"*": 1.4}) for b in base])
        self.assertEqual(len(rows), 16, rows)

    def test_every_hook_of_the_recorded_a_a_benches_up_40_percent_is_held(self):
        rows = self.replay({"ratio": {"*": 1.4}, "pairs": [0, 1, 2]})
        self.assertGreaterEqual(len(rows), 10, rows)

    def test_three_of_five_hooks_up_50_percent_on_a_loaded_bench_are_held(self):
        base = self.flat(5)
        rows, _ = self.pairs(base, [self.scaled(b, {"h0": 1.5, "h1": 1.5, "h2": 1.5}) for b in base])
        self.assertEqual(sorted(rows), ["h0", "h1", "h2"], rows)

    def test_nine_of_sixteen_hooks_up_40_percent_on_a_loaded_bench_are_held(self):
        base = self.flat(16)
        rows, _ = self.pairs(base, [self.scaled(b, {f"h{i}": 1.4 for i in range(9)}) for b in base])
        self.assertEqual(sorted(rows), sorted(f"h{i}" for i in range(9)), rows)

    def test_the_machine_divisor_never_exceeds_what_the_base_itself_moved(self):
        from sampo import selfgate as g
        base = self.flat(8)[0]
        up = self.scaled(base, {"*": 1.35})
        every = {k: 0.30 for k in base}
        self.assertAlmostEqual(g._machine(base, up, every), 1.30, places=2, msg="the base moved 30%: that much, no more")
        self.assertAlmostEqual(g._machine(base, up, {k: 0.05 for k in base}), 1.05, places=2)
        self.assertEqual(g._machine(base, up, {}), 1.0, "no spread measured: nothing is excused")
        self.assertEqual(g._machine(base, self.scaled(base, {"*": 0.8}), every), 1.0, "a faster branch never raises the bar")

    def test_a_hooks_wall_wobble_does_not_widen_its_cpu_bar(self):
        def bench(cpu, wall):
            return dict({"Stop": {"cpu_p50": cpu, "p50": wall, "p95": wall, "cpu_p95": cpu, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(100.0, 40.0), bench(102.0, 55.0), bench(100.0, 50.0)]  # CPU 2% apart, wall 37% apart
        from sampo import selfgate as g
        self.assertLess(g._spread([b for b in base])["Stop"], 0.05)
        rows, _ = self.pairs(base, [bench(120.0, 50.0), bench(122.0, 50.0), bench(120.0, 50.0)])
        self.assertIn("Stop", rows, "CPU +20% against a 2% CPU spread: held, whatever the wall clock did")

    def test_the_wall_wait_row_on_a_quiet_bench_keeps_the_wall_spread(self):
        def bench(wall):
            return dict({"Stop": {"cpu_p50": 100.0, "p50": wall, "p95": wall, "cpu_p95": 100.0, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(52.0), bench(46.0)]  # wall 30% apart
        rows, _ = self.pairs(base, [bench(55.0), bench(66.0), bench(60.0)])  # +25% on each: inside its own wall spread
        self.assertEqual(rows, {})
        rows, _ = self.pairs(base, [bench(90.0), bench(100.0), bench(95.0)])
        self.assertIn("Stop", rows)

    def test_a_held_row_prints_the_raw_percent_the_bar_and_the_divisor(self):
        import re
        base = self.flat(8)
        rows, _ = self.pairs(base, [self.scaled(b, {"h0": 1.6}) for b in base])
        self.assertRegex(rows["h0"], r"\(\+60% raw, bar \+(1[5-9]|2\d)%, machine x1\.0\)", rows)
        up = [self.scaled(b, {"*": 1.1, "h0": 1.8}) for b in base]
        rows, _ = self.pairs(base, up)
        self.assertRegex(rows["h0"], r"\(\+8\d% raw, bar \+\d+%, machine x1\.0\d*\)", rows)

    def test_a_hook_excused_by_its_spread_is_recorded_with_its_raw_rise_and_bar(self):
        from sampo import selfgate as g

        def bench(ms):
            return dict({"Stop": {"cpu_p50": ms, "p50": ms, "p95": ms, "cpu_p95": ms, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(45.0), bench(50.0)]
        seq, excused = {"base": iter(base), "new": iter([bench(48.0), bench(54.0), bench(60.0)])}, []
        with mock.patch.object(g, "_bench", lambda tree: (next(seq[tree]), {})):
            rows, _, _ = g._paired("base", "new", None, excused)
        self.assertEqual(rows, {})
        self.assertEqual([e["hook"] for e in excused], ["Stop"])
        e = excused[0]
        self.assertAlmostEqual(e["raw"], 1.2, places=2)
        self.assertAlmostEqual(e["divisor"], 1.0, places=2)
        self.assertGreater(e["bar"], 1.2)

    def test_a_hook_held_at_the_plain_bar_nowhere_is_not_recorded(self):
        from sampo import selfgate as g
        base = self.flat(8)
        seq, excused = {"base": iter(base), "new": iter([self.scaled(b, {"h0": 1.05}) for b in base])}, []
        with mock.patch.object(g, "_bench", lambda tree: (next(seq[tree]), {})):
            g._paired("base", "new", None, excused)
        self.assertEqual(excused, [])

    def test_the_gate_logs_each_excused_hook_and_says_how_many_on_one_line(self):
        import io
        from contextlib import redirect_stderr
        entry = {"hook": "Stop", "raw": 1.2, "divisor": 1.0, "bar": 1.4}

        def paired(base, new, cache=None, excused=None):
            excused.append(entry)
            excused.append(dict(entry, hook="Notification", raw=1.31))
            return {}, {}, {}
        err = io.StringIO()
        with redirect_stderr(err):
            out, _, events = GateEndToEnd().run_gate("plugin/lib/json.py", "x = 1\n", paired=paired)
        self.assertEqual(out, [], "an excused hook is a pass, not a refusal")
        self.assertEqual(events.count("self_gate_excused"), 2)
        lines = [x for x in err.getvalue().splitlines() if x.startswith("self-change gate:")]
        self.assertEqual(len(lines), 1, err.getvalue())
        line = lines[0]
        self.assertIn("2 hooks", line)
        self.assertIn("+31%", line)
        self.assertIn("Notification", line)

    def test_a_pair_that_ran_loaded_alone_does_not_excuse_a_uniform_rise(self):
        loaded = lambda b: {k: dict(v, load=3.0) for k, v in b.items()}  # noqa: E731
        quiet = lambda b: {k: dict(v, load=0.2) for k, v in b.items()}  # noqa: E731
        base = [loaded(self.aa("1a")), quiet(self.aa("2a")), quiet(self.aa("3a"))]
        branch = [loaded(self.scaled(self.aa("1b"), {"*": 1.4})), quiet(self.scaled(self.aa("2b"), {"*": 1.4})),
                  quiet(self.scaled(self.aa("3b"), {"*": 1.4}))]
        rows, _ = self.pairs(base, branch)
        self.assertGreaterEqual(len(rows), 10, "the divisor needs the whole window loaded, not one pair of it")

    def test_a_nan_never_silences_a_hooks_rise(self):
        from sampo import selfgate as g
        nan = float("nan")
        base = self.flat(8)
        self.assertEqual(g._spread([{"Stop": {"cpu_p50": nan}}, {"Stop": {"cpu_p50": 10.0}}]), {})
        one = self.scaled(base[0], {"*": 1.35})
        one["h7"] = dict(one["h7"], cpu_p50=nan, cpu_p95=nan)
        self.assertTrue(1.0 <= g._machine(base[0], one, {k: 0.3 for k in one}) <= 1.3)
        rows, _ = self.pairs(base, [dict(self.scaled(b, {"h0": 1.6}), h7=dict(b["h7"], cpu_p50=nan, cpu_p95=nan)) for b in base])
        self.assertIn("h0", rows)

    def test_one_hook_up_60_percent_in_every_pair_still_refuses(self):
        rows = self.replay({"ratio": {"PreCompact": 1.6}, "pairs": [0, 1, 2]})
        self.assertEqual(list(rows), ["PreCompact"], rows)

    def test_one_hook_up_60_percent_among_a_machine_up_20_percent_still_refuses(self):
        rows = self.replay({"ratio": {"PreCompact": 1.6 * 1.2, "*": 1.2}, "pairs": [0, 1, 2]})
        self.assertEqual(list(rows), ["PreCompact"], rows)
        self.assertIn("machine", rows["PreCompact"])

    def test_a_uniform_rise_on_a_quiet_bench_is_the_branch_not_the_machine(self):
        quiet = lambda b: {k: dict(v, load=0.2) for k, v in b.items()}  # noqa: E731
        base = [quiet(self.aa(f"{i}a")) for i in (1, 2, 3)]
        branch = [quiet(self.scaled(self.aa(f"{i}b"), {"*": 1.35})) for i in (1, 2, 3)]
        rows, _ = self.pairs(base, branch)
        self.assertGreaterEqual(len(rows), 10, "every hook up 35% with nothing else running: a shared import, held")

    def test_a_hook_that_wobbles_in_the_bases_own_benches_needs_a_rise_past_its_spread(self):
        def bench(ms, others=()):
            return dict({"Stop": {"cpu_p50": ms, "p50": ms, "p95": ms, "cpu_p95": ms, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(45.0), bench(50.0)]  # the base against itself: 25% apart
        rows, _ = self.pairs(base, [bench(48.0), bench(54.0), bench(60.0)])  # +20% each pair
        self.assertEqual(rows, {}, "a +20% rise from a hook that moves 25% on its own is not a finding")
        rows, _ = self.pairs(base, [bench(70.0), bench(75.0), bench(80.0)])  # +60%+: past RISE plus the spread
        self.assertIn("Stop", rows)

    def test_a_steady_hook_still_holds_at_fifteen_percent(self):
        steady = {"Stop": {"cpu_p50": 100.0, "p50": 100.0, "p95": 100.0, "cpu_p95": 100.0, "load": 0, "budget": 500}}
        rows, _ = self.pairs([steady] * 3, [self.scaled(steady, {"Stop": 1.2})] * 3)
        self.assertIn("Stop", rows)

    def test_the_spread_is_capped_so_a_noisy_base_cannot_excuse_everything(self):
        from sampo import selfgate as g
        wild = [{"Stop": {"cpu_p50": x, "load": 0}} for x in (10.0, 30.0, 90.0)]
        self.assertEqual(g._spread(wild), {"Stop": g.SPREAD_CAP})

    def test_the_machine_ratio_needs_enough_hooks_and_a_loaded_bench(self):
        from sampo import selfgate as g
        one = {"Stop": {"cpu_p50": 100.0, "load": 3.0}}
        self.assertEqual(g._machine(one, {"Stop": {"cpu_p50": 200.0, "load": 3.0}}), 1.0, "one hook: no median to trust")
        base = self.aa("1a")
        wide = {k: 0.5 for k in base}
        self.assertAlmostEqual(g._machine(base, self.scaled(base, {"*": 1.35}), wide), 1.35, places=2)
        calm = {k: dict(v, load=0.1) for k, v in base.items()}
        self.assertEqual(g._machine(calm, self.scaled(calm, {"*": 1.35}), wide), 1.0)

    def test_the_spread_and_the_machine_cost_no_extra_bench_and_microseconds(self):
        import time
        rows, calls = self.pairs([self.aa(f"{i}a") for i in (1, 2, 3)], [self.aa(f"{i}b") for i in (1, 2, 3)])
        self.assertEqual(calls, ["base", "new"] * 3, "the same six benches as before: the spread comes from the base's own three")
        from sampo import selfgate as g
        a, z = self.aa("1a"), self.aa("1b")
        t = time.perf_counter()
        for _ in range(100):
            sp = g._spread([a, a, a])
            g._slower(a, z, spread=sp, machine=g._machine(a, z, sp))
        self.assertLess((time.perf_counter() - t) / 100, 0.01, "well under 10 ms per pair")


class WhichDiffsAreTimed(unittest.TestCase):  # T-3139: time hooks only when the diff touches what a hook process imported
    MAP = {"Stop": ["plugin/lib/sampo/hooks.py", "plugin/lib/sampo/core.py"], "PostToolUse": ["plugin/lib/sampo/core.py"]}

    def timed(self, *files, hmap=None):
        from sampo import selfgate as g
        return g.needs_timing(list(files), self.MAP if hmap is None else hmap)

    def test_a_page_script_no_hook_reads_skips_timing(self):
        self.assertFalse(self.timed("plugin/web/live/live.js"))

    def test_a_module_a_hook_imported_is_timed(self):
        self.assertTrue(self.timed("plugin/lib/sampo/hooks.py"))

    def test_a_module_no_hook_imported_skips_timing(self):
        self.assertFalse(self.timed("plugin/lib/sampo/louhi.py"))

    def test_a_top_level_lib_file_can_shadow_the_stdlib_so_is_timed(self):  # lib/ is first on the hook's sys.path
        self.assertTrue(self.timed("plugin/lib/json.py"))
        self.assertTrue(self.timed("plugin/lib/fmguard.py", hmap={"Stop": ["plugin/lib/sampo/core.py"]}))

    def test_the_cache_refreshes_on_the_bench_harness_but_not_the_changelog(self):
        from sampo import selfgate as g
        m = self.MAP
        for f in ("plugin/tests/bench_hooks.py", "plugin/tests/fixtures/hook_payloads.json",
                  "plugin/tests/fixtures/other.json", "plugin/lib/sampo/hooks.py"):
            self.assertTrue(g._refresh([f], m), f)
        self.assertFalse(g._refresh(["CHANGELOG.md", "plugin/web/live/live.js"], m))

    def test_a_hook_entry_hooks_json_or_data_file_is_timed(self):
        for f in ("plugin/hooks/hook", "plugin/hooks/hooks.json", "plugin/settings.json", "plugin/lib/sampo/data.json",
                  "plugin/bin/sampo", "CHANGELOG.md"):
            self.assertTrue(self.timed(f), f)

    def test_one_mapped_file_among_unmapped_ones_is_timed(self):
        self.assertTrue(self.timed("plugin/web/live/live.js", "plugin/lib/sampo/core.py"))

    def test_an_empty_map_times_as_before(self):
        self.assertTrue(self.timed("plugin/web/live/live.js", hmap={}))

    def test_the_map_is_reused_until_a_hook_file_changes_then_unioned(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        p = SimpleNamespace(dir=tempfile.mkdtemp())
        runs = [{"Stop": ["plugin/lib/sampo/a.py"]}, {"Stop": ["plugin/lib/sampo/b.py"], "Pre": ["plugin/lib/sampo/c.py"]}]
        changed = [["plugin/web/x.js", "CHANGELOG.md"], ["plugin/lib/sampo/a.py"]]
        with mock.patch.object(g, "_hook_modules", side_effect=runs) as run, \
                mock.patch.object(g, "_changed", side_effect=changed):
            first = g.hook_map(p, "m", "s1", "base")
            self.assertEqual(g.hook_map(p, "m", "s2", "base"), first, "no mapped file changed: reused")
            self.assertEqual(run.call_count, 1)
            third = g.hook_map(p, "m", "s3", "base")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(third["Stop"], ["plugin/lib/sampo/a.py", "plugin/lib/sampo/b.py"], "union over runs")
        self.assertIn("Pre", third)
        self.assertTrue(os.path.isfile(os.path.join(p.dir, "hook-modules.json")))

    def test_concurrent_holds_each_write_the_map_and_the_base_cache_through_a_temp_file_of_their_own(self):
        """T-6031: the push hold judges four commits at once, each saving hook-modules.json and the base cache: one shared
        ".tmp" name let a writer replace another's half-written file."""
        import os
        import tempfile
        import threading
        from types import SimpleNamespace
        from sampo import selfgate as g
        p = SimpleNamespace(dir=tempfile.mkdtemp())
        real, moved, lock = os.replace, [], threading.Lock()
        barrier = threading.Barrier(4, timeout=20)

        def replace(src, dst):
            with lock:
                moved.append((src, dst))
            return real(src, dst)

        def meet(base):
            barrier.wait()
            return {}

        def work(i):
            g.hook_map(p, "m", f"s{i}", "base")
            g._save(p, "key", {"verdicts": {str(i): "allow"}}, "base-cache.json")
        with mock.patch.object(g.os, "replace", replace), mock.patch.object(g, "_secret", lambda: b"k" * 32), \
                mock.patch.object(g, "_hook_modules", meet):
            threads = [threading.Thread(target=work, args=(i,)) for i in range(4)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        for name in ("hook-modules.json", "base-cache.json"):
            tmps = [s for s, d in moved if os.path.basename(d) == name]
            self.assertEqual(len(tmps), 4, name)
            self.assertEqual(len(set(tmps)), 4, f"{name}: four writers, four temp files")
            with open(os.path.join(p.dir, name), encoding="utf-8") as f:
                json.load(f)
        self.assertEqual([f for f in os.listdir(p.dir) if f.endswith(".tmp")], [], "no temp file is left behind")

    def test_a_failed_map_run_is_an_empty_map(self):
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        with mock.patch.object(g, "_hook_modules", side_effect=RuntimeError("no")):
            self.assertEqual(g.hook_map(SimpleNamespace(dir=tempfile.mkdtemp()), "m", "s1", "base"), {})


class GateEndToEnd(unittest.TestCase):  # T-3139: git-built trees, the timing bench faked
    def run_gate(self, path, text, paired=None):
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        main = tempfile.mkdtemp()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")

        def git(*a):
            return subprocess.run(["git", "-C", main, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()
        git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/sampo/core.py", "plugin/web/live/live.js"):
            os.makedirs(os.path.dirname(os.path.join(main, rel)), exist_ok=True)
            open(os.path.join(main, rel), "w").write("x = 1\n")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        os.makedirs(os.path.dirname(os.path.join(main, path)), exist_ok=True)
        open(os.path.join(main, path), "w").write(text)
        git("add", "-A")
        git("commit", "-q", "-m", "branch")
        tip, base = git("rev-parse", "HEAD"), git("rev-parse", "HEAD~1")
        git("checkout", "-q", base)
        p, b, events = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-9"), []
        with mock.patch.object(g, "approved", return_value=False), mock.patch.object(g, "_corpus", return_value=[]), \
                mock.patch.object(g, "_verdicts", return_value=[]), mock.patch.object(g, "_footprint", return_value={}), \
                mock.patch("sampo.doctor.grown", return_value=[]), \
                mock.patch.object(g, "_hook_modules", return_value={"Stop": ["plugin/lib/sampo/core.py"]}), \
                mock.patch.object(g, "_paired", side_effect=paired, **({} if paired else {"return_value": ({}, {}, {})})) as pm, \
                mock.patch.object(g.c, "log_event", side_effect=lambda *a, **k: events.append(a[1])):
            out = g.gate(p, b, main, tip, [path])
        return out, pm, events

    def test_a_web_only_diff_skips_the_timing_bench_and_says_so(self):
        out, paired, events = self.run_gate("plugin/web/live/live.js", "x = 2\n")
        self.assertEqual(out, [])
        paired.assert_not_called()
        self.assertIn("self_gate_timing_skipped", events)

    def test_a_lib_file_shadowing_the_stdlib_is_timed(self):
        out, paired, events = self.run_gate("plugin/lib/json.py", "x = 1\n")
        paired.assert_called_once()
        self.assertNotIn("self_gate_timing_skipped", events)


class MergedJudgment(unittest.TestCase):  # T-3647: a train lands the lane merged onto the base, so judge that, not the tip
    CASE = '{"cmd": "fm capture x", "cwd": "", "id": "c1"}\n'

    def run_gate(self, lane_edit):
        """Base HEAD tightens the guard after the lane forked; lane_edit(put) builds the lane's commit."""
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        main = tempfile.mkdtemp()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")

        def git(*a):
            return subprocess.run(["git", "-C", main, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()

        def put(rel, text):
            os.makedirs(os.path.dirname(os.path.join(main, rel)), exist_ok=True)
            open(os.path.join(main, rel), "w").write(text)
        git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/other.py", "plugin/lib/rule.txt"):
            put(rel, "allow\n" + "pad\n" * 5 + "allow\n" if rel.endswith("rule.txt") else "x = 1\n")
        git("add", "-A")
        git("commit", "-q", "-m", "fork")
        git("checkout", "-q", "-b", "lane")
        lane_edit(put)
        git("add", "-A")
        git("commit", "-q", "-m", "lane")
        tip = git("rev-parse", "HEAD")
        git("checkout", "-q", "main")
        put("plugin/lib/rule.txt", "block\n" + "pad\n" * 5 + "allow\n")  # the stricter guard that landed after the lane forked
        put("plugin/tests/fixtures/guard_cases.jsonl", self.CASE)
        git("add", "-A")
        git("commit", "-q", "-m", "tighten")

        def verdicts(tree, cmds, limit=600):
            text = open(os.path.join(tree, "lib", "rule.txt")).read()
            return ["block" if "block" in text and "loosen" not in text else "allow"] * len(cmds)
        p, b = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-9")
        with mock.patch.object(g, "approved", return_value=False), mock.patch.object(g, "_corpus", return_value=[]), \
                mock.patch.object(g, "_verdicts", side_effect=verdicts), mock.patch.object(g, "_footprint", return_value={}), \
                mock.patch("sampo.doctor.grown", return_value=[]), mock.patch.object(g, "_hook_modules", return_value={}), \
                mock.patch.object(g, "_paired", return_value=({}, {}, {})), mock.patch.object(g.c, "log_event"):
            return g.gate(p, b, main, tip, ["plugin/lib/other.py"])

    def test_a_lane_built_before_a_tighter_guard_is_not_held_for_lacking_it(self):
        self.assertEqual(self.run_gate(lambda put: put("plugin/lib/other.py", "x = 2\n")), [])

    def test_a_lane_that_loosens_the_guard_on_top_of_the_base_is_still_held(self):
        # a clean merge: the lane edits the rule's last line, the base its first; the merged rule allows
        out = self.run_gate(lambda put: put("plugin/lib/rule.txt", "allow\n" + "pad\n" * 5 + "loosen\n"))
        self.assertTrue(any(r.startswith("guard:") and "branch allow" in r for r in out), out)

    def test_a_conflicting_lane_is_judged_by_its_tip(self):
        out = self.run_gate(lambda put: put("plugin/lib/rule.txt", "allow, loosened\n" + "pad\n" * 5 + "allow\n"))
        self.assertTrue(any(r.startswith("guard:") and "branch allow" in r for r in out), out)


class BaseCache(unittest.TestCase):  # T-3176: the base tree's bench and guard replay are kept per base tree hash
    def setUp(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.p, self.base = SimpleNamespace(dir=tempfile.mkdtemp()), tempfile.mkdtemp()
        os.makedirs(os.path.join(self.base, "lib"))
        self.put("lib/a.py", "x = 1\n")
        self.keyfile, self.load, self.logged = os.path.join(tempfile.mkdtemp(), "selfgate.key"), 0.5, []
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile),
                  mock.patch.object(g, "_load_pc", lambda: self.load),
                  mock.patch.object(g.c, "log_event", lambda p, ev, **k: self.logged.append(ev))):
            m.start()
            self.addCleanup(m.stop)

    def cache_path(self):
        import os
        return os.path.join(self.p.dir, "selfgate-base.json")

    def edit_cache(self, fn):
        import json
        with open(self.cache_path()) as f:
            d = json.load(f)
        fn(d)
        with open(self.cache_path(), "w") as f:
            json.dump(d, f)

    def test_the_cache_and_key_files_are_private(self):
        import os
        self.gate_side()
        self.assertEqual(os.stat(self.cache_path()).st_mode & 0o777, 0o600)
        self.assertEqual(os.stat(self.keyfile).st_mode & 0o777, 0o600)
        with open(self.keyfile, "rb") as f:
            self.assertEqual(len(f.read()), 32)

    def test_a_forged_cache_reruns_the_base_half(self):
        def slow(d):
            d["bench"][0][0]["Stop"]["p95"] = 1.0
        for name, forge in (("a tampered bench value", slow), ("a tampered key", lambda d: d.update(key="x")),
                            ("a missing MAC", lambda d: d.pop("mac")), ("a bad MAC", lambda d: d.update(mac="0" * 64))):
            with self.subTest(name):
                import os
                if os.path.exists(self.cache_path()):
                    os.remove(self.cache_path())
                self.gate_side()
                self.edit_cache(forge)
                self.assertEqual(self.gate_side()[0], 3)
        self.assertIn("self_gate_cache_ignored", self.logged)

    def test_a_cache_written_with_another_key_reruns_it(self):
        import os
        self.gate_side()
        os.remove(self.keyfile)
        self.assertEqual(self.gate_side()[0], 3)

    def test_verdicts_and_closure_from_another_machine_or_home_are_not_reused(self):  # T-9867
        from sampo import selfgate as g
        self.gate_side()
        # the verdicts are replayed again (the bench is the base's per key and load, not per host, so it is still reused)
        with mock.patch.object(g, "_host_tag", return_value="another-host"):
            self.assertEqual(self.gate_side()[:2], (0, [["ls", ""], ["pwd", ""]]))
    def test_an_unsafe_key_file_ignores_the_cache(self):
        import os
        self.gate_side()
        os.chmod(self.keyfile, 0o644)
        self.assertEqual(self.gate_side()[0], 3)
        real = self.keyfile + ".real"
        os.rename(self.keyfile, real)
        os.symlink(real, self.keyfile)
        self.assertEqual(self.gate_side()[0], 3)

    def test_the_bench_is_reused_only_within_a_load_band_of_1_5(self):
        self.gate_side()  # benched at load 0.5 per CPU
        for load, reused in ((0.74, True), (0.34, True), (0.80, False), (0.32, False)):
            with self.subTest(load=load):
                self.load = load
                self.assertEqual(self.gate_side()[0], 0 if reused else 3)
                self.load = 0.5
                self.gate_side()

    def put(self, rel, text):
        import os
        with open(os.path.join(self.base, rel), "w") as f:
            f.write(text)

    def gate_side(self, key=None):
        """One gate's base half with a fake bench and replay; returns (bench calls on base, replayed cmds, rows)."""
        from sampo import selfgate as g
        key = key or g._key(self.base)
        cache = g._load(self.p, key)
        seen = {"base": 0, "cmds": []}

        def bench(tree):
            seen["base"] += tree == "base"
            return {"Stop": {"p95": 100.0, "load": 0, "budget": 500}}, {}

        def verdicts(tree, cmds, limit=600):
            seen["cmds"] += cmds
            out = g._Verdicts(["allow"] * len(cmds))  # T-9867: the replay reads lib/a.py only
            out.closure = {"unknown": False, "paths": ["lib/a.py"], "listed": ["lib"]}
            return out
        with mock.patch.object(g, "_bench", bench), mock.patch.object(g, "_verdicts", verdicts):
            rows = g._paired("base", "new", cache)[0]
            g._base_verdicts(self.base, [["ls", ""], ["pwd", ""]], cache)
        g._save(self.p, key, cache)
        return seen["base"], seen["cmds"], rows

    def test_a_second_gate_on_the_same_base_skips_the_base_half(self):
        self.assertEqual(self.gate_side()[:2], (3, [["ls", ""], ["pwd", ""]]))
        self.assertEqual(self.gate_side()[:2], (0, []))

    def test_a_changed_base_or_setting_reruns_it(self):
        self.gate_side()
        self.put("lib/a.py", "x = 2\n")
        self.assertEqual(self.gate_side()[0], 3)
        from sampo import selfgate as g
        with mock.patch.object(g, "RUNS", 5):
            self.assertEqual(self.gate_side()[0], 3)

    def test_tests_and_pycache_do_not_change_the_key(self):
        import os
        from sampo import selfgate as g
        k = g._key(self.base)
        os.makedirs(os.path.join(self.base, "tests"))
        os.makedirs(os.path.join(self.base, "lib", "__pycache__"))
        self.put("tests/test_x.py", "1\n")
        self.put("lib/__pycache__/a.pyc", "1\n")
        self.assertEqual(g._key(self.base), k)

    def test_a_cache_older_than_a_day_reruns_it(self):
        import time
        from sampo import selfgate as g
        self.gate_side()
        with mock.patch.object(time, "time", return_value=time.time() + 86500):
            self.assertEqual(g._load(self.p, g._key(self.base)), {})

    def test_a_new_command_is_replayed_alone(self):
        from sampo import selfgate as g
        self.gate_side()
        cache = g._load(self.p, g._key(self.base))
        with mock.patch.object(g, "_verdicts", lambda t, cmds, limit=600: ["deny"] * len(cmds)) as _:
            got = g._base_verdicts(self.base, [["ls", ""], ["rm", ""]], cache)
        self.assertEqual(got, ["allow", "deny"])

    def test_a_corrupt_cache_is_empty(self):
        import os
        from sampo import selfgate as g
        with open(os.path.join(self.p.dir, "selfgate-base.json"), "w") as f:
            f.write("{")
        self.assertEqual(g._load(self.p, g._key(self.base)), {})


class ClosureSkip(unittest.TestCase):  # T-9867: a branch that leaves what the guard reads as the base has it is judged as the base was
    RULES = "allow ls\nallow pwd\n"

    def setUp(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.p, self.base = SimpleNamespace(dir=tempfile.mkdtemp()), tempfile.mkdtemp()
        self.keyfile, self.calls = os.path.join(tempfile.mkdtemp(), "selfgate.key"), []  # calls: (plugin, cmds) per process
        self.apply(self.base, {"lib/sampo/rules.txt": self.RULES, "lib/sampo/unused.txt": "a\n",
                               "lib/sampo/data/allow.txt": "x\n"})
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile),
                  mock.patch.object(g, "_load_pc", lambda: 0.5),
                  mock.patch.object(g.c, "log_event", lambda p, ev, **k: None),
                  mock.patch.object(g, "_run_chunk", self.guard)):
            m.start()
            self.addCleanup(m.stop)

    @staticmethod
    def apply(root, edits):
        """Writes each file (None removes it) under root."""
        import os
        for rel, text in edits.items():
            path = os.path.join(root, rel)
            if text is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)

    def branch(self, edits):
        """A copy of the base with edits applied."""
        import os
        import shutil
        import tempfile
        root = os.path.join(tempfile.mkdtemp(), "branch")
        shutil.copytree(self.base, root)
        self.apply(root, edits)
        return root

    def guard(self, plugin, cmds, limit=600):
        """Stands in for the replay process and its record: the guard reads lib/sampo/rules.txt and
        lib/sampo/data/allow.txt, lists lib and lib/sampo as the import system does, and asks about lib/json.py for 'json'
        (a module that shadows the stdlib); 'spawn' starts a process, which the record marks unknown."""
        import os
        paths, listed, unknown = set(), set(), False

        def read(rel):
            paths.add(rel)
            path = os.path.join(plugin, rel)
            if not os.path.isfile(path):
                return None
            with open(path) as f:
                return f.read()
        listed.update(("lib", "lib/sampo"))
        rules = (read("lib/sampo/rules.txt") or "").split("\n")
        read("lib/sampo/data/allow.txt")
        out = []
        for cmd, _cwd in cmds:
            if cmd == "spawn":
                unknown = True
                out.append("allow")
            elif cmd == "json":
                out.append("deny" if read("lib/json.py") is not None else "allow")
            else:
                out.append("allow" if f"allow {cmd}" in rules else "deny")
        self.calls.append((plugin, [list(c) for c in cmds]))
        return out, {"unknown": unknown, "paths": sorted(paths), "listed": sorted(listed)}

    def judge(self, branch, cmds=("ls", "rm"), reads_only=True):
        """The gate's base and branch replays through the cache on disk, as gate() runs them."""
        from sampo import selfgate as g
        key = g._key(self.base)
        cache = g._load(self.p, key)
        self.calls.clear()
        got = g._pair_verdicts(self.base, branch, [[c, ""] for c in cmds], cache, reads_only)
        g._save(self.p, key, cache)
        return got

    def chunks(self, root):
        return sum(1 for plugin, _ in self.calls if plugin == root)

    def test_a_change_outside_the_closure_runs_no_branch_chunk_and_is_judged_as_the_base_was(self):
        b = self.branch({"lib/sampo/unused.txt": "b\n"})
        v0, v1, ran = self.judge(b)
        self.assertEqual((v0, v1, ran), (["allow", "deny"], ["allow", "deny"], False))
        self.assertEqual((self.chunks(self.base), self.chunks(b)), (1, 0))

    def test_a_closure_module_change_replays_the_branch(self):
        v0, v1, ran = self.judge(self.branch({"lib/sampo/rules.txt": self.RULES + "allow rm\n"}))
        self.assertEqual((v0, v1, ran), (["allow", "deny"], ["allow", "allow"], True))

    def test_a_file_added_or_removed_in_an_import_dir_replays_the_branch(self):
        for name, edits in (("added", {"lib/sampo/extra.py": "x = 1\n"}), ("removed", {"lib/sampo/unused.txt": None})):
            with self.subTest(name):
                self.assertTrue(self.judge(self.branch(edits))[2])

    def test_a_new_module_that_shadows_an_import_replays_the_branch(self):
        v0, v1, ran = self.judge(self.branch({"lib/json.py": "x = 1\n"}), cmds=("ls", "json"))
        self.assertEqual((v0, v1, ran), (["allow", "allow"], ["allow", "deny"], True))

    def test_a_changed_data_file_the_guard_opens_replays_the_branch(self):
        self.assertTrue(self.judge(self.branch({"lib/sampo/data/allow.txt": "y\n"}))[2])

    def test_a_guard_run_that_started_a_process_is_never_reused(self):
        cmds = ("ls", "spawn")
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}), cmds=cmds)[2])
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "c\n"}), cmds=cmds)[2])
        self.assertEqual(self.chunks(self.base), 1, "the base is replayed again, not kept")

    def test_a_cache_written_before_closures_replays_both_halves(self):
        import json
        from sampo import selfgate as g
        g._save(self.p, g._key(self.base), {"verdicts": {json.dumps(["ls", ""]): "allow", json.dumps(["rm", ""]): "deny"}})
        v0, v1, ran = self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}))
        self.assertEqual((self.chunks(self.base), ran), (1, True))
        self.assertEqual(v0, ["allow", "deny"])

    def test_the_cache_survives_a_base_move_outside_the_closure(self):
        self.judge(self.branch({}))
        self.apply(self.base, {"lib/sampo/unused.txt": "b\n"})  # the base's key changes; what the verdicts read does not
        v0, v1, ran = self.judge(self.branch({}))
        self.assertEqual((self.chunks(self.base), ran, v0), (0, False, ["allow", "deny"]))
        self.apply(self.base, {"lib/sampo/rules.txt": self.RULES + "allow rm\n"})
        v0, v1, ran = self.judge(self.branch({}))
        self.assertEqual((self.chunks(self.base), v0), (1, ["allow", "allow"]), "a closure change replays the base")

    def test_hooks_bin_settings_and_plugin_json_are_never_closure_only(self):
        from sampo import selfgate as g
        self.assertTrue(g._closure_only(["plugin/lib/sampo/unused.py", "plugin/tests/test_x.py"]))
        for f in ("plugin/hooks/x.py", "plugin/bin/fm", "plugin/settings.json", "plugin/.claude-plugin/plugin.json"):
            self.assertFalse(g._closure_only(["plugin/lib/sampo/a.py", f]), f)

    def test_a_changed_pycache_file_is_never_closure_only(self):
        # the replay reads a cached .pyc as its module's source, so a .pyc change alone is invisible to the closure
        from sampo import selfgate as g
        self.assertFalse(g._closure_only(["plugin/lib/sampo/__pycache__/rules.cpython-313.pyc"]))
        self.assertFalse(g._closure_only(["plugin/lib/sampo/__pycache__/rules.cpython-313.pyc", "plugin/lib/sampo/rules.py"]))

    def test_a_case_change_replays_the_branch_even_outside_the_closure(self):
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}), reads_only=False)[2])


class RunnerRecord(unittest.TestCase):  # T-9867: the real replay process records the files and folders it reads under its tree
    def test_the_replay_records_the_modules_it_imports_and_the_folders_it_lists(self):
        import os
        from sampo import selfgate as g
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        clo = g._closure_after(plugin, None, g._verdicts(plugin, [["ls", ""]]).closure)
        self.assertFalse(clo["unknown"])
        self.assertIn("lib/sampo/replay.py", clo["states"])
        self.assertIn("lib/sampo", clo["states"])
        self.assertTrue(g._holds(plugin, clo))


class ReplayHalves(unittest.TestCase):  # T-7047: the base and branch replays share the stage's deadline, half each
    def test_each_half_gets_half_the_stage_limit_so_neither_is_starved(self):
        from sampo import selfgate as g

        class Stage:
            def remaining(self):
                return 1200.0
        got = {}

        def base(b, cmds, cache, limit=600):
            got["base"] = limit
            return ["allow"] * len(cmds)

        def branch(plugin, cmds, limit=600):
            got["branch"] = limit
            return ["allow"] * len(cmds)
        with mock.patch.object(g, "_base_verdicts", base), mock.patch.object(g, "_verdicts", branch):
            v0, v1, ran = g._judge_replay("base", "new", [["ls", ""]], {}, Stage())
        self.assertEqual(got, {"base": 600.0, "branch": 600.0})
        self.assertEqual((v0, v1, ran), (["allow"], ["allow"], True))


class KeyPath(unittest.TestCase):  # T-3192: the MAC key lives in the account's own ~/.config/sampo, whatever SAMPO_SECRETS says
    def setUp(self):
        import os
        import tempfile
        from types import SimpleNamespace
        home, elsewhere = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.addCleanup(elsewhere.cleanup)
        self.home, self.elsewhere = home.name, elsewhere.name
        fake_pw = SimpleNamespace(pw_dir=self.home)
        env = {"SAMPO_SECRETS": os.path.join(self.elsewhere, "secrets.env"),
               "FOREMAN_SECRETS": os.path.join(self.elsewhere, "secrets.env")}
        for m in (mock.patch("pwd.getpwuid", lambda uid: fake_pw), mock.patch.dict(os.environ, env)):
            m.start()
            self.addCleanup(m.stop)

    def test_the_key_path_is_the_account_home_whatever_the_env_says(self):
        import os
        from sampo import selfgate as g
        self.assertEqual(g._keyfile(), os.path.join(self.home, ".config", "sampo", "selfgate.key"))

    def test_an_env_redirected_run_neither_reads_nor_writes_a_key_there(self):
        import os
        from sampo import selfgate as g
        planted = os.path.join(self.elsewhere, "selfgate.key")  # an agent-written key where the env points
        with open(planted, "wb") as f:
            f.write(b"k" * 32)
        key = g._secret()
        self.assertEqual(len(key), 32)
        self.assertNotEqual(key, b"k" * 32)
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".config", "sampo", "selfgate.key")))
        self.assertEqual(os.listdir(self.elsewhere), ["selfgate.key"])


class ReplayStop(unittest.TestCase):  # T-7047 review: a replay cut by its window is a stopped stage, even before the stage's deadline
    def test_a_window_cut_is_recorded_as_a_stopped_stage(self):
        from sampo import breaker, selfgate
        rows = []
        with mock.patch.object(breaker, "limit_s", return_value=1200.0), \
                mock.patch.object(breaker.c, "log_event", side_effect=lambda p, kind, task=None, data=None: rows.append((kind, data))), \
                mock.patch.object(selfgate, "_judge_replay", side_effect=selfgate.ReplayTimeout("guard replay: a chunk timed out")):
            with self.assertRaises(RuntimeError):
                selfgate._judged_replay(None, "T-1", "base", "new", [("cmd", "")], None)
        stopped = [d for kind, d in rows if kind == "stage_stopped"]
        self.assertEqual([d["stage"] for d in stopped], ["replay"])


class ReplayChunks(unittest.TestCase):  # T-6154: the guard replay runs in chunks, a few processes at once; a timed-out chunk runs once more alone
    CMDS = [(f"cmd {i}", "") for i in range(10)]

    def fake(self, hang=None):
        """Stands in for each replay process (subprocess.run, so no Popen pid is ever killed): a command's verdict is its own
        text, so order shows. hang(cmds, attempt) True makes that run time out. Returns (run, log): one row per run."""
        import subprocess
        import threading
        import time
        lock, log, live, tries = threading.Lock(), [], [0], {}

        def run(args, input=None, env=None, **kw):
            cmds = json.loads(input)
            key = json.dumps(cmds)
            with lock:
                tries[key] = tries.get(key, 0) + 1
                attempt = tries[key]
                live[0] += 1
                log.append({"cmds": cmds, "state": env["FOREMAN_STATE"], "attempt": attempt, "live": live[0]})
            try:
                time.sleep(0.05)
                if hang and hang(cmds, attempt):
                    raise subprocess.TimeoutExpired(args, 600)
                return subprocess.CompletedProcess(args, 0, json.dumps([f"verdict {c}" for c, _ in cmds]), "")
            finally:
                with lock:
                    live[0] -= 1
        return run, log

    def replay(self, cmds, chunk, jobs, hang=None):
        from unittest import mock
        from sampo import selfgate as g
        run, log = self.fake(hang)
        with mock.patch.object(g, "REPLAY_CHUNK", chunk), mock.patch.object(g, "REPLAY_JOBS", jobs), \
                mock.patch.object(g.subprocess, "run", side_effect=run):
            return g._verdicts("/nonexistent/plugin", cmds), log

    def test_the_chunks_keep_the_order_and_equal_one_process(self):
        chunked, log = self.replay(self.CMDS, chunk=3, jobs=4)
        one, one_log = self.replay(self.CMDS, chunk=100, jobs=4)
        self.assertEqual(chunked, [f"verdict cmd {i}" for i in range(10)])
        self.assertEqual(chunked, one)
        self.assertEqual(len(log), 4, "10 commands in chunks of 3 are 4 runs")
        self.assertEqual(len(one_log), 1, "one chunk is one process, as before")

    def test_no_more_than_the_jobs_run_at_once(self):
        got, log = self.replay([(f"cmd {i}", "") for i in range(12)], chunk=1, jobs=3)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(12)])
        self.assertEqual(len(log), 12)
        self.assertLessEqual(max(r["live"] for r in log), 3)
        self.assertGreater(max(r["live"] for r in log), 1, "the chunks ran beside each other")

    def test_each_chunk_gets_its_own_state_folder_and_it_is_removed(self):
        import os
        _, log = self.replay(self.CMDS, chunk=3, jobs=4)
        states = [r["state"] for r in log]
        self.assertEqual(len(set(states)), len(states))
        self.assertFalse(any(os.path.exists(s) for s in states), "each state folder is cleaned up when its run ends")

    def test_a_timed_out_chunk_is_run_once_more_alone(self):
        got, log = self.replay(self.CMDS, chunk=3, jobs=4,
                               hang=lambda cmds, attempt: attempt == 1 and ["cmd 4", ""] in cmds)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
        retries = [r for r in log if r["attempt"] == 2]
        self.assertEqual(len(retries), 1, "the timed-out chunk is run once more")
        self.assertEqual(retries[0]["live"], 1, "the retry runs alone, no other chunk in flight")
        self.assertEqual(len(log), 5, "four chunks and one retry")

    def test_a_real_replay_in_chunks_equals_one_process(self):  # the guard itself, no stub: chunks of 2 against one process
        import os
        from sampo import selfgate as g
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cmds = [["ls", ""], ["rm -rf /", ""], ["git status", ""], ["rm -rf ~", ""], ["pwd", ""]]
        with mock.patch.object(g, "REPLAY_CHUNK", 2), mock.patch.object(g, "REPLAY_JOBS", 3):
            chunked = g._verdicts(plugin, cmds)
        with mock.patch.object(g, "REPLAY_CHUNK", 100):
            one = g._verdicts(plugin, cmds)
        self.assertEqual(chunked, one)
        self.assertEqual(len(one), 5)
        self.assertNotEqual(one[1], "allow", "the guard still blocks rm -rf /")

    def test_a_chunk_that_times_out_twice_refuses_with_the_reason(self):
        from unittest import mock
        from sampo import selfgate as g
        run, log = self.fake(hang=lambda cmds, attempt: ["cmd 4", ""] in cmds)
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 4), \
                mock.patch.object(g.subprocess, "run", side_effect=run), \
                self.assertRaisesRegex(RuntimeError, "guard replay: .*timed out twice"):
            g._verdicts("/nonexistent/plugin", self.CMDS)
        self.assertEqual(sum(1 for r in log if ["cmd 4", ""] in r["cmds"]), 2, "exactly one retry, then the refusal")

    def fake_clocked(self, clock, runs, hang):
        """A subprocess stand-in on a fake clock: a run takes 1 s, or all of its timeout when hang(cmds) says so."""
        import subprocess

        def run(args, input=None, env=None, timeout=None, **kw):
            cmds = json.loads(input)
            runs.append(timeout)
            if hang(cmds):  # a process killed at its timeout has used all of it
                clock[0] += timeout
                raise subprocess.TimeoutExpired(args, timeout)
            clock[0] += 1
            return subprocess.CompletedProcess(args, 0, json.dumps([f"verdict {c}" for c, _ in cmds]), "")
        return run

    def test_a_retry_gets_only_what_the_window_has_left(self):  # T-7047 review: a first run leaves its retry the rest
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs, hangs = [0.0], [], [0]

        def hang(cmds):  # the chunk holding cmd 4 hangs once, then answers
            if ["cmd 4", ""] in cmds and not hangs[0]:
                hangs[0] += 1
                return True
            return False
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_clocked(clock, runs, hang)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(len(got), len(self.CMDS))
        self.assertEqual(hangs[0], 1, "the hung chunk was retried once")
        self.assertLess(runs[1], 50, "the first run takes at most half the window, so its retry has room")
        self.assertAlmostEqual(runs[-1], 100 - (clock[0] - 1), delta=1e-6, msg="the retry gets what the window has left")
        self.assertLessEqual(clock[0], 100, "the replay never runs past its window")

    def test_queued_chunks_stay_inside_the_window(self):  # T-7047 review: chunks queued behind the pool share one window
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_clocked(clock, runs, lambda cmds: True)), \
                self.assertRaisesRegex(RuntimeError, "timed out twice|deadline has passed"):
            g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertLessEqual(clock[0], 100, "every chunk's run, retries included, ends inside the window")


class TmpNoFollow(unittest.TestCase):  # T-7047 review: the hook map's tmp write must not follow a planted symlink
    def test_a_symlink_planted_at_the_tmp_name_does_not_redirect_the_write(self):
        import tempfile
        from sampo import selfgate as g
        d = tempfile.mkdtemp()
        path, victim = os.path.join(d, "hook-modules.json"), os.path.join(d, "victim.txt")
        with open(victim, "w", encoding="utf-8") as f:
            f.write("keep me")
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        os.symlink(victim, tmp)  # the predictable name a concurrent or hostile writer would plant
        with self.assertRaises(OSError):
            g._write_nofollow(path, {"sha": "x", "map": {}})
        with open(victim, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep me")
        self.assertFalse(os.path.exists(path), "nothing was written at the real path either")

    def test_the_hook_map_is_written_through_the_nofollow_helper(self):
        import tempfile
        from sampo import selfgate as g
        d = tempfile.mkdtemp()
        g._write_nofollow(os.path.join(d, "hook-modules.json"), {"sha": "abc", "map": {"Stop": ["a.py"]}})
        with open(os.path.join(d, "hook-modules.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"sha": "abc", "map": {"Stop": ["a.py"]}})


class CorpusLiveState(unittest.TestCase):  # T-7148: a guard verdict that reads a live process is not a gate input
    def test_a_command_reading_a_process_by_pid_is_left_out_of_the_corpus(self):
        from sampo import selfgate as g
        recent = [("readlink /proc/906493/fd/1", "/x"), ("readlink /proc/$p/fd/2", "/x"), ("git status", "/x")]
        with mock.patch("sampo.replay.corpus", return_value=recent):
            self.assertEqual(g._corpus(), [("git status", "/x")],
                             "a verdict that depends on whether /proc/<pid> is alive flips between base and branch")

    def test_a_command_naming_proc_without_a_pid_stays(self):
        from sampo import selfgate as g
        with mock.patch("sampo.replay.corpus", return_value=[("cat /proc/cpuinfo", "/x")]):
            self.assertEqual(g._corpus(), [("cat /proc/cpuinfo", "/x")])


class HoldAtAccept(unittest.TestCase):
    """T-10487: the self-change hold a lane accept starts in the background keeps its clean verdict per (lane tip, hold_basis:
    the digest of the trunk files the hold reads, T-10723), and the train's own hold reuses it: a 72-lane train spent
    about an hour judging lanes at its start."""
    PATH = "plugin/lib/other.py"

    def setUp(self):
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.main, self.env = tempfile.mkdtemp(), dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x",
                                                       GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")
        self.subprocess, self.os = subprocess, os
        self.git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/sampo/core.py", self.PATH):
            self.put(rel, "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.put(self.PATH, "x = 2\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "lane")
        self.tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "HEAD~1")
        self.p, self.b, self.events = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-9"), []
        self.keyfile = os.path.join(tempfile.mkdtemp(), "selfgate.key")
        self.slow = {}
        self.paired = mock.Mock(side_effect=lambda *a: (dict(self.slow), {}, {}))
        self.tree = mock.Mock(wraps=g._tree)
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile), mock.patch.object(g, "approved", return_value=False),
                  mock.patch.object(g, "_corpus", return_value=[]), mock.patch.object(g, "_verdicts", return_value=[]),
                  mock.patch.object(g, "_footprint", return_value={}), mock.patch("sampo.doctor.grown", return_value=[]),
                  mock.patch.object(g, "_hook_modules", return_value={"Stop": ["plugin/lib/other.py"]}),
                  mock.patch.object(g, "_paired", self.paired), mock.patch.object(g, "_tree", self.tree),
                  mock.patch.object(g.c, "consent_overridden", return_value=False),
                  mock.patch.object(g.c, "read_meta", return_value={}),
                  mock.patch.object(g.c, "log_event", side_effect=lambda *a, **k: self.events.append(a[1]))):
            m.start()
            self.addCleanup(m.stop)

    def git(self, *a):
        return self.subprocess.run(["git", "-C", self.main, *a], check=True, capture_output=True, text=True,
                                   env=self.env).stdout.strip()

    def put(self, rel, text):
        self.os.makedirs(self.os.path.dirname(self.os.path.join(self.main, rel)), exist_ok=True)
        with open(self.os.path.join(self.main, rel), "w") as f:
            f.write(text)

    def gate(self, files=None, timing=True):
        from sampo import selfgate as g
        return g.gate(self.p, self.b, self.main, self.tip, files or [self.PATH], timing=timing)

    def kept(self):
        d = self.os.path.join(self.p.dir, "selfgate-holds")
        return [self.os.path.join(d, n) for n in self.os.listdir(d)] if self.os.path.isdir(d) else []

    def test_a_hold_computed_at_accept_is_reused_by_the_train_for_the_same_tip_and_base(self):
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the accept-time hold judged the lane")
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the train's hold built and benched nothing")
        self.assertIn("self_gate_hold_reused", self.events)

    def test_a_moved_base_recomputes(self):
        self.gate()
        self.put("plugin/lib/more.py", "y = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "trunk moved")
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (4, 2))
        self.assertEqual(len(self.kept()), 2, "one verdict per (tip, base)")

    def trunk_moves(self, rel, text="y = 1\n"):
        self.put(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"trunk moved {rel}")

    def test_trunk_moving_only_in_files_the_hold_does_not_read_keeps_the_verdict(self):
        """T-10723: tests, docs and a plugin/web page are not read by the hold: the land reuses the verdict, builds and
        benches nothing, and stores no second file."""
        self.assertEqual(self.gate(), [])
        for rel in ("docs/guide.md", "plugin/tests/test_new.py", "plugin/web/page.js", "plugin/lib/notes.md",
                    "plugin/skills/x/reference.md"):
            with self.subTest(rel):
                self.trunk_moves(rel)
                self.events.clear()
                self.assertEqual(self.gate(), [])
                self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "nothing built or benched")
                self.assertEqual(self.events, ["self_gate_hold_reused"])
                self.assertEqual(len(self.kept()), 1)

    def test_trunk_changing_a_file_the_hold_reads_reruns_that_lane_and_stores_under_the_new_digest(self):
        """T-10723: a plugin/lib module, a hook, a guard-case fixture, the replay harness, the changelog or a footprint page
        is read by the hold: the kept verdict misses, the hold reruns, and a new file is stored beside the old."""
        from sampo import selfgate as g
        self.assertEqual(self.gate(), [])
        kept = 1
        for rel in ("plugin/lib/more.py", "plugin/hooks/h.py", "plugin/tests/fixtures/guard_cases.jsonl",
                    "plugin/tests/fixtures/guard_allow.jsonl", "plugin/tests/bench_hooks.py", "plugin/lib/sampo/replay.py",
                    "plugin/tests/fixtures/hook_payloads.json", "CHANGELOG.md", "plugin/skills/x/SKILL.md",
                    "plugin/agents/a.md", "plugin/rules/sampo.md", "plugin/settings.json"):
            with self.subTest(rel):
                before = self.git("rev-parse", "HEAD")
                self.trunk_moves(rel)
                self.assertNotEqual(g.hold_basis(self.main, before), g.hold_basis(self.main, self.git("rev-parse", "HEAD")))
                runs = self.paired.call_count
                self.assertEqual(self.gate(), [])
                self.assertEqual(self.paired.call_count, runs + 1, "that lane's hold reran")
                kept += 1
                self.assertEqual(len(self.kept()), kept, "stored under the new digest, the old file untouched")
                self.assertEqual(self.gate(), [])
                self.assertEqual(self.paired.call_count, runs + 1, "and the new verdict is reused")

    def test_a_trunk_move_that_reverts_to_the_same_read_set_serves_the_old_verdict(self):
        self.gate()
        self.trunk_moves("plugin/lib/more.py")
        self.git("rm", "-q", "plugin/lib/more.py")
        self.git("commit", "-q", "-m", "gone again")
        runs = self.paired.call_count
        self.gate()
        self.assertEqual(self.paired.call_count, runs, "the digest of what the hold reads is the one it was kept under")

    def test_an_unreadable_digest_keeps_and_reuses_nothing(self):
        from sampo import selfgate as g
        self.assertEqual(g.hold_basis(self.main, "0" * 40), "", "a commit git can't list gives no digest")
        self.assertEqual(g.hold_basis(self.main + "-missing", self.git("rev-parse", "HEAD")), "")
        with mock.patch.object(g, "hold_basis", return_value=""):
            self.assertEqual(self.gate(), [])
            self.assertEqual(self.kept(), [], "no digest: nothing stored")
            self.assertEqual(self.gate(), [])
            self.assertEqual(self.paired.call_count, 2, "and nothing reused")
        self.assertFalse(g.hold_cached(self.p, self.tip, "", True, [self.PATH]))

    def test_a_failed_digest_is_not_remembered(self):
        from sampo import selfgate as g
        head = self.git("rev-parse", "HEAD")
        with mock.patch.object(g, "_git", return_value=mock.Mock(returncode=128, stdout=b"")):
            self.assertEqual(g.hold_basis(self.main, head), "")
        self.assertEqual(len(g.hold_basis(self.main, head)), 64, "the next ask reads git again")

    def test_the_digest_is_read_from_git_once_per_head(self):
        from sampo import selfgate as g
        head = self.git("rev-parse", "HEAD")
        calls = mock.Mock(wraps=g._git)
        with mock.patch.object(g, "_git", calls):
            self.assertEqual(g.hold_basis(self.main, head), g.hold_basis(self.main, head))
        self.assertEqual(calls.call_count, 1)

    def test_a_symlinked_hold_folder_is_refused_and_nothing_outside_it_is_deleted(self):
        import tempfile
        outside = tempfile.mkdtemp()
        old =self.os.path.join(outside, "precious.txt")
        with open(old, "w") as f:
            f.write("keep")
        self.os.utime(old, (1, 1))  # far past the day the prune removes
        self.os.symlink(outside, self.os.path.join(self.p.dir, "selfgate-holds"))
        self.assertEqual(self.gate(), [])
        self.assertEqual(self.os.listdir(outside), ["precious.txt"], "no verdict written through the link, nothing pruned")
        self.assertEqual(self.gate(), [])
        self.assertEqual(self.paired.call_count, 2, "nothing was kept, so the train judges again")

    def test_the_prune_removes_only_expired_verdict_files_and_keeps_any_other_name(self):
        d = self.os.path.join(self.p.dir, "selfgate-holds")
        self.os.makedirs(d, mode=0o700)
        stale, other = f"{'a' * 40}-{'b' * 40}.json", "notes.txt"
        for name in (stale, other, f"{'a' * 40}-{'b' * 40}.json.1.2.tmp"):
            with open(self.os.path.join(d, name), "w") as f:
                f.write("{}")
            self.os.utime(self.os.path.join(d, name), (1, 1))
        self.gate()
        from sampo import selfgate as g
        self.assertEqual(sorted(self.os.listdir(d)),
                         sorted([other, f"{self.tip}-{g.hold_basis(self.main, self.git('rev-parse', 'HEAD'))}.json"]))

    def test_a_refusal_is_not_kept_and_is_judged_again(self):
        self.slow = {"Stop": "hook Stop p95 10 -> 20 ms"}
        self.assertTrue(self.gate())
        self.assertEqual(self.kept(), [])
        self.assertTrue(self.gate())
        self.assertEqual(self.paired.call_count, 2)

    def test_a_forged_or_unsigned_verdict_is_judged_again(self):
        import json
        for name, forge in (("a tampered field", lambda d: d.update(sha="0" * 40)), ("a missing MAC", lambda d: d.pop("mac")),
                            ("a bad MAC", lambda d: d.update(mac="0" * 64)), ("another key", lambda d: d.update(key="x"))):
            with self.subTest(name):
                self.gate()
                path, = self.kept()
                with open(path) as f:
                    d = json.load(f)
                forge(d)
                with open(path, "w") as f:
                    json.dump(d, f)
                before = self.paired.call_count
                self.gate()
                self.assertEqual(self.paired.call_count, before + 1)

    def test_a_verdict_older_than_a_day_or_for_other_files_is_judged_again(self):
        import time
        self.gate()
        before = self.paired.call_count
        self.gate(files=[self.PATH, "plugin/lib/sampo/core.py"])
        self.assertEqual(self.paired.call_count, before + 1, "another changed-file list is another judgement")
        with mock.patch.object(time, "time", return_value=time.time() + 86500):
            self.gate(files=[self.PATH, "plugin/lib/sampo/core.py"])
        self.assertEqual(self.paired.call_count, before + 2)

    def test_a_verdict_without_the_hook_timing_does_not_serve_a_timed_hold(self):
        self.gate(timing=False)
        self.assertEqual(self.paired.call_count, 0)
        self.gate(timing=True)
        self.assertEqual(self.paired.call_count, 1, "timing was left out the first time: it runs now")
        self.gate(timing=False)
        self.assertEqual(self.paired.call_count, 1, "a timed verdict serves a timing-off hold")

    def test_the_push_hold_and_a_recorded_pass_keep_and_read_no_verdict(self):
        from sampo import selfgate as g
        g.gate(self.p, self.b, self.main, self.tip, [self.PATH], cache_name="selfgate-push.json")
        g.gate(self.p, self.b, self.main, self.tip, [self.PATH], passes={})
        self.assertEqual(self.kept(), [])

    def test_the_lane_train_hold_reuses_it_through_land_holds(self):
        from sampo import lanes
        self.gate()
        guard = mock.Mock(return_value=None)
        with mock.patch.object(lanes, "private_refusal", return_value=("", "")), \
                mock.patch.object(lanes, "lane_files", return_value=[self.PATH]), \
                mock.patch("fmguard.check", guard), mock.patch.object(lanes.c, "read_meta", return_value={}), \
                mock.patch.object(lanes.c, "consent_allow", return_value=[]), \
                mock.patch.object(lanes.c, "consent_standing", return_value={}):
            held = lanes.land_holds(self.p, self.b, self.main, self.tip, review=False)
        self.assertEqual(held.why if hasattr(held, "why") else str(held), "")
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the train ran no hold")

    def test_accept_starts_the_hold_once_per_tip_and_base_for_a_lane_that_changes_plugin(self):
        from sampo import cli, train
        b = mock.Mock(id="T-9", meta={})
        with mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(cli, "mutate") as mut, \
                mock.patch.object(train, "live_mode", return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]):
            self.assertEqual(train.hold_at_accept(self.p, b, self.main, self.tip), 4242)
            spawn.assert_called_once_with(self.p, b, self.main, self.tip)
            mut.assert_called_once()
            from sampo import selfgate as g
            basis = g.hold_basis(self.main, self.git("rev-parse", "HEAD"))
            self.assertEqual(mut.call_args.args[2](b) or b.meta["hold_started"], f"{self.tip}:{basis}")
            self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip), "the same tip and digest: started once")
            self.assertEqual(spawn.call_count, 1)
            self.trunk_moves("docs/guide.md")
            self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip),
                              "trunk moved outside what the hold reads: the same digest, so no second start")
            self.assertEqual(spawn.call_count, 1)
            self.trunk_moves("plugin/lib/more.py")
            self.assertEqual(train.hold_at_accept(self.p, b, self.main, self.tip), 4242, "what the hold reads moved: it reruns")
            self.assertEqual(spawn.call_count, 2)
        with mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(train, "live_mode",
                                                                                                    return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]), \
                mock.patch.object(g, "hold_basis", return_value=""):
            self.assertIsNone(train.hold_at_accept(self.p, mock.Mock(id="T-9", meta={}), self.main, self.tip),
                              "an unreadable digest keeps nothing: a hold started for it could never be reused")
            spawn.assert_not_called()

    def test_accept_starts_no_hold_for_a_lane_that_leaves_plugin_alone_or_has_one_kept(self):
        from sampo import selfgate as g
        from sampo import train
        b = mock.Mock(id="T-9", meta={})
        with mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(train, "live_mode",
                                                                                                    return_value=False):
            with mock.patch("sampo.lanes.lane_files", return_value=["docs/a.md"]):
                self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip))
            self.gate()
            with mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]):
                self.assertTrue(g.hold_cached(self.p, self.tip, g.hold_basis(self.main, self.git("rev-parse", "HEAD")), True,
                                              [self.PATH]))
                self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip), "a clean verdict is already kept")
        spawn.assert_not_called()

    def test_the_hold_process_judges_the_lane_it_was_started_for_and_nothing_else(self):
        from sampo import cli, train
        a = {"project": ["s", "r", self.p.dir, "l"], "main": self.main, "id": "T-9", "tip": self.tip}
        gate = mock.Mock(return_value=[])
        with mock.patch.object(train.c, "Project", return_value=self.p), \
                mock.patch.object(cli, "need_brief", return_value=self.b), mock.patch.object(train, "live_mode", return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]), mock.patch("sampo.selfgate.gate", gate), \
                mock.patch.object(train, "_check_turn", mock.MagicMock()):
            with mock.patch.object(train, "_lane_tip", return_value=self.tip):
                train._hold_child(a)
            gate.assert_called_once_with(self.p, self.b, self.main, self.tip, [self.PATH], timing=True)
            with mock.patch.object(train, "_lane_tip", return_value="f" * 40):
                train._hold_child(a)
            self.assertEqual(gate.call_count, 1, "the lane's tip moved: no hold for the old one")


if __name__ == "__main__":
    unittest.main()
