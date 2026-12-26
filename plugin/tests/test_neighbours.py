"""B11: a declared link between two of the user's own projects that no longer holds becomes one task, by the hourly sweep."""
import json
import os
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import neighbours, outsideeyes

NOW = int(time.time())


class Neighbours(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.up = os.path.join(self.tmp, "upstream")
        self.write(self.up, "names.json", '{"name": "olm"}\n')
        self.write(self.repo, "uses.txt", "needs: ['olm@olm']\n")
        self.link = {"up": self.up, "down": self.repo, "kind": "text", "up_files": ["names.json"], "down_files": ["uses.txt"],
                     "words": [["olm@olm", '"name": "olm"']]}
        self.declare(self.link)

    def write(self, root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def declare(self, *links):
        self.write(c.state_dir(), neighbours.FILE, json.dumps(links))

    def sweep(self, hours):
        """What the pass at that hour files for the links (the other readers are quiet)."""
        quiet = dict.fromkeys(("repo", "state", "pages", "processes", "ci"), {})
        return outsideeyes.sweep(self.p, NOW + hours * 3601, given=quiet)["captured"]

    def test_a_name_the_other_project_dropped_is_one_task_that_names_both_files(self):
        self.assertEqual(self.sweep(0), [])
        self.write(self.up, "names.json", '{"name": "ask"}\n')
        (tid,) = self.sweep(1)
        text = c.find_brief(self.p, tid).section("Raw request")
        for word in ("uses.txt", "names.json", "upstream", "olm@olm"):
            self.assertIn(word, text)
        self.assertEqual(self.sweep(2), [], "said once")
        self.write(self.repo, "uses.txt", "needs: ['ask@ask']\n")
        self.assertEqual(neighbours.check(self.link), ("ok", ""))

    def test_a_copy_that_was_changed_or_fell_behind_is_broken_until_it_is_copied_again(self):
        source = ["import web", "ui()", "a = 1", "b = 2"]
        link = {"up": self.up, "down": self.repo, "kind": "copy", "up_files": ["source.py"], "down_files": ["copied/part.py"], "own": [1, 1]}
        copy = ["'''copied'''", *(x for x in source if x != "ui()")]
        self.write(self.up, "source.py", "\n".join(source))
        self.write(self.repo, "copied/part.py", "\n".join(copy))
        self.assertEqual(neighbours.check(link), ("ok", ""))
        self.write(self.repo, "copied/part.py", "\n".join([*copy, "fixed()"]))
        state, why = neighbours.check(link)
        self.assertEqual(state, "broken")
        self.assertIn("copied/part.py has 1 line(s) that source.py lacks", why)
        self.write(self.up, "source.py", "\n".join([*source, "fixed()"]))
        self.assertEqual(neighbours.check(link), ("ok", ""), "the fix went back to where it belongs")
        self.write(self.up, "source.py", "\n".join([*source, "fixed()", "c = 3"]))
        self.assertIn("its copy copied/part.py lacks", neighbours.check(link)[1])

    def test_what_cannot_be_read_is_unknown_and_files_nothing(self):
        gone = dict(self.link, up=os.path.join(self.tmp, "moved-away"))
        self.declare(gone, dict(self.link, kind="new"), dict(self.link, up_files=["../secret"]), {"up": self.up, "down": self.repo}, "x", {})
        self.assertEqual(neighbours.of(self.p), {"links": 4, "unknown": 4, "broken": []})
        self.assertEqual(self.sweep(0), [])
        self.write(c.state_dir(), neighbours.FILE, "{")
        self.assertEqual(neighbours.of(self.p)["links"], 0)

    def test_a_link_counts_at_both_ends_and_a_sensitive_project_is_never_named(self):
        self.write(self.up, "names.json", "{}\n")
        self.fm("init", cwd=self.up)
        other = c.find_project(self.up, create=False)
        self.assertEqual(neighbours.of(other)["broken"][0]["with"], os.path.basename(self.repo))
        self.assertEqual(len(neighbours.of(self.p)["broken"]), 1)
        c.update_meta(other, sensitive=True)
        self.assertEqual(neighbours.of(self.p), {"links": 0, "unknown": 0, "broken": []})

    def test_a_project_without_a_link_reads_no_other_project(self):
        self.declare(dict(self.link, down=os.path.join(self.tmp, "third")))
        self.assertEqual(neighbours.of(self.p)["links"], 0)
