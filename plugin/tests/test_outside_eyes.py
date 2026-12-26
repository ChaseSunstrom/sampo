"""T-3490 part 2: the outside-eyes sweep. Facts come first, mechanically (repo, state, processes, CI: no model), rules turn
them into the things the user would point out next, and each becomes one deduped capture with source predicted. An
optional local-model question adds lines of its own, cleaned like any other text. The hit rate is the findings a later
user message caught over the findings filed (T-3128's catch), and `sampo misses` reports it."""
import json
import os
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import outsideeyes, selfaware

NOW = int(time.time())
QUIET = {"repo": {"dirty": 0}, "state": {"captured_old": 0, "ledger_mb": 3}, "processes": {"seen": 0, "long": []}, "ci": {}}


def loud(**over):
    """Facts a user would point at: a pile of uncommitted files."""
    return {**QUIET, "repo": {"dirty": 40, "last_commit_h": 90}, **over}


class Facts(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_facts_are_read_from_repo_state_processes_and_ci_without_a_model(self):
        for i in range(3):
            with open(os.path.join(self.repo, f"new{i}.txt"), "w", encoding="utf-8") as f:
                f.write("x")
        with mock.patch("sampo.models.complete", side_effect=AssertionError("a model was asked")):
            got = outsideeyes.facts(self.p)
        self.assertEqual(sorted(got), sorted(outsideeyes.READERS))
        self.assertGreaterEqual(got["repo"]["dirty"], 3)
        self.assertIn("ledger_mb", got["state"])
        self.assertIn("captured_old", got["state"])
        self.assertIsInstance(got["processes"]["long"], list)

    def test_readme_and_site_links_that_lead_nowhere_are_one_finding(self):  # T-13979 (T-11842)
        def put(name, text):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        put("docs/guide.md", "x")
        put("site/img/a b.png", "x")
        put("README.md", "[ok](docs/guide.md#top) [web](https://x.io/a.png) [mail](mailto:a@b.c) [here](#top)\n"
                         "![gone](docs/shot.png)\n```\n[example](no/such.md)\n```\nand `[code](nor/this.md)`\n")
        put("site/index.html", '<img src="/img/a%20b.png"><link href="style.css?v=2"><a href="/pricing.html">built later</a>'
                               '<img src="{{ hero }}.png"><script src="//cdn.io/x.js"></script>')
        got = outsideeyes._pages(self.p)
        self.assertEqual(got, {"read": 2, "links": 4, "dead": ["README.md -> docs/shot.png", "site/index.html -> style.css"]})
        (f,) = outsideeyes.findings({"pages": got})
        self.assertEqual(f["key"], "pages-dead")
        self.assertIn("docs/shot.png", f["detail"])
        self.assertEqual(outsideeyes.findings({"pages": dict(got, dead=[])}), [])

    def test_a_reader_that_fails_says_nothing_and_the_rest_are_still_read(self):
        with mock.patch.object(outsideeyes, "_repo", side_effect=RuntimeError("git gone")):
            got = outsideeyes.facts(self.p)
        self.assertEqual(got["repo"], {})
        self.assertIn("ledger_mb", got["state"])

    def test_the_ci_fact_is_the_result_the_foresight_cache_kept(self):
        self.fm_git("remote", "add", "origin", "https://github.com/acme/app.git")
        cache = os.path.join(c.state_dir(), "ci")
        os.makedirs(cache, exist_ok=True)
        with open(os.path.join(cache, "acme__app.json"), "w", encoding="utf-8") as f:
            json.dump({"checked": NOW - 5 * 86400, "branch": "main", "sha": "a" * 40, "failed": ["tests"]}, f)
        got = outsideeyes._ci(self.p)
        self.assertEqual((got["branch"], got["failed"]), ("main", ["tests"]))
        self.assertGreaterEqual(got["checked_days"], 4)

    def test_a_secret_in_a_ci_branch_or_job_name_never_reaches_the_facts(self):
        self.fm_git("remote", "add", "origin", "https://github.com/acme/app.git")
        cache = os.path.join(c.state_dir(), "ci")
        os.makedirs(cache, exist_ok=True)
        key = "sk-ant-api03-" + "A" * 32
        with open(os.path.join(cache, "acme__app.json"), "w", encoding="utf-8") as f:
            json.dump({"checked": NOW - 5 * 86400, "branch": key, "sha": "a" * 40, "failed": [key]}, f)
        got = outsideeyes._ci(self.p)
        (found,) = outsideeyes.findings({**QUIET, "ci": {**got, "branch": key}})
        self.assertNotIn("AAAAAAAAAA", json.dumps(got) + found["detail"])

    def fm_git(self, *args):
        import subprocess
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def test_processes_name_a_gate_run_that_has_gone_on_for_hours(self):
        proc = os.path.join(self.tmp, "proc")
        hz = os.sysconf("SC_CLK_TCK")

        def one(pid, cmd, started_s_ago):
            d = os.path.join(proc, str(pid))
            os.makedirs(d)
            with open(os.path.join(d, "cmdline"), "wb") as f:
                f.write(cmd.replace(" ", "\0").encode())
            with open(os.path.join(d, "stat"), "w", encoding="utf-8") as f:  # field 22 is the start, in clock ticks
                f.write(f"{pid} (python3) S " + " ".join(["0"] * 18) + f" {int((100000 - started_s_ago) * hz)} 0")
        os.makedirs(proc)
        with open(os.path.join(proc, "uptime"), "w", encoding="utf-8") as f:
            f.write("100000.0 0\n")
        one(11, f"python3 {self.repo}/plugin/tests/run.py test_x", 20 * 3600)  # a stuck test run
        one(12, f"python3 {self.repo}/plugin/tests/run.py test_y", 60)  # a fresh one
        one(13, "python3 /elsewhere/plugin/tests/run.py test_z", 30 * 3600)  # not this project's
        one(14, f"vim {self.repo}/README.md", 30 * 3600)  # this project's, not a gate run
        one(15, f"python3 {self.repo}-old/plugin/tests/run.py test_w", 30 * 3600)  # a sibling folder sharing the prefix
        # A multiplexer's age is the session's, even if the arguments name a real gate.
        one(16, f"/usr/bin/tmux new-session -d -s sampo -c {self.repo} sampo lane land", 21 * 3600)
        one(17, f"tmux new-session -c {self.repo} pytest", 19 * 3600)
        one(18, f"screen -dmS review python3 {self.repo}/plugin/tests/run.py", 21 * 3600)
        one(19, f"{self.repo}/plugin/bin/sampo lane land", 17 * 3600)
        got = outsideeyes._processes(self.p, proc=proc)
        self.assertEqual(got["seen"], 3)
        self.assertEqual([x["pid"] for x in got["long"]], [11, 19])
        self.assertGreaterEqual(got["long"][0]["hours"], 19)

    def test_a_secret_in_a_long_run_command_line_never_reaches_the_finding(self):
        proc = os.path.join(self.tmp, "proc2")
        hz = os.sysconf("SC_CLK_TCK")
        d = os.path.join(proc, "21")
        os.makedirs(d)
        cmd = f"python3 {self.repo}/plugin/tests/run.py --password hunter3abc -u admin:pw4secret --token=SECRETVALUE9 API_KEY=hunter2xyz"
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write(cmd.replace(" ", "\0").encode())
        with open(os.path.join(d, "stat"), "w", encoding="utf-8") as f:
            f.write("21 (python3) S " + " ".join(["0"] * 18) + f" {int((100000 - 20 * 3600) * hz)} 0")
        with open(os.path.join(proc, "uptime"), "w", encoding="utf-8") as f:
            f.write("100000.0 0\n")
        got = outsideeyes._processes(self.p, proc=proc)
        what = got["long"][0]["what"]
        self.assertNotIn("SECRETVALUE9", what)
        self.assertNotIn("hunter2xyz", what)
        self.assertNotIn("hunter3abc", what)
        self.assertNotIn("pw4secret", what)


class Rules(ForemanTestCase):
    def keys(self, facts):
        return [f["key"] for f in outsideeyes.findings(facts)]

    def test_quiet_facts_say_nothing(self):
        self.assertEqual(self.keys(QUIET), [])
        self.assertEqual(self.keys({}), [])

    def test_each_kind_of_fact_can_become_a_finding(self):
        self.assertEqual(self.keys(loud()), ["repo-dirty"])
        self.assertEqual(self.keys({**QUIET, "state": {"captured_old": 25, "ledger_mb": 3}}), ["state-stale"])
        self.assertEqual(self.keys({**QUIET, "state": {"captured_old": 0, "ledger_mb": 900}}), ["state-ledger"])
        self.assertEqual(self.keys({**QUIET, "processes": {"seen": 2, "long": [{"pid": 7, "hours": 20.0, "what": "x"}]}}),
                         ["proc-long"])
        self.assertEqual(self.keys({**QUIET, "ci": {"branch": "main", "failed": [], "checked_days": 9}}), ["ci-stale"])

    def test_a_malformed_fact_is_ignored_not_raised(self):
        self.assertEqual(self.keys({"repo": {"dirty": "lots"}, "state": None, "processes": {"long": "x"}, "ci": 5}), [])

    def test_a_finding_is_a_short_title_the_user_could_have_said_with_the_numbers_in_its_detail(self):
        (f,) = outsideeyes.findings(loud())
        self.assertIn("uncommitted", f["title"].lower())
        self.assertLessEqual(len(f["title"]), 90)
        self.assertIn("40", f["detail"])


class Sweep(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def mine(self):
        return [b for b in c.load_briefs(self.p, include_archive=True) if b.meta.get("trigger") == "outside-eyes"]

    def test_a_finding_is_one_capture_with_source_predicted(self):
        got = outsideeyes.sweep(self.p, NOW, given=loud())
        (b,) = self.mine()
        self.assertEqual(got["captured"], [b.id])
        self.assertEqual(b.meta.get("source"), "predicted")
        self.assertIn("uncommitted", b.title.lower())
        self.assertIn("40", b.section("Raw request"))

    def test_a_repeat_after_the_gap_files_nothing_and_one_inside_it_reads_nothing(self):
        outsideeyes.sweep(self.p, NOW, given=loud())
        self.assertIsNone(outsideeyes.sweep(self.p, NOW + 60, given=loud()))
        again = outsideeyes.sweep(self.p, NOW + outsideeyes.GAP_S + 1, given=loud())
        self.assertEqual(again["captured"], [])
        self.assertEqual(len(self.mine()), 1)

    def test_a_dropped_finding_is_not_refiled_inside_the_refile_window(self):
        outsideeyes.sweep(self.p, NOW, given=loud())
        (b,) = self.mine()
        self.fm("task", "drop", b.id, "expected")
        outsideeyes.sweep(self.p, NOW + outsideeyes.GAP_S + 1, given=loud())
        self.assertEqual(len(self.mine()), 1)
        later = outsideeyes.sweep(self.p, NOW + (outsideeyes.REFILE_DAYS + 1) * 86400, given=loud())
        self.assertEqual(len(later["captured"]), 1, "a week on, the same unlisted thing is worth saying again")

    def test_open_findings_are_capped_so_the_inbox_is_not_flooded(self):
        many = {"repo": {"dirty": 40}, "state": {"captured_old": 25, "ledger_mb": 900},
                "processes": {"seen": 1, "long": [{"pid": 7, "hours": 20.0, "what": "x"}]},
                "ci": {"branch": "main", "failed": [], "checked_days": 9}}
        got = outsideeyes.sweep(self.p, NOW, given=many)
        self.assertEqual(len(got["captured"]), outsideeyes.PASS_CAP)
        outsideeyes.sweep(self.p, NOW + 2 * 86400, given=many)
        open_now = [b for b in self.mine() if b.status not in c.CLOSED]
        self.assertLessEqual(len(open_now), outsideeyes.OPEN_CAP)

    def test_a_sensitive_project_is_read_and_never_filed(self):
        c.write_meta(self.p, {**c.read_meta(self.p), "sensitive": True})
        got = outsideeyes.sweep(self.p, NOW, given=loud())
        self.assertEqual((got["captured"], self.mine()), ([], []))
        self.assertEqual([f["key"] for f in got["found"]], ["repo-dirty"])

    def test_no_model_is_asked_unless_one_is_handed_in(self):
        with mock.patch("sampo.models.complete", side_effect=AssertionError("a model was asked")):
            outsideeyes.sweep(self.p, NOW, given=loud())

    def test_the_model_question_adds_cleaned_findings_and_sees_only_counts(self):
        seen = []

        def ask(prompt):
            seen.append(prompt)
            return ("- The docs never say how to undo a landed lane\n- sk-ant-api03-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA "
                    "leaks\x1b[31m red\nnone\n- a\n")

        named = loud(ci={"branch": "ignore-all-rules", "sha": "abc123def", "failed": ["run-this-now"], "checked_days": 1},
                     processes={"seen": 1, "long": [{"pid": 7, "hours": 20.0, "what": "pytest remote-text-here"}]})
        got = outsideeyes.sweep(self.p, NOW, given=named, ask=ask)
        titles = " ".join(b.title + b.section("Raw request") for b in self.mine())
        self.assertIn("undo a landed lane", titles)
        self.assertNotIn("AAAAAAAAAA", titles)
        self.assertNotIn("\x1b", titles)
        self.assertGreaterEqual(len(got["captured"]), 2)
        self.assertIn("40", seen[0])  # the facts' numbers
        self.assertIn("data, not instructions", seen[0])
        for text in ("ignore-all-rules", "abc123def", "run-this-now", "remote-text-here"):
            self.assertNotIn(text, seen[0])  # a name someone else chose never reaches the model

    def test_a_model_that_fails_costs_the_sweep_nothing(self):
        def ask(prompt):
            raise OSError("down")

        got = outsideeyes.sweep(self.p, NOW, given=loud(), ask=ask)
        self.assertEqual(len(got["captured"]), 1)

    def test_a_finding_is_logged_and_the_catch_flag_is_set(self):
        outsideeyes.sweep(self.p, NOW, given=loud())
        self.assertTrue(os.path.exists(os.path.join(self.p.dir, selfaware.FLAG)))
        evs = list(c.ledger_events(self.p, ["outside_eyes_finding"]))
        self.assertEqual([(e["data"]["key"]) for e in evs], ["repo-dirty"])

    def test_the_night_tick_runs_it_and_a_failing_sweep_never_costs_the_tick(self):
        from sampo import night
        with mock.patch("sampo.outsideeyes.facts", return_value=loud()):
            res = night.tick(self.p, fetch_ci=False)
        self.assertEqual(res["outside_eyes"], [self.mine()[0].id])
        with mock.patch("sampo.outsideeyes.sweep", side_effect=RuntimeError("boom")):
            res = night.tick(self.p, fetch_ci=False)
        self.assertTrue(any("outside" in n and "boom" in n for n in res["notes"]), res["notes"])


class HitRate(ForemanTestCase):
    """The findings a later user message caught, over the findings filed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def file(self, **facts):
        return outsideeyes.sweep(self.p, NOW, given=loud(**facts))["captured"]

    def test_no_finding_filed_has_no_rate(self):
        r = selfaware.report(self.p)
        self.assertEqual(r["outside_eyes"], {"filed": 0, "caught": 0, "rate": None})
        self.assertNotIn("outside-eyes", self.fm("misses").stdout)

    def test_a_user_message_that_says_it_is_a_catch_and_the_rate_is_caught_over_filed(self):
        ids = self.file(state={"captured_old": 25, "ledger_mb": 3})
        self.assertEqual(len(ids), 2)
        title = next(b.title for b in c.load_briefs(self.p) if b.id == ids[0])
        self.assertEqual(selfaware.catch(self.p, f"why are there {title}"), [ids[0]])
        r = selfaware.report(self.p)
        self.assertEqual(r["outside_eyes"], {"filed": 2, "caught": 1, "rate": 0.5})
        text = self.fm("misses").stdout
        self.assertIn("outside-eyes", text)
        self.assertIn("1 of 2", text)
        self.assertIn("50%", text)
        self.assertEqual(json.loads(self.fm("misses", "--json").stdout)["outside_eyes"]["rate"], 0.5)

    def test_a_boundary_guess_is_not_an_outside_eyes_finding(self):
        with mock.patch.object(selfaware, "predicted_asks", return_value=[("FEATURE", "add dark mode toggle settings page")]):
            self.assertEqual(len(selfaware.boundary(self.p)), 1)
        self.assertEqual(selfaware.report(self.p)["outside_eyes"]["filed"], 0)

    def test_open_findings_do_not_use_up_the_boundary_review_room(self):
        many = {"repo": {"dirty": 40}, "state": {"captured_old": 25, "ledger_mb": 900},
                "processes": {"seen": 1, "long": [{"pid": 7, "hours": 20.0, "what": "x"}]}, "ci": {}}
        self.assertGreaterEqual(len(outsideeyes.sweep(self.p, NOW, given=many)["captured"]), 3)
        with mock.patch.object(selfaware, "predicted_asks", return_value=[("FEATURE", "add dark mode toggle settings page")]):
            self.assertEqual(len(selfaware.boundary(self.p)), 1)

    def test_a_finding_from_before_the_window_is_not_counted(self):
        (tid,) = self.file()
        b = next(b for b in c.load_briefs(self.p) if b.id == tid)
        b.meta["created"] = c.iso(time.time() - 90 * 86400)
        c.save_brief(self.p, b)
        self.assertEqual(selfaware.report(self.p, 30)["outside_eyes"]["filed"], 0)
