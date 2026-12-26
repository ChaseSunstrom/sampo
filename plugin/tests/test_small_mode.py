"""T-4028 (catch-it-earlier for T-3974): small-model mode came from a profile's "small" key or --small, and a resumed run
must stay small in both cases. The T-2878 tests drove small mode only through --small on a fresh run; nothing resumed
one or set small in a profile, so a resume that dropped the key went unseen."""
import json
import os

from test_code import CLOSE, PLAN, CodeCase, call, journal_text, plan

FIX_EDIT = call("edit", file="calc.py", old="a - b", new="a + b")
DONE = call("done", summary="fixed")
LOOK = call("done", summary="calc.add subtracts (calc.py:2): a - b should be a + b")  # small mode looks before it plans


class ProfileResume(CodeCase):
    def set_profile(self, name="fake", **keys):
        path = os.path.join(self.home, "models.json")
        with open(path, encoding="utf-8") as fh:
            conf = json.load(fh)
        conf["profiles"][name].update(keys)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(conf, fh)

    def journal_path(self):
        return os.path.join(os.path.dirname(os.path.dirname(self.task()["path"])), "code", "T-0001.jsonl")

    def start_record(self):
        return json.loads(journal_text(self).splitlines()[0])

    def test_profile_resume_keeps_small_from_the_profile_and_the_journal(self):
        self.serve("openai", LOOK, plan(PLAN), call("read", path="calc.py"), call("read", path="calc.py"))
        self.set_profile(small=True)
        r = self.code("fix add", "--model", "fake", "--max-steps", "2", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIs(self.start_record()["options"]["small"], True, "the profile's small reaches the journal")
        self.serve("openai", FIX_EDIT, DONE, CLOSE)
        r = self.code("--resume", check=False)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        self.assertIs(self.start_record()["options"]["small"], True, "a resume stays small")

    def test_profile_resume_stays_small_when_the_journal_predates_the_key(self):
        self.serve("openai", LOOK, plan(PLAN), call("read", path="calc.py"), call("read", path="calc.py"))
        self.set_profile(small=True)
        r = self.code("fix add", "--model", "fake", "--max-steps", "2", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        with open(self.journal_path(), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        start = json.loads(lines[0])
        del start["options"]["small"]  # a journal written before the option was kept
        with open(self.journal_path(), "w", encoding="utf-8") as fh:
            fh.write("\n".join([json.dumps(start)] + lines[1:]) + "\n")
        self.serve("openai", FIX_EDIT, DONE, CLOSE)
        r = self.code("--resume", check=False)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        self.assertIn("a + b", self.calc())
