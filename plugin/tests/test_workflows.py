"""T-0787: the workflows Foreman ships (plugin/workflows/*.js, run as /sampo:<name>) load: a pure-literal meta first,
its name the file's, every phase() title declared in meta.phases, valid ES module syntax, and nothing that breaks resume
(Date.now, Math.random, an argless new Date)."""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FLOWS = sorted(glob.glob(os.path.join(HERE, "..", "workflows", "*.js")))
REVIEW = os.path.join(HERE, "..", "workflows", "review.js")

# T-8901: runs a workflow body under node with stub agent/parallel/pipeline/phase/log; the Scope agent returns the
# given scope, every other agent returns no findings. Prints {result, calls}: the labels of the agents it called.
DRIVER = r"""
const fs = require('fs');
const [flow, scopeJson, argsJson] = process.argv.slice(2);
const body = fs.readFileSync(flow, 'utf8').replace('export const meta', 'const meta');
const scope = JSON.parse(scopeJson);
const calls = [];
let scopePrompt = '';
const agent = async (prompt, opts) => {
  if (opts.label.startsWith('gate:')) return { raw: '{"action":"run"}' };  // T-10463: the spend gate lets each stage start
  calls.push(opts.label);
  if (opts.label === 'scope') scopePrompt = prompt;
  return opts.label === 'scope' ? scope : { findings: [] };
};
const parallel = items => Promise.all(items.map(f => typeof f === 'function' ? f() : f));
const pipeline = async (items, ...stages) => Promise.all(items.map(async item => {
  let v = item;
  for (const s of stages) v = await s(v, item);
  return v;
}));
const phase = () => {};
const log = () => {};
const AsyncFunction = (async () => {}).constructor;
const fn = new AsyncFunction('agent', 'parallel', 'pipeline', 'phase', 'log', 'args', 'budget', body);
fn(agent, parallel, pipeline, phase, log, JSON.parse(argsJson), undefined)
  .then(result => process.stdout.write(JSON.stringify({ result, calls, scopePrompt })));
"""


def run_review(scope, target=""):
    with tempfile.TemporaryDirectory() as d:
        driver = os.path.join(d, "driver.js")
        with open(driver, "w", encoding="utf-8") as f:
            f.write(DRIVER)
        r = subprocess.run(["node", driver, REVIEW, json.dumps(scope), json.dumps(target)],
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise AssertionError(r.stderr)
        return json.loads(r.stdout)


def need_node(test):
    """T-11107: node is a gate, not an optional extra: without it the test fails, since a skip would read green."""
    if shutil.which("node") is None:
        test.fail("install node, then re-run: a skip would read green")


class Workflows(unittest.TestCase):
    def test_review_and_ideas_ship(self):
        self.assertEqual({os.path.basename(f) for f in FLOWS} >= {"review.js", "ideas.js"}, True, FLOWS)

    def test_each_loads(self):
        for path in FLOWS:
            with self.subTest(path=os.path.basename(path)), open(path, encoding="utf-8") as f:
                text = f.read()
                self.assertTrue(text.startswith("export const meta = {"), "meta must be the first statement")
                meta = text[:text.index("\n}\n") + 2]
                self.assertNotRegex(meta, r"\$\{|\.\.\.|\w\(", "meta is a pure literal: no interpolation, spreads or calls")
                name = re.search(r"\bname:\s*'([\w-]+)'", meta)
                self.assertEqual(name and name.group(1), os.path.basename(path)[:-3])
                self.assertRegex(meta, r"\bdescription:\s*'[^']+'")
                declared = set(re.findall(r"\{\s*title:\s*'([^']+)'", meta))
                used = set(re.findall(r"\bphase\(\s*'([^']+)'", text)) | set(re.findall(r"phase:\s*'([^']+)'", text))
                self.assertTrue(used, "phases are named")
                self.assertLessEqual(used, declared, "every phase used is declared in meta.phases")
                self.assertNotRegex(text, r"Date\.now|Math\.random|new Date\(\s*\)", "breaks resume")

    def test_each_parses(self):
        # the runner executes the body as an async function (top-level await and return), so check it that way
        need_node(self)
        for path in FLOWS:
            with self.subTest(path=os.path.basename(path)), tempfile.TemporaryDirectory() as d, \
                    open(path, encoding="utf-8") as f:
                body = f.read().replace("export const meta", "const meta", 1)
                wrapped = os.path.join(d, "flow.js")
                with open(wrapped, "w", encoding="utf-8") as out:
                    out.write("async function workflow(agent, parallel, pipeline, phase, log, args, budget) {\n"
                              + body + "\n}\n")
                r = subprocess.run(["node", "--check", wrapped], capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)


class ReviewDraftSkip(unittest.TestCase):
    """T-8901: a draft pull request is skipped after Scope with a one-line note and no reviewer is spawned."""

    DRAFT = '{"isDraft":true,"number":7}'
    READY = '{"isDraft":false,"number":7}'

    def setUp(self):
        need_node(self)

    def scope(self, **kw):
        base = {"diff_path": "/tmp/review.diff", "files": ["a.py"], "described": "PR #7", "task": "",
                "pr_view": "", "error": ""}
        base.update(kw)
        return base

    def test_draft_skip(self):
        out = run_review(self.scope(pr_view=self.DRAFT), "7")
        self.assertEqual(out["result"]["confirmed"], [])
        self.assertIn("draft", out["result"]["note"])
        self.assertIn("#7", out["result"]["note"])
        self.assertEqual(out["calls"], ["scope"], "no reviewer agent is called")

    def test_draft_skip_empty_draft(self):
        # the draft check runs before the no-files check, so an empty draft still reports the skip
        out = run_review(self.scope(pr_view=self.DRAFT, files=[]), "#7")
        self.assertIn("draft", out["result"]["note"])
        self.assertEqual(out["calls"], ["scope"])

    def test_draft_skip_passes(self):
        out = run_review(self.scope(described="uncommitted change"), "")
        self.assertNotIn("note", out["result"])
        self.assertIn("review:intent", out["calls"])
        self.assertIn("review:maintainer", out["calls"])

    def test_draft_skip_ready_pr_reviews(self):
        out = run_review(self.scope(pr_view=self.READY), "7")
        self.assertNotIn("note", out["result"])
        self.assertIn("review:intent", out["calls"])

    def test_draft_skip_unreadable_pr_fails_closed(self):
        # gh failed: the state is unknown, so nothing is reviewed and the note says why
        out = run_review(self.scope(pr_view="", error="gh: not logged in", files=[]), "7")
        self.assertEqual(out["result"]["confirmed"], [])
        self.assertIn("could not read pull request 7", out["result"]["note"])
        self.assertEqual(out["calls"], ["scope"])

    def test_draft_skip_bare_number_is_a_pull_request(self):
        out = run_review(self.scope(pr_view=self.READY), "7")
        self.assertIn("gh pr view 7", out["scopePrompt"])
        self.assertNotIn("HEAD...", out["scopePrompt"])
        for spelling in ("PR 7", "#7"):
            with self.subTest(target=spelling):
                again = run_review(self.scope(pr_view=self.READY), spelling)["scopePrompt"]
                self.assertIn("gh pr view 7", again)

    def test_draft_skip_wrong_pr_fails_closed(self):
        # the relayed state must name the requested PR; another PR's draft state is not this one's
        out = run_review(self.scope(pr_view='{"isDraft":false,"number":8}', files=[]), "7")
        self.assertIn("could not read pull request 7", out["result"]["note"])
        self.assertEqual(out["calls"], ["scope"])

    def test_draft_skip_url_suffix_is_the_same_pull_request(self):
        url = "https://github.com/o/r/pull/7"
        out = run_review(self.scope(pr_view=self.READY), url + "/files")
        self.assertIn(f"gh pr view {url} ", out["scopePrompt"])
        self.assertIn("review:intent", out["calls"])

    def test_draft_skip_unrecognized_pull_url_is_a_note(self):
        out = run_review(self.scope(pr_view=self.READY), "http://github.com/o/r/pull/7")
        self.assertIn("unrecognized pull request target", out["result"]["note"])
        self.assertEqual(out["calls"], [])

    def test_draft_skip_branch_target_asks_gh_for_its_pull_request(self):
        out = run_review(self.scope(described="feature/x: 2 commits"), "feature/x")
        self.assertIn("git diff HEAD...<branch>", out["scopePrompt"])
        self.assertIn("gh pr view feature/x --json isDraft,number", out["scopePrompt"])

    def test_draft_skip_branch_with_a_draft_pull_request_is_skipped(self):  # T-14044: the branch target, not only a number
        out = run_review(self.scope(described="feature/x: 2 commits", pr_view=self.DRAFT), "feature/x")
        self.assertEqual(out["result"]["confirmed"], [])
        self.assertIn("skipped: draft pull request #7", out["result"]["note"])
        self.assertEqual(out["calls"], ["scope"], "no reviewer agent is called")

    def test_draft_skip_branch_with_a_ready_or_no_pull_request_is_reviewed(self):
        out = run_review(self.scope(described="feature/x: 2 commits", pr_view=self.READY), "feature/x")
        self.assertNotIn("note", out["result"])
        self.assertIn("review:intent", out["calls"])
        out = run_review(self.scope(described="feature/x: 2 commits", pr_view="", error="no pull requests found"), "feature/x")
        self.assertNotIn("note", out["result"])
        self.assertIn("review:intent", out["calls"])

    def test_draft_skip_task_and_range_targets_do_not_ask_gh(self):
        for target in ("T-0123", "main..feature/x", "feature/x;rm -rf ~"):
            with self.subTest(target=target):
                out = run_review(self.scope(described="x", pr_view=self.DRAFT), target)
                self.assertNotIn("gh pr view", out["scopePrompt"])
                self.assertNotIn("skipped", (out.get("result") or {}).get("note", ""))


# T-1245: the repo's own CI workflows (.github/workflows/*.yml), read as text (stdlib only): every action is pinned to a
# 40-hex commit SHA, and pages.yml builds read-only while only its deploy job holds pages/id-token write.
CI = os.path.join(HERE, "..", "..", ".github", "workflows")


class NodeIsAGate(unittest.TestCase):
    def test_no_node_fails_both_cases_and_skips_neither(self):  # T-11107: a skip would read green
        from unittest import mock
        cases = [Workflows("test_each_parses"), ReviewDraftSkip("test_draft_skip")]
        result = unittest.TestResult()
        with mock.patch("shutil.which", return_value=None):
            for case in cases:
                case.run(result)
        self.assertEqual(result.testsRun, 2)
        self.assertEqual(len(result.failures) + len(result.errors), 2, result.errors + result.failures)
        self.assertEqual(result.skipped, [])


def ci_text(name):
    with open(os.path.join(CI, name), encoding="utf-8") as f:
        return f.read()


def ci_jobs(text):
    """(the text before `jobs:`, {job name: its text})."""
    top, _, rest = text.partition("\njobs:\n")
    parts = re.split(r"(?m)^  ([\w-]+):\s*$", rest)
    return top, {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


class CiWorkflows(unittest.TestCase):
    def test_every_uses_is_pinned(self):
        for name in sorted(os.listdir(CI)):
            if not name.endswith((".yml", ".yaml")):
                continue
            lines = [l for l in ci_text(name).splitlines() if re.match(r"\s*-?\s*uses:", l)]
            self.assertTrue(lines, name)
            for l in lines:
                self.assertRegex(l, r"uses:\s*\S+@[0-9a-f]{40}\s+#\s*\S+", f"{name}: {l.strip()}")

    def test_pages_permissions_split(self):
        top, js = ci_jobs(ci_text("pages.yml"))
        self.assertTrue({"build", "deploy"} <= set(js), list(js))
        self.assertRegex(js["deploy"], r"(?m)^    needs:\s*build\s*$")
        for w in ("pages: write", "id-token: write"):
            self.assertNotIn(w, top)
            self.assertNotIn(w, js["build"])
            self.assertIn(w, js["deploy"])
        self.assertIn("contents: read", js["build"])
        self.assertNotRegex(top, r"(?m)^\s*\w[\w-]*:\s*write\b")


if __name__ == "__main__":
    unittest.main()
