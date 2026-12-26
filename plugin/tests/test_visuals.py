"""T-5279. Exercise real discovery and drawing. No application or browser is launched."""
import contextlib
import io
import json
import os
import shlex
from pathlib import Path
from unittest import mock
import stackrepos
from helpers import SampoTestCase
from sampo import visuals, readme


class Make(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.root = Path(stackrepos.build("webapp", self.tmp))
        self.doc = self.root / "README.md"
        self.doc.write_text("# Market\n\nKeep this paragraph.\n")

    def test_make_cli_rerun_is_byte_and_timestamp_stable(self):
        args = ("visuals", str(self.root), "--no-shots", "--into", "README.md", "--json")
        first = json.loads(self.fm(*args).stdout)
        self.assertTrue(first["figures"])
        self.assertIn(visuals.START, self.doc.read_text())
        self.assertIn("Keep this paragraph.", self.doc.read_text())
        self.assertNotIn(self.tmp, self.doc.read_text())
        def snapshot():
            return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        self.fm(*args)
        self.assertEqual(before, snapshot())
        self.doc.write_text("# Market\n\n![](bad.png)\n")
        bad = self.fm("visuals", "check", str(self.root), check=False)
        self.assertEqual(bad.returncode, 1, bad.stderr)
        self.assertIn("bad.png", bad.stdout)
        self.assertIn("readme", bad.stdout)

    def test_a_found_start_command_gives_the_screenshots_and_its_failure_only_a_note(self):  # T-5279
        found = readme.plan(str(self.root))["start"]
        self.assertTrue(found)
        with mock.patch.object(visuals, "check", return_value={"faults": []}), \
                mock.patch.object(visuals, "own_project", return_value=True):
            for broken in ({"side_effect": RuntimeError("the app stopped")}, {"side_effect": visuals.c.PolicyError("guard")},
                           {"return_value": {"shots": ["a.png"], "failed": [], "refused": ["/login"]}}):
                said = io.StringIO()
                with self.subTest(broken=broken), mock.patch.object(readme, "shots", **broken) as shoot, \
                        contextlib.redirect_stderr(said):
                    result = visuals.make(self.root, into="README.md")
                self.assertEqual((shoot.call_args.kwargs["cmd"], shoot.call_args.kwargs["found"]), (found, True))
                self.assertIn(found, said.getvalue(), "the command is named before it starts")
                self.assertIn("--no-shots", said.getvalue())
                self.assertEqual(result["faults"], [])
                self.assertTrue(any("sampo readme shots --cmd" in n for n in result["notes"]), result["notes"])
                self.assertIn(visuals.START, self.doc.read_text())  # the drawings stand
                self.assertFalse((self.root / readme.SCREENS).exists())
            with mock.patch.object(readme, "shots", side_effect=self.shoots) as shoot:
                visuals.make(self.root, into="README.md")
                visuals.make(self.root, into="README.md")  # the pictures are there: the app is not started again
            self.assertEqual(shoot.call_count, 1)
            self.assertIn("docs/assets/screens/cart.png", self.doc.read_text())
            with mock.patch.object(readme, "shots", side_effect=RuntimeError("asked for")), self.assertRaises(RuntimeError):
                visuals.make(self.root, cmd="npm run dev", force=True)

    def test_a_found_command_of_any_other_folder_is_only_named(self):  # T-5279 review: a fresh clone's script never runs unasked
        found = readme.plan(str(self.root))["start"]
        with mock.patch.object(visuals, "check", return_value={"faults": []}), \
                mock.patch.object(readme, "shots", side_effect=AssertionError("started")):
            notes = visuals.make(self.root)["notes"]
        self.assertTrue(any(f"--cmd {shlex.quote(found)}" in n for n in notes), notes)

    def test_only_the_sessions_own_trusted_project_is_its_own(self):
        from sampo import serve
        self.fm("init")
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.repo}):
            for root, trusted, want in ((self.repo, True, True), (self.repo, False, False), (str(self.root), True, False)):
                with self.subTest(root=root, trusted=trusted), mock.patch.object(serve, "trusted", return_value=trusted):
                    self.assertIs(visuals.own_project(root), want)
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)}), mock.patch.object(serve, "trusted", return_value=True):
            self.assertFalse(visuals.own_project(self.repo), "the session works in another folder")
        with mock.patch.dict(os.environ), mock.patch.object(serve, "trusted", return_value=True):  # a shell call has no such variable
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
            for here, want in ((self.repo, True), (str(self.root), False)):
                with self.subTest(here=here), mock.patch.object(os, "getcwd", return_value=here):
                    self.assertIs(visuals.own_project(self.repo), want)

    def test_the_roots_own_script_comes_before_a_subfolders(self):
        for d in ("apps/old", "legacy", "."):  # git lists apps/ and legacy/ before package.json
            (self.root / d).mkdir(parents=True, exist_ok=True)
            (self.root / d / "package.json").write_text('{"scripts": {"dev": "vite"}}')
            (self.root / d / "manage.py").write_text("")
        self.assertEqual(readme.scan(str(self.root))["start"], "npm run dev")
        (self.root / "package.json").unlink()
        self.assertEqual(readme.scan(str(self.root))["start"], "cd legacy && npm run dev")

    def test_a_script_that_leaves_something_running_is_not_started(self):  # stop() ends the command's own group only
        pkg = self.root / "package.json"
        for scripts, runs in (({"dev": "next dev"}, True), ({"dev": "vite --open=false", "test": "docker compose up -d"}, True),
                              ({"dev": "docker compose up -d && next dev"}, False), ({"dev": "next dev", "predev": "podman start db"}, False),
                              ({"dev": "npm run db && next dev", "db": "docker start db"}, False), ({"dev": "nohup node a.js"}, False),
                              ({"dev": "node worker.js & next dev"}, False), ({"dev": "pm2 start app.js"}, False),
                              ({"dev": "make up"}, False), ({"dev": "./up.sh"}, False), ({"dev": "sh scripts/up.sh"}, False),
                              ({"dev": "node a.js && node b.js 2>&1"}, True), ({"start": "supabase start && next start"}, False)):
            pkg.write_text(json.dumps({"name": "m", "scripts": scripts}))
            found = readme.plan(str(self.root))["start"]
            with self.subTest(scripts=scripts):
                self.assertIs(readme.stays_in_its_group(str(self.root), found), runs)
        with mock.patch.object(visuals, "check", return_value={"faults": []}), mock.patch.object(visuals, "own_project", return_value=True), \
                mock.patch.object(readme, "shots", side_effect=AssertionError("started")):
            notes = visuals.make(self.root)["notes"]
        self.assertTrue(any("keeps running" in n for n in notes), notes)

    def test_a_folder_name_in_a_found_start_command_is_one_word(self):  # T-5279: it runs without a person reading it
        odd = "web;touch x"
        got = readme._start(str(self.root), [], {"manage.py": odd + "/manage.py"}, [])
        self.assertEqual(shlex.split(got)[1], odd + "/manage.py")
        self.assertEqual(shlex.split(readme._start(str(self.root), [], {}, [("flask", odd + "/app.py", "app")]))[4], odd + "/app.py")
        self.assertEqual(shlex.split(readme._start(str(self.root), [], {}, [("fastapi", odd + "/app.py", "app")]))[2], odd)
        (self.root / odd).mkdir()
        (self.root / odd / "package.json").write_text('{"scripts": {"dev": "vite"}}')
        got = readme._start(str(self.root), [], {"package.json": odd + "/package.json"}, [])
        self.assertEqual(shlex.split(got), ["cd", odd, "&&", "npm", "run", "dev"])

    def test_does_not_start_an_app_with_no_shots_or_replace_hand_specs(self):
        with mock.patch.object(readme, "shots", side_effect=AssertionError("unexpected launch")):
            visuals.make(self.root, shots=False)
        spec = self.root / readme.DIAGRAMS / "flow.json"
        edited = dict(json.loads(spec.read_text()), title="My flow")
        spec.write_text(json.dumps(edited))
        with mock.patch.object(visuals, "check", return_value={"faults": []}):
            visuals.make(self.root, shots=False)
            self.assertEqual(json.loads(spec.read_text()), edited)
            visuals.make(self.root, shots=False, force=True)
            self.assertNotEqual(json.loads(spec.read_text()), edited)

    @staticmethod
    def shoots(root, out, **opts):
        f = Path(out, "cart.png")
        f.write_bytes(b"cart")
        Path(out, readme.RECORD).write_text('{"cart.png": {"cmd": "sampo readme shots"}}')
        return {"shots": [str(f)], "snippets": [], "notes": [], "failed": [], "refused": []}

    def test_an_address_is_shot_once_and_again_only_with_force(self):
        with mock.patch.object(readme, "shots", side_effect=self.shoots) as shoot, mock.patch.object(
                visuals, "check", return_value={"faults": []}):
            for force in (False, False, True):
                result = visuals.make(self.root, url="http://localhost", into="README.md", force=force)
                self.assertEqual(result["faults"], [])
                self.assertIn("docs/assets/screens/cart.png", self.doc.read_text())
            self.assertEqual(shoot.call_count, 2)

    def test_linked_output_and_outside_readme_refused_before_publication(self):
        other = self.root.parent / "outside"
        other.mkdir()
        (self.root / "docs").symlink_to(other)
        for into in ("README.md", "../outside/readme"):
            with self.assertRaises((OSError, ValueError)):
                visuals.make(self.root, shots=False, into=into)
        self.assertFalse(list(other.iterdir()))
        self.assertNotIn(visuals.START, self.doc.read_text())
