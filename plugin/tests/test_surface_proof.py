"""T-4516 (T-4189's surface proof): a project whose surface is a device (an install, a device log, a drive) names its own
surface commands. The refusal names the exact meta.json entry that adds one, and Sampo proposes the project's surface
commands from what its own closes ran, judged by a local model (never a fixed list). A proposal is shown, never run and
never written to meta.json. No test here calls a model: callcards._ask is patched where a model is needed."""
import json
from unittest import mock

from helpers import ForemanTestCase

from sampo import concerns as cn
from sampo import core as c


class SurfaceProof(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        meta = c.read_meta(self.p)
        meta["surface_paths"] = ["device/**"]  # the device's own files are what the user looks at
        c.write_meta(self.p, meta)

    def task(self, title="install on the car"):
        return json.loads(self.fm("capture", title, "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def run_line(self, tid, cmd, step=1, ok=True):
        b = self.brief(tid)
        if not b.steps():
            b.add_step("do it")
        b.add_evidence(cmd, "exit 0" if ok else "✗ exit 1", step=step, tree=c.worktree_id(self.repo), ran=True)
        c.save_brief(self.p, b)

    def touch_device(self, tid):
        c.log_event(self.p, "touched", task=tid, data={"file": f"{self.repo}/device/install.sh"})

    def model_keeps(self, reply):
        return mock.patch("sampo.callcards._ask", return_value={"text": json.dumps({"keep": reply}), "model": "x",
                                                                "usage": {}})

    def test_device_surface_refusal_names_the_exact_meta_entry_that_adds_one(self):
        tid = self.task()
        self.touch_device(tid)
        self.run_line(tid, "python3 plugin/tests/run.py test_x")
        got = cn.surface_gaps(self.p, self.brief(tid))
        self.assertEqual(len(got), 1, got)
        self.assertIn('"surface_commands": ["<the command that shows what the user gets>"]', got[0],
                      "the refusal names the exact entry to add, with a placeholder when nothing is proposed")

    def test_device_surface_proof_refusal_names_the_entry_too(self):
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("no local model")):
            _, why = cn._run_argv(self.p, "make deploy-staging")
        self.assertIn("make deploy-staging", why or "", "the proof says it is no surface command")
        self.assertIn('add one to meta.json "surface_commands"', why, "and names the entry that makes it one")

    def test_device_surface_proposes_only_what_the_model_keeps_from_the_closes(self):
        for i in range(2):
            self.run_line(self.task(f"deploy {i}"), "make deploy-staging")
        self.run_line(self.task("log"), "journalctl -u jarvis --since today")
        self.run_line(self.task("tests"), "python3 plugin/tests/run.py test_x")
        self.run_line(self.task("wipe"), "rm -rf build")
        with self.model_keeps(["make deploy-staging", "make invented-by-the-model"]) as ask:
            got = cn._proposals(self.p)[0]
        self.assertEqual(got, ["make deploy-staging"], "the model's answers that were asked, nothing it added")
        prompt = ask.call_args.args[1]
        self.assertIn("make deploy-staging", prompt)
        self.assertIn("journalctl", prompt, "a log reader is judged by the model")
        self.assertNotIn("run.py", prompt, "a test run is never proposed")
        self.assertNotIn("rm -rf", prompt, "a destructive command is never shown to a model")

    def test_device_surface_proposal_is_shown_not_run_or_written(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with self.model_keeps(["make deploy-staging"]):
            hint = cn.add_hint(self.p)
            self.assertIn('"surface_commands": ["make deploy-staging"]', hint)
            self.assertIn("proposed from this project's closes", hint)
        self.assertNotIn("surface_commands", c.read_meta(self.p), "a proposal is never saved to meta.json")
        tid = self.task("the device")
        self.touch_device(tid)
        self.run_line(tid, "make deploy-staging")
        self.assertEqual(len(cn.surface_gaps(self.p, self.brief(tid))), 1,
                         "the proposal does not count as a surface run until it is named in meta.json")

    def test_device_surface_without_a_local_model_still_names_the_entry(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("no local model is configured here")):
            self.assertEqual(cn._proposals(self.p)[0], [])
            hint = cn.add_hint(self.p)
        self.assertIn('add one to meta.json "surface_commands"', hint)
        self.assertNotIn("proposed from", hint)

    def test_device_surface_a_project_that_names_its_commands_gets_no_hint(self):
        meta = c.read_meta(self.p)
        meta["surface_commands"] = ["make deploy-staging"]
        c.write_meta(self.p, meta)
        self.assertEqual(cn.add_hint(self.p), "")
        self.assertEqual(cn._proposals(self.p)[0], [])

    def test_device_surface_proof_refusal_never_names_the_refused_command_as_the_entry(self):
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("no local model")):
            _, why = cn._run_argv(self.p, "make deploy-staging")
        self.assertNotIn('"surface_commands": ["make deploy-staging"]', why,
                         "naming the refused command would make it a surface command: it is never the entry")

    def test_device_surface_without_a_model_names_the_most_run_close_as_unjudged(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("no local model is configured here")):
            hint = cn.add_hint(self.p)
        self.assertIn('"surface_commands": ["make deploy-staging"]', hint, "the exact entry, not a placeholder")
        self.assertIn("not judged", hint, "and it says no model judged it")

    def test_device_surface_a_model_that_keeps_nothing_is_not_overridden_by_a_close(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with self.model_keeps([]):
            hint = cn.add_hint(self.p)
        self.assertNotIn("make deploy-staging", hint, "a judgment that keeps nothing is not replaced by a close")
        self.assertIn("<the command that shows what the user gets>", hint)

    def test_device_surface_a_failed_judgment_is_not_saved_so_the_next_refusal_asks_again(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("the local model is down")):
            self.assertEqual(cn._proposals(self.p)[0], [])
        with self.model_keeps(["make deploy-staging"]) as ask:
            got = cn._proposals(self.p)[0]
        self.assertEqual(got, ["make deploy-staging"], "a model that errored first is asked again, not read back as []")
        self.assertEqual(ask.call_count, 1)

    def test_device_surface_a_string_in_surface_commands_is_not_a_named_list(self):
        meta = c.read_meta(self.p)
        meta["surface_commands"] = "make deploy-staging"  # malformed: not a list, so nothing counts as named
        c.write_meta(self.p, meta)
        with mock.patch("sampo.callcards._ask", side_effect=ValueError("no local model")):
            hint = cn.add_hint(self.p)
        self.assertIn('add one to meta.json "surface_commands"', hint,
                      "a string in place of the list still gets the hint, so the entry can be fixed")

    def test_device_surface_never_proposes_a_path_to_a_destructive_program_or_a_git_push(self):
        for i, cmd in enumerate(["/bin/rm -rf build", "git -C . push origin main", "make deploy-staging"]):
            self.run_line(self.task(f"cmd {i}"), cmd)
        with self.model_keeps([]) as ask:
            cn._proposals(self.p)[0]
        prompt = ask.call_args.args[1]
        self.assertNotIn("/bin/rm", prompt, "a destructive program reached by its path is never shown to a model")
        self.assertNotIn("git -C . push", prompt, "a push with a git option before it is never shown to a model")
        self.assertIn("make deploy-staging", prompt)

    def test_device_surface_judges_the_same_closes_once(self):
        self.run_line(self.task("deploy"), "make deploy-staging")
        with self.model_keeps(["make deploy-staging"]) as ask:
            cn._proposals(self.p)[0]
            cn._proposals(self.p)[0]
            cn.add_hint(self.p)
        self.assertEqual(ask.call_count, 1, "one judgment per set of closes, kept across processes, not one per refusal")

    def test_device_surface_the_closes_commands_are_judged_once_each_with_one_meta_read(self):
        # T-12529: a close spent 627 s here: the meta was parsed once per command (43k reads for 39k commands)
        for i in range(6):
            self.run_line(self.task(f"deploy {i}"), "make deploy-staging")
        for i in range(3):
            self.run_line(self.task(f"log {i}"), "journalctl -u svc --since today")
        judged, reads = [], []
        real_run, real_meta = cn._surface_run, c.read_meta
        with mock.patch.object(cn, "_surface_run",
                               side_effect=lambda p, cmd, *a, **k: judged.append(cmd) or real_run(p, cmd, *a, **k)), \
                mock.patch.object(c, "read_meta", side_effect=lambda *a, **k: reads.append(1) or real_meta(*a, **k)):
            got = cn._closed_commands(self.p)
        self.assertEqual(sorted(got), ["journalctl -u svc --since today", "make deploy-staging"])
        self.assertEqual(sorted(judged), ["journalctl -u svc --since today", "make deploy-staging"],
                         "each distinct command is judged once, not once per brief that ran it")
        self.assertLessEqual(len(reads), 1, "the project meta is read once for the whole pass")

    def test_device_surface_gaps_judges_each_command_with_one_meta_read(self):
        # T-12529: surface_gaps (the close's refusal path) judged each command with its own meta read, like _closed_commands
        tid = self.task("install")
        self.touch_device(tid)
        for i in range(5):
            self.run_line(tid, f"journalctl -u svc{i} --since today")
        reads = []
        real_meta = c.read_meta
        with mock.patch.object(c, "read_meta", side_effect=lambda *a, **k: reads.append(1) or real_meta(*a, **k)):
            got = cn.surface_gaps(self.p, self.brief(tid))
        self.assertEqual(len(got), 1, got)
        self.assertLessEqual(len(reads), 2, "the meta is read once for the refusal, not once per command run")

    def test_multiple_refusals_share_the_configuration_and_a_new_pass_reads_changes(self):
        b = self.brief(self.task("two visible changes"))
        for prefix in (cn.SURFACE_STEP, cn.DEEPER_STEP):
            b.add_step(prefix)
            b.add_evidence("journalctl -u fixture", "exit 0", step=len(b.steps()), ran=True)
        c.update_meta(self.p, surface_commands=["make preview"])
        with mock.patch.object(c, "read_meta", wraps=c.read_meta) as reads:
            gaps = cn.surface_gaps(self.p, b)
        self.assertEqual(len(gaps), 2)
        self.assertTrue(all("make preview" in line for line in gaps))
        self.assertEqual(reads.call_count, 1)
        c.update_meta(self.p, surface_commands=["journalctl -u fixture"])
        self.assertEqual(cn.surface_gaps(self.p, b), [])
