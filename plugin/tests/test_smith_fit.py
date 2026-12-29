"""T-2939: a local profile whose prompt is over its context (less an output reserve) is cut to fit (the project file
list first, then older tool results, never the instructions) and says what it left out; anything that fits, and any
profile that is not local, is sent unchanged; when only the instructions and request remain and still do not fit, the
run stops as before."""
import json
import os
import subprocess
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import smith
from test_code import CodeCase, plan
from test_code_truncation import LONG

NAMES = 150


LOCAL = {"name": "x", "kind": "openai", "base_url": "http://127.0.0.1:1/v1", "context": 4000}


def sent_tokens(body):
    return sum(len(str(x.get("content") or "")) for x in body["messages"]) // 4


class History(unittest.TestCase):
    def test_ranked_and_previous_listings_can_still_be_shortened_in_plans_and_closing_looks(self):
        names = [f".sampo/tasks/T-{i:04d}-padding-title.md" for i in range(300)] + ["src/price.py"]
        run = mock.Mock(root="/repo", request="Fix src/price.py", fence=lambda s: "<f>" + s + "</f>")
        for query in ("", run.request):
            for role in ("system", "user"):
                ordered = smith.smith_context.ordered(names, query)
                before = "The tree's files:\n" + run.fence(smith._file_list(ordered))
                content = [{"role": role, "content": before}, {"role": "user", "content": "x" * 11000}]
                with mock.patch.object(smith, "_names", return_value=names) as read:
                    out = smith.fit(run, LOCAL, content)
                read.assert_called_once_with(run.root)
                self.assertEqual(out[0]["content"], "The tree's files:\n" + run.fence(smith._file_list(ordered, 20)))
                self.assertEqual("src/price.py" in out[0]["content"], bool(query))
                self.assertEqual(out[1], content[1])
                self.assertEqual(content[0]["content"], before)

    def test_each_fit_reads_one_fresh_file_list_for_all_shorter_versions(self):
        names = [f"module_{i:04}.py" for i in range(210)]
        run = type("R", (), {"emit": lambda *a: None, "root": "/repo", "fence": lambda s, t: f"<f>{t}</f>"})()
        with mock.patch.object(smith, "_names", return_value=names) as read:
            for n in (210, 211):
                listing = run.fence("\n".join(names[:200]) + f"\n… {n - 200} more")
                history = [{"role": "system", "content": listing}, {"role": "user", "content": "q" * 11950}]
                out = smith.fit(run, LOCAL, history)
                self.assertEqual(out[0]["content"], run.fence(f"\n… {n} more"))
                self.assertEqual(out[1], history[1])
                names.append("next.py")
            self.assertEqual(read.call_count, 2)

    def test_an_empty_checkout_does_not_rewrite_missing_assistant_text(self):
        run = type("R", (), {"emit": lambda *a: None, "root": "/repo", "fence": lambda s, t: t})()
        messages = [{"role": "user", "content": "q" * 15000}, {"role": "assistant", "content": None}]
        with mock.patch.object(smith, "_names", return_value=[]):
            self.assertEqual(smith.fit(run, LOCAL, messages), messages)

    def test_the_offered_schema_can_push_older_results_out_of_a_local_window(self):
        run = type("R", (), {"emit": lambda *a: None, "root": "/nonexistent", "fence": lambda s, t: t})()
        msgs = [{"role": "user", "content": "repair"}] + [
            {"role": "tool", "content": f"read {i}\n" + "x" * 1900} for i in range(5)]
        self.assertIs(smith.fit(run, LOCAL, msgs), msgs)
        tools = [{"name": "read", "description": "a" * 4000}]
        sent = smith.fit(run, LOCAL, msgs, tools)
        self.assertLessEqual(smith._tokens(sent) + len(json.dumps(tools)) // 4, 3000)
        self.assertEqual(sent[-1], msgs[-1])
        self.assertEqual(sent[0], msgs[0])
        self.assertEqual(len(msgs[1]["content"]), 1907)

    def test_write_arguments_trigger_compaction_before_older_results_overflow_the_window(self):
        msgs = [{"role": "user", "content": "repair"}]
        for i in range(5):
            call = {"id": str(i), "name": "edit", "args": {"new": "a" * 1600}}
            msgs.extend([{"role": "assistant", "content": "", "tool_calls": [call]},
                         {"role": "tool", "tool_call_id": str(i), "content": "ok\n" + "b" * 1150}])
        run = type("R", (), {"emit": lambda *a: None, "root": "/nonexistent", "fence": lambda s, t: t})()
        before = json.dumps(msgs)
        out = smith.fit(run, LOCAL, msgs)
        self.assertTrue(out[2]["content"].startswith("(older result cut"))
        self.assertLessEqual(smith._tokens(out), 3000)
        self.assertEqual(out[-1], msgs[-1])
        self.assertEqual(before, json.dumps(msgs))

    def test_a_truncated_reply_after_a_large_edit_is_refused(self):
        call = {"id": "a", "name": "edit", "args": {"new": "x" * 12000}}
        msgs = [{"role": "assistant", "tool_calls": [call]}, {"role": "tool", "content": "ok"}]
        with self.assertRaisesRegex(smith.CodeError, "truncated"):
            smith.check_truncated(LOCAL, msgs, {"usage": {"in": 150}})

    def test_wide_characters_have_the_same_cost_in_both_budgets(self):
        self.assertEqual(smith._tokens([{"role": "user", "content": "漢" * 2000}]), 2000)


class Fit(CodeCase):
    def test_planner_gets_a_named_file_even_after_two_hundred_earlier_paths(self):
        for i in range(230):
            open(os.path.join(self.repo, f"aaa-{i:04d}-padding.txt"), "w").close()
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        f, result, output = self.run_with(2400, request="Make calc.py add accurately")
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("calc.py", f.seen[0]["messages"][0]["content"])
        self.assertIn("left out", output)

    def files(self):
        for i in range(NAMES):
            open(os.path.join(self.repo, f"module_with_a_long_name_{i:04d}_for_padding.txt"), "w").close()
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "many files"], check=True)

    def run_with(self, context, request="make calc.add add", name="fake", used=0):
        f = self.serve("openai", dict(plan(), **{"in": used}))  # used 0: a server that reports no usage
        path = os.path.join(self.home, "models.json")
        with open(path) as src:
            conf = json.load(src)
        conf["profiles"][name]["context"] = context
        with open(path, "w") as dst:
            json.dump(conf, dst)
        r = self.code(request, "--model", name, "--dry-plan", "--json", check=False)
        return f, r, r.stdout + r.stderr

    def test_a_prompt_over_the_context_is_cut_and_says_what_was_left_out(self):
        self.files()
        f, r, out = self.run_with(2500)
        self.assertEqual(r.returncode, 0, out)
        self.assertRegex(out, r"left out \d+ files")
        self.assertLessEqual(sent_tokens(f.seen[0]), 2500 - 2500 // 4)

    def test_a_prompt_within_the_context_is_sent_whole_with_no_note(self):
        self.files()
        f, r, out = self.run_with(32768)
        self.assertEqual(r.returncode, 0, out)
        self.assertNotIn("left out", out)
        self.assertIn("module_with_a_long_name_0000", json.dumps(f.seen[0]))

    def test_only_the_instructions_and_request_left_still_stops(self):
        f, r, out = self.run_with(100, LONG)  # nothing left to cut: refused before it is sent (T-13104)
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("fills the 100-token context: no room for output", out)
        self.assertEqual(f.seen, [])

    def test_older_results_are_cut_before_the_prompt_is_sent(self):
        msgs = [{"role": "system", "content": "rules"}, {"role": "user", "content": "go"}]
        for i in range(8):
            msgs += [{"role": "assistant", "content": "x"}, {"role": "tool", "content": f"result {i}\n" + "y" * 4000}]
        run = type("R", (), {"emit": lambda s, *a, **k: s.notes.append(a), "notes": [], "root": "/nonexistent", "fence": lambda s, t: t})()
        out = smith.fit(run, LOCAL, msgs)
        self.assertLessEqual(sum(len(x["content"]) for x in out) // 4, 3000)
        self.assertEqual(msgs[3]["content"][:8], "result 0")  # the stored conversation is untouched
        self.assertRegex(run.notes[0][1], r"left out 0 files, \d+ older results")

    def test_a_profile_that_is_not_local_is_never_cut(self):
        msgs = [{"role": "system", "content": "s" * 40000}, {"role": "user", "content": "go"}]
        self.assertIs(smith.fit(None, dict(LOCAL, base_url="https://api.example.com/v1"), msgs), msgs)


if __name__ == "__main__":
    unittest.main()
