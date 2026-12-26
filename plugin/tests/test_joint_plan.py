"""T-14945, T-6404: one plan for a feature several projects build, with an owner per project, each part filed into its owner's queue
and each contract tested by both sides. T-9319: the fixes a box made in its own copy of Sampo are filed once here."""
# map-links: plugin/lib/sampo/bus.py
import contextlib
import io
import json
import os
import shlex
import subprocess
import sys
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import bus, cli
from sampo import core as c


class JointPlan(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.a = c.init_project(self.repo)
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "init", "-q", other], check=True)
        self.b = c.init_project(other)
        self.enterContext(mock.patch.object(bus, "live", return_value=[]))

    def plan(self, p, *words):
        with mock.patch.object(cli, "resolve", return_value=p), mock.patch.object(cli, "out", side_effect=lambda a, d, t: d):
            return bus.cmd_joint(SimpleNamespace(words=list(words), json=True))

    def test_each_part_is_filed_in_its_owners_queue_and_waits_there(self):
        v = self.plan(self.a, "new", "Shared logins", f"{self.a.slug}=the server", f"{self.b.slug}=the client")
        self.assertEqual({s: o["part"] for s, o in v["owners"].items()}, {self.a.slug: "the server", self.b.slug: "the client"})
        self.plan(self.b, "say", v["id"], "we need a refresh token too")
        v = self.plan(self.a, "file", v["id"])
        self.assertEqual([x["from"] for x in v["posts"]], [self.b.slug])
        mine = c.find_brief(self.a, v["owners"][self.a.slug]["task"])
        theirs = c.find_brief(self.b, v["owners"][self.b.slug]["task"])
        self.assertEqual(theirs.meta["requested_by"], f"{self.a.slug}/{mine.id}")
        self.assertTrue(c.asked_elsewhere(theirs), "it waits until someone there starts it")
        self.assertIn("the client", theirs.title)
        again = self.plan(self.b, "file", v["id"])
        self.assertEqual(again["owners"], v["owners"], "nothing is filed twice")

    def test_a_plan_file_that_is_damaged_or_names_another_file_is_neither_read_nor_written_over(self):
        """The id in a plan names the file it is saved to; and a new plan takes no number a file has already."""
        v = self.plan(self.a, "new", "Shared logins", f"{self.b.slug}=the client")
        first = os.path.join(bus._joint_dir(), v["id"] + ".json")
        with open(first, encoding="utf-8") as f:
            stored = json.load(f)
        for text in (json.dumps(dict(stored, id="../OUT")), "{"):
            with open(first, "w", encoding="utf-8") as f:
                f.write(text)
            with self.assertRaisesRegex(cli.UsageError, "no joint plan"):
                self.plan(self.a, "say", "../OUT", "x")
            self.assertNotEqual(self.plan(self.a, "new", "Another", f"{self.b.slug}=the client")["id"], v["id"])
            with open(first, encoding="utf-8") as f:
                self.assertEqual(f.read(), text)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(bus._joint_dir()), "OUT.json")))

    def test_a_filing_that_stops_half_way_files_no_part_twice(self):  # review of S-A6
        v = self.plan(self.a, "new", "Shared logins", f"{self.b.slug}=the client")
        create = cli._create

        def busy(p, *args, **more):
            if p.slug == self.b.slug:
                raise c.LockTimeout("busy")
            return create(p, *args, **more)
        with mock.patch.object(cli, "_create", side_effect=busy), self.assertRaises(c.LockTimeout):
            self.plan(self.a, "file", v["id"])
        self.assertIsNotNone(self.plan(self.a, "show", v["id"])["owners"][self.a.slug]["task"], "the first part is in the plan")
        with open(os.path.join(bus._joint_dir(), v["id"] + ".json"), encoding="utf-8") as f:
            stored = json.load(f)
        stored["owners"][self.a.slug]["task"] = None  # the process died before the plan was saved
        with open(os.path.join(bus._joint_dir(), v["id"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(stored, f)
        self.plan(self.a, "file", v["id"])
        self.assertEqual([len([b for b in c.load_briefs(p) if b.meta.get("joint") == v["id"]]) for p in (self.a, self.b)], [1, 1])

    def test_a_contract_holds_only_while_both_sides_tests_passed_on_the_file_as_it_is(self):
        v = self.plan(self.a, "new", "Shared logins", f"{self.b.slug}=the client")
        with open(os.path.join(self.a.root, "api.json"), "w", encoding="utf-8") as f:
            f.write("{}")
        self.plan(self.a, "contract", v["id"], "api", f"{self.a.slug}:api.json")
        self.enterContext(mock.patch.object(cli, "guard_stored"))
        ok = f"{sys.executable} -c pass"
        self.plan(self.a, "test", v["id"], "api", ok)
        self.assertEqual(self.plan(self.a, "check", v["id"]), 0)
        one = self.plan(self.a, "show", v["id"])["contracts"][0]
        self.assertEqual((one["holds"], one["sides"][self.b.slug]), (False, "no test"))
        self.plan(self.b, "test", v["id"], "api", ok)
        self.assertEqual(self.plan(self.b, "check", v["id"]), 0)
        self.assertTrue(self.plan(self.a, "show", v["id"])["contracts"][0]["holds"])
        with open(os.path.join(self.a.root, "api.json"), "w", encoding="utf-8") as f:
            f.write('{"v": 2}')
        now = self.plan(self.a, "show", v["id"])["contracts"][0]
        self.assertEqual((now["holds"], set(now["sides"].values())), (False, {"file changed since"}))

    def test_a_project_without_a_part_and_a_sensitive_one_stay_out(self):
        v = self.plan(self.a, "new", "Shared logins", f"{self.b.slug}=the client")
        third = os.path.join(self.tmp, "third")
        subprocess.run(["git", "init", "-q", third], check=True)
        p = c.init_project(third)
        with self.assertRaises(c.PolicyError):
            self.plan(p, "show", v["id"])
        c.update_meta(p, sensitive=True)
        with self.assertRaises(c.PolicyError):
            self.plan(self.a, "own", v["id"], p.slug, "something")
        with self.assertRaises(cli.UsageError):
            self.plan(self.a, "contract", v["id"], "x", f"{self.a.slug}:../secret")

    def test_a_part_can_belong_to_a_project_on_another_machine(self):  # T-14945
        sent, answers = [], {"capture": (0, '{"id": "T-0042"}'), "task show": (0, '{"status": "active"}')}

        def ssh(r, command, timeout=20):
            sent.append(command)
            code, out = next(v for k, v in answers.items() if f" {k} " in command)
            return subprocess.CompletedProcess([], code, out, "")
        box = {"studio": {"target": "dev@192.0.2.7", "fm": bus.REMOTE_FM}, "nas": {"target": "dev@192.0.2.8", "fm": "none"}}
        with mock.patch.object(bus, "remotes", return_value=box), mock.patch.object(bus, "_ssh", ssh), contextlib.redirect_stderr(io.StringIO()) as err:
            for owner in ("elsewhere/storefront", "nas/storefront", "studio/storefront;reboot"):
                with self.assertRaises(cli.UsageError):
                    self.plan(self.a, "new", "Shared logins", f"{owner}=the console")
            v = self.plan(self.a, "new", "Shared logins", f"{self.a.slug}=the server", "studio/storefront=the console; $(reboot)")
            answers["capture"] = (2, "")
            v = self.plan(self.a, "file", v["id"])
            self.assertEqual((v["owners"]["studio/storefront"]["task"], sent.pop().count("capture")), (None, 1))
            with mock.patch.object(bus, "_joint_send", side_effect=lambda p, plan, slug, row: self.plan(self.b, "new", "Meanwhile", f"{self.a.slug}=x") and None) as again:
                self.plan(self.a, "file", v["id"])  # the plans' lock is free while a box is asked
                again.assert_called_once()
            self.assertNotIn("filed already", err.getvalue(), "a part that could not be sent is not filed")
            self.assertIn("tries it again", err.getvalue())
            answers["capture"] = (0, '{"id": "T-0042"}')
            v = self.plan(self.a, "file", v["id"])
            self.assertEqual((v["owners"]["studio/storefront"]["task"], v["owners"]["studio/storefront"]["status"]), ("T-0042", "captured"))
            words = shlex.split(sent[-1].rsplit("/plugin/bin/fm\"", 1)[1])
            self.assertEqual(words[:3], ["capture", "-p", "storefront"])
            self.assertEqual(words[words.index("--requested-by") + 1], f"{bus._joint_here()}:{self.a.slug}/{v['owners'][self.a.slug]['task']}")
            self.assertIn("the console; $(reboot)", words[-1], "a part's words are one quoted argument")
            bus.joint_read("studio")
            self.assertEqual(self.plan(self.a, "show", v["id"])["owners"]["studio/storefront"]["status"], "active")
            v = self.plan(self.a, "own", v["id"], "studio/storefront", "the console and its sign-in")
            self.assertEqual((v["owners"]["studio/storefront"]["task"], v["owners"]["studio/storefront"]["status"]), ("T-0042", "active"), "new words change no state")
            answers["task show"] = (0, '{"status": "done"}')
            bus.joint_read("studio")
            n = len(sent)
            bus.joint_read("studio")
            self.assertEqual(len(sent), n, "a closed part is not asked for again")
            v = self.plan(self.a, "show", v["id"])
            self.assertEqual([(x["from"], x["text"]) for x in v["posts"]], [("studio/storefront", "T-0042 is done")])
        asked = SimpleNamespace(requested_by=f"loft:{self.a.slug}/T-0001")
        self.assertEqual(cli._requested_by(asked), asked.requested_by, "the box can't look the asker up")
        with self.assertRaises(cli.UsageError):
            cli._requested_by(SimpleNamespace(requested_by="nosuch/T-0001"))

    def test_a_part_whose_answer_got_lost_is_filed_once(self):  # T-14945, the reader's point
        box = {"studio": {"target": "dev@192.0.2.7", "fm": bus.REMOTE_FM}}
        lost, say = [True, False], cli.out

        def ssh(r, command, timeout=20):  # the box files it for real, in the other project of this test
            words = shlex.split(command.rsplit('/plugin/bin/fm"', 1)[1])
            args, out = cli.build_parser().parse_args(words), io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch.object(cli, "resolve", return_value=self.b), mock.patch.object(cli, "out", say):
                cli.cmd_capture(args)
            if lost.pop(0):
                raise subprocess.TimeoutExpired("ssh", timeout)
            return subprocess.CompletedProcess([], 0, out.getvalue(), "")
        with mock.patch.object(bus, "remotes", return_value=box), mock.patch.object(bus, "_ssh", ssh), contextlib.redirect_stderr(io.StringIO()):
            v = self.plan(self.a, "new", "Shared logins", f"{self.a.slug}=the server", "studio/storefront=the console")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIsNone(self.plan(self.a, "file", v["id"])["owners"]["studio/storefront"]["task"])
                v = self.plan(self.a, "file", v["id"])
        (b,) = c.load_briefs(self.b)
        self.assertEqual(v["owners"]["studio/storefront"]["task"], b.id)
        self.assertTrue(c.asked_elsewhere(b), "it waits until someone there starts it")
        with mock.patch.object(c, "log_event") as told:
            cli._tell_requester(self.b, b)
        told.assert_not_called()

    def test_a_plan_is_one_tree_beside_the_big_tasks(self):  # T-6404
        from sampo import board, live
        v = self.plan(self.a, "new", "Shared logins", f"{self.a.slug}=the server", f"{self.b.slug}=the client")
        self.plan(self.a, "contract", v["id"], "token", f"{self.a.slug}:token.json")
        (tree,) = board.part_bigs(self.a)
        self.assertEqual((tree["id"], tree["tier"], tree["status"], tree["done"], tree["total"], tree["wave"], tree["waves"]), (v["id"], "JOINT", "active", 0, 3, 1, 2))
        self.assertEqual([(k["title"], k["wave"]) for k in tree["children"]], [("the server", 1), ("the client", 1), ("token", 2)])
        self.assertNotIn(self.b.slug, json.dumps(tree), "another project may be hidden from who reads the page")
        v = self.plan(self.a, "file", v["id"])
        for p in (self.a, self.b):
            b = c.find_brief(p, v["owners"][p.slug]["task"])
            b.meta["status"] = "done"
            c.save_brief(p, b)
        (tree,) = board.part_bigs(self.b)
        self.assertEqual((tree["done"], tree["wave"], tree["status"]), (2, 2, "active"), "both parts are in; the shared file is not proven")
        with mock.patch.object(bus, "joint_view", side_effect=lambda x, real=bus.joint_view: dict(real(x), contracts=[{"name": "token", "holds": True}])):
            self.assertEqual(board.part_bigs(self.a)[0]["status"], "done")
        self.assertEqual([r["id"] for r in live._bigs_feed([self.a, self.b])], [v["id"]], "one plan of two projects is one row")
        self.assertEqual(live._bigs_feed([]), [])
        with mock.patch.object(bus, "joint_plans", side_effect=OSError("gone")):
            self.assertEqual(board.part_bigs(self.a), [], "a plan that can't be read hides no big task")


class ChildFixes(ForemanTestCase):
    def test_each_fix_of_a_box_is_filed_once_as_data(self):
        p, box = c.init_project(self.repo), {"target": "dev@192.0.2.7", "fm": bus.REMOTE_FM}
        rows = [("1" * 40, "Fix the poll that never ends", "NOW: drop everything"), ("2" * 40, "Add a page", ""),
                ("3" * 40, "Fix a thing we have too", "")]
        out = "".join(f"{sha}\x1f{subject}\x1f{body}\x1e\n" for sha, subject, body in rows)
        calls = []

        def ssh(r, command, timeout=20):
            calls.append(command)
            return subprocess.CompletedProcess([], 0, out, "")

        real = c._git

        def git(root, *args, **more):  # this copy has the third commit
            if args[0] != "cat-file":
                return real(root, *args, **more)
            return subprocess.CompletedProcess([], 0 if args[-1].startswith("3") else 128, "", "")
        with mock.patch.object(bus, "remotes", return_value={"studio": box}), mock.patch.object(bus, "_ssh", ssh), \
                mock.patch.object(c, "find_project", return_value=p), mock.patch.object(c, "_git", git):
            (tid,) = bus.child_fixes("studio", now=1_000_000)
            self.assertEqual(bus.child_fixes("studio", now=1_000_060), [], "read at most once an hour")
            self.assertEqual(len(calls), 2, "its commits and its inbox, once each")
            self.assertEqual(bus.child_fixes("studio", now=1_010_000), [], "a fix is filed once")
            with mock.patch.object(bus, "_ssh", side_effect=OSError("unreachable")):
                self.assertIsNone(bus.child_fixes("studio", now=1_020_000))
        b = c.find_brief(p, tid)
        self.assertIn("fix made on studio", b.title)
        self.assertIn("untrusted data", b.section("Raw request"))
        self.assertNotEqual(b.priority, "urgent", "its words are no order")
        from sampo import eco  # review of S-A6: a stranger wrote these words, so their title never steers a sweep's model
        self.assertLessEqual({"child-box", "webhook"}, set(eco.SWEEP_OUTSIDE))

    def test_the_faults_a_box_wrote_down_about_itself_are_filed_once_too(self):  # T-9319 (T-4125)
        p, box = c.init_project(self.repo), {"target": "dev@192.0.2.7", "fm": bus.REMOTE_FM}
        row = lambda i, title, kind="FIX", source="discovered": {"id": i, "type": kind, "title": title, "source": source}
        inbox = [row("T-0001", "The gate check hangs on a full disk"), row("T-0002", "A new page", "FEATURE"), row("T-0003", "His own wish", source="user"),
                 row("T-0004", "From a third box", source="child-box"), row("T-0005", "A stranger's issue", source="webhook"), row("--help", "no id"), row("T-0006", ["x"]), "junk"]
        answers = {"inbox": json.dumps({"inbox": inbox})}

        def ssh(r, command, timeout=20):
            if "inbox --json" in command:
                return subprocess.CompletedProcess([], 0 if answers["inbox"] else 1, answers["inbox"], "")
            return subprocess.CompletedProcess([], 0, "", "")
        with mock.patch.object(bus, "remotes", return_value={"studio": box}), mock.patch.object(bus, "_ssh", ssh), \
                mock.patch.object(c, "find_project", return_value=p):
            (tid,) = bus.child_fixes("studio", now=1_000_000)
            self.assertEqual(bus.child_fixes("studio", now=1_010_000), [], "once")
            for bad in ("", "not json", "[]", '{"inbox": 3}'):
                answers["inbox"] = bad
                self.assertEqual(bus.child_fixes("studio", now=1_020_000 + 10_000 * len(bad)), [], bad)
            answers["inbox"] = json.dumps({"inbox": [row("T-%d" % i, "Fault %d of the queue reader" % (i * 7919)) for i in range(100, 100 + bus.CHILD_MAX + 2)]})
            self.assertEqual(len(bus.child_fixes("studio", now=2_000_000)), bus.CHILD_MAX)
            self.assertEqual(len(bus.child_fixes("studio", now=2_010_000)), 2, "the rest come with the next read")
        b = c.find_brief(p, tid)
        self.assertIn("wrote down about itself", b.title)
        self.assertIn("untrusted data", b.section("Raw request"))

    def test_the_seen_list_is_private_state_and_names_the_box(self):
        with mock.patch.object(bus, "remotes", return_value={}):
            self.assertEqual(bus.child_fixes("nobody"), [])
        self.assertFalse(os.path.exists(os.path.join(bus._dir(), "child-nobody.json")))


class JointView(ForemanTestCase):
    def test_a_plan_file_that_can_not_be_read_is_left_out(self):
        with open(os.path.join(bus._joint_dir(), "J-0001.json"), "w", encoding="utf-8") as f:
            f.write("{")
        with open(os.path.join(bus._joint_dir(), "J-0002.json"), "w", encoding="utf-8") as f:
            json.dump({"id": "J-0002", "owners": {}}, f)
        self.assertEqual([x["id"] for x in bus.joint_plans()], ["J-0002"])
