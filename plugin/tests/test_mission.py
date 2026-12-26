"""fm mission (T-0375): Foreman composes the mission and the brainstorm seeds for an open-ended request itself, for any
project: the user's own words, the open work, the surfaces it finds and the pillars a complete pass covers."""
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase, read_text


class Mission(ForemanTestCase):
    def files(self, names):
        for name, text in names.items():
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "files"], check=True)

    def test_mission_composes_pack_pillars_and_lenses(self):
        # the user asked twice for a hand-written JARVIS prompt; Foreman now writes it from the project itself
        self.files({"README.md": "# Jarvis\nA home assistant that runs on my server, phone and car.\n",
                    "web/src/App.svelte": "<main/>\n", "android/app/src/main/AndroidManifest.xml": "<manifest/>\n",
                    "server/requirements.txt": "anthropic\nfastapi\n", "Dockerfile": "FROM python\n"})
        self.fm("init")
        self.fm("capture", "make the car voice reliable")
        res = json.loads(self.fm("mission", "--request", "super improve jarvis, everything", "--json").stdout)
        text = read_text(res["path"])
        for part in ("super improve jarvis, everything", "make the car voice reliable", "A home assistant"):
            self.assertIn(part, text)
        self.assertTrue({"web UI", "mobile app", "server", "AI and agents"} <= set(res["surfaces"]), res["surfaces"])
        for lens in ("capability map", "approaches", "beautiful UI and motion", "every device and surface",
                     "agents of agents", "privacy and local-first"):
            self.assertIn(lens, res["lenses"])
            self.assertIn(f"--lens '{lens}'", res["ideas"])
        self.assertIn(res["pack"], res["ideas"])
        self.assertTrue(os.path.isfile(res["pack"]))
        for pillar in ("Capability map", "every idea", "screenshot", "real path", "repo sweep", "comes back dry",
                       "builder lanes"):
            self.assertIn(pillar.lower(), text.lower())

    def test_a_cli_project_gets_no_ui_lenses(self):
        self.files({"README.md": "# tool\nA command-line tool.\n", "src/main.rs": "fn main() {}\n",
                    "Cargo.toml": "[package]\nname = \"tool\"\n", "docs/index.html": "<p/>\n",
                    "server/Main.kt": "fun main() {}\n"})  # docs pages and server Kotlin aren't apps
        self.fm("init")
        res = json.loads(self.fm("mission", "--json").stdout)
        self.assertNotIn("beautiful UI and motion", res["lenses"])
        self.assertNotIn("every device and surface", res["lenses"])
        self.assertIn("capability map", res["lenses"])
        self.assertFalse({"web UI", "mobile app"} & set(res["surfaces"]), res["surfaces"])

    def test_mission_and_pack_carry_each_unreversed_steer_in_standing_rules(self):
        # T-2160: a mission brainstorm sees the user's standing rules, not only the cold read
        self.files({"README.md": "# P\nA tool.\n"})
        self.fm("init")
        haiku = self.user_steer("Testing cadence: Haiku is smoke only")  # T-4845: a steer counts when it quotes a prompt
        self.fm("decide", "Testing cadence: Haiku is smoke only", "--cites", haiku.replace("user steer", "the user's steer"))
        self.fm("decide", "Provisional selection until the exam", "--cites",
                self.user_steer("Provisional selection until the exam"))
        # T-4917: a later steer settles a rule only when the user's own quoted words name it
        self.fm("decide", "Selection is final", "--cites", self.user_steer("The provisional selection is over, it is final now", "2026-11-01"),
                "--reverses", "Provisional selection")
        self.fm("decide", "session undo", "--reverses", "Haiku is smoke")
        self.fm("decide", "a plain decision")
        res = json.loads(self.fm("mission", "--json").stdout)
        for text in (read_text(res["path"]), read_text(res["pack"]), res["mission"]):
            rules = text.split("## The user's standing rules (steers)", 1)[1].split("\n## ", 1)[0]
            self.assertIn("Haiku is smoke only", rules)
            self.assertNotIn("Provisional selection until", rules)
            self.assertNotIn("session undo", rules)
            self.assertNotIn("a plain decision", rules)

    def _capture_friction(self, words):
        """T-7819: capture a complaint the way the UserPromptSubmit hook does, in-process, so the mission subprocess
        (same FOREMAN_HOME and repo) reads the friction-marked brief back from the shared task folder."""
        from sampo import cli, core as c
        return cli.capture_friction(c.find_project(self.repo), words)

    def test_a_captured_friction_reaches_the_pack(self):
        # T-7819: the user's complaint with lanes reaches the pack and the mission, in their own words
        self.files({"README.md": "# P\nA tool.\n"})
        self.fm("init")
        area, _tid, _ = self._capture_friction(
            "why can't the 60+ lanes just merge and fix everything so we can keep going")
        self.assertEqual(area, "lanes")
        res = json.loads(self.fm("mission", "--request", "super improve", "--json").stdout)
        pack, mission = read_text(res["pack"]), read_text(res["path"])
        self.assertIn("## The user's friction", pack)
        for text in (pack, mission):
            self.assertIn("lanes", text)   # the area is named
            self.assertIn("merge", text)   # the user's own words survive into both artefacts

    def test_the_mission_names_the_friction_area(self):
        # T-7819: a captured complaint becomes a pillar that lands as it goes, naming the area it complains of
        self.files({"README.md": "# P\nA tool.\n"})
        self.fm("init")
        area, _tid, _ = self._capture_friction("the guard keeps blocking my edits, it's confusing")
        self.assertEqual(area, "the guard")
        res = json.loads(self.fm("mission", "--request", "super improve", "--json").stdout)
        pillars = read_text(res["path"]).split("## Pillars", 1)[1].split("## Brainstorm seeds", 1)[0]
        self.assertIn("the guard", pillars)

    def test_the_mission_asks_whether_a_thin_catalog_should_hold_more(self):
        # T-3315: "there's only 26 tower ideas, how come there's not more?", asked of any project's own collections
        names = {f"guide/{n}.md": f"# {n}\n\n" + "- one\n" * k for n, k in {"api": 20, "ui": 24, "ops": 18, "tower": 5}.items()}
        names.update({f"books/{n}/{i}.md": "text\n" for n, k in {"build": 7, "review": 9, "debug": 6, "design": 1}.items()
                      for i in range(k)})
        self.files(names)
        res = json.loads(self.fm("mission", "--request", "super improve", "--json").stdout)
        for text in (read_text(res["pack"]), res["mission"]):
            self.assertIn("guide: 4 .md lists, usually 20 items; thin: tower.md 5", text)
            self.assertIn("books: 4 folders of .md files, usually 7 items; thin: design 1", text)
        self.assertIn("Question the project's own framework", res["mission"])
        self.assertIn("Start with the 2 listed as thin", res["mission"])
        os.remove(os.path.join(self.repo, "guide", "tower.md"))
        os.remove(os.path.join(self.repo, "books", "design", "0.md"))
        self.files({"books/build/7.md": "text\n"})
        self.assertNotIn("Thin beside their siblings", json.loads(self.fm("mission", "--json").stdout)["mission"])

    def test_a_repo_git_cannot_list_is_refused_not_called_even(self):
        from sampo import core, mission
        with mock.patch.object(core, "_git", return_value=None), self.assertRaisesRegex(core.PolicyError, "could not list"):
            mission.catalogs(self.repo)

    def test_no_friction_changes_nothing(self):
        # T-7819: with no complaint captured the pack has no friction block, and pillars() with empty friction is untouched
        self.files({"README.md": "# P\nA tool.\n"})
        self.fm("init")
        self.fm("capture", "a plain request with no complaint in it")
        res = json.loads(self.fm("mission", "--json").stdout)
        self.assertNotIn("## The user's friction", read_text(res["pack"]))
        from sampo import mission
        found = ["web UI"]
        self.assertEqual(mission.pillars(found), mission.pillars(found, friction=()))
        two = mission.pillars(found, friction=[("lanes", "t", "why can't the lanes merge"),
                                               ("the guard", "t", "the guard blocks my edits")])
        self.assertEqual(len(two), len(mission.pillars(found)) + 2)  # one pillar per area
        joined = " ".join(two)
        self.assertIn("lanes", joined)
        self.assertIn("the guard", joined)
