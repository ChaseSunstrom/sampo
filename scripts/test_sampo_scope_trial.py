import contextlib
import io
import json
from unittest import TestCase, mock

import sampo_scope_trial as trial


class ScopeTrial(TestCase):
    def grade(self, files, test="spec.py"):
        return trial.grade(json.dumps(dict(files=files, test=test)), ["a.py", "b.py", "c.py", "spec.py"],
                           {"a.py", "b.py"}, "spec.py")

    def test_an_unlisted_test_or_incomplete_change_cannot_pass(self):
        self.assertTrue(self.grade(["a.py", "b.py"])["both"])
        self.assertFalse(self.grade(["a.py", "a.py"])["source"])
        self.assertFalse(self.grade(["a.py", "b.py"], "unexpected.py")["listed"])
        self.assertFalse(self.grade(["a.py", "b.py"], "")["both"])
        self.assertFalse(self.grade(["a.py", "b.py"], "c.py")["both"])
        with self.assertRaises(RuntimeError):
            self.grade(["a.py", "b.py", "c.py"])

    def test_a_missing_historical_test_has_no_free_point(self):
        result = trial.grade('{"files":["impl"],"test":""}', ["impl"], {"impl"}, None)
        self.assertTrue(result["source"])
        self.assertFalse(result["exists"] or result["test"] or result["both"])

    def test_preview_is_idle_and_per_model_and_rejects_changes(self):
        a, b = list(trial.lead.MODELS)
        self.assertNotEqual(trial.preview(a)["digest"], trial.preview(b)["digest"])
        with mock.patch.object(trial, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            trial.main(["--model", a])
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                trial.main(["--model", a, "--execute", trial.preview(b)["digest"]])
            run.assert_not_called()

    def test_neighbor_check_changes_only_the_candidate_list_and_skips_equal_pairs(self):
        case = next(iter(trial.scope.CASES.values()))
        names = [f"src/code{i}.py" for i in range(24)]
        test = "plugin/tests/" + case.adjacent.split(".")[0] + ".py"
        model = next(iter(trial.lead.MODELS))
        with mock.patch.object(trial.scope, "CASES", {"example": case}), \
                mock.patch.object(trial.scope, "candidates", return_value=(names + [test], "", "")), \
                mock.patch.object(trial.scope, "window") as window, \
                mock.patch.object(trial.scope, "git", return_value=names[1]):
            window.return_value = (names, False, 1500, 1200)
            self.assertFalse(list(trial.comparisons(True)))
            window.return_value = (names + [test], False, 1500, 1210)
            old, new = trial.comparisons(True)
            self.assertIn(case.adjacent, old[1])
            self.assertEqual(old[1], new[1])
            self.assertEqual(new[3], old[3] + [test])
            self.assertEqual(trial.preview(model, True)["calls"], 3)
            self.assertNotEqual(trial.preview(model, True)["digest"], trial.preview(model)["digest"])

    def test_import_hints_use_the_parent_and_exclude_untracked_modules_and_namesakes(self):
        case = next(iter(trial.scope.CASES.values()))
        test = "plugin/tests/" + case.adjacent.split(".")[0] + ".py"
        path = "plugin/lib/sampo/real.py"
        with mock.patch.object(trial.scope, "git", return_value="parent") as lookup, \
                mock.patch.object(trial.scope.serve, "_plan_test_uses", return_value=["gone", path]) as uses:
            self.assertEqual(trial.inspection(case, [test, path]), [path])
            lookup.assert_called_once_with("rev-parse", case.revision + "^")
            self.assertEqual(uses.call_args.args[-2:], ("parent", test))
            self.assertFalse(trial.inspection(case, [test, path, test.replace("plugin/tests/test_", "plugin/lib/sampo/")]))
            self.assertEqual(uses.call_count, 1)

    def test_a_broken_control_never_starts_a_repair(self):
        model, digest = next(iter(trial.lead.MODELS.items()))
        with mock.patch.object(trial.lead, "resident", return_value=set()), \
                mock.patch.object(trial.lead, "request", return_value=dict(models=[dict(name=model, digest=digest)])), \
                mock.patch.object(trial.lead, "capacity"), mock.patch.object(trial.lead, "admit"), \
                mock.patch.object(trial, "comparisons") as cases, mock.patch.object(
                    trial,"call", return_value=('{"files":[],"test":""}', dict(prompt=9, output=4))):
            with self.assertRaisesRegex(RuntimeError, "control failed"):
                trial.run(model, lambda row: None)
            cases.assert_not_called()
