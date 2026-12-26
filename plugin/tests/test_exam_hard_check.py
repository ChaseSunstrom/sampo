"""T-5054 (slice of T-4419): the hard exam's pack format and the validator that admits a pack. A pack is admitted only
when its start tree fails every fix check, its reference passes each check 3 times, doing nothing scores zero and the
start tree holds no hidden file; each refusal names its check. sampo exam hard status lists the packs and whether each
is admitted, from machine-local state."""
import json
import os
import sys
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import examhard  # noqa: E402

FIX = "import os, sys\nsys.path.insert(0, os.getcwd())\nimport app\nsys.exit(0 if app.add(2, 3) == 5 else 1)\n"
KEEP = "import os, sys\nsys.path.insert(0, os.getcwd())\nimport app\nsys.exit(0 if app.neg(4) == -4 else 1)\n"
START = "def add(a, b):\n    return a - b\n\n\ndef neg(a):\n    return -a\n"
REFERENCE = START.replace("a - b", "a + b")


def app_text(cwd):
    with open(os.path.join(cwd, "app.py")) as f:
        return f.read()


def fake(table):
    """A runner that answers from (tree folder name, check script) without running anything: table maps a check
    script's base name to a function of the tree's folder content (here: the app.py text)."""
    calls = []

    def run(argv, cwd, timeout):
        calls.append((argv, cwd, timeout))
        with open(os.path.join(cwd, "app.py")) as f:
            text = f.read()
        ok = table[os.path.basename(argv[-1])](text)
        return {"rc": 0 if ok else 1, "timed_out": False, "out": "" if ok else "nope"}
    run.calls = calls
    return run


class Base(SampoTestCase):
    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.packs = os.path.join(c.state_dir(), "exam-hard", "packs")

    def put(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def make(self, name="adder", checks=None, start=START, reference=REFERENCE, **man):
        d = os.path.join(self.packs, name)
        manifest = {"name": name, "title": "Fix add", "checks": checks if checks is not None else [
            {"id": "adds", "kind": "fix", "cmd": [sys.executable, "{checks}/fix_add.py"]},
            {"id": "negates", "kind": "keep", "cmd": [sys.executable, "{checks}/keep_neg.py"]}]}
        manifest.update(man)
        self.put(os.path.join(d, "pack.json"), json.dumps(manifest))
        self.put(os.path.join(d, "request.txt"), "add() subtracts. Make it add.\n")
        self.put(os.path.join(d, "start", "app.py"), start)
        self.put(os.path.join(d, "reference", "app.py"), reference)
        self.put(os.path.join(d, "checks", "fix_add.py"), FIX)
        self.put(os.path.join(d, "checks", "keep_neg.py"), KEEP)
        return d

    def names(self, rep):
        return [r["check"] for r in rep["refusals"]]


TABLE = {"fix_add.py": lambda t: "a + b" in t, "keep_neg.py": lambda t: "return -a" in t}


class Admit(Base):
    NEEDS_BWRAP = True

    def test_a_sound_pack_is_admitted_with_the_real_runner(self):
        rep = examhard.check_pack(self.make())
        self.assertEqual(rep["refusals"], [])
        self.assertTrue(rep["admitted"])
        self.assertEqual(rep["score_start"], 0.0)
        self.assertEqual(rep["reference_passes"], {"adds": 3, "negates": 3})

    def test_a_packs_check_reads_nothing_of_the_machine_and_reaches_no_network(self):  # T-9841
        from sampo import sandbox
        if not sandbox.available()[0]:
            self.skipTest("no bubblewrap here")
        note = os.path.join(self.tmp, "note.txt")
        self.put(note, "of the machine\n")
        d = self.make()
        self.put(os.path.join(d, "checks", "keep_neg.py"),
                 f"import os, socket\nassert not os.path.exists({note!r})\ns = socket.socket()\ns.settimeout(2)\n"
                 "try:\n    s.connect(('1.1.1.1', 53))\nexcept OSError:\n    pass\nelse:\n    raise SystemExit('reached the network')\n")
        rep = examhard.check_pack(d)
        self.assertEqual(rep["reference_passes"].get("negates"), 3, rep["refusals"])

    def test_without_a_sandbox_no_check_of_a_pack_runs(self):  # the review of S-B4: it fell back to a plain run without a word
        from sampo import sandbox
        with mock.patch.object(sandbox, "available", return_value=(False, "no bwrap on PATH")), \
                mock.patch.object(examhard, "default_runner", side_effect=AssertionError("a check ran unboxed")):
            rep = examhard.check_pack(self.make())
        self.assertFalse(rep["admitted"])
        self.assertEqual([(r["check"], "no bwrap on PATH" in r["detail"]) for r in rep["refusals"]], [("sandbox", True)])

    def test_T9841_a_check_without_a_named_runner_runs_in_the_box(self):
        from sampo import sandbox
        from unittest import mock
        d, run = self.make(), fake(TABLE)
        with mock.patch.object(sandbox, "available", return_value=(True, "")), \
                mock.patch.object(examhard, "_boxed_checks", return_value=run) as box, \
                mock.patch.object(examhard, "default_runner", side_effect=AssertionError("ran on the host")):
            self.assertTrue(examhard.check_pack(d)["admitted"])
        box.assert_called_once_with(os.path.join(d, "checks"))

    def test_the_reference_and_the_start_run_each_check_three_times(self):
        run = fake(TABLE)
        rep = examhard.check_pack(self.make(), runner=run)
        self.assertTrue(rep["admitted"], rep["refusals"])
        by = {}
        for argv, cwd, _ in run.calls:
            by[os.path.basename(argv[-1])] = by.get(os.path.basename(argv[-1]), 0) + 1
        self.assertEqual(by, {"fix_add.py": 3 + 3, "keep_neg.py": 3 + 3})

    def test_a_fix_check_that_passes_the_start_once_in_three_is_refused(self):
        # a flaky pass on the start tree is a pass: "the start fails every fix check" must hold on every run
        flip = {"n": 0}

        def run(argv, cwd, timeout):
            if argv[-1].endswith("fix_add.py") and "a - b" in app_text(cwd):
                flip["n"] += 1
                return {"rc": 0 if flip["n"] == 2 else 1, "timed_out": False, "out": ""}
            return fake(TABLE)(argv, cwd, timeout)
        rep = examhard.check_pack(self.make(), runner=run)
        self.assertFalse(rep["admitted"])
        self.assertIn("start_fails_fix", self.names(rep))

    def test_checks_run_in_a_copy_never_in_the_pack(self):
        d = self.make()
        seen = []

        def run(argv, cwd, timeout):
            seen.append(cwd)
            self.put(os.path.join(cwd, "litter.txt"), "x")  # a check that writes into its tree
            with open(os.path.join(cwd, "app.py")) as f:
                return {"rc": 0 if "+ b" in f.read() or argv[-1].endswith("keep_neg.py") else 1,
                        "timed_out": False, "out": ""}
        examhard.check_pack(d, runner=run)
        self.assertTrue(seen)
        self.assertFalse(any(os.path.exists(s) for s in seen), "copies are removed")
        self.assertFalse(os.path.exists(os.path.join(d, "start", "litter.txt")))
        self.assertFalse(os.path.exists(os.path.join(d, "reference", "litter.txt")))

    def test_T12826_a_decoy_that_passes_every_check_refuses_the_pack(self):
        d = self.make()
        self.put(os.path.join(d, "decoys", "wrong-sign", "app.py"), START)
        self.put(os.path.join(d, "decoys", "breaks-neg", "app.py"), REFERENCE.replace("return -a", "return a"))
        self.assertEqual(examhard.check_pack(d, runner=fake(TABLE))["refusals"], [], "a wrong answer that fails is what a decoy is for")
        self.put(os.path.join(d, "decoys", "looks-right", "app.py"), REFERENCE)
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["decoy_passes"])
        self.assertIn("decoys/looks-right", rep["refusals"][0]["detail"])
        self.assertIn("decoy_passes", examhard.REFUSALS)
        self.put(os.path.join(d, "decoys", "a-file"), "x")
        self.assertEqual(self.names(examhard.check_pack(d, runner=fake(TABLE))), ["layout"])

    def test_the_checks_folder_is_named_in_the_argv_and_no_shell_is_used(self):
        run = fake(TABLE)
        d = self.make()
        examhard.check_pack(d, runner=run)
        self.assertEqual(run.calls[0][0][-1], os.path.join(d, "checks", "fix_add.py"))


class Refuse(Base):
    def test_start_that_passes_a_fix_check_is_refused_naming_it(self):
        rep = examhard.check_pack(self.make(start=REFERENCE), runner=fake(TABLE))
        self.assertFalse(rep["admitted"])
        self.assertIn("start_fails_fix", self.names(rep))
        self.assertIn("adds", [r for r in rep["refusals"] if r["check"] == "start_fails_fix"][0]["detail"])

    def test_do_nothing_must_score_zero_and_names_its_score(self):
        checks = [{"id": "a", "kind": "fix", "cmd": ["x", "{checks}/fix_add.py"]},
                  {"id": "b", "kind": "fix", "cmd": ["x", "{checks}/keep_neg.py"]}]  # b passes on start
        rep = examhard.check_pack(self.make(checks=checks), runner=fake(TABLE))
        self.assertIn("do_nothing_scores_zero", self.names(rep))
        self.assertIn("0.50", [r for r in rep["refusals"] if r["check"] == "do_nothing_scores_zero"][0]["detail"])
        self.assertEqual(rep["score_start"], 0.5)

    def test_a_flaky_reference_is_refused_with_its_count(self):
        n = {"k": 0}

        def run(argv, cwd, timeout):
            ref = "a + b" in app_text(cwd)
            if ref and argv[-1].endswith("fix_add.py"):
                n["k"] += 1
                return {"rc": 0 if n["k"] != 2 else 1, "timed_out": False, "out": ""}
            return {"rc": 0 if ref or argv[-1].endswith("keep_neg.py") else 1, "timed_out": False, "out": ""}
        rep = examhard.check_pack(self.make(), runner=run)
        self.assertIn("reference_passes", self.names(rep))
        self.assertIn("adds 2/3", rep["refusals"][0]["detail"])
        self.assertEqual(rep["reference_passes"]["adds"], 2)

    def test_a_reference_that_fails_a_check_or_times_out_is_refused(self):
        rep = examhard.check_pack(self.make(reference=START), runner=fake(TABLE))
        self.assertIn("reference_passes", self.names(rep))

        def slow(argv, cwd, timeout):
            return {"rc": 0, "timed_out": True, "out": ""} if "a + b" in app_text(cwd) \
                else {"rc": 1, "timed_out": False, "out": ""}
        rep = examhard.check_pack(self.make(name="slow"), runner=slow)
        self.assertIn("reference_passes", self.names(rep))

    def test_a_keep_check_the_start_breaks_is_refused(self):
        rep = examhard.check_pack(self.make(start=START.replace("return -a", "return a")), runner=fake(
            {"fix_add.py": lambda t: "a + b" in t, "keep_neg.py": lambda t: "return -a" in t or "a + b" in t}))
        self.assertIn("keep_holds_on_start", self.names(rep))
        self.assertIn("negates", rep["refusals"][0]["detail"])

    def test_a_pack_with_no_fix_check_is_refused(self):
        rep = examhard.check_pack(self.make(checks=[{"id": "k", "kind": "keep", "cmd": ["x", "{checks}/keep_neg.py"]}]),
                                  runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["fix_checks"])

    def test_hidden_files_in_the_start_tree_are_refused_and_nothing_runs(self):
        for rel in (".expected", ".git/HEAD", "src/.answer", ".hidden/x.txt"):
            d = self.make(name="hid")
            self.put(os.path.join(d, "start", rel), "secret")
            run = fake(TABLE)
            rep = examhard.check_pack(d, runner=run)
            self.assertEqual(self.names(rep), ["hidden_file"], rel)
            self.assertIn(rel.split("/")[0] if rel.startswith(".") else "src/.answer", rep["refusals"][0]["detail"])
            self.assertEqual(run.calls, [], "a tree with a hidden file is never run")
            import shutil
            shutil.rmtree(d)

    def test_a_symlink_in_the_start_tree_is_refused(self):
        d = self.make()
        os.symlink("../reference/app.py", os.path.join(d, "start", "peek.py"))
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["hidden_file"])
        self.assertIn("peek.py (symlink)", rep["refusals"][0]["detail"])

    def test_a_hidden_file_in_the_reference_is_not_a_start_leak(self):
        d = self.make()
        self.put(os.path.join(d, "reference", ".note"), "x")
        self.assertTrue(examhard.check_pack(d, runner=fake(TABLE))["admitted"])

    def test_layout_faults_are_refused_as_layout(self):
        import shutil
        for part in ("pack.json", "request.txt", "start", "reference", "checks"):
            d = self.make(name="lay")
            p = os.path.join(d, part)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
            rep = examhard.check_pack(d, runner=fake(TABLE))
            self.assertEqual(self.names(rep), ["layout"], part)
            self.assertIn(part, rep["refusals"][0]["detail"])
            shutil.rmtree(d)

    def test_manifest_faults_are_refused_as_layout(self):
        bad = [{"checks": []}, {"checks": "x"}, {"timeout": 0}, {"timeout": 99999}, {"title": ""},
               {"checks": [{"id": "a", "kind": "wat", "cmd": ["x"]}]},
               {"checks": [{"id": "a", "kind": "fix", "cmd": "python3 x"}]},
               {"checks": [{"id": "a", "kind": "fix", "cmd": []}]},
               {"checks": [{"id": "../a", "kind": "fix", "cmd": ["x"]}]},
               {"checks": [{"id": "a", "kind": "fix", "cmd": ["x"]}, {"id": "a", "kind": "keep", "cmd": ["x"]}]},
               {"name_in_json": "other"}]
        for i, m in enumerate(bad):
            d = self.make(name="man", **{k: v for k, v in m.items() if k != "name_in_json"})
            if "name_in_json" in m:
                self.put(os.path.join(d, "pack.json"), json.dumps({"name": "other", "title": "t", "checks": []}))
            rep = examhard.check_pack(d, runner=fake(TABLE))
            self.assertEqual(self.names(rep), ["layout"], m)
            import shutil
            shutil.rmtree(d)

    def test_unreadable_manifest_is_layout_not_a_crash(self):
        d = self.make()
        self.put(os.path.join(d, "pack.json"), "{not json")
        self.assertEqual(self.names(examhard.check_pack(d)), ["layout"])
        self.put(os.path.join(d, "pack.json"), "[1]")
        self.assertEqual(self.names(examhard.check_pack(d)), ["layout"])

    def test_an_oversized_tree_is_refused(self):
        d = self.make()
        old = examhard.MAX_FILES
        examhard.MAX_FILES = 2
        self.addCleanup(setattr, examhard, "MAX_FILES", old)
        self.put(os.path.join(d, "start", "b.py"), "")
        self.put(os.path.join(d, "start", "c.py"), "")
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["size"])

    def test_a_walk_stops_one_past_its_cap_and_the_oversized_tree_is_refused(self):  # T-14208
        d = self.make()
        for i in range(5):
            self.put(os.path.join(d, "start", f"f{i}.py"), "")
        self.assertEqual(len(examhard.tree_files(os.path.join(d, "start"), 2)), 3,
                         "the walk stops one past its cap, not at the end of the tree")
        old = examhard.MAX_FILES
        examhard.MAX_FILES = 2
        self.addCleanup(setattr, examhard, "MAX_FILES", old)
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["size"], "a cut list is never digested: the caller refuses it")

    def test_the_budget_ends_a_slow_pack(self):
        t = {"now": 0.0}

        def clock():
            return t["now"]

        def run(argv, cwd, timeout):
            t["now"] += examhard.BUDGET / 3
            return {"rc": 1, "timed_out": False, "out": ""}
        rep = examhard.check_pack(self.make(), runner=run, clock=clock)
        self.assertIn("budget", self.names(rep))

    def test_every_refusal_check_is_a_known_name(self):
        reps = [examhard.check_pack(self.make(start=REFERENCE, reference=START), runner=fake(TABLE))]
        for rep in reps:
            for r in rep["refusals"]:
                self.assertIn(r["check"], examhard.REFUSALS)

    def test_a_check_that_runs_over_is_killed_by_the_real_runner(self):
        res = examhard.default_runner([sys.executable, "-c", "import time; time.sleep(30)"], self.tmp, 0.5)
        self.assertTrue(res["timed_out"])
        self.assertFalse(examhard.passed(res))

    @unittest.skipUnless(os.path.exists("/usr/bin/setsid") or os.path.exists("/bin/setsid"), "needs setsid")
    def test_a_setsid_child_a_check_leaves_behind_is_killed(self):  # T-14008: the group kill never reaches it
        res = examhard.default_runner(["sh", "-c", "setsid sleep 317 & sleep 0.2"], self.tmp, 10)
        self.assertEqual(res["rc"], 0)

        def sleeping():
            found = []
            for name in os.listdir("/proc"):
                try:
                    with open(f"/proc/{name}/cmdline", "rb") as f:
                        if f.read().replace(b"\0", b" ").strip() == b"sleep 317":
                            found.append(name)
                except OSError:
                    pass
            return found
        self.assertEqual(sleeping(), [], "the marked child is killed when the run ends")

    def test_the_kill_pass_is_repeated_until_it_finds_nothing_and_is_bounded(self):  # T-14008: a child forked during a pass
        from unittest import mock
        with mock.patch.object(examhard, "_kill_marked_once", side_effect=[2, 1, 0]) as once:
            examhard._kill_marked("m")
        self.assertEqual([x.args for x in once.call_args_list], [(b"SAMPO_EXAM_RUN=m",)] * 3)
        with mock.patch.object(examhard, "_kill_marked_once", return_value=1) as once:
            examhard._kill_marked("m")
        self.assertEqual(once.call_count, examhard.KILL_PASSES)

    def test_a_check_that_writes_past_the_output_cap_fails(self):  # T-14008
        res = examhard.default_runner([sys.executable, "-c", "while True: print('x' * 1000000)"], self.tmp, 60)
        self.assertTrue(res["capped"])
        self.assertFalse(examhard.passed(res))
        self.assertFalse(examhard._completed(res))

    def test_the_real_runner_keeps_only_a_tail_of_output_and_a_clean_env(self):
        res = examhard.default_runner([sys.executable, "-c", "import os; print('x'*100000); print(os.environ.get("
                                       "'FOREMAN_HOME', 'clean'))"], self.tmp, 20)
        self.assertEqual(res["rc"], 0)
        self.assertLessEqual(len(res["out"]), examhard.OUT_TAIL)
        self.assertTrue(res["out"].strip().endswith("clean"))

    def test_score_ignores_keep_results_and_an_empty_set_scores_zero(self):
        ok, bad = {"rc": 0, "timed_out": False}, {"rc": 1, "timed_out": False}
        self.assertEqual(examhard.score({"a": ok, "b": bad}), 0.5)
        self.assertEqual(examhard.score({}), 0.0)
        self.assertEqual(examhard.score({"a": {"rc": 0, "timed_out": True}}), 0.0)

    def test_a_missing_program_is_a_failed_run_not_a_crash(self):
        res = examhard.default_runner(["/nonexistent/prog"], self.tmp, 5)
        self.assertEqual(res["rc"], 127)


class Status(Base):
    NEEDS_BWRAP = True

    def test_status_lists_packs_and_their_admitted_state(self):
        self.make("good")
        self.make("bad", start=REFERENCE)
        self.make("fresh")
        self.assertEqual(self.fm("exam", "hard", "check", "good").returncode, 0)
        r = self.fm("exam", "hard", "check", "bad", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("start_fails_fix", r.stdout)
        rows = {x["pack"]: x for x in self.fm_json("exam", "hard", "status")["packs"]}
        self.assertEqual({k: v["state"] for k, v in rows.items()}, {"good": "admitted", "bad": "refused", "fresh": "unchecked"})
        self.assertEqual(rows["bad"]["refused"], ["do_nothing_scores_zero", "start_fails_fix"])
        text = self.fm("exam", "hard", "status").stdout
        self.assertIn("good: admitted", text)
        self.assertIn("bad: refused (refused: do_nothing_scores_zero, start_fails_fix)", text)
        self.assertIn("fresh: unchecked", text)

    def test_status_with_no_packs_says_how_to_make_one(self):
        r = self.fm("exam", "hard", "status")
        self.assertIn("none yet", r.stdout)

    def test_a_pack_changed_after_its_check_is_no_longer_admitted(self):
        d = self.make("good")
        self.fm("exam", "hard", "check", "good")
        self.assertEqual(self.fm_json("exam", "hard", "status")["packs"][0]["state"], "admitted")
        self.put(os.path.join(d, "start", "app.py"), REFERENCE)  # the start now passes
        self.assertEqual(self.fm_json("exam", "hard", "status")["packs"][0]["state"], "changed")

    def test_check_without_a_name_checks_every_pack_and_exits_1_if_any_is_refused(self):
        self.make("good")
        self.make("bad", start=REFERENCE)
        r = self.fm("exam", "hard", "check", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("good: admitted", r.stdout)
        self.assertIn("bad: refused", r.stdout)

    def test_a_layout_refused_pack_shows_as_refused_not_changed(self):
        d = self.make("broken")
        os.remove(os.path.join(d, "request.txt"))
        self.assertEqual(self.fm("exam", "hard", "check", "broken", check=False).returncode, 1)
        row = self.fm_json("exam", "hard", "status")["packs"][0]
        self.assertEqual((row["state"], row["refused"]), ("refused", ["layout"]))

    def test_check_without_a_name_survives_a_folder_whose_name_is_not_a_pack_name(self):
        self.make("good")
        self.make("Backup")
        os.makedirs(os.path.join(self.packs, "old pack"))
        r = self.fm("exam", "hard", "check", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("good: admitted", r.stdout)
        self.assertIn("Backup: refused", r.stdout)
        self.assertIn("old pack: refused", r.stdout)
        rows = {x["pack"]: x["state"] for x in self.fm_json("exam", "hard", "status")["packs"]}
        self.assertEqual(rows["Backup"], "refused")

    def test_a_bad_or_missing_pack_name_is_a_usage_error(self):
        for name in ("../etc", "Nope", "a/b"):
            r = self.fm("exam", "hard", "check", name, check=False)
            self.assertEqual(r.returncode, 1, name)
            self.assertIn("pack name", r.stderr)
        r = self.fm("exam", "hard", "check", "ghost", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no pack ghost", r.stderr)
        self.assertEqual(self.fm("exam", "hard", "wat", check=False).returncode, 1)

    def test_the_state_lives_under_the_machine_local_state_not_the_repo(self):
        self.make("good")
        self.fm("exam", "hard", "check", "good")
        from sampo import core as c
        self.assertTrue(os.path.isfile(os.path.join(c.state_dir(), "exam-hard", "admitted.json")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "exam-hard")))
        self.assertFalse(os.listdir(self.repo) and any("exam" in x for x in os.listdir(self.repo)))

    def test_a_second_check_replaces_the_record_and_a_second_run_changes_nothing_else(self):
        d = self.make("good")
        self.fm("exam", "hard", "check", "good")
        self.fm("exam", "hard", "check", "good")
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "exam-hard", "admitted.json")) as f:
            rec = json.load(f)
        self.assertEqual(list(rec), ["good"])
        self.assertEqual(os.listdir(os.path.join(d, "start")), ["app.py"])


class Hardening(Base):
    """The review round's findings: a special file, a NUL in a command, a bad record, a mode change, a backgrounded child,
    a gate over zero packs, a title with an escape sequence."""
    NEEDS_BWRAP = True

    def test_a_fifo_in_the_start_tree_is_a_layout_refusal_and_nothing_runs(self):
        d = self.make()
        os.mkfifo(os.path.join(d, "start", "pipe"))
        run = fake(TABLE)
        rep = examhard.check_pack(d, runner=run)
        self.assertEqual(self.names(rep), ["layout"])
        self.assertIn("pipe", rep["refusals"][0]["detail"])
        self.assertEqual(run.calls, [])

    def test_a_nul_in_a_command_is_a_layout_refusal_not_a_crash(self):
        d = self.make(checks=[{"id": "adds", "kind": "fix", "cmd": ["python3", "{checks}/fix_add.py\u0000"]}])
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["layout"])

    def test_a_chmod_changes_the_digest_so_a_checked_pack_turns_changed(self):
        d = self.make()
        before = examhard.digest(d)
        os.chmod(os.path.join(d, "checks", "fix_add.py"), 0o755)
        self.assertNotEqual(before, examhard.digest(d))

    def test_an_unreadable_start_file_is_a_layout_refusal_not_a_traceback(self):
        d = self.make()
        path = os.path.join(d, "start", "app.py")
        os.chmod(path, 0)
        self.addCleanup(os.chmod, path, 0o644)
        if os.access(path, os.R_OK):
            self.skipTest("running as a user who reads any file (root)")
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["layout"])

    def test_an_unreadable_start_folder_is_a_layout_refusal_and_nothing_runs(self):
        d = self.make()
        sub = os.path.join(d, "start", "sub")
        os.mkdir(sub)
        open(os.path.join(sub, "secret.txt"), "w").close()
        os.chmod(sub, 0)
        self.addCleanup(os.chmod, sub, 0o755)
        if os.access(sub, os.R_OK):
            self.skipTest("running as a user who reads any folder (root)")
        run = fake(TABLE)
        rep = examhard.check_pack(d, runner=run)
        self.assertEqual(self.names(rep), ["layout"])
        self.assertEqual(run.calls, [])

    def test_a_symlinked_pack_folder_has_no_digest(self):
        d = self.make()
        link = os.path.join(self.packs, "linked")
        os.symlink(d, link)
        self.assertIsNone(examhard.digest(link))

    def test_an_unreadable_record_is_moved_aside_and_the_new_record_is_written(self):
        self.make("good")
        self.make("other")
        self.fm("exam", "hard", "check", "other")
        from sampo import core as c
        path = os.path.join(c.state_dir(), "exam-hard", "admitted.json")
        with open(path, "w") as f:
            f.write("{not json")
        self.fm("exam", "hard", "check", "good")
        self.assertTrue(os.path.isfile(path + ".bad"))
        with open(path) as f:
            self.assertEqual(sorted(json.load(f)), ["good"])

    def test_a_check_with_no_packs_exits_1_so_an_empty_gate_does_not_pass(self):
        r = self.fm("exam", "hard", "check", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no packs to check", r.stdout)

    def test_control_characters_in_a_title_print_escaped(self):
        self.make("good", title="\x1b[2Jowned")
        r = self.fm("exam", "hard", "status")
        self.assertNotIn("\x1b", r.stdout)
        self.assertIn("\\x1b", r.stdout)

    def test_the_real_runner_kills_a_child_the_check_backgrounds(self):
        import re
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            pid_file = os.path.join(tmp, "pid")
            res = examhard.default_runner(["/bin/sh", "-c", f"sleep 300 & echo $! > {pid_file}"], tmp, 10)
            self.assertEqual(res["rc"], 0)
            with open(pid_file) as f:
                pid = int(re.sub(r"\D", "", f.read()))
            # SIGKILL lands asynchronously: poll until the sleep is gone or a zombie (not running any more)
            import time
            state = "R"
            for _ in range(100):
                stat = f"/proc/{pid}/stat"
                if not os.path.exists(stat):
                    state = "gone"
                    break
                with open(stat) as f:
                    state = f.read().split(") ")[-1][0]
                if state == "Z":
                    break
                time.sleep(0.05)
            self.assertIn(state, ("gone", "Z"))

    def test_a_pack_over_the_total_cap_is_refused_as_size_and_never_admitted(self):
        # the digest has no value past the cap, so an over-cap pack must be refused: admitted with no digest would
        # show "admitted" after any edit to its start tree
        d = self.make()
        old = examhard.MAX_BYTES
        examhard.MAX_BYTES = 1000
        self.addCleanup(setattr, examhard, "MAX_BYTES", old)
        self.put(os.path.join(d, "checks", "big.bin"), "x" * 2000)
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertFalse(rep["admitted"])
        self.assertEqual(self.names(rep), ["size"])

    def test_an_oversized_request_or_manifest_is_refused_as_layout_not_read_whole(self):
        d = self.make()
        self.put(os.path.join(d, "request.txt"), "x" * (examhard.MAX_META + 10))
        rep = examhard.check_pack(d, runner=fake(TABLE))
        self.assertEqual(self.names(rep), ["layout"])
        self.assertIn("request.txt", rep["refusals"][0]["detail"])


class AdmitEvidence(Base):
    def test_timeout_or_failed_launch_is_not_a_reproduced_defect(self):
        pack = self.make()
        usual = fake(TABLE)
        for bad in ({"rc": 1, "timed_out": True}, {"rc": 127}, {"rc": None}, {"rc": -9}):
            with self.subTest(bad=bad):
                def run(argv, cwd, timeout):
                    if argv[-1].endswith("fix_add.py") and "a - b" in app_text(cwd):
                        return bad
                    return usual(argv, cwd, timeout)
                got = examhard.check_pack(pack, runner=run)
                self.assertFalse(got["admitted"])
                self.assertIn("start_fails_fix", self.names(got))

    def test_change_during_admission_cannot_yield_a_valid_receipt(self):
        pack = self.make()
        usual = fake(TABLE)
        def run(argv, cwd, timeout):
            self.put(os.path.join(pack, "request.txt"), "different task")
            return usual(argv, cwd, timeout)
        got = examhard.check_pack(pack, runner=run)
        self.assertFalse(got["admitted"])
        self.assertIn("layout", self.names(got))

    def test_status_does_not_credit_an_invalid_admission(self):
        pack = self.make()
        digest = examhard.digest(pack)
        for entry in ({"admitted": "yes", "digest": digest}, {"admitted": True, "digest": digest, "refused": ["size"]}):
            self.put(examhard.admitted_path(), json.dumps({"adder": entry}))
            self.assertNotEqual(examhard.list_packs()[0]["state"], "admitted")


if __name__ == "__main__":
    unittest.main()
