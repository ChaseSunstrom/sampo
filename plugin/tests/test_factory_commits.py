"""T-10618: a machine's agent sends the commits of its lanes with their diffs, and a change's page shows them."""
import json
import os
import time
from unittest import mock

from helpers import ForemanTestCase, busy_factor, git_repo
from test_factory_web import HubCase

from sampo import core
from sampo.factory import commits
from sampo.factory.machines import Machines

SHAS = ["%x" % i * 40 for i in range(1, 6)]
DIFF = "--- a/shop.py\n+++ b/shop.py\n@@ -1 +1 @@\n-open = 9\n+open = 8\n"


class OnTheHub(HubCase):
    def setUp(self):
        super().setUp()
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(self.acme), "box")
        self.mid, self.token = got["machine_id"], got["token"]
        for head in SHAS[:2]:
            self.report(head)

    def report(self, head):
        Machines(self.store).report(self.token, self.mid, {"sessions": [], "trains": [], "tasks": {}, "lanes": [
            {"task": "T-7", "title": "Opening hours", "project": "shop", "stage": "building", "head": head}]})

    def send(self, token=None, mid=None, **over):
        body = dict({"lane": "T-7", "sha": SHAS[1], "subject": "Open an hour earlier", "diff": DIFF}, **over)
        return self.call("POST", "/api/v1/machines/%s/commits" % (mid or self.mid), token=token or self.token, body=body)[0]

    def page(self, kind, ident):
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/changes/%s/%s" % (self.acme, kind, ident), token=self.acme_token)
        self.assertEqual(status, 200, raw)
        return self.json_of(raw)["change"]

    def test_a_lanes_page_shows_its_commit_once_with_its_diff(self):
        self.assertEqual([c["sha"] for c in self.page("lane", "T-7")["commits"]], [SHAS[1]], "the report said that the tip moved")
        self.assertEqual(self.send(), 200)
        self.report(SHAS[2])  # a later move without a diff hides nothing
        got = self.page("lane", "T-7")["commits"]
        self.assertEqual(sorted(c["sha"] for c in got), sorted(SHAS[1:3]))
        mine = next(c for c in got if c["sha"] == SHAS[1])
        self.assertEqual((mine["subject"], mine["diff"]), ("Open an hour earlier", DIFF))

    def test_only_a_machine_and_only_for_a_lane_it_reported(self):
        self.assertEqual(self.send(token=self.acme_token), 401)
        self.assertEqual(self.send(mid="other"), 403)
        self.assertEqual(self.send(lane="T-8"), 404)
        for bad in ({"sha": "abc"}, {"sha": None}, {"diff": 5}, {"subject": ["x"]}):
            with self.subTest(bad=bad):
                self.assertEqual(self.send(**bad), 400)
        with mock.patch.object(commits, "PER_HOUR", 2):
            self.assertEqual([self.send(sha=s) for s in SHAS[2:4]], [200, 429], "the report's own event counts")

    def notes(self, *notes, token=None, mid=None, lane="T-7"):
        body = {"lane": lane, "notes": [dict(zip(commits.NOTE_KEYS, n)) for n in notes]}
        return self.call("POST", "/api/v1/machines/%s/notes" % (mid or self.mid), token=token or self.token, body=body)[0]

    def test_what_the_checks_and_reviews_said_is_on_the_lanes_page(self):
        self.assertEqual(self.notes(("test", "step 1: the shop opens", "pass"), ("finding", "edge: midnight is not a day", "open")), 200)
        self.assertEqual(self.notes(("finding", "edge: midnight is not a day", "pass")), 200)
        self.assertEqual([(n["note"], n["text"], n["result"]) for n in self.page("lane", "T-7")["notes"]],
                         [("test", "step 1: the shop opens", "pass"), ("finding", "edge: midnight is not a day", "pass")], "a fixed finding is not open beside itself")
        self.assertEqual(self.notes(("test", "x", "pass"), token=self.acme_token), 401)
        self.assertEqual(self.notes(("test", "x", "pass"), mid="other"), 403)
        self.assertEqual(self.notes(("test", "x", "pass"), lane="T-8"), 404)
        for bad in ((), (("note", "x", "pass"),), (("test", "x", "green"),), (("test", ["x"], "pass"),), (("test", " ", "pass"),), [("test", "x", "pass")] * 41):
            with self.subTest(bad=bad):
                self.assertEqual(self.notes(*bad), 400)
        with mock.patch.object(commits, "NOTES_PER_HOUR", 3):
            self.assertEqual(self.notes(("test", "one more", "pass")), 429)

    def test_a_long_diff_in_any_script_fits_an_event(self):
        self.assertEqual(self.send(diff="+" + "\u4e2d" * 100_000, subject="\u4e2d" * 5000), 200)
        self.assertTrue(self.page("commit", SHAS[1])["commits"][0]["diff"].startswith("+\u4e2d"))


class OnTheMachine(ForemanTestCase):
    def setUp(self):
        super().setUp()
        os.makedirs(core.state_dir(), exist_ok=True)
        self.root = git_repo(self.tmp, "shop")
        self.first = self.commit("shop.py", "open = 9\n", "First")
        self.enterContext(mock.patch.object(core, "all_projects", return_value=[(mock.Mock(slug="shop", root=self.root, dir=self.tmp), {})]))
        self.posts, self.refuse = [], None
        self.share({"diffs": True})

    def share(self, said):
        with open(commits._state(commits.SHARE_NAME), "w", encoding="utf-8") as f:
            json.dump(said, f)

    def commit(self, name, text, subject):
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as f:
            f.write(text)
        core._git(self.root, "add", "-A", fail=None)
        core._git(self.root, "-c", "user.name=t", "-c", "user.email=t@t.test", "commit", "-qm", subject, fail=None)
        return core._git(self.root, "rev-parse", "HEAD", fresh=True).strip()

    def tick(self, head, base="http://127.0.0.1:8080", project="shop"):
        test = self

        class Client:
            def post(self, path, body):
                if test.refuse:
                    raise test.refuse
                test.posts.append((path, body))
        client = Client()
        client.base = base
        commits.agent_tick(client, {"machine_id": "m1", "lanes": [{"task": "T-7", "project": project, "head": head}]})

    def test_each_new_commit_goes_once_with_its_diff(self):
        self.tick(self.first)
        self.assertEqual(self.posts, [], "a lane seen for the first time is only noted")
        second = self.commit("shop.py", "open = 8\n", "Open earlier")
        third = self.commit("key.py", 'token = "ghp_%s"\n' % ("a1B2" * 9), "A key by mistake")
        self.refuse = OSError("the hub is away")
        self.tick(third)
        self.refuse = None
        for _ in range(2):
            self.tick(third)
        self.assertEqual([(p, b["lane"], b["sha"], b["subject"]) for p, b in self.posts],
                         [("/api/v1/machines/m1/commits", "T-7", second, "Open earlier"), ("/api/v1/machines/m1/commits", "T-7", third, "A key by mistake")])
        self.assertIn("-open = 9\n+open = 8", self.posts[0][1]["diff"])
        self.assertNotIn("a1B2a1B2", self.posts[1][1]["diff"], "a secret is masked before it leaves")

    def test_no_hub_gets_code_until_the_owner_says_so(self):
        """Review of S-A2: an address on this machine may be a tunnel, or a hub that serves others through a proxy."""
        self.tick(self.first)
        os.remove(commits._state(commits.SHARE_NAME))
        head = self.commit("shop.py", "open = 8\n", "Open earlier")
        for base in ("https://factory.example.test", "http://127.0.0.1:8080", "http://localhost:8080"):
            with self.subTest(base=base):
                self.tick(head, base=base)
                self.assertEqual(self.posts, [])
        self.share({"diffs": True})
        self.tick(head)
        self.assertEqual(len(self.posts), 1)
        self.share({"diffs": False})
        self.tick(self.commit("shop.py", "open = 7\n", "Earlier still"))
        self.assertEqual(len(self.posts), 1, "nor once it is off")

    def test_what_was_checked_and_found_goes_once_and_a_fixed_finding_is_told(self):
        from sampo import lanes
        brief = os.path.join(self.tmp, "T-7.md")
        lines, found = ["- (step 1) `make test` \u2192 \u2717 exit 1 \u00b7 2 failed (2026-12-22T10:00:00Z)"], [{"lens": "edge", "text": "midnight is not a day"}]
        b, audits = mock.Mock(path=brief), []
        b.audits.side_effect = lambda: list(audits)
        b.evidence.side_effect = lambda: list(lines)

        def touch(at):
            with open(brief, "w") as f:
                f.write("x")
            os.utime(brief, (at, at))
        sent = lambda: [[(n["note"], n["text"][:37], n["result"]) for n in body["notes"]] for path, body in self.posts if path.endswith("/m1/notes")]
        touch(1000)
        with mock.patch.object(core, "find_brief", return_value=b), mock.patch.object(core, "_task_paths", return_value={"T-7": brief}), mock.patch.object(lanes, "fixes_for", side_effect=lambda p, b: {"findings": list(found)}):
            for _ in range(2):
                self.tick(self.first)
            self.assertEqual(sent(), [[("test", "step 1: `make test` \u2192 \u2717 exit 1 \u00b7 2 fa", "fail"), ("finding", "edge: midnight is not a day", "open")]])
            found.clear()
            lines.append("- (audit edge) `%s` (2026-12-22T11:00:00Z)" % ("ghp_" + "a1B2" * 9))
            self.refuse = OSError("the hub is away")
            touch(2000)
            self.tick(self.first)
            self.refuse = None
            self.tick(self.first)
            self.assertEqual([n[::2] for n in sent()[1]], [("evidence", "pass")], "the builder's return alone does not say that it was fixed")
            audits.append(("edge", core.iso(time.time() + 60 * busy_factor()), None))
            touch(2500)
            self.tick(self.first)
            self.assertEqual(sent()[2], [("finding", "edge: midnight is not a day", "pass")])
            self.assertNotIn("a1B2a1B2", json.dumps(self.posts), "a secret is masked before it leaves")
            self.share({"diffs": False})
            lines.append("- (step 2) `make` \u2192 exit 0 (2026-12-22T12:00:00Z)")
            touch(3000)
            self.tick(self.first)
            self.assertEqual(len(sent()), 3, "what a review says of the code leaves only with the owner's word, as the diffs do")

    def test_a_refusal_for_good_is_not_sent_again(self):
        self.tick(self.first)
        head = self.commit("shop.py", "open = 8\n", "Open earlier")
        self.refuse = OSError("no such route")
        self.refuse.status = 404
        self.tick(head)
        self.refuse = None
        self.tick(head)
        self.assertEqual(self.posts, [])
