"""bench/smith_repo.py: the loop that lets a local model change a full-size repository through tool calls."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT / "plugin" / "lib")]
import smith_native as native  # noqa: E402
import smith_repo as repo  # noqa: E402


def call(name, **fields):
    return dict(name=name, arguments=json.dumps(fields))


class Change(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name) / "repo"
        self.work.mkdir()
        self.tree = repo.Folder(self.work)
        (self.work / "a.py").write_text("def one():\n    return 1\n\n\ndef two():\n    return 1\n")

    def test_edit_replaces_the_one_place_and_keeps_the_mode(self):
        os.chmod(self.work / "a.py", 0o755)
        self.assertEqual(repo.change(self.tree, "/repo/a.py", old="def two():\n    return 1", new="def two():\n    return 2"), "Changed a.py")
        self.assertIn("def one():\n    return 1\n\n\ndef two():\n    return 2\n", (self.work / "a.py").read_text())
        self.assertEqual((self.work / "a.py").stat().st_mode & 0o777, 0o755)

    def test_a_refused_edit_says_why_and_changes_nothing(self):
        before = (self.work / "a.py").read_text()
        for path, old, new, why in (("a.py", "    return 1", "    return 3", "more than once"), ("a.py", "    return 9", "x", "is not in the file"),
                                    ("a.py", "def two():", "def two(:", "would not parse"), ("b.py", "x", "y", "there is no file"),
                                    ("a.py", " ", "y", "old text is empty"), ("../x.py", "x", "y", "not a file of the repository")):
            self.assertIn(why, repo.change(self.tree, path, old=old, new=new))
        self.assertIn("not a file", repo.change(self.tree, ".git/config", content="x"))
        self.assertEqual((self.work / "a.py").read_text(), before)

    def test_write_makes_folders_and_a_broken_call_is_told(self):
        self.assertEqual(repo.use(self.tree, call("write", path="new/b.txt", content="hi\n")), "Changed new/b.txt")
        self.assertEqual((self.work / "new/b.txt").read_text(), "hi\n")
        for bad in (call("edit", path="a.py"), dict(name="bash", arguments="{"), dict(name="bash", arguments="[]")):
            self.assertIn("could not be read", repo.use(self.tree, bad))
        self.assertIn("no tool 'python'", repo.use(self.tree, call("python")))


class Loop(unittest.TestCase):
    def play(self, answers):
        """Runs the loop with canned answers: {reply, calls}. Gives how it ended, and the conversation at each question."""
        asked, events = [], []

        def ask(messages, seconds, **options):
            asked.append(json.loads(json.dumps(messages)))
            return dict(dict(reply="", input_tokens=1, output_tokens=1), **answers.pop(0))
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()
            end = repo.solve("The goal", repo.Folder(work, lambda work, command: f"ran {command}\n[exit 0]"), ask, events.append, clock=lambda: 0)
            self.left = sorted(p.name for p in work.iterdir())
            self.assertFalse((Path(folder) / "probe").exists())
        return end, asked, events

    def test_tool_results_answer_their_calls_and_a_fresh_context_tries_the_change_before_the_end(self):
        end, asked, _ = self.play([dict(calls=[call("bash", command="ls"), dict(name="bash", arguments="{")], thinking="look"), dict(reply="DONE"),
                                   dict(calls=[call("write", path="x", content="y")]), dict(reply="One form fails"), dict(reply="DONE")])
        self.assertEqual(end, "done")
        turn = asked[1][2:]
        self.assertEqual([m["role"] for m in turn], ["assistant", "tool", "tool"])
        self.assertEqual([c["id"] for c in turn[0]["tool_calls"]], [m["tool_call_id"] for m in turn[1:]])
        self.assertEqual((turn[0]["reasoning"], turn[0]["tool_calls"][1]["function"]["arguments"]), ("look", "{}"))
        self.assertEqual([m["role"] for m in asked[2]], ["system", "user"])  # it sees the goal alone
        self.assertNotIn("DONE", json.dumps(asked[2]))
        self.assertIn("Changed x", asked[3][-1]["content"])
        self.assertIn("One form fails", asked[4][-1]["content"])
        self.assertEqual(self.left, [])  # what it wrote went to a copy

    def test_nothing_wrong_ends_it_and_silence_does_not_go_on(self):
        self.assertEqual(self.play([dict(reply="DONE"), dict(reply="NOTHING")])[0], "done")
        self.assertEqual(self.play([dict(reply="hm")] * 5)[0], "idle")

    def test_a_trial_out_of_turns_still_says_what_it_saw(self):
        look = dict(calls=[call("bash", command="ls")])
        end, asked, _ = self.play([dict(reply="DONE")] + [look] * repo.PROBE_TURNS + [dict(reply="It printed nothing"), dict(reply="DONE")])
        self.assertEqual(end, "done")
        self.assertIn("Stop here", asked[-2][-1]["content"])
        self.assertIn("It printed nothing", asked[-1][-1]["content"])

    def test_an_answer_that_was_all_thinking_is_acted_on_not_thought_again(self):
        given = []

        def ask(messages, seconds, **options):
            given.append((messages[-1]["content"], options.get("think", True)))
            if len(given) == 1:
                return dict(reply="", thinking="x" * 90_000 + "the fix goes into b.py", input_tokens=1, output_tokens=16000)
            return dict(reply="NOTHING" if "try out a change" in messages[0]["content"] else "DONE", input_tokens=1, output_tokens=1)
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()
            tree = repo.Folder(work, lambda work, command: "ran\n[exit 0]")
            self.assertEqual(repo.solve("g", tree, ask, lambda row: None, clock=lambda: 0), "done")
        self.assertEqual([think for _, think in given], [True, False, True])
        self.assertIn("the fix goes into b.py", given[1][0])
        self.assertLess(len(given[1][0]), 20_000)

    def test_the_end_of_a_trial_has_time_to_think_and_missing_it_does_not_end_the_run(self):
        for late in (False, True):
            now, left, rows = [0], [], []

            def ask(messages, seconds, **options):
                if "Stop here" in str(messages[-1]["content"]):
                    left.append(seconds)
                    if late:
                        raise TimeoutError("no time left")
                    return dict(reply="It printed nothing", input_tokens=1, output_tokens=1)
                if "try out a change" in messages[0]["content"]:
                    now[0] += 100
                    return dict(reply="", calls=[call("bash", command="ls")], input_tokens=1, output_tokens=1)
                return dict(reply="DONE", input_tokens=1, output_tokens=1)
            with self.subTest(late=late), tempfile.TemporaryDirectory() as folder:
                work = Path(folder) / "repo"
                work.mkdir()
                tree = repo.Folder(work, lambda work, command: "ran\n[exit 0]")
                self.assertEqual(repo.solve("g", tree, ask, rows.append, clock=lambda: now[0], seconds=3000), "done")
                self.assertEqual(left, [repo.PROBE_LAST])
                self.assertEqual("printed nothing" in json.dumps(rows), not late)

    def test_a_change_not_done_in_time_is_tried_as_it_stands_and_can_still_be_mended(self):
        now, asked = [0], []

        def ask(messages, seconds, **options):
            asked.append(messages[0]["content"][:20])
            if "try out a change" in messages[0]["content"]:
                return dict(reply="It printed nothing", input_tokens=1, output_tokens=1)
            if any("printed nothing" in str(m["content"]) for m in messages):
                return dict(reply="DONE", input_tokens=1, output_tokens=1)
            now[0] += 100
            return dict(reply="", calls=[call("bash", command="ls")], input_tokens=1, output_tokens=1)
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()
            tree = repo.Folder(work, lambda work, command: f"ran {now[0]}\n[exit 0]")
            self.assertEqual(repo.solve("g", tree, ask, lambda row: None, clock=lambda: now[0], seconds=1000), "done")
        self.assertEqual((now[0], len(asked)), (600, 8))  # six steps to 0.55 of the time, one trial, one answer

    def test_an_answer_under_way_when_the_building_time_ends_does_not_end_the_run(self):
        now, left = [0], []

        def ask(messages, seconds, **options):
            left.append(seconds)
            if "try out a change" in messages[0]["content"]:
                return dict(reply="NOTHING", input_tokens=1, output_tokens=1)
            now[0] += 500
            if len(left) == 2:
                raise TimeoutError("no time left")
            return dict(reply="", calls=[call("bash", command="ls")], input_tokens=1, output_tokens=1)
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()
            tree = repo.Folder(work, lambda work, command: f"ran {now[0]}\n[exit 0]")
            self.assertEqual(repo.solve("g", tree, ask, lambda row: None, clock=lambda: now[0], seconds=2000), "done")
        self.assertEqual(left[:2], [2000, 1500])  # the whole rest, not only what is left to build in
        self.assertEqual(len(left), 4)  # one more step, since there is time left to build in, then the trial

    def test_a_run_that_only_looks_is_told_so_and_an_empty_change_is_not_tried(self):
        now, said, wrote = [0], [], []

        def ask(messages, seconds, **options):
            self.assertNotIn("try out a change", messages[0]["content"])
            now[0] += 100
            told = [m["content"] for m in messages if "repository is unchanged" in str(m["content"])]
            said.append(len(told))
            if len(told) == 2 and not wrote:
                wrote.append(now[0])
            return dict(reply="DONE", input_tokens=1, output_tokens=1) if wrote and now[0] > 800 else dict(
                reply="", calls=[call("bash", command=f"ls {now[0]}")], input_tokens=1, output_tokens=1)
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()
            tree = repo.Folder(work, lambda work, command: f"{'M a.py' if wrote else ''}\n[exit 0]" if "status" in command else f"{command}\n[exit 0]")
            self.assertEqual(repo.solve("g", tree, ask, lambda row: None, clock=lambda: now[0], seconds=1000), "done")
        self.assertEqual(said, [0, 0, 0, 1, 1, 1, 2, 2, 2])  # told at 0.3 of the time and at 0.55

    def test_the_plain_run_has_the_tools_and_none_of_the_method(self):
        asked = []
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "repo"
            work.mkdir()

            def ask(messages, seconds, **options):
                asked.append((messages[0]["content"], options["tools"]))
                return dict(reply="DONE", input_tokens=1, output_tokens=1)
            self.assertEqual(repo.solve("g", repo.Folder(work, lambda work, command: "ran"), ask, lambda row: None, plain=True), "done")
        self.assertEqual(asked, [(repo.PLAIN.replace("{root}", "/repo"), repo.TOOLS)])  # one question: no trial after it

    def test_output_seen_before_is_named(self):
        _, asked, _ = self.play([dict(calls=[call("bash", command="x" * 90)]), dict(calls=[call("bash", command="x" * 90)])] + [dict(reply="hm")] * 5)
        self.assertNotIn("already shown", asked[1][-1]["content"])
        self.assertIn("already shown", asked[2][-1]["content"])

    def test_the_oldest_outputs_go_first(self):
        talk = [dict(role=r, content=c * 200_000) for r, c in (("system", ""), ("user", "g"), ("tool", "a"), ("tool", "b"))] + [dict(role="tool", content="c")] * 8
        kept = repo.trim(talk)
        self.assertEqual((len(kept[2]["content"]) < 100, len(kept[3]["content"]) < 100, len(kept[1]["content"])), (True, False, 200_000))


class Bounds(unittest.TestCase):
    @unittest.skipUnless(shutil.which("bwrap"), "needs bwrap")
    def test_a_flood_of_output_is_cut_and_the_sandbox_sees_only_the_repository(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as tmp:
            if "[exit 0]" not in repo.jail(folder, "true"):
                self.skipTest("no sandbox can start here")
            repo.jail(folder, "echo kept > /tmp/note", tmp=tmp)
            self.assertIn("kept", repo.jail(folder, "cat /tmp/note", tmp=tmp))
            self.assertIn("No such file", repo.jail(folder, "cat /tmp/note"))
            out = repo.jail(folder, "yes | head -c 5000000; echo end; ls /home; touch made")
            self.assertTrue((Path(folder) / "made").exists())
        self.assertLess(len(out), repo.OUTPUT + 500)
        self.assertIn("bytes left out", out)
        self.assertRegex(out, r"end\nls: [^\n]*\n\n\[exit 0\]$")

    def test_a_goal_without_a_check_is_not_done(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "answer" / "repo"
            work.mkdir(parents=True)
            got = repo.score(dict(src=folder, target="HEAD", test_files=[], checks=[], sample=[]), work)
        self.assertFalse(got["done"])
        self.assertIn("names no check", got["why"]["checks"])

    def test_grading_never_writes_through_a_link_in_the_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            out, work = Path(folder) / "out", Path(folder) / "answer" / "repo"
            for d in (out, work):
                d.mkdir(parents=True)
            (work / "tests").symlink_to(out)
            key = dict(src=folder, target="HEAD", test_files=["tests/test_a.py"], checks=[], sample=[])
            with self.assertRaisesRegex(RuntimeError, "leaves the repository"):
                repo.score(key, work)
            self.assertEqual(list(out.iterdir()), [])


class Stream(unittest.TestCase):
    def test_a_tool_call_is_put_together_from_its_parts(self):
        def row(**choice):
            return b"data: " + json.dumps(dict(model="m", choices=[choice])).encode() + b"\n"
        rows = [row(delta=dict(tool_calls=[dict(index=0, function=dict(name="bash", arguments=""))])),
                row(delta=dict(tool_calls=[dict(index=0, function=dict(arguments='{"command": '))])),
                row(delta=dict(tool_calls=[dict(index=0, function=dict(arguments='"ls"}')), dict(index=1, function=dict(name="write", arguments="{}"))])),
                row(delta={}, finish_reason="tool_calls")]
        self.assertEqual(native.streamed(rows, "m", float("inf"))["calls"], [call("bash", command="ls"), dict(name="write", arguments="{}")])


if __name__ == "__main__":
    unittest.main()
