"""Self-improvement pass 4 (T-0286): the guard parses cd-prefixed python heredocs (T-0282), tests can't reach the real
claude (T-0283), the adversary lens follows untrusted text to its sinks (T-0284), escapes are attributed to the task
that closed them (T-0285), and hunk proof reaches new files (T-0279)."""
import contextlib
import io
import json
import os
import subprocess
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase, read_text
from test_guard import GuardCase

from sampo import cli, core as c, verifier


class GuardHeredoc(GuardCase):
    def driving(self, cmd):
        return "driving Sampo's modules" in str(self.bash(cmd) or "")

    def test_a_cd_prefix_is_parsed_like_a_bare_heredoc(self):
        edit = "s = open('fmx.py').read()\ns = s.replace('a', '''    import fmcli\\n    p = fmcli.resolve(args)\\n''')\n" \
               "open('fmx.py', 'w').write(s)\n"
        for pre in ("", "cd /tmp/x && ", "cd /tmp/x && cd sub && ", "x=1 && "):  # T-1887: name=value && too
            self.assertFalse(self.driving(f"{pre}python3 - <<'PY'\n{edit}PY"), pre)
        drive = "import fmhooks\nfmhooks.save_brief(x)\n"
        for pre in ("cd /tmp/x && ", "cd /tmp/x; ", "cd $(mktemp -d) && ", "cd /tmp/x | ", "true && "):
            self.assertTrue(self.driving(f"{pre}python3 - <<'PY'\n{drive}PY"), pre)  # a real drive still blocks
        self.assertFalse(self.driving(f"cd /tmp/x; python3 - <<'PY'\n{edit}PY"))  # T-3538: plain commands chained by ; name it only in strings
        for pre in ("cd `pwd` && ", "x=$(id) && "):  # an expansion in the lead keeps the text match
            self.assertTrue(self.driving(f"{pre}python3 - <<'PY'\n{edit}PY"), pre)


    def test_what_bash_runs_is_what_the_guard_parses(self):
        # review (T-0286): mismatches between the guard's heredoc parse and bash's let a body hide a write
        settings = "{home}/.claude/settings.json"
        for pre in ("", "cd /tmp && "):
            cont = f"{pre}python3 - <<'X' \\\n1>{settings}\nsettings=1\nopen('/tmp/a','w').write('1')\nX"
            self.assertIsNotNone(self.bash(cont), "a continued starter line")
            two = f"{pre}python3 - <<'X' <<\\E\nprint(1)\nX\nopen('{settings}','w').write('1')\nE"
            self.assertIsNotNone(self.bash(two), "a second heredoc bash reads instead")
            space = f"{pre}python3 - <<'X'\nX=1\nX \nopen('{settings}','w').write('1')\nX"
            self.assertIsNotNone(self.bash(space), "a delimiter line with a trailing space doesn't end the body")

    def test_every_splitter_ends_a_body_where_bash_does(self):
        # data after a `X ` line is still body to bash: no false block — and a substitution there still runs
        self.assertIsNone(self.bash("cat <<'X' > /tmp/notes.txt\nhello\nX \nrm -rf ~/Documents\nX"))
        self.assertIsNone(self.bash("cat <<'X' > /tmp/a.py\nX \npython3 -c \"open('{fhome}/plugin/lib/fmguard.py', "
                                    "'w')\"\nX"))
        self.assertIsNotNone(self.bash("cat <<X > /tmp/notes.txt\nX \n$(rm -rf ~/Documents)\nX"))

    def test_a_module_in_the_cd_target_shadows_the_import(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "json.py"), "w") as f:
                f.write("")
            core = "{fhome}/plugin/lib/fmguard.py"
            body = f"import json\nx = '{core}'\nopen('/tmp/ok.txt', 'w').write(json.dumps(1))\n"
            self.assertIsNone(self.bash(f"cd /tmp && python3 - <<'PY'\n{body}PY"))  # no json.py there: proved
            self.assertIsNotNone(self.bash(f"cd {d} && python3 - <<'PY'\n{body}PY"))  # json.py there runs instead
            drive = "import json\ns = 'import fmcore\\nfmcore.write_meta(p, {{}})'\nprint(json.dumps(s))\n"
            self.assertFalse(self.driving(f"cd /tmp && python3 - <<'PY'\n{drive}PY"))
            self.assertTrue(self.driving(f"cd {d} && python3 - <<'PY'\n{drive}PY"))


class Lockout(ForemanTestCase):
    def test_a_stub_that_cant_run_never_reaches_the_real_claude(self):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write("import sys\nprint('stub')\n")  # no shebang: exec fails and PATH lookup moves on
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        p = subprocess.run(["claude", "--version"], capture_output=True, text=True,
                           env=dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"]))
        self.assertEqual(p.returncode, 97, p.stdout + p.stderr)
        self.assertIn("real claude", p.stderr)


class Sinks(ForemanTestCase):
    def test_network_code_needs_the_adversary_lens_and_its_sinks(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "fetch it", "--type", "FEATURE", "--tier", "M", "--ac", "x :: true",
                                 "--step", "work in notes.md", "--interpretation", "Reading 1: a. Reading 2: b.", "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a", "--json").stdout)["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, "get.py"), "w") as f:
            f.write("import urllib.request\n\n\ndef get(url):\n    return urllib.request.urlopen(url).read()\n")
        out = self.fm("audit", "prep", tid).stdout
        self.assertIn("urlopen", out.split("Pre-audit: security-sensitive:", 1)[1].splitlines()[0])
        brief = read_text(os.path.join(self.state_dir(), "audits", f"{tid}.review.md"))
        for sink in ("terminal", "model prompt", "URL", "shell", "file path", "git config"):
            self.assertIn(sink, brief)

    def state_dir(self):
        from sampo import core as c
        return c.find_project(self.repo).dir


class Escapes(ForemanTestCase):
    def finished(self, title):
        tid = json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "x",
                                 "--step", "x", "--json").stdout)["id"]
        self.fm("focus", tid)
        self.fm("task", "step", tid, "done", "1", "--evidence", "x", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "x", "ok")
        self.fm("task", "audit", tid, "self", "x", "ok")
        self.fm("task", "audit", tid, "adversary", "x", "ok")
        self.fm("task", "done", tid)
        return tid

    def test_a_fix_naming_a_done_task_is_an_escape(self):
        self.fm("init")
        done = self.finished("fm deps")
        self.fm("capture", f"SECURITY: fm deps ({done}) prints registry text unescaped", "--type", "SECURITY")
        self.fm("capture", f"FEATURE: more like {done}", "--type", "FEATURE")  # not a fix: not an escape
        self.fm("task", "new", f"Fix the deps listing from {done}", "--type", "FIX", "--tier", "S")
        out = self.fm("friction").stdout
        section = out.split("escapes", 1)[1]
        self.assertIn(done, section)
        self.assertIn("adversary", section)  # the lens that passed it
        self.assertIn("prints registry text", section)
        self.assertNotIn("more like", section)
        self.assertIn("Fix the deps listing", section)  # fm task new counts too


class EscapeKindOverlap(ForemanTestCase):
    """T-10428: distinguish a shared file from a mere task reference, and evidence from a prediction."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def closed(self, tid, *paths):
        b = c.Brief.new(tid, "Prior work", "FEATURE", "S", scope=["src/app.py"], status="done")
        if paths:
            b.set_section("Files touched", "".join(f"- {f}\n" for f in paths))
        c.save_brief(self.p, b)

    def events(self, kind):
        return c.ledger_events(self.p, [kind])

    def test_citations_only_open_requested_briefs_and_scan_archive_once_for_misses(self):
        from unittest import mock
        for tid in ("T-0001", "T-0002", "T-0003"):
            self.closed(tid, "src/app.py")
        archived = os.path.join(self.p.dir, "archive", "older")
        os.makedirs(archived, exist_ok=True)
        old = c.find_brief(self.p, "T-0001").path
        os.rename(old, os.path.join(archived, os.path.basename(old)))
        fix = c.Brief.new("T-0004", "Regression", "FIX", "S", scope=["src/app.py"])
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("read every brief")), \
                mock.patch.object(c, "archived_paths", wraps=c.archived_paths) as paths, \
                mock.patch.object(c, "_read_brief", wraps=c._read_brief) as read:
            cli._note_escapes(self.p, fix, "T-0002 T-0002")
            paths.assert_not_called()
            cli._note_escapes(self.p, fix, "T-0001 T-0033 T-0044")
            self.assertEqual(paths.call_count, 1)
            self.assertEqual(read.call_count, 2)
        self.assertEqual([e["task"] for e in self.events("escape")], ["T-0002", "T-0001"])

    def test_new_fix_uses_its_declared_file_and_the_files_each_finished_task_actually_touched(self):
        self.closed("T-0001", "src/app.py")
        self.closed("T-0002", "tests/app.py")
        self.closed("T-0003")  # even a matching plan cannot substitute for missing close records
        self.fm("task", "new", "Fix regression from T-0001 T-0001 T-0002 T-0003", "--type", "FIX", "--tier", "S",
                "--scope", "./src/app.py")
        rows = self.events("escape")
        self.assertEqual([e["task"] for e in rows], ["T-0001", "T-0002", "T-0003"])
        self.assertEqual([e["data"]["kind"] for e in rows], ["real", "noise", "noise"])
        self.assertEqual([e["data"]["file_overlap"] for e in rows], [True, False, None])

    def test_capture_keeps_a_missing_or_non_specific_file_list_distinct_from_disjoint_files(self):
        self.closed("T-0001", "src/app.py")
        self.fm("capture", "T-0001 introduces a security issue", "--type", "SECURITY")
        self.fm("capture", "T-0001 has an unsafe input path", "--type", "SECURITY", "--scope", "src/app.py")
        for scope in (["src/*.py"], ["src"], ["../src/app.py"]):
            b = c.Brief.new("T-0099", "A regression in T-0001", "FIX", "S", scope=scope)
            cli._note_escapes(self.p, b, b.title)
        self.assertEqual([e["data"]["kind"] for e in self.events("escape")],
                         ["noise", "real", "noise", "noise", "noise"])
        self.assertIsNone(self.events("escape")[0]["data"]["file_overlap"])

    def test_the_runners_guessed_scope_is_not_a_file_list_from_the_fix(self):
        self.closed("T-0001", "src/app.py")
        b = c.Brief.new("T-0002", "T-0001 regressed", "FIX", "S", scope=["src/app.py"])
        b.meta["scope_derived"] = ["src/app.py"]
        cli._note_escapes(self.p, b, b.title)
        self.assertEqual(self.events("escape")[0]["data"]["kind"], "noise")
        self.assertIsNone(self.events("escape")[0]["data"]["file_overlap"])

    def test_recorded_fix_files_outrank_a_matching_plan_and_an_unfinished_reference_is_ignored(self):
        self.closed("T-0001", "src/app.py")
        c.save_brief(self.p, c.Brief.new("T-0002", "Pending", "CLEAN", "S"))
        b = c.Brief.new("T-0003", "T-0001 T-0002 T-0003", "FIX", "S", scope=["src/app.py"])
        b.set_section("Files touched", "- src/elsewhere.py\n")
        cli._note_escapes(self.p, b, b.title)
        self.assertEqual([(e["task"], e["data"]["kind"]) for e in self.events("escape")], [("T-0001", "noise")])

    def edited(self, tid, field="text", tier="S"):
        b = c.Brief.new(tid, "Parser", "FEATURE", tier)
        b.append_log("focused", ts="2026-01-01T01:00:00Z")
        b.append_log(f"criterion 1 {field}: before → after", ts="2026-01-01T02:00:00Z")
        return b

    def test_criteria_edited_needs_an_earlier_run_for_that_criterion_even_when_smooth(self):
        b = self.edited("T-0001", tier="M")
        old = "2026-01-01T01:59:59Z"
        b.add_evidence("check", "exit 0", ac=1, ts=old)  # typed
        b.add_evidence("check", "exit 0", step=1, ts=old, ran=True, world="fixture")
        b.add_evidence("check", "exit 0", ac=2, ts=old, ran=True, world="fixture")
        b.add_evidence("check", "exit 0", ac=1, ts=old, ran=True, inconclusive=True, world="fixture")
        b.add_evidence("check", "exit 0", ac=1, ts="2026-01-01T02:00:01Z", ran=True, world="fixture")
        self.assertIn("criteria edited after work started", "\n".join(cli._honest(self.p, b)))
        self.assertEqual([e["data"]["kinds"] for e in self.events("closeout_flags")], [["smooth"]])

    def test_criteria_edited_counts_failed_or_passed_runs_before_a_text_or_verify_edit(self):
        for i, (field, result) in enumerate([("text", "exit 0"), ("verify", "✗ exit 1")], 1):
            b = self.edited(f"T-{i:04}", field)
            b.add_evidence("check", result, ac=1, ts="2026-01-01T01:59:59Z", ran=True, world="fixture")
            cli._honest(self.p, b)
        self.assertEqual([(e["task"], e["data"]["kinds"]) for e in self.events("closeout_flags")],
                         [("T-0001", ["criteria_edited"]), ("T-0002", ["criteria_edited"])])

    def test_criteria_edited_uses_ledger_order_for_same_second_runs_and_skips_unknown_order(self):
        stamp = "2026-01-01T02:00:00Z"
        evidence = ("evidence", {"ac": 1, "cmd": "check", "result": "exit 0"})
        edit = ("ac_edit", {"ac": 1})
        other = ("evidence", {"ac": 1, "cmd": "other", "result": "exit 0"})
        for i, sequence in enumerate([(evidence, edit), (edit, evidence), (), (other, edit), (evidence, edit, evidence)], 1):
            b = self.edited(f"T-{i:04}")
            if i == 5:
                b.add_evidence("check", "exit 0", ac=1, ts=stamp)  # typed duplicate makes the ledger row ambiguous
            b.add_evidence("check", "exit 0", ac=1, ts=stamp, ran=True, world="fixture")
            for kind, data in sequence:
                c.log_event(self.p, kind, task=b.id, data=data, ts=stamp)
            self.assertTrue(cli._honest(self.p, b), "the after-focus warning remains")
        self.assertEqual([(e["task"], e["data"]["kinds"]) for e in self.events("closeout_flags")],
                         [("T-0001", ["criteria_edited"])])

    def friction(self, tid, guards=3, gates=2, changes=1, blocks=1):
        for kind, amount in (("guard_block", guards), ("gate_refused", gates),
                             ("pilot_changes", changes), ("task_block", blocks)):
            for _ in range(amount):
                c.log_event(self.p, kind, task=tid)

    def test_finish_with_four_signals_and_no_weights_asks_for_a_second_lens_without_running_it(self):
        tid = json.loads(self.fm("task", "new", "tidy", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "tidy", "--focus", "--json").stdout)["id"]
        self.friction(tid)
        result = self.fm("task", "finish", tid, "--audit", "checked", "--run", "true", "--docs", "none")
        self.assertIn("fresh second lens", result.stderr)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "done")
        self.assertEqual({lens for lens, *_ in b.audits()}, {"self"})
        scores = self.events("close_score")
        self.assertEqual([e["task"] for e in scores], [tid])
        self.assertEqual(scores[0]["data"]["friction"], 4)
        self.assertIsNone(scores[0]["data"]["score"])
        self.assertFalse(scores[0]["data"]["live"])

    def test_direct_done_scores_once_after_the_gates_pass(self):
        tid = json.loads(self.fm("task", "new", "Parser", "--type", "FEATURE", "--tier", "S", "--ac", "parses",
                                 "--step", "code", "--focus", "--json").stdout)["id"]
        self.friction(tid)
        refused = self.fm("task", "done", tid, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertNotIn("second lens", refused.stderr)
        self.assertFalse(self.events("close_score"))
        self.fm("task", "step", tid, "done", "1", "--evidence", "read", "correct")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "read", "correct")
        self.fm("task", "audit", tid, "self", "read", "correct")
        result = self.fm("task", "done", tid)
        self.assertIn("fresh second lens", result.stderr)
        self.assertEqual([e["task"] for e in self.events("close_score")], [tid])
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        retry = self.fm("task", "done", tid, check=False)
        self.assertNotIn("second lens", retry.stderr)
        self.assertEqual(len(self.events("close_score")), 1)
        self.assertEqual(len(self.events("task_done")), 1)

    def test_finish_retry_preserves_the_first_close_without_repeating_its_side_effects(self):
        tid = json.loads(self.fm("task", "new", "tidy", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "tidy", "--focus", "--json").stdout)["id"]
        finish = ["task", "finish", tid, "--audit", "checked", "--run", "true", "--docs", "none"]
        self.fm(*finish)
        brief = Path(c.find_brief(self.p, tid).path)
        before = brief.read_bytes()
        refusals = self.events("gate_refused")
        again = self.fm(*finish, check=False)
        self.assertNotEqual(again.returncode, 0, "a duplicate must not report a new successful close")
        self.assertEqual(self.events("gate_refused"), refusals, "a duplicate cannot invalidate a verified close")
        self.assertEqual(len(self.events("task_done")), 1)
        self.assertEqual(len(self.events("close_score")), 1)
        self.assertEqual(brief.read_bytes(), before)
        self.assertIn("already done", again.stdout + again.stderr)

    def test_finish_rejected_by_a_late_gate_gives_no_lens_advice_or_score(self):
        tid = json.loads(self.fm("task", "new", "tidy", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "tidy", "--focus", "--json").stdout)["id"]
        self.friction(tid)
        prepare = cli._close_advice

        def add_requirement(p, b):
            result = prepare(p, b)
            changed = c.find_brief(p, tid)
            changed.add_ac("new requirement", "true")
            c.save_brief(p, changed)
            return result

        err = io.StringIO()
        with contextlib.chdir(self.repo), mock.patch.object(cli, "_close_advice", side_effect=add_requirement), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            rc = cli.main(["task", "finish", tid, "--audit", "checked", "--run", "true", "--docs", "none"])
        self.assertNotEqual(rc, 0)
        self.assertIn("new requirement", err.getvalue())
        self.assertNotIn("second lens", err.getvalue())
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")
        self.assertFalse(self.events("close_score"))

    def test_three_signals_stay_quiet_and_repeats_probes_and_unrelated_events_add_no_points(self):
        self.friction("T-9999")
        for i, fewer in enumerate([dict(guards=2), dict(gates=1), dict(changes=0), dict(blocks=0)], 1):
            b = c.Brief.new(f"T-{i:04}", "Check", "FEATURE", "S")
            self.friction(b.id, **dict(guards=6, gates=4, changes=4, blocks=2) | fewer)
            c.log_event(self.p, "guard_block", task=b.id, session=c.GUARD_PROBE_SESSION + "-probe")
            self.assertIsNone(verifier.close_score(self.p, b))
        self.assertEqual([e["data"]["friction"] for e in self.events("close_score")], [3] * 4)

    def test_bad_weights_keep_the_friction_advice_without_a_fabricated_score(self):
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        self.friction(b.id)
        wp = Path(self.p.dir, verifier.WEIGHTS)
        wp.parent.mkdir(parents=True, exist_ok=True)
        for text in ("broken", "{}"):
            wp.write_text(text)
            self.assertIn("fresh second lens", verifier.close_score(self.p, b) or "")
        self.assertEqual([e["data"]["score"] for e in self.events("close_score")], [None, None])

    def test_bad_weights_never_turn_a_partial_or_nonfinite_model_into_a_live_close_score(self):
        from sampo import models
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        self.friction(b.id)
        n = len(verifier.FEATURES)
        valid = dict(mu=[0] * n, sd=[1] * n, w=[0] * n, b=0, threshold=0.9, trained=dict(auc=0.8, projects=3))
        wp = Path(self.p.dir, verifier.WEIGHTS)
        wp.parent.mkdir(parents=True, exist_ok=True)
        damaged = [dict(mu=[]), dict(sd=[]), dict(w=[1] * (n - 1)), dict(features=list(reversed(verifier.FEATURES))),
                   dict(sd=[-1] * n), dict(b=float("nan")), dict(w=[float("inf")] * n), dict(threshold=float("inf")),
                   dict(trained=dict(auc=float("inf"), projects=3)), dict(trained=dict(auc=0.8, projects=float("inf")))]
        with mock.patch.object(models, "live", return_value=True):
            for index, changed in enumerate(damaged, 1):
                with self.subTest(field=next(iter(changed))):
                    wp.write_text(json.dumps(dict(valid, **changed)))
                    note = verifier.close_score(self.p, b) or ""
                    self.assertIn("fresh second lens", note)
                    self.assertNotIn("close score", note)
                    rows = self.events("close_score")
                    self.assertEqual(len(rows), index)
                    d = rows[-1]["data"]
                    self.assertEqual((d["friction"], d["score"], d["live"], d["low"]), (4, None, False, False))

    def test_friction_orders_valid_offsets_before_checkpointing_and_skips_invalid_timestamps(self):
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        b.meta["created"] = "2026-01-01T00:00:00Z"
        early, late = "2026-01-01T01:30:00+02:00", "2025-12-31T20:30:00-05:00"
        with mock.patch.object(c, "LEDGER_INDEX_MIN", 1):
            c.log_event(self.p, "pilot_changes", task=b.id, ts="invalid")
            c.log_event(self.p, "task_block", task=b.id, ts=early)
            for stamp in (late, late, late, early):
                c.log_event(self.p, "guard_block", task=b.id, ts=stamp)
            self.assertEqual(verifier._close_friction(self.p, b), ["guard_block"])
            for stamp in (late, "2026-01-01T00:00:00Z"):
                c.log_event(self.p, "gate_refused", task=b.id, ts=stamp)
            c.log_event(self.p, "task_block", task=b.id, ts=late)
            c.log_event(self.p, "pilot_changes", task=b.id, ts="9999-12-31T23:59:59-01:00")
            self.assertIsNone(verifier.close_score(self.p, b))
            self.assertEqual(self.events("close_score")[-1]["data"]["friction"], 3)
            c.log_event(self.p, "pilot_changes", task=b.id, ts=late)
            self.assertIn("fresh second lens", verifier.close_score(self.p, b))

    def test_broken_creation_time_cannot_claim_a_quiet_close_or_break_advice(self):
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        self.friction(b.id)
        for ts in ("invalid", "9999-12-31T23:59:59-01:00"):
            with self.subTest(ts=ts):
                b.meta["created"] = ts
                self.assertIsNone(verifier.close_score(self.p, b))
                self.assertIsNone(self.events("close_score")[-1]["data"]["friction"])

    def test_friction_reads_only_appends_after_checkpoint_and_ignores_older_signals(self):
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        b.meta["created"] = "2026-01-01T00:00:00Z"
        for i in range(5):
            c.log_event(self.p, "guard_block", task=b.id, ts="2025-12-31T23:59:59Z")
        self.friction(b.id, guards=2, gates=2, changes=0, blocks=0)
        with mock.patch.object(c, "LEDGER_INDEX_MIN", 1):
            self.assertEqual(verifier._close_friction(self.p, b), ["gate_refused"])
            prefix = os.path.getsize(c.ledger_files(self.p)[-1])
            c.log_event(self.p, "guard_block", task=b.id)
            with mock.patch.object(c, "_totals_events", wraps=c._totals_events) as reads:
                self.assertEqual(verifier._close_friction(self.p, b), ["guard_block", "gate_refused"])
                self.assertEqual([call.args[1] for call in reads.call_args_list], [prefix])

    def test_live_low_score_and_friction_advice_are_independent(self):
        from sampo import models
        b = c.Brief.new("T-0001", "Check", "FEATURE", "S")
        self.friction(b.id)
        n = len(verifier.FEATURES)
        wp = Path(self.p.dir, verifier.WEIGHTS)
        wp.parent.mkdir(parents=True, exist_ok=True)
        wp.write_text(json.dumps({"b": 0, "mu": [0] * n, "sd": [1] * n, "w": [0] * n,
                                  "threshold": 0.9, "trained": {"auc": 0.8, "projects": 3}}))
        with mock.patch.object(models, "live", return_value=True):
            advice = verifier.close_score(self.p, b)
        self.assertIn("close score 0.50 is under 0.90", advice)
        self.assertIn("fresh second lens", advice)
        data = self.events("close_score")[0]["data"]
        self.assertEqual((data["friction"], data["score"], data["live"], data["low"]), (4, 0.5, True, True))


class NewFiles(ForemanTestCase):
    def test_each_definition_of_a_new_file_is_removed_alone(self):
        self.fm("init")
        with open(os.path.join(self.repo, "base.py"), "w") as f:
            f.write("X = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        tid = json.loads(self.fm("task", "new", "extra", "--type", "FEATURE", "--tier", "S", "--ac", "x :: true",
                                 "--step", "x", "--json").stdout)["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, "extra.py"), "w") as f:
            f.write('"""Extra."""\nimport os\n\n\ndef used():\n    return 1\n\n\n@staticmethod\ndef unused():\n    return 2\n')
        res = json.loads(self.fm("task", "prove", tid, "--hunks", "--run",
                                 "python3 -c 'import extra; assert extra.used() == 1'", "--json", check=False).stdout)
        self.assertEqual((res["total"], res["proven"]), (2, 1))  # the docstring and the import aren't mutated
        self.assertIn("def unused", res["unproven"][0]["text"])
        self.assertIn("@staticmethod", read_text(os.path.join(self.repo, "extra.py")))  # the real file is untouched

    def test_each_hunk_is_reverted_where_it_is(self):
        # found proving this batch: git apply -R --unidiff-zero put a hunk back at the nearest identical line counted
        # from the old file's position, so a shifted hunk mutated the wrong line and its verdict was someone else's
        self.fm("init")
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write("def f():\n    return 1\n\n\ndef g():\n    return 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "calc"], check=True)
        tid = json.loads(self.fm("task", "new", "two", "--type", "FIX", "--tier", "S", "--ac", "x :: true",
                                 "--step", "x", "--json").stdout)["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write("def f():\n    return 2\n\n\n" + "".join(f"# note {i}\n" for i in range(10))
                    + "def g():\n    return 2\n")
        res = json.loads(self.fm("task", "prove", tid, "--hunks", "--run",
                                 "python3 -c 'import calc; assert calc.g() == 2'", "--json", check=False).stdout)
        # T-14707: the notes between them only shift g's hunk, and a comment needs no proof
        self.assertEqual((res["total"], res["proven"], res["words"]), (2, 1, 1))  # g's hunk is the one the check tests
        self.assertNotIn("+16", " ".join(u["at"] for u in res["unproven"]))


class EditTool(GuardCase):
    def test_the_driving_refusal_names_the_edit_tool(self):
        # T-0740: 9 refusals in one day from edit scripts whose text names fm modules; the way out is the Edit tool
        said = str(self.bash("python3 - <<'PY'\nimport fmcli\nfmcli.main()\nPY") or "")
        self.assertIn("driving Sampo's modules", said)
        self.assertIn("Edit or Write tool", said)
