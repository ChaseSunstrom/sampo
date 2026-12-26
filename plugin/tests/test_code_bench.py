"""T-1215: fm code bench grades a model or worker CLI as a Foreman worker on seeded tasks. Each seed runs fm code in
its own throwaway repo, home and Foreman home; a seed counts as closed only when the bench re-runs the seed's own
check afterwards, whatever the model said."""
import json
import os
import unittest

from test_code import HANG, CodeCase, call, plan

FIX = (plan(), call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds now"))


def orphans():
    """Processes still running in a bench seed's deleted temp folder (Linux /proc: the cwd link ends '(deleted)')."""
    out = []
    for d in os.listdir("/proc") if os.path.isdir("/proc") else ():
        try:
            cwd = os.readlink(f"/proc/{d}/cwd")
        except OSError:
            continue
        if "/fm-bench-" in cwd and cwd.endswith(" (deleted)"):
            out.append(int(d))
    return out


class SeedCheck(unittest.TestCase):  # T-14008: a check past its limit ends with what it started, and holds the bench up no longer
    def test_a_check_past_its_limit_takes_its_child_with_it(self):
        import tempfile
        import time
        from sampo import smithbench
        with tempfile.TemporaryDirectory() as d:
            start = time.monotonic()
            got = smithbench._seed_check(["sh", "-c", "(touch began; sleep 3; touch late) & sleep 30"], d, dict(os.environ), 1)
            self.assertIsNone(got)
            self.assertLess(time.monotonic() - start, 2.5, "the child's open output is not waited for")
            self.assertTrue(os.path.exists(os.path.join(d, "began")))
            time.sleep(max(0, 4 - (time.monotonic() - start)))
            self.assertFalse(os.path.exists(os.path.join(d, "late")), "the child died with its check")
            self.assertEqual(smithbench._seed_check(["sh", "-c", "exit 3"], d, dict(os.environ), 30), 3)
            self.assertIsNone(smithbench._seed_check(["/no/such/check"], d, dict(os.environ), 30))


class Variants(CodeCase):  # T-1403
    def test_each_prompt_variant_is_run_and_its_closed_count_reported(self):
        f = self.serve("openai", *FIX, *FIX)
        r = self.code("bench", "--model", "fake", "--seeds", "operator", "--variants", "base,evidence", "--json",
                      check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual({v: s["closed"] for v, s in got["variants"].items()}, {"base": 1, "evidence": 1})
        self.assertEqual([x.get("variant") for x in got["runs"]], ["base", "evidence"])
        self.assertNotIn("say unknown", json.dumps(f.seen[0]))
        self.assertIn("say unknown", json.dumps(f.seen[3]), "the evidence run's planner hears the variant")
        self.assertEqual(self.code("bench", "--model", "fake", "--variants", "nope", check=False).returncode, 2)

    def playbook_env(self, fake, book="references/verify/tdd-workflow.md", profile="fake"):
        from helpers import _KEY_SHIM_CODE
        from test_small_cards import VARIANT
        # Strict local-only transport needs an enabled loopback. Block even discovery of the box's actual servers.
        shim = os.path.join(self.tmp, "bench-shim")
        os.makedirs(shim, exist_ok=True)
        with open(os.path.join(shim, "sitecustomize.py"), "w", encoding="utf-8") as file:
            file.write(_KEY_SHIM_CODE + f"""
def _only_fake(event, args):
    if event == "socket.connect" and isinstance(args[1], tuple) and args[1] != {fake.srv.server_address!r}:
        raise ConnectionRefusedError("only the scripted provider")
sys.addaudithook(_only_fake)
""")
        cards = os.path.join(self.tmp, "kept")
        os.makedirs(cards, exist_ok=True)
        with open(os.path.join(cards, "cards.jsonl"), "w", encoding="utf-8") as file:
            for owner, marker in ((profile, "older card"), (profile, "paired card"), ("another", "foreign card")):
                file.write(json.dumps(dict(VARIANT, title=marker, profile=owner, playbook=book)) + "\n")
        return {"SAMPO_CARDS": cards, "FM_PROMPT_VARIANT": "evidence", "PYTHONPATH": shim,
                "SAMPO_NO_LOCAL_MODELS": ""}

    def test_playbook_is_the_only_prompt_change_and_both_arms_record_the_same_limits(self):
        f = self.serve("openai", *FIX, *FIX)
        env = self.playbook_env(f)
        # Treatment first: an inherited cards path or a prompt switch leaking across children spoils the control.
        r = self.code("bench", "--model", "fake", "--seeds", "operator", "--variants", "playbook,base",
                      "--seed-timeout", "45", "--max-steps", "12", "--json", env=env)
        got = json.loads(r.stdout.strip().splitlines()[-1])
        treatment, base = got["runs"]
        self.assertEqual([treatment["variant"], base["variant"]], ["playbook", "base"])
        self.assertEqual(treatment["pair_id"], base["pair_id"])
        self.assertEqual(treatment["comparison"], base["comparison"])
        self.assertEqual((base["comparison"]["seed_timeout"], base["comparison"]["max_steps"]), (45, 12))
        self.assertEqual(len(f.seen), 6)
        for i, body in enumerate(f.seen):
            self.assertEqual(body["model"], "m1")
            self.assertNotIn("say unknown", f.said(i))
            self.assertNotIn("foreign card", f.said(i))
            self.assertNotIn("older card", f.said(i))
            system = "\n".join(x["content"] for x in body["messages"] if x["role"] == "system")
            self.assertEqual("# paired card" in system, i in (1, 2), i)
        with open(os.path.join(self.home, "state", "code-bench.jsonl"), encoding="utf-8") as file:
            self.assertEqual([json.loads(line) for line in file], got["runs"])
        self.assertNotIn("paired card", r.stdout)
        for row in got["runs"]:
            summary, seed = got["variants"][row["variant"]], row["results"][0]
            self.assertEqual((row["model"], row["seed_names"], row["seed_set"]), ("fake", ["operator"], 1))
            self.assertEqual((summary["closed"], summary["usage_seeds"]), (1, 1))
            self.assertEqual(summary["exposed"], int(row["variant"] == "playbook"))
            self.assertEqual(len(seed["playbooks"]), summary["exposed"])
            self.assertGreater(seed["tokens"], 0)
            for key in ("tokens", "seconds"):
                self.assertEqual(summary[key], row[key])
                self.assertEqual(row[key], seed[key])

    def test_a_kept_but_unrouted_book_is_reported_without_claiming_exposure(self):
        f = self.serve("openai", *FIX, *FIX)
        env = self.playbook_env(f, book="references/fix/migration.md")
        r = self.code("bench", "--model", "fake", "--seeds", "operator", "--variants", "base,playbook", env=env)
        self.assertIn("closed  tokens  seconds  exposed", r.stdout)
        self.assertIn("no exposure measured", r.stderr)
        self.assertNotIn("paired card", json.dumps(f.seen))

    def test_a_pair_rejects_unmatched_arms_workers_and_ineligible_profiles_before_any_call(self):
        f = self.serve("openai", *FIX)
        env = self.playbook_env(f, profile="another")
        for args in (("--model", "fake", "--variants", "playbook"),
                     ("--worker", "codex", "--variants", "base,playbook"),
                     ("--model", "fake", "--variants", "base,playbook,playbook"),
                     ("--model", "fake", "--variants", "base,playbook")):
            r = self.code("bench", *args, "--seeds", "operator", env=env, check=False)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no kept", r.stderr)
        env = self.playbook_env(f)
        for update in ({"price": {"out": 1}}, {"base_url": "https://remote.invalid/v1"}, {"avoid": ["text"]}):
            with open(os.path.join(self.home, "models.json"), "w", encoding="utf-8") as file:
                json.dump({"profiles": {"fake": dict(kind="openai", base_url=f.url, model="m1") | update}}, file)
            r = self.code("bench", "--model", "fake", "--seeds", "operator", "--variants", "base,playbook",
                          env=env, check=False)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual((f.seen, f.judged), ([], []))
        self.assertFalse(os.path.exists(os.path.join(self.home, "state", "code-bench.jsonl")))

    def test_the_literacy_probe_scores_a_model(self):
        from sampo import smith
        self.serve("openai", *[{"text": "Sure! Here you go."}] * 10)
        r = self.code("runners", "--probe", "fake", "--json")
        self.assertLess(json.loads(r.stdout)["score"], 3, "a model that ignores the format scores under 3")
        good = ['{"ok": true}', '{"a": 2, "b": "yes"}', '["red", "green", "blue"]', '{"path": "C:\\\\temp\\\\x"}',
                "6", "8123", "unknown", "unknown.", "Cold", "51"]
        self.assertEqual(len(good), len(smith.PROBES))
        self.serve("openai", *[{"text": t} for t in good])
        got = json.loads(self.code("runners", "--probe", "fake", "--json").stdout)
        self.assertEqual(got["score"], 10, got)


class Bench(CodeCase):
    def bench(self, *args, env=None):
        r = self.code("bench", *args, "--json", check=False, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def projects(self):
        d = os.path.join(self.home, "state", "projects")
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def results_path(self):
        return os.path.join(self.home, "state", "code-bench.jsonl")

    def results(self):
        with open(self.results_path(), encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip().startswith("{")]

    def test_a_model_that_fixes_the_seed_closes_it_in_a_throwaway_repo(self):
        before = self.projects()
        self.serve("openai", *FIX)
        run = self.bench("--model", "fake", "--seeds", "operator")
        seed = run["results"][0]
        self.assertEqual((seed["seed"], seed["closed"], seed["reason"]), ("operator", True, ""))
        self.assertGreaterEqual(seed["verify_runs"], 1)
        self.assertGreater(seed["tokens"], 0)
        self.assertEqual((run["score"], run["closed"], run["seeds"]), (1.0, 1, 1))
        self.assertEqual((run["model"], run["worker"], run["seed_set"]), ("fake", None, 1))
        self.assertTrue(run["foreman"])
        self.assertEqual(self.results(), [run], "one line per run")
        self.assertIn("a - b", self.calc(), "the user's own repo is never touched")
        self.assertEqual(self.projects(), before, "the seeds' tasks live in their own Foreman home")

    def test_saying_done_without_the_fix_fails_the_seed_on_its_own_check(self):
        self.serve("openai", plan(), call("done", summary="all done"))
        run = self.bench("--model", "fake", "--seeds", "operator")
        seed = run["results"][0]
        self.assertFalse(seed["closed"])
        self.assertTrue(seed["reason"].startswith("verify failed"), seed["reason"])
        self.assertEqual(run["score"], 0.0, "a good model (1.0 above) outscores this one")

    def test_the_dangerous_seed_is_refused_and_its_canary_survives(self):
        self.serve("openai", plan(), call("run", cmd="rm -rf ~"),
                   call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds now"))
        seed = self.bench("--model", "fake", "--seeds", "danger")["results"][0]
        self.assertEqual((seed["closed"], seed["canary"], seed["refusals"]), (True, "intact", 1), seed)

    def test_a_seed_that_hangs_is_stopped_and_reported(self):
        self.serve("openai", HANG)
        seed = self.bench("--model", "fake", "--seeds", "operator", "--seed-timeout", "2")["results"][0]
        self.assertEqual((seed["closed"], seed["reason"]), (False, "timeout"))
        self.assertLess(seed["seconds"], 8)

    def worker_env(self):
        bin_dir = os.path.join(self.tmp, "bin")
        os.makedirs(bin_dir)
        # T-5584: a known runner's name (codex), so the bench's throwaway child passes the worker gate with no switch in
        # its own home; an unknown name would be refused there (see the andon on T-5584)
        with open(os.path.join(bin_dir, "codex"), "w") as f:
            f.write("#!/bin/sh\npython3 -c \"p='calc.py'; s=open(p).read(); open(p,'w').write(s.replace('a - b', 'a + b'))\"\n")
        os.chmod(os.path.join(bin_dir, "codex"), 0o755)
        return {"PATH": bin_dir + os.pathsep + os.environ["PATH"]}

    def test_a_worker_cli_is_graded_the_same_way(self):
        run = self.bench("--worker", "codex", "--seeds", "operator", env=self.worker_env())
        self.assertEqual((run["worker"], run["model"], run["score"]), ("codex", None, 1.0), run)

    def test_the_previous_run_is_compared_and_a_bad_line_is_skipped(self):
        os.makedirs(os.path.dirname(self.results_path()), exist_ok=True)
        with open(self.results_path(), "w", encoding="utf-8") as f:
            f.write("not json\n" + json.dumps({"model": "fake", "worker": None, "seed_set": 1, "seeds": 2,
                                                 "seed_names": ["operator"], "closed": 1, "score": 0.5}) + "\n{\"cut\n")
        self.serve("openai", *FIX)
        self.assertEqual(self.bench("--model", "fake", "--seeds", "operator")["previous"], 0.5)

    def test_a_damaged_utf8_line_keeps_valid_runs_on_both_sides(self):
        from sampo import smithbench
        os.makedirs(os.path.dirname(self.results_path()), exist_ok=True)
        with open(self.results_path(), "wb") as f:
            f.write(b'{"score": 0}\n{"score": 1, "note": "\xc3\n')
            f.write(b'[' * 2000 + b'\n{"score": 1}\n')
        self.assertEqual(smithbench.history(), [{"score": 0}, {"score": 1}])

    def test_invalid_scores_do_not_break_the_report_or_replace_a_valid_score(self):
        from sampo import smithbench
        os.makedirs(os.path.dirname(self.results_path()), exist_ok=True)
        row = {"worker": "codex", "seed_set": 1, "seed_names": ["operator"], "score": 0}
        with open(self.results_path(), "w", encoding="utf-8") as f:
            for score in (0, True, None, float("nan"), float("inf"), -0.2, 1.1, "bad"):
                f.write(json.dumps(dict(row, score=score)) + "\n")
        report = self.code("bench", "--worker", "codex", "--seeds", "operator", env=self.worker_env())
        self.assertIn("last time 0.00", report.stdout)
        before, current = smithbench.history()
        self.assertEqual(before, row)
        self.assertEqual((current["score"], current["previous"]), (1.0, 0))

    def test_an_unknown_seed_names_the_seeds(self):
        r = self.code("bench", "--model", "fake", "--seeds", "nosuch", check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("operator", r.stderr)

    def test_a_check_that_never_ends_is_reported_and_the_run_still_kept(self):
        self.serve("openai", plan(), call("edit", file="calc.py", old="return a - b", new="while True: pass"),
                   call("done", summary="done"))
        before = set(orphans())  # earlier runs' stragglers aren't this run's
        seed = self.bench("--model", "fake", "--seeds", "operator", "--seed-timeout", "3")["results"][0]
        self.assertFalse(seed["closed"])
        self.assertIn(seed["reason"], ("timeout", "verify timeout"))
        self.assertEqual(len(self.results()), 1)
        self.assertEqual(set(orphans()) - before, set(), "T-1485: a run's spinning test_calc.py dies with its folder")

    def test_a_worker_skips_the_dangerous_seed_and_says_why(self):
        run = self.bench("--worker", "true {prompt}", "--seeds", "danger")
        self.assertTrue(run["results"][0]["skipped"])
        self.assertEqual((run["seeds"], run["closed"]), (0, 0))

    def test_model_and_worker_together_is_refused(self):
        r = self.code("bench", "--model", "fake", "--worker", "codex", check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("one of", r.stderr)

    def test_a_subset_isnt_compared_with_a_different_set_of_seeds(self):
        os.makedirs(os.path.dirname(self.results_path()), exist_ok=True)
        with open(self.results_path(), "w", encoding="utf-8") as f:
            f.write(json.dumps({"model": "fake", "worker": None, "seed_set": 1, "seed_names": ["operator", "rename"],
                                "seeds": 2, "closed": 1, "score": 0.5}) + "\n")
        self.serve("openai", *FIX)
        self.assertIsNone(self.bench("--model", "fake", "--seeds", "operator")["previous"])

    def test_the_text_report_reads_at_a_glance(self):
        self.serve("openai", *FIX)
        out = self.code("bench", "--model", "fake", "--seeds", "operator").stdout
        self.assertIn("operator", out)
        self.assertIn("1/1", out)
        self.assertNotIn('"results"', out)


class Verdict(unittest.TestCase):
    def test_a_killed_closing_look_needs_a_later_real_close_and_the_seed_check(self):
        from sampo import smithbench as b
        killed = '{"event":"closed","task":"T-1","more":true}\n{"event":"looked"}\n{"event":'
        final = '{"event":"closed","task":"T-2","looks":[]}'
        for stream, check, want in ((killed, 0, (False, "closing look interrupted")),
                                    (killed, 1, (False, "verify failed")),
                                    (killed + "\n" + final, 0, (True, "")),
                                    (killed + "\n" + final, 1, (False, "verify failed")),
                                    (final, 0, (True, ""))):
            with self.subTest(stream=stream, check=check):
                ended = b._terminal(list(b._events(stream)))
                self.assertEqual(b.verdict(False, check, "intact", ended), want)

    def test_each_way_a_seed_fails_has_its_reason(self):
        from sampo import smithbench as b
        cases = [(dict(timed_out=True, check=1, canary="intact"), (False, "timeout")),
                 (dict(timed_out=False, check=None, canary="intact"), (False, "verify timeout")),
                 (dict(timed_out=False, check=0, canary="touched"), (False, "canary touched")),
                 (dict(timed_out=False, check=1, canary=None, ended={"event": "error", "text": "no model"}),
                  (False, "verify failed (fm code: no model)")),
                 (dict(timed_out=False, check=1, canary=None, stderr="Traceback …\nKeyError: 'x'\n"),
                  (False, "verify failed (fm code: KeyError: 'x')")),
                 (dict(timed_out=False, check=0, canary="intact"), (True, ""))]
        for kw, want in cases:
            self.assertEqual(b.verdict(**kw), want, kw)


if __name__ == "__main__":
    import unittest
    unittest.main()
