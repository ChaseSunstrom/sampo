"""T-5238. Check only new public capabilities in the close's own change and on its actual checkout."""
# map-links: plugin/lib/sampo/wired.py plugin/lib/sampo/cli.py
import os
import tempfile
import unittest
from unittest import mock

from test_close_one_view import Base, MASTER
from test_wired import VERB_FILES, build
from sampo import core as c, train, triggers, wired


LOOK = "plugin/lib/sampo/look.py"
CLI = "plugin/lib/sampo/cli.py"
NEW = VERB_FILES["lib/sampo/look.py"] + "\nasync def fresh():\n    return 1\n"


class Wiring(Base):
    def setUp(self):
        super().setUp()
        build(os.path.join(self.repo, "plugin"), VERB_FILES)
        self.put({"MASTER.md": MASTER.replace("## 4.", "| `plugin/lib/` | code |\n## 4.")})
        self.git("add", "-A")
        self.git("commit", "-qm", "command fixture")

    def finish(self, tid, *args):
        return self.fm("task", "finish", tid, "--audit", "self", "--run", "true", *args, check=False,
                       env={"FOREMAN_SENTINEL": "off"})

    def test_both_closes_name_the_new_definition_and_waiver_only(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        for result in (self.finish(tid), self.fm("task", "done", tid, check=False)):
            self.assertNotEqual(result.returncode, 0, result.stdout)
            text = result.stdout + result.stderr
            self.assertIn(LOOK + ":4", text)
            self.assertIn("look.fresh", text)
            self.assertIn("unwired waived:", text)
            self.assertNotIn("look.cmd_look", text)
        self.assertFalse(c.ledger_events(self.p, ("run",)))
        self.put({"plugin/hooks/observe": "#!/usr/bin/env python3\nfrom sampo import look\nlook.fresh()\n"})
        self.assertEqual(wired.safe_gaps(self.p, self.brief(tid)), [])

    def test_real_finish_passes_after_the_new_function_is_called_by_a_hook_path(self):
        self.put({"plugin/hooks/use": "#!/usr/bin/env python3\nfrom sampo import look\nlook.cmd_look(None)\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "existing entry point")
        tid, _ = self.task(LOOK)
        code = NEW.replace("async def fresh", "def fresh")
        self.put({LOOK: code})
        refused = self.finish(tid)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("look.fresh", refused.stdout + refused.stderr)
        self.put({LOOK: code.replace("return 3", "return fresh()")})
        result = self.finish(tid)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.brief(tid).status, "done")
        self.assertNotIn("unwired waived", self.brief(tid).section("Log"))

    def test_new_verb_even_with_existing_handler_but_never_old_verbs(self):
        tid, _ = self.task(CLI)
        self.put({CLI: VERB_FILES["lib/sampo/cli.py"] + "    add(\n        'new-look', lazy('sampo.look', 'cmd_look'))\n"})
        gap, = wired.safe_gaps(self.p, self.brief(tid))
        self.assertIn(CLI + ":", gap)
        self.assertIn("new-look", gap)
        self.put({"plugin/hooks/show": "#!/bin/sh\nsampo new-look\n"})
        self.assertEqual(wired.safe_gaps(self.p, self.brief(tid)), [])

    def test_no_census_for_existing_signature_nested_defs_or_private_helpers(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: "def cmd_look(args=None):\n    def nested(): pass\n    return 1\n\ndef _helper(): pass\n"})
        with mock.patch.object(wired, "scan_full") as scan:
            self.assertEqual(wired.safe_gaps(self.p, self.brief(tid)), [])
        scan.assert_not_called()

    def test_scan_error_and_skipped_seed_are_not_a_waiver(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        self.fm("task", "log", tid, "unwired waived: a script runner needs a public entry")
        with mock.patch.object(wired, "scan_full", side_effect=OSError("unavailable")):
            self.assertIn("incomplete", " ".join(wired.safe_gaps(self.p, self.brief(tid))))
        self.put({"plugin/hooks/broken": "#!/usr/bin/env python3\nif :\n"})
        self.assertIn("incomplete", " ".join(wired.safe_gaps(self.p, self.brief(tid))))

    def test_existing_standalone_declaration_is_per_function(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW + "def another(): return 3\n"})
        b = self.brief(tid)
        b.set_section("Approach", "opt-in: look.fresh — called from a standalone script\n")
        gap, = wired.safe_gaps(self.p, b)
        self.assertIn("look.another", gap)
        self.assertNotIn("look.fresh", gap)

    def test_land_and_finish_reject_placeholders_and_examples_outside_the_planning_fields(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        b = self.brief(tid)
        for field, mark in (("Approach", "opt-in: fresh — <why it is opt-in>"),
                            ("Approach", "opt-in: fresh —\nother notes"),
                            ("Raw request", "opt-in: fresh — an example in the request")):
            with self.subTest(field=field, mark=mark):
                b.set_section("Approach", "")
                b.set_section(field, mark)
                c.save_brief(self.p, b)
                result = self.finish(tid, "--dry")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("look.fresh", result.stdout + result.stderr)
                self.assertIn("look.fresh", " ".join(train._close_refusals(self.p, b, self.repo)))
        b.set_section("Docs impact", "- opt-in: `look.fresh` — loaded by a standalone script")
        self.assertEqual(wired.safe_gaps(self.p, b), [])
        self.assertNotIn("look.fresh", " ".join(train._close_refusals(self.p, b, self.repo)))

    def test_a_qualified_opt_in_cannot_clear_either_gate_without_a_candidate_verdict(self):
        tid, base = self.task(LOOK)
        self.put({LOOK: NEW})
        b = self.brief(tid)
        b.set_section("Approach", "opt-in: look.fresh — called from a standalone script")
        self.assertEqual(wired.safe_gaps(self.p, b), [])
        self.assertEqual(wired.opt_in_gaps(self.repo, base, b), [])
        # An unavailable verdict could hide a namesake or a new verb. Both
        # readers must refuse even a qualified opt-in on this path.
        with mock.patch.object(wired, "_candidate_rows", return_value=None):
            land = wired.opt_in_gaps(self.repo, base, b)
            finish = wired.safe_gaps(self.p, b)
        self.assertEqual(land, finish)
        self.assertIn("wiring check incomplete", " ".join(finish))
        self.assertIn(tid, " ".join(finish))

    def test_land_and_finish_count_a_wired_namesake_when_checking_a_bare_mark(self):
        tid, _ = self.task("plugin/lib/sampo")
        self.put({LOOK: NEW, "plugin/lib/sampo/train.py": "def accept(args): return fresh()\ndef fresh(): return 1\n"})
        b = self.brief(tid)
        b.set_section("Non-goals", "opt-in: fresh — loaded by a standalone script")
        c.save_brief(self.p, b)
        result = self.finish(tid, "--dry")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("look.fresh", result.stdout + result.stderr)
        gaps = " ".join(train._close_refusals(self.p, b, self.repo))
        self.assertIn("look.fresh", gaps)
        self.assertNotIn("train.fresh", gaps)
        self.assertIn("opt-in: look.fresh", gaps)
        b.set_section("Non-goals", "opt-in: look.fresh — loaded by a standalone script")
        self.assertEqual(wired.safe_gaps(self.p, b), [])
        self.assertNotIn("look.fresh", " ".join(train._close_refusals(self.p, b, self.repo)))

    def new_target(self):
        return self.fm_json("task", "new", "Integrate the new API", "--type", "FEATURE", "--tier", "S",
                            "--ac", "reachable :: true", "--step", "add a call", "--scope", "a.py")["id"]

    def test_waiver_in_the_actual_log_can_close_and_hand_off_exactly_once(self):
        target = self.new_target()
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        self.fm("task", "log", tid, f"unwired waived: connect the consumer on {target}")
        before = c.brief_revision(self.brief(target).path)
        preview = self.finish(tid, "--dry")
        self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
        self.assertEqual(before, c.brief_revision(self.brief(target).path))
        refused = self.fm("task", "done", tid, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(before, c.brief_revision(self.brief(target).path))
        finished = self.finish(tid)
        self.assertEqual(finished.returncode, 0, finished.stdout + finished.stderr)
        self.assertEqual(self.brief(tid).status, "done")
        item, = triggers.follow_items(self.brief(target))
        self.assertEqual(item["mark"], " ")
        self.assertIn("look.fresh", item["body"])
        self.assertIn(tid, item["body"])
        other = self.fm("task", "done", target, check=False)
        self.assertIn(item["key"], other.stdout + other.stderr)
        self.fm("task", "follow", target, "f-" + item["key"], "--done")
        after = c.brief_revision(self.brief(target).path)
        with c.lock(self.p.dir):
            self.assertEqual(wired.safe_gaps(self.p, self.brief(tid), apply=True), [])
        self.assertEqual(after, c.brief_revision(self.brief(target).path))
        self.assertEqual(triggers.follow_gaps(self.p, self.brief(target)), [])

    def test_mention_or_unexplained_waiver_is_insufficient_and_no_implicit_target(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        for text in ('suggestion: unwired waived: do not use this example', 'unwired waived: <why>'):
            self.fm("task", "log", tid, text)
            self.assertIn("look.fresh", " ".join(wired.safe_gaps(self.p, self.brief(tid))))
        self.fm("task", "log", tid, "unwired waived: intentionally exposed for use by hand")
        result = self.finish(tid)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_target_status_rechecked_at_application_and_no_follow_on_a_failed_scan(self):
        target = self.new_target()
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        self.fm("task", "log", tid, f"unwired waived: wire later under {target}")
        b = self.brief(tid)
        rows = wired._close_rows(self.p, b)
        self.assertEqual(wired.safe_gaps(self.p, b, review=rows), [])
        host = self.brief(target)
        host.meta["builder"] = "busy"
        c.save_brief(self.p, host)
        with c.lock(self.p.dir):
            self.assertIn("cannot receive", " ".join(wired.safe_gaps(self.p, b, review=rows, apply=True)))
        self.assertFalse(triggers.follow_items(self.brief(target)))

    def test_unrelated_and_changed_signatures_never_pay_for_a_census(self):
        tid, _ = self.task()
        self.put({"a.py": "def unrelated(): return 1\n"})
        with mock.patch.object(wired, "scan_full") as scan:
            self.assertEqual(wired.safe_gaps(self.p, self.brief(tid)), [])
        scan.assert_not_called()
        result = self.finish(tid)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_a_sibling_landing_in_the_same_module_is_not_an_added_api_of_this_task(self):
        tid, base = self.task(LOOK)
        ours = VERB_FILES["lib/sampo/look.py"] + "\ndef ours(): pass\n"
        self.land(tid, {LOOK: ours}, base)
        self.direct("T-9000", {LOOK: ours + "\ndef sibling(): pass\n"})
        gap, = wired.safe_gaps(self.p, self.brief(tid))
        self.assertIn("look.ours", gap)
        self.assertNotIn("sibling", gap)

    def test_untrusted_example_in_a_request_is_not_an_intentional_api_declaration(self):
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        b = self.brief(tid)
        b.set_section("Raw request", "opt-in: look.fresh — this example must not waive the close\n")
        b.set_section("Approach", "opt-in: look.fresh —\nother notes\n")
        self.assertIn("look.fresh", " ".join(wired.safe_gaps(self.p, b)))

    def test_retries_cannot_redirect_a_follow_up_to_an_ambiguous_id(self):
        target = self.new_target()
        tid, _ = self.task(LOOK)
        self.put({LOOK: NEW})
        self.fm("task", "log", tid, f"unwired waived: wire later under {target}")
        host = self.brief(target)
        with open(os.path.join(self.p.dir, "tasks", target + "-copy.md"), "w") as f:
            f.write(host.render())
        with c.lock(self.p.dir):
            self.assertIn("unique", " ".join(wired.safe_gaps(self.p, self.brief(tid), apply=True)))
        self.assertFalse(triggers.follow_items(self.brief(target)))

    def test_a_literal_direct_top_level_parser_is_a_verb_but_subcommands_are_not(self):
        tid, _ = self.task(CLI)
        self.put({CLI: VERB_FILES["lib/sampo/cli.py"] + "    sp.add_parser('raw-verb')\n    tsp.add_parser('nested')\n"})
        gap, = wired.safe_gaps(self.p, self.brief(tid))
        self.assertIn("raw-verb", gap)
        self.assertNotIn("nested", gap)

    def test_declarative_verb_and_handler_are_checked_without_importing_lane_code(self):
        path = "plugin/lib/sampo/verbs/sample.py"
        tid, _ = self.task(path)
        source = ('NAME = "sample"\nTIER = ("Every task", 99)\nHELP = "show the sample"\n'
                  'FN = ("sampo.look", "cmd_look")\nALIASES = ("preview",)\n'
                  'raise RuntimeError("never import the checked module")\n')
        self.put({path: source})
        b = self.brief(tid)
        b.set_section("Approach", "opt-in: verbs.sample — run this command by hand")
        gap, = wired.safe_gaps(self.p, b)
        self.assertIn(path + ":1", gap)
        self.assertIn("unwired verb sample", gap)
        land = " ".join(train._close_refusals(self.p, b, self.repo))
        self.assertIn(path + ":1", land)
        self.assertIn("unwired verb sample", land)
        plugin = os.path.join(self.repo, "plugin")
        self.assertEqual(wired.status(plugin)["look.cmd_look"], "opt-in")
        self.put({"plugin/hooks/use": "#!/bin/sh\nsampo preview\n"})
        self.assertEqual(wired.safe_gaps(self.p, b), [])
        self.assertEqual(wired.status(plugin)["look.cmd_look"], "wired")
        self.assertNotIn("unwired verb sample", " ".join(train._close_refusals(self.p, b, self.repo)))
        self.put({path: source.replace('"sample"', 'computed_name()')})
        self.assertIn("incomplete", " ".join(wired.safe_gaps(self.p, b)))
        self.assertIn("wiring check incomplete", " ".join(train._close_refusals(self.p, b, self.repo)))


class ReportRun(Base):
    """T-3943: a report that only its fixtures ever ran does not close; one real run of it, or a logged reason, does."""
    TALLY = "plugin/lib/sampo/tally.py"
    BODY = "LIMIT = 3\n\n\ndef _rows():\n    return LIMIT\n\n\ndef cmd_tally(a):\n    return _rows()\n\n\ndef cmd_dev(a):\n    return 0\n"

    def setUp(self):
        super().setUp()
        build(os.path.join(self.repo, "plugin"), VERB_FILES)
        self.old_cli = VERB_FILES["lib/sampo/cli.py"]
        self.with_tally = self.old_cli + ("    add('tally', _terse(lazy('sampo.tally', 'cmd_tally'), 'tally'), aliases=['tl'], "
                                          "tier=('Reports', 9))\n    add('dev', lazy('sampo.tally', 'cmd_dev'), tier=('Every task', 1))\n")
        self.put({"MASTER.md": MASTER.replace("## 4.", "| `plugin/lib/` | code |\n## 4."),
                  "plugin/hooks/show": "#!/bin/sh\nsampo tally\nsampo dev\n",
                  "plugin/bin/sampo": "import sys\nprint('3 rows of', sys.argv[1:])\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "command fixture")

    def registered(self):
        self.put({self.TALLY: self.BODY, CLI: self.with_tally})
        self.git("add", "-A")
        self.git("commit", "-qm", "the report stands")

    def gaps(self, tid):
        return wired.safe_gaps(self.p, self.brief(tid))

    def ran(self, tid, cmd):
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_new_report_needs_one_real_run_and_help_or_another_command_is_none(self):
        tid, _ = self.task("plugin/lib/sampo")
        self.put({self.TALLY: self.BODY, CLI: self.with_tally})
        gap, = self.gaps(tid)
        self.assertIn("new report not run for real since its last edit", gap)
        self.assertIn("do not run it: sampo task log", gap, "one that costs money has another way out")
        self.assertIn("plugin/bin/sampo tally", gap)
        # the lane hears it from its own preflight, before it lands: the same words, not a close left over after the merge
        self.assertEqual(wired.opt_in_gaps(self.repo, self.head(), self.brief(tid)), [gap])
        self.ran(tid, "python3 plugin/bin/sampo tally --help")
        self.ran(tid, "python3 plugin/bin/sampo dev")
        self.assertEqual(self.gaps(tid), [gap])
        self.ran(tid, "python3 plugin/bin/sampo tl")
        self.assertEqual(self.gaps(tid), [])

    def test_a_changed_report_counts_by_the_code_it_runs_and_a_comment_or_another_command_does_not(self):
        self.registered()
        tid, _ = self.task("plugin/lib/sampo")
        self.put({self.TALLY: "# a word\n" + self.BODY.replace("def cmd_dev(a):\n    return 0", "def cmd_dev(a):\n    return 1")})
        self.assertEqual(self.gaps(tid), [])
        self.put({self.TALLY: self.BODY.replace("LIMIT = 3", "LIMIT = 4")})
        gap, = self.gaps(tid)
        self.assertIn("changed report not run for real since its last edit", gap)
        self.fm("task", "log", tid, "report run waived: it needs a paid model")
        self.assertEqual(self.gaps(tid), [])

    def test_a_run_from_before_the_last_edit_of_the_report_does_not_count(self):
        self.registered()
        tid, _ = self.task("plugin/lib/sampo")

        def edit(text, at):
            self.put({self.TALLY: text})
            return mock.patch.object(c, "task_touches", return_value={self.TALLY: at, CLI: "2999-01-01T00:00:00Z"})
        self.ran(tid, "python3 plugin/bin/sampo tally")
        with edit(self.BODY.replace("LIMIT = 3", "LIMIT = 4"), "2999-01-01T00:00:00Z"):
            self.assertIn("since its last edit", " ".join(self.gaps(tid)), "the number before the change is the old code's")
            self.assertIn("since its last edit", " ".join(wired.opt_in_gaps(self.repo, self.head(), self.brief(tid))))
        with edit(self.BODY.replace("LIMIT = 3", "LIMIT = 5"), "2000-01-01T00:00:00Z"):
            self.assertEqual(self.gaps(tid), [], "another module's later edit asks for no new run")
        with mock.patch.object(c, "task_touches", return_value={}):
            self.assertEqual(self.gaps(tid), [], "an edit no hook saw has no time")

    def test_every_report_of_the_real_tree_is_read_with_its_handler(self):
        root = os.path.dirname(c.PLUGIN_ROOT)
        got = {name: fn for name, _, _, fn in wired._cli_reports(root)}
        self.assertEqual(got["cost"], ("cost", "cmd_cost"), "read through its _terse wrapper")
        self.assertEqual([n for n, (_, fn) in got.items() if not fn], [])
        with open(os.path.join(c.PLUGIN_ROOT, "lib", "sampo", "cli.py"), encoding="utf-8") as f:
            lines = [x for x in f if wired.REPORTS in x]
        self.assertEqual(len(got), sum('tier=("Reports", ' in x for x in lines))
        # _report_rows parses cli.py only for a module these lines name: a handler on a line of its own would be missed
        self.assertEqual([n for n, (m, _) in got.items() if not any("sampo." + m + '"' in x for x in lines)], [])
        self.assertTrue(all(fn for *_, (_, fn) in wired._declared_reports(root)))

    def test_a_fix_or_a_report_of_long_ago_owes_no_run(self):
        self.registered()
        tid, _ = self.task("plugin/lib/sampo", type_="FIX")
        self.put({self.TALLY: self.BODY.replace("LIMIT = 3", "LIMIT = 4")})
        self.assertEqual(self.gaps(tid), [])
        self.put({self.TALLY: self.BODY})  # the next task starts from the committed report
        tid, _ = self.task("plugin/lib/sampo")
        self.put({CLI: self.with_tally + "    add('later', lazy('sampo.tally', 'cmd_dev'), tier=('Every task', 2))\n",
                  "plugin/hooks/show": "#!/bin/sh\nsampo tally\nsampo dev\nsampo later\n"})
        self.assertEqual(self.gaps(tid), [])


class NarrowProof(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin = os.path.join(tmp.name, "plugin")
        build(self.plugin)

    def test_unknown_module_refuses_before_building_the_graph(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from types import SimpleNamespace
        with mock.patch.object(c, "PLUGIN_ROOT", self.plugin), \
                mock.patch.object(wired, "scan_full", return_value=([], [])) as scan, \
                redirect_stderr(StringIO()) as diagnostic, self.assertRaises(SystemExit) as exc:
            wired.cmd_wired(SimpleNamespace(module="missing.py"))
        self.assertEqual(exc.exception.code, 2)
        self.assertIn("no module missing", diagnostic.getvalue())
        scan.assert_not_called()

    def test_import_blocks_and_scoped_calls_preserve_their_namespaces(self):
        import ast
        tree = ast.parse("""
try:
    from sampo import a
except OSError:
    from sampo import b
else:
    class Namespace:
        from sampo import c
finally:
    match flag:
        case 1:
            from sampo import d
def first(mod):
    from sampo import hidden
    def inner(mod=mod.choose()):
        return mod.other()
first(a)
first(b)
""")
        # Definitions don't leak their own imports. The last visited call in source order binds first
        # in the graph's reverse walk, and each other module a call passes is followed after it (T-13964).
        self.assertEqual([n.names[0].name for n in wired._own_imports(tree.body)], list("abcd"))
        graph = wired.Graph({"example": tree}, {"example", "a", "b", "c", "d", "hidden"})
        self.assertEqual(graph.arg_mods["example"]["first"], {"mod": ["sampo.b", "sampo.a"]})
        calls = [[(n.func.attr, aliases.get("mod")) for n, aliases, _ in wired._walk_scoped(
            [tree], graph.mod_alias["example"], graph.name_alias["example"],
            graph._module, graph._scopes, binds, calls_only=True)
            if isinstance(n.func, ast.Attribute)] for binds in wired._bind_variants(graph.arg_mods["example"])]
        self.assertEqual(calls, [[("other", None), ("choose", "sampo.b")], [("other", None), ("choose", "sampo.a")]])

    def test_actual_qualified_caller_fits_before_an_unrelated_early_module(self):
        # An early 1 MB file mentions both words. Spending the bounded parse
        # budget on it used to send a direct candidate to the full census.
        build(self.plugin, {
            "lib/sampo/aa.py": "# feat in a note about orphan\n#" + "a" * 1000000,
            "lib/sampo/zz.py": "from sampo import feat\ndef relay(): return feat.orphan()\n#" + "z" * 550000,
            "hooks/check": "#!/usr/bin/env python3\nfrom sampo import zz\nzz.relay()\n"})
        wanted = {("feat", "orphan", False)}
        with mock.patch.object(wired, "_scan", wraps=wired._scan) as full:
            self.assertEqual(wired.scan_full(self.plugin, candidates=wanted), ([], []))
            full.assert_not_called()
            build(self.plugin, {"lib/sampo/zz.py":
                                "from sampo import feat\ndef relay(): pass  # feat.orphan()\n"})
            rows, skipped = wired.scan_full(self.plugin, candidates=wanted)
            full.assert_called_once()
        self.assertFalse(skipped)
        self.assertEqual([r["name"] for r in rows], ["orphan"])

    def test_identical_candidate_evidence_to_full_census_with_scopes_and_opt_in_handlers(self):
        rows, skipped, status = wired._scan(self.plugin)
        self.assertFalse(skipped)
        for m, n in status:
            with self.subTest(module=m, name=n):
                expected = [r for r in rows if r["module"] == m and r["name"] == n and r["kind"] != "verb"]
                self.assertEqual(wired.scan_full(self.plugin, candidates={(m, n, False)}), (expected, []))

    def test_proof_shortcuts_direct_references_only_and_rechecks_after_removal(self):
        import_path = "hooks/check"
        build(self.plugin, {import_path: "#!/usr/bin/env python3\nfrom sampo import feat as f\nf.orphan()\n"})
        wanted = {("feat", "orphan", False)}
        with mock.patch.object(wired, "_scan", wraps=wired._scan) as full:
            self.assertEqual(wired.scan_full(self.plugin, candidates=wanted), ([], []))
            full.assert_not_called()
            build(self.plugin, {import_path: "#!/usr/bin/env python3\n# f.orphan() once ran here\n"})
            rows, skipped = wired.scan_full(self.plugin, candidates=wanted | {("feat", "cmd_x", False)})
            full.assert_called_once()
        self.assertFalse(skipped)
        self.assertEqual([r["name"] for r in rows], ["orphan"])

    def test_duplicate_verb_does_not_turn_an_unmatched_registration_green(self):
        build(self.plugin, {"lib/sampo/cli.py": "def main():\n    add('v', None)\n    add('v', None, aliases=['alias'])\n",
                            "hooks/check": "#!/bin/sh\nsampo alias\n"})
        wanted = {("cli", "v", True)}
        rows, _ = wired.scan_full(self.plugin, candidates=wanted)
        self.assertEqual([r["name"] for r in rows], ["v"])

    def test_missing_intermediate_triggers_exact_fallback_not_a_refusal(self):
        build(self.plugin, {"lib/sampo/bridge.py": "from sampo import feat\ndef relay(): return feat.orphan()\n",
                            "lib/sampo/third.py": "from sampo import bridge\ndef call(): return bridge.relay()\n",
                            "hooks/check": "#!/usr/bin/env python3\nfrom sampo import third\nthird.call()\n"})
        with mock.patch.object(wired, "_scan", wraps=wired._scan) as full:
            self.assertEqual(wired.scan_full(self.plugin, candidates={("feat", "orphan", False)}), ([], []))
            full.assert_called_once()

    def test_a_direct_hit_does_not_hide_a_skipped_seed_or_broken_changed_module(self):
        build(self.plugin, {"lib/sampo/broken.py": "def (\n",
                            "hooks/check": "#!/usr/bin/env python3\nfrom sampo import feat\nfeat.orphan()\n"})
        paths = {"plugin/lib/sampo/broken.py"}
        _, skipped = wired.scan_full(self.plugin, candidates={("feat", "orphan", False)}, required=paths)
        self.assertEqual({s["file"] for s in skipped}, paths)
        build(self.plugin, {"hooks/bad": "#!/usr/bin/env python3\nif :\n"})
        _, skipped = wired.scan_full(self.plugin, candidates={("feat", "orphan", False)})
        self.assertTrue(wired.fatal(skipped))
