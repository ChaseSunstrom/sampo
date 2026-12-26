"""T-13985. Plant synthetic markers only, never execute text under inspection."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401
from sampo import core as c, secrets


class ExecSpan(unittest.TestCase):
    def test_a_division_or_statement_never_swallows_a_call(self):
        for line in ("x = /b; exec(p); /d/.exec(l)", "x = /b; exec(p); /d.exec(l)",
                     "y = a / b; exec(p); z = y /r.exec(l)", "y = a / b /r.exec(l)"):
            with self.subTest(line=line):
                self.assertIn("exec(", c.sensitive([], "+" + line + "\n"))

    def test_plain_regex_matching_keeps_its_exemption(self):
        for line in (r"const m = /a\/b/gi.exec(line)", r"/^abc/.exec(l)"):
            self.assertEqual(c.sensitive([], "+" + line + "\n"), [])
        self.assertEqual(c.sensitive([], "+x = /" + "\\" * 4096 + " exec(p)"), ["exec("])


KEY = "-" * 5 + "BEGIN OPENSSH PRIVATE KEY" + "-" * 5
TOKEN = "ghp_" + "R" * 36


class PemNoEnd(unittest.TestCase):
    def test_end_of_input_is_also_an_end_marker(self):
        for line in (KEY + "\nSyntheticKeyBody", KEY + " SyntheticKeyBody", KEY):
            self.assertEqual(c.redact(line), "[REDACTED PRIVATE KEY]")
            self.assertEqual(c.secret_kinds(line), ["a private key"])
            self.assertEqual(secrets.scan_text(line), [(1, "private key")])
            self.assertEqual(c.cmd_for_log(line, 80), "[REDACTED PRIVATE KEY]")
        closed = KEY + "\nSyntheticKeyBody\n" + KEY.replace("BEGIN", "END")
        self.assertEqual(c.redact(closed + "\nkeep this"), "[REDACTED PRIVATE KEY]\nkeep this")

    def test_invisible_characters_do_not_leave_either_half_visible(self):
        for mark in ("\u200b", "\u2060", "\ufe0f"):
            for at in (2, 18, 33):
                hidden = TOKEN[:at] + mark + TOKEN[at:]
                self.assertEqual(c.redact(hidden), "[REDACTED]")
                self.assertEqual(c.secret_kinds(hidden), ["an API key or token"])
                self.assertEqual(secrets.scan_text("line 1\n" + hidden), [(2, "GitHub token")])
            self.assertEqual(c.redact(KEY.replace("BEGIN", "BE" + mark + "GIN") + "\nbody"),
                             "[REDACTED PRIVATE KEY]")
        self.assertEqual(c.redact("before\u200b" + TOKEN + " " + TOKEN),
                         "before [REDACTED] [REDACTED]")
        benign = "ship\t👷\u200d♀️ today\n"
        self.assertEqual(c.redact(benign), benign)


EMAIL = "planted+local@contact.invalid"
HIDDEN = TOKEN[:31] + "\u200b" + TOKEN[31:]


class Sites(unittest.TestCase):
    def assert_clean(self, text):
        for marker in ("planted", "contact.invalid", "ghp_R", "RRRR", "\u200b"):
            self.assertNotIn(marker.lower(), str(text).lower())

    def test_filter_before_turn_waste_cut_and_spool(self):
        with mock.patch.object(c, "log_event", return_value=None) as log, \
                mock.patch.object(c, "_spool_turn_waste") as spool:
            c.log_turn_waste(object(), "usage_error", what=TOKEN, gap=EMAIL + " " + "x" * 88 + " " + HIDDEN, wait=False)
        self.assert_clean(log.call_args.kwargs["data"])
        self.assertEqual(log.call_args.kwargs["data"]["what"], "")
        self.assert_clean(spool.call_args.args[-1])

    def test_reports_logs_and_problem_keys(self):
        from sampo import shape, recover, problems
        for emit in (shape.plain, recover._report_cmd, recover._safe, problems.kind,
                     problems._clean, lambda s: c.cmd_for_log(s, 48)):
            with self.subTest(emit=emit.__name__):
                out = emit(f"error {EMAIL} {HIDDEN}")
                self.assertIn("error", out)
                self.assert_clean(out)
        self.assertNotIn("456", c.cmd_for_log("curl -u 123:456 x", 100))

    def test_automation_refuses_a_secret_without_rewriting_or_lending_trust(self):
        from sampo import automations as au
        with tempfile.TemporaryDirectory() as root, mock.patch.object(au, "_guarder", return_value=lambda _: None), \
                mock.patch.object(au, "_stamp_unlocked") as stamp, mock.patch.object(au, "_clear"):
            path = Path(root, au.PATH_REL)
            base = dict(name="gate", point="gate", run="true", dry_run="true", inputs=["Makefile"])
            for field, value in (("run", "echo " + TOKEN), ("dry_run", "echo " + HIDDEN),
                                 ("why", EMAIL), ("inputs", [TOKEN]), ("run", "curl -u 123:456 x"),
                                 ("name", TOKEN)):
                with self.subTest(field=field):
                    with self.assertRaisesRegex(ValueError, "sensitive") as err:
                        au.put(root, dict(base, **{field: value}), keep_trust=True)
                    self.assert_clean(err.exception)
                    self.assertFalse(path.exists())
            stamp.assert_not_called()
            au.put(root, dict(base, run="echo '@ok'"))
            self.assertIn("echo '@ok'", path.read_text())

    def test_automation_failure_record_is_redacted_before_its_cut(self):
        from sampo import automations as au
        ledger = {}
        with mock.patch.object(au, "_update", side_effect=lambda root, fn: fn(ledger)):
            out = "x" * (au.FAIL_CHARS - 14) + " " + TOKEN
            au._record(None, "k", "task", "gate", "echo " + EMAIL, 1, out, "run")
            ledger["k"]["attempts"] = 2
            au._record(None, "k", "task", "gate", "echo " + EMAIL, 1, out, "run")
            answer = json.dumps({"run": "echo " + HIDDEN})
            au._fail(None, {"name": "job", "point": "gate"}, answer, EMAIL, 1, out, "draft")
            self.assertEqual(ledger["job"]["last"], "[REDACTED]")
        self.assert_clean(ledger)
        self.assertEqual(ledger["k"]["attempts"], 2)

    def test_panel_refuses_private_values_without_showing_them(self):
        from sampo import custompanels as cp
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "private_terms", return_value=["localnode"]), \
                mock.patch.object(cp, "_edit") as edit:
            for value in ("localnode", TOKEN, EMAIL, HIDDEN):
                panel = {"name": "queue", "kind": "tanks", "title": value,
                         "source": {"file": "tanks.json"}, "cadence": 30}
                with self.subTest(value=value):
                    with self.assertRaises(ValueError) as err:
                        cp.add(root, panel)
                    self.assertNotIn("localnode", str(err.exception))
                    self.assert_clean(err.exception)
            edit.assert_not_called()
        self.assert_clean(cp._line("oops " + EMAIL + " " + HIDDEN, 46))

    def test_only_the_derived_task_name_changes(self):
        with tempfile.TemporaryDirectory() as root:
            p = c.Project("fixture", root, root)
            Path(root, "tasks").mkdir()
            b = c.Brief.parse("---\nid: T-0001\ntype: FIX\nstatus: planned\n---\n# " + HIDDEN + " " + EMAIL + "\n")
            original = b.title
            path = Path(c.save_brief(p, b))
            self.assert_clean(path.name)
            self.assertIn("redacted", path.name)
            self.assertEqual(b.title, original)
            self.assertEqual(c.save_brief(p, b), str(path))

    def test_repeat_drafts_screen_titles_before_slugging_or_shortening_them(self):
        from sampo import eco, repeats
        steps = [SimpleNamespace(text=TOKEN + " " + EMAIL), SimpleNamespace(text="check")]
        briefs = [SimpleNamespace(id=f"T-{i:04}", status="done", steps=lambda: steps, evidence=lambda: [])
                  for i in range(1, 6)]
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "private_terms", return_value=[]), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(c, "load_briefs", return_value=briefs), \
                mock.patch.object(eco, "capture_once", return_value=(SimpleNamespace(id="T-0006"), False)) as capture:
            p = c.Project("fixture", root, root)
            path, texts, _ = repeats.draft(p)
            self.assert_clean(texts)
            self.assert_clean(Path(path).name + Path(path).read_text())
            self.assert_clean(repeats.scan(p))
            made = repeats.forge(p)
            routine = dict(calls=[HIDDEN, EMAIL], count=3, sessions=3, example=[HIDDEN, EMAIL, "curl -u 123:456 x"])
            with mock.patch.object(repeats, "sequences", return_value={"sequences": [routine]}):
                made += repeats.forge(p, routines=True)
            self.assertGreaterEqual(len(made), 2)
            self.assert_clean(capture.call_args_list)
            for file in Path(root).rglob("*"):
                self.assert_clean(file.name)
                if file.is_file():
                    self.assert_clean(file.read_text())
                    self.assertNotIn("123:456", file.read_text())

    def test_eval_files_screen_values_before_yaml_and_pattern_escaping(self):
        from sampo import cost
        with tempfile.TemporaryDirectory() as root:
            b = c.Brief.parse("---\nid: T-0001\ntype: FIX\nstatus: blocked\n---\n"
                              f"# {EMAIL}\n\n## Raw request\n> task {HIDDEN}\n\n"
                              f"## Acceptance criteria\n- [ ] check — verify with `echo '{EMAIL}'`\n\n"
                              f"## Log\n- blocked: owner's report for {EMAIL}\n")
            folder, files = cost.eval_case(c.Project("fixture", root, root), b)
            self.assert_clean(Path(folder).name)
            b.meta["id"] = "T-0002"
            other, _ = cost.eval_case(c.Project("fixture", root, root), b)
            self.assertNotEqual(folder, other)
            self.assertIn("owner''s", files["prompt.md"])
            self.assertIn("graders/ran-checks.md", files)
            for name, body in files.items():
                self.assert_clean(body)
                self.assertEqual(body, Path(folder, name).read_text())

    def test_stack_rule_card_suggestion_screens_full_text_before_cut(self):
        from sampo import cardmine
        with tempfile.TemporaryDirectory() as root, mock.patch.object(cardmine.lib, "CARDS", root), \
                mock.patch.object(cardmine, "_stack_names", return_value=["fixture"]):
            path = Path(root, "example", "fixture.md")
            path.parent.mkdir()
            path.write_text("---\nname: fixture\nlicence: MIT\n---\n## Avoid\n- "
                            + EMAIL + " " + "x" * 156 + " " + HIDDEN + "\n")
            rows = cardmine._stack_rules(None)
            self.assertEqual(len(rows), 1)
            self.assertIn("stack card fixture", rows[0]["title"])
            self.assert_clean(rows)
            with mock.patch.object(cardmine, "_stack_names", return_value=[TOKEN]):
                path.rename(path.with_name(TOKEN + ".md"))
                self.assertEqual(cardmine._stack_rules(None), [])

    def test_bad_argv_never_echoes_sensitive_words_or_logs_a_prefix(self):
        from sampo import cli
        parser = cli.build_parser()
        for argv in ([EMAIL], [HIDDEN], ["x" * 28 + "-" + TOKEN], ["next", "--" + TOKEN],
                     ["next", "--password", "SyntheticPass"], ["lane", "accept", "T-0001", "--audit", "intent", EMAIL]):
            with self.subTest(argv=argv), mock.patch.object(c, "find_project", return_value=object()), \
                    mock.patch.object(c, "log_event") as event, mock.patch.object(c, "append_line") as append, \
                    mock.patch.object(c, "state_dir", return_value="/fixture"), mock.patch.object(c, "log_gate_refused") as gate, \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as ex:
                    parser.parse_args(argv)
                self.assertEqual(ex.exception.code, 2)
                self.assertTrue(event.called)
                self.assertEqual(gate.call_count, int(argv[0] == "lane"))
                for output in (err.getvalue(), event.call_args_list, append.call_args_list, gate.call_args_list):
                    self.assert_clean(output)
                    self.assertNotIn("SyntheticPass", str(output))
