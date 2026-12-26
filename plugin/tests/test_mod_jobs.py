"""T-5273. The actual mod selector, fed with fixture data and no interactive session."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401  (provide the library path in isolated runner children)
from sampo import jobsview, live

MOD = Path(__file__).resolve().parents[2] / "mods" / "sampo-ui"


def run_ts(case, source):
    if not shutil.which("bun"):
        case.skipTest("Bun needed for offline TypeScript checks")
    # T-14694: a checkout where a person ran the plugin's own tooling has a git-ignored tsconfig.json beside the mod. It picks
    # another JSX factory, so the same source failed there and passed in a clean tree: every run reads this empty one
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "tsconfig.json"
        config.write_text("{}\n")
        result = subprocess.run(["bun", f"--tsconfig-override={config}", "--no-install", "-e", source], cwd=MOD, timeout=30,
                                capture_output=True)
    case.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))


def run_mod_tests(case, name, pattern):
    """The mod's own tests in mods/sampo-ui/tests/NAME whose titles match `pattern`, run here through bun's test runner
    (Claude Code's testing module has the same test and expect), so run.py can prove them."""
    if not shutil.which("bun"):
        case.skipTest("Bun needed for offline TypeScript checks")
    with tempfile.TemporaryDirectory() as tmp:
        config, pre = Path(tmp) / "tsconfig.json", Path(tmp) / "pre.ts"
        config.write_text("{}\n")
        pre.write_text("import {expect, mock, test} from 'bun:test'\n"
                       "mock.module('claude-code/testing', () => ({expect, test}))\n")
        result = subprocess.run(["bun", f"--tsconfig-override={config}", "test", "--preload", str(pre), "-t", pattern,
                                 f"./tests/{name}"], cwd=MOD, timeout=60, capture_output=True, text=True)
    out = result.stdout + result.stderr
    case.assertEqual(result.returncode, 0, out)
    case.assertRegex(out, r"(?m)^ *[1-9]\d* pass", "a pattern that matches nothing proves nothing")


class StationMap(unittest.TestCase):
    def test_the_narrow_map_keeps_every_name_whole_and_marks_the_users_place(self):  # T-14624
        run_mod_tests(self, "map-gauges.test.tsx", "T-14624 columns")

    def test_the_wide_map_gives_title_figure_label_and_caption_their_own_weight(self):  # T-14625
        run_mod_tests(self, "map-gauges.test.tsx", "T-14625 type scale")


class UnreadHeavyPart(unittest.TestCase):  # T-14312: watch.py sends next and unproven as null until the first full read
    def test_the_pane_has_an_unread_state_for_next_and_draws_no_unproven_count_without_one(self):
        self.assertRegex((MOD / "hooks" / "register.tsx").read_text(encoding="utf-8"),
                         r"v\.next == null[^\n]*\n\s*\? <Text[^>]*>Reading the queue…</Text>")
        for path in sorted((MOD / "hooks").glob("*.ts*")):
            text = path.read_text(encoding="utf-8")
            if "unproven" in text:  # nothing draws it today; the day something does, null must not read as 0
                self.assertRegex(text, r"unproven\s*===?\s*null", path.name)


class ModJobs(unittest.TestCase):
    def test_only_known_project_commands_carry_a_join_key(self):
        recent = [dict(kind="check", name=command) for command in ("check --affected", "check --key=private", "check")]
        with mock.patch.object(live, "jobs", return_value=recent), mock.patch.object(jobsview, "_queue", return_value=[]):
            rows = jobsview.rows(None, 100)["rows"]
        self.assertEqual([r.get("match") for r in rows], ["check --affected", None, "check"])
        self.assertNotIn("private", str(rows))

    def test_project_commands_queues_results_elapsed_and_more(self):
        run_ts(self, """
import assert from 'node:assert/strict'
import {jobLines} from './hooks/jobs'
import {C} from './hooks/kit'
const shell = command => ({command, startedAt:0})
const job = {state:'running', name:'check', kind:'check', match:'check --affected', last:'on suite 3',
             progress:{done:2,total:4,unit:'checks'}, elapsed:5, typical:100}
const jobs = {rows:[job,
  {state:'queued',kind:'land',name:'T-0056',place:2},
  {state:'running',kind:'manual',name:'release',why:'verify',elapsed:2,typical:8},
  {state:'ended',name:'check',result:'failed',last:'unmet criterion'}],more:0}
const view = {jobs, project:'here'}
const shells = [shell('sampo check --affected -p here'), shell('cargo test')]
const {rows,more} = jobLines(view,shells,1000)
assert.equal(rows.length,5)
assert.equal(more,0)
assert.equal(rows[0].fraction,.5)
assert.match(rows[0].detail,/2 of 4 checks.*on suite 3/)
assert.equal(rows[1].status,'queued #2')
assert.equal(rows[1].name,'land T-0056')
assert.equal(rows[2].fraction,.25)
assert.match(rows[2].detail,/verify/)
assert.equal(rows[3].status,'failed')
assert.equal(rows[3].color,C.err)
assert.equal(rows[4].name,'cargo test')
assert.equal(rows[4].fraction,null)
const other = jobLines(view, [shell('fm check --affected -p other'),shell('fm check --affected && echo')], 2000)
assert.equal(other.more,1)
assert.equal(jobLines(view,[shell('fm check --affected'),shell('fm check --affected')],0).rows.length,5)
jobs.more=8
assert.equal(jobLines(view,shells,1000,2).more,11)
assert.deepEqual(jobLines({},[],0),{rows:[],more:0})
assert.equal(jobs.rows.length,4)
assert.equal(shells.length,2)
""")

    def test_both_mod_entry_points_parse_and_draw_the_jobs(self):
        run_ts(self, """
import assert from 'node:assert/strict'
const t = new Bun.Transpiler({loader:'tsx'})
for (const name of ['rows','register']) {
  const source = await Bun.file('hooks/' + name + '.tsx').text()
  const js = t.transformSync(source)
  assert.match(js, /jobBand\\(/)
  assert.match(js, name === 'rows' ? /row.fraction/ : /jobLines\\(/)
}
""")
