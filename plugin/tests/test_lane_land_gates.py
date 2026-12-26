"""T-13992: the lane land and review gates refuse each planted bypass. An id set swapped between the lead's hold and the land
lands only the ids held; a lane whose tip moved after the read is left out; a diff the batch cut is never merged past
review; `sampo task set -p` from inside a lane is refused; and an accept allowlist fails closed (an unknown category, or a
user-only one, is refused and nothing is written)."""
# map-links: plugin/lib/sampo/lanedrive.py, plugin/lib/sampo/fastmerge.py, plugin/lib/sampo/cli.py
import contextlib
import io
import os
import subprocess
import types
from types import SimpleNamespace
from unittest import mock

from test_lane_land import LandCase, OLD

import fmguard
from sampo import cli
from sampo import core as c
from sampo import fastmerge
from sampo import hitl
from sampo import lanedrive
from sampo import train


class LandGates(LandCase):
    def proj(self):
        return c.find_project(self.repo)

    def args(self, land=None, why="read: no findings"):
        """The namespace sampo lane drive [--land IDS --why READ] parses to (cmd_lane hands it to lanedrive.cmd)."""
        return types.SimpleNamespace(action="drive", land=land, why=why, json=False, id=None)

    def drive(self):
        """sampo lane drive, in-process: the batch is printed and recorded for the lead."""
        out = io.StringIO()
        with self.in_project(), contextlib.redirect_stdout(out):
            lanedrive.cmd(self.proj(), self.args(), self.repo)
        return out.getvalue()

    def test_the_id_set_the_hold_saw_is_the_one_that_lands(self):  # T-13992: id set swapped between approval and land
        a = self.lane(1, "a.txt", when=OLD)
        b = self.lane(2, "b.txt", when=OLD)
        for t in (a, b):
            self.returned(t)
        self.fm("lane", "mode", "lead")
        self.drive()
        args = self.args(land=[a])

        def hold_then_swap(*_a, **_k):
            args.land.append(b)  # between the hold's approval and the land, the list the land reads grows
            return None  # no hold: the verb goes on

        landed = []

        def fake(p, ids, why, main=None, past_review=False, skip_judge=False, printed=None, **kw):
            landed.extend(ids)
            return {"merged": list(ids), "refused": {}, "forgiven": [], "judged": {}}

        with self.in_project(), mock.patch.object(hitl, "stage_hold", side_effect=hold_then_swap), \
                mock.patch.object(fastmerge, "merge_now", side_effect=fake), contextlib.redirect_stdout(io.StringIO()):
            lanedrive.cmd(self.proj(), args, self.repo)
        self.assertEqual(landed, [a], "only the lane the hold approved lands")
        self.assertIsNone(c.find_brief(self.proj(), b).meta.get("lead_audit"), "the unapproved lane gets no lead audit")

    def test_a_tip_moved_after_the_read_is_left_out(self):  # T-13992: tip swapped after review
        a = self.lane(1, "a.txt", when=OLD)
        self.returned(a)
        p = self.proj()
        old = train._lane_tip(self.repo, c.find_brief(p, a))
        path = os.path.join(self.tmp, "lane1")
        with open(os.path.join(path, "later.txt"), "w") as f:
            f.write("a commit the lead never read\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "later"], check=True)
        with self.in_project():
            ok, refused = fastmerge._resolve(p, self.repo, lanedrive._trunk(self.repo), [a], printed={a: old})
        self.assertIn(a, refused, "a tip the lead did not read is left out, named")
        self.assertEqual([b.id for b, _ in ok], [])

    def test_a_truncated_diff_is_never_merged_past_review(self):  # T-13992: truncated diff
        big = "".join(f"line {i}\n" for i in range(4000))
        whole = self.lane(1, "a.txt", when=OLD)
        cut = self.lane(2, "big.txt", text=big, when=OLD)
        for t in (whole, cut):
            self.returned(t)
        self.fm("lane", "mode", "lead")
        self.assertIn("diff cut", self.drive(), "the batch cuts the big diff")
        calls = []

        def fake(p, ids, why, main=None, past_review=False, skip_judge=False, printed=None, **kw):
            calls.append((list(ids), past_review))
            return {"merged": list(ids), "refused": {}, "forgiven": [], "judged": {}}

        with self.in_project(), mock.patch.object(fastmerge, "merge_now", side_effect=fake), \
                contextlib.redirect_stdout(io.StringIO()):
            lanedrive.cmd(self.proj(), self.args(land=[whole, cut]), self.repo)
        self.assertEqual(calls, [([whole], True)], "the cut lane is not merged; the whole one is, past review")

    def test_a_dangling_alternates_link_refuses_the_land(self):  # T-13992: unreadable alternate refuses the land
        a = self.lane(1, "a.txt", when=OLD)
        self.returned(a)
        p = self.proj()
        alt = subprocess.run(["git", "-C", self.repo, "rev-parse", "--git-path", "objects/info/alternates"],
                             capture_output=True, text=True, check=True).stdout.strip()
        alt = os.path.join(self.repo, alt) if not os.path.isabs(alt) else alt
        os.makedirs(os.path.dirname(alt), exist_ok=True)
        os.symlink(os.path.join(self.tmp, "gone", "objects"), alt)  # a link to a store that is not there
        self.addCleanup(lambda: os.path.lexists(alt) and os.remove(alt))
        with self.in_project():
            ok, refused = fastmerge._resolve(p, self.repo, lanedrive._trunk(self.repo), [a])
        self.assertEqual(ok, [], "a store whose alternates can't be read lands nothing")
        self.assertIn("alternates", refused.get(a, ""), "the refusal names the alternates file")

    def test_an_alternates_file_naming_a_store_that_is_gone_refuses_the_land(self):  # T-13992: the store, not the file
        a = self.lane(1, "a.txt", when=OLD)
        self.returned(a)
        p = self.proj()
        alt = subprocess.run(["git", "-C", self.repo, "rev-parse", "--git-path", "objects/info/alternates"],
                             capture_output=True, text=True, check=True).stdout.strip()
        alt = os.path.join(self.repo, alt) if not os.path.isabs(alt) else alt
        os.makedirs(os.path.dirname(alt), exist_ok=True)
        with open(alt, "w") as f:
            f.write(os.path.join(self.tmp, "gone", "objects") + "\n")  # a readable file naming a store that is not there
        self.addCleanup(lambda: os.path.lexists(alt) and os.remove(alt))
        with self.in_project():
            ok, refused = fastmerge._resolve(p, self.repo, lanedrive._trunk(self.repo), [a])
        self.assertEqual(ok, [], "a store it borrows that can't be read lands nothing")
        self.assertIn("can't be read", refused.get(a, ""))

    def test_an_unreadable_alternates_file_refuses_the_land(self):  # T-13992
        if os.geteuid() == 0:
            self.skipTest("root reads any file, so the file is readable here")
        a = self.lane(1, "a.txt", when=OLD)
        self.returned(a)
        p = self.proj()
        alt = subprocess.run(["git", "-C", self.repo, "rev-parse", "--git-path", "objects/info/alternates"],
                             capture_output=True, text=True, check=True).stdout.strip()
        alt = os.path.join(self.repo, alt) if not os.path.isabs(alt) else alt
        os.makedirs(os.path.dirname(alt), exist_ok=True)
        with open(alt, "w") as f:
            f.write(os.path.join(self.tmp, "other", "objects") + "\n")
        os.chmod(alt, 0o000)
        self.addCleanup(lambda: os.path.lexists(alt) and (os.chmod(alt, 0o600), os.remove(alt)))
        with self.in_project():
            ok, refused = fastmerge._resolve(p, self.repo, lanedrive._trunk(self.repo), [a])
        self.assertEqual(ok, [], "an alternates file that can't be read lands nothing")
        self.assertIn("alternates", refused.get(a, ""))

    def test_a_pending_changes_request_is_not_passed_by_past_review(self):  # T-13992: an accepted tip, changes asked
        b = SimpleNamespace(id="T-1", type="FEATURE", meta={"accepted_tip": "a" * 40, "changes_asked": "lane-pilot"})
        why = fastmerge._review_pass(b, "a" * 40, "HEAD", self.repo, fastmerge._g())
        self.assertIn("changes_asked", why, "the pending ask holds the accepted tip past the review")

    def test_task_set_allow_fails_closed(self):  # T-13992: characterization: the existing accept allowlist, pinned (passes before too)
        p = self.proj()
        with self.assertRaises(cli.UsageError):
            cli.task_set(p, SimpleNamespace(allow=["no-such-category"], assignments=[], id="T-1"))
        for cat in sorted(fmguard.USER_ONLY):
            with self.assertRaises(c.PolicyError, msg=f"{cat} is granted only by the user"):
                cli.task_set(p, SimpleNamespace(allow=[cat], assignments=[], id="T-1"))
