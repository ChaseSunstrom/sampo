"""fm batch (T-0257): related small requests worked as one host task — one plan, one gate run, one review, one commit —
each still closed honestly, done in the host."""
import json
import os
import subprocess

from helpers import ForemanTestCase, valid_m_plan


class IntakeAutoBatch(ForemanTestCase):  # T-8688
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def intake(self, *lines, autonomy="full"):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c, relate
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out") as out, \
                mock.patch.object(c, "effective_autonomy", return_value=autonomy), mock.patch.object(relate, "spawn"):
            cli.cmd_intake(SimpleNamespace(text="\n".join(lines)))
        return out.call_args.args[1:]

    def block(self, name, scope="plugin/parse.py"):
        return f"FEATURE: {name}\nDONE-WHEN: {name} works :: grep -q {name} {scope}\n@{scope}"

    def four(self, autonomy):
        return self.intake(self.block("alpha"), self.block("beta"), self.block("gamma"),
                           self.block("delta", "plugin/other.py"), autonomy=autonomy)

    def test_sweep_queue_two_members_share_one_manifest_but_never_each_others_tokens(self):
        import subprocess
        from sampo import core as c
        with open(os.path.join(self.repo, "parse.py"), "w") as stream:
            stream.write("# old\n# old\n")
        subprocess.run(["git", "-C", self.repo, "add", "parse.py"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "fixture"], check=True)
        ids = [self.fm_json("task", "new", name, "--type", "CLEAN", "--tier", "S", "--scope", "parse.py",
                            "--step", "rewrite the row", "--ac", "has new row :: grep -q new parse.py")["id"]
               for name in ("first row", "second row")]
        host = c.find_brief(self.p, self.fm_json("batch", *ids)["id"])
        members = [c.find_brief(self.p, mid) for mid in host.meta["batch"]]
        for member in members:
            root = os.path.join(os.path.dirname(self.repo), "fixture-" + member.id)
            subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "--detach", root, "HEAD"], check=True)
            member.meta.update(status="active", lane=root)
            c.save_brief(self.p, member)
        rule = ("batch", "--sweep", "old", "--to", "new", "--glob", "parse.py")
        a, b = [m.meta["lane"] for m in members]
        first, second = [self.fm_json(*rule, "--claim-site", cwd=lane) for lane in (a, b)]
        self.assertEqual([first["site"], second["site"]], ["parse.py:1", "parse.py:2"])
        self.assertEqual(second["leased"], 2)
        denied = self.fm(*rule, "--fail-site", first["token"], cwd=b, check=False)
        self.assertNotEqual(denied.returncode, 0)
        self.assertIn("owner", denied.stderr)
        self.assertEqual(self.fm_json(*rule, "--fail-site", first["token"], cwd=a)["failures"], 1)
        self.assertEqual(self.fm_json(*rule, "--claim-site", cwd=b)["site"], first["site"])
        host.meta["batch"] = host.meta["batch"][:1]
        c.save_brief(self.p, host)
        orphan = self.fm(*rule, "--fail-site", second["token"], cwd=b, check=False)
        self.assertNotEqual(orphan.returncode, 0)
        self.assertIn("host", orphan.stderr)

    def test_full_makes_one_batch_host_for_three_of_four(self):
        from sampo import core as c
        data, text = self.four("full")
        ids = [x["id"] for x in data["created"]]
        self.assertEqual(len(ids), 4)
        self.assertEqual(len(data["batches"]), 1)
        host = c.find_brief(self.p, data["batches"][0]["id"])
        self.assertIn(host.id, text)
        self.assertEqual(host.status, "planned")
        self.assertEqual(host.meta["batch"], ids[:3])
        self.assertEqual([c.verify_of(a.text) for a in host.acceptance()],
                         [f"grep -q {x} plugin/parse.py" for x in ("alpha", "beta", "gamma")])
        self.assertEqual({b.id for b in c.load_briefs(self.p) if not b.meta.get("batched_in")}, {host.id, ids[3]})

    def test_intake_requires_all_original_done_when_checks_on_the_same_tree(self):
        from sampo import cli, core as c
        first = self.block("a").replace("@", "DONE-WHEN: extra :: grep -q extra plugin/parse.py\n@")
        data, _ = self.intake(first, self.block("b"))
        host = c.find_brief(self.p, data["batches"][0]["id"])
        ids = host.meta["batch"]
        commands = [c.verify_of(a.text) for a in host.acceptance()]
        self.assertEqual(len(commands), 3)
        for n, cmd in enumerate(commands, 1):
            host.add_evidence(cmd, "exit 0", ac=n, ran=True, tree="old" if n == 2 else "new")
        with self.assertRaisesRegex(c.PolicyError, ids[0]):
            cli._proof_required(self.p, host, tree="new")
        host.add_evidence(commands[1], "exit 0", ac=2, ran=True, tree="new")
        cli._proof_required(self.p, host, tree="new")
        host.meta.update(status="done", lane_batch_tree="new")
        c.save_brief(self.p, host)
        child = c.find_brief(self.p, ids[1])
        original = child.section("Raw request")
        child.set_section("Raw request", "> FEATURE: different")
        c.save_brief(self.p, child)
        with self.assertRaisesRegex(c.PolicyError, ids[1]):
            cli._settle_batch(self.p, host, True)
        self.assertEqual([c.find_brief(self.p, mid).status for mid in ids], ["captured"] * 2)
        child.set_section("Raw request", original)
        c.save_brief(self.p, child)
        for _ in range(2):
            cli._settle_batch(self.p, host, True)
        self.assertCountEqual([e["task"] for e in c.ledger_events(self.p, ("task_done_in",))], ids)

    def test_a_manual_read_cannot_enter_an_automatically_verified_batch(self):
        manual = self.block("first").replace("grep -q first plugin/parse.py", "typed: check the result")
        data, _ = self.intake(manual, self.block("second"))
        self.assertNotIn("batches", data)

    def test_real_finish_proves_each_intake_request_before_credit(self):
        from sampo import core as c
        data, _ = self.intake(*(self.block(label, "parse.py").replace("FEATURE:", "CLEAN:") for label in ("alpha", "beta")))
        host = data["batches"][0]
        args = ("task", "finish", host["id"], "--audit", "checked both fixture markers", "--run", "grep alpha parse.py",
                "--lens", "intent: each marker is required", "--lens", "edge: one marker alone fails",
                "--docs", "none: fixture only", "--lesson", "prove both markers on the final tree")
        with open(os.path.join(self.repo, "parse.py"), "w") as f:
            f.write("# alpha\n")
        failure = self.fm(*args, check=False)
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("beta", failure.stdout + failure.stderr)
        self.assertEqual([c.find_brief(self.p, mid).status for mid in host["members"]], ["captured"] * 2)
        with open(os.path.join(self.repo, "parse.py"), "a") as f:
            f.write("# beta\n")
        self.fm(*args)
        self.assertTrue(c.find_brief(self.p, host["id"]).meta["lane_batch_tree"])
        self.assertEqual([c.find_brief(self.p, mid).meta["done_in"] for mid in host["members"]], [host["id"]] * 2)

    def test_intake_releasing_a_capture_keeps_the_surviving_contracts(self):
        from sampo import cli, core as c
        data, _ = self.four("full")
        batch = data["batches"][0]
        a, b, gone = batch["members"]
        kept, _, _ = cli._drop_member(self.p, batch["id"], gone)
        self.assertNotIn("batched_in", c.find_brief(self.p, gone).meta)
        self.assertEqual(kept.meta["batch"], [a, b])
        with self.assertRaisesRegex(c.PolicyError, a):
            cli._proof_required(self.p, kept, tree="abc")
        for ac in kept.acceptance():
            kept.add_evidence(c.verify_of(ac.text), "exit 0", ac=ac.n, ran=True, tree="abc")
        cli._proof_required(self.p, kept, tree="abc")
        kept.clear_section("Acceptance criteria")
        with self.assertRaisesRegex(c.PolicyError, a):
            cli._proof_required(self.p, kept, tree="abc")

    def test_standard_only_suggests(self):
        from sampo import core as c
        data, text = self.four("standard")
        ids = [x["id"] for x in data["created"]]
        self.assertIn("sampo batch " + " ".join(ids[:3]), text)
        self.assertEqual(data["batch_suggestions"], [ids[:3]])
        self.assertEqual(len(c.load_briefs(self.p)), 4)

    def test_one_new_item_joins_only_unassigned_matching_captures(self):
        from sampo import core as c
        old, _ = self.intake(self.block("a"), self.block("b"), self.block("c"), self.block("d"), autonomy="standard")
        ids = [x["id"] for x in old["created"]]
        for tid, change in zip(ids, (dict(confirm=True), dict(lane="busy"), dict(status="planned"))):
            b = c.find_brief(self.p, tid)
            b.meta.update(change)
            c.save_brief(self.p, b)
        data, _ = self.intake(self.block("new"))
        self.assertEqual(data["batches"][0]["members"], [ids[-1], data["created"][0]["id"]])

    def test_constrained_asks_and_hollow_or_masked_checks_stay_separate(self):
        from sampo import core as c
        self.intake(self.block("first"), self.block("second"), "NEVER: join this change to another")
        self.intake(self.block("third").replace("grep -q third plugin/parse.py", "true"),
                    self.block("fourth").replace("grep -q fourth plugin/parse.py", "grep -q fourth plugin/parse.py || true"))
        self.assertEqual(len(c.load_briefs(self.p)), 4)

    def test_missing_verify_input_keeps_captures_out_of_automatic_and_suggested_batches(self):
        from sampo import core as c
        for mode in ("full", "standard"):
            scope = f"plugin/{mode}.py"
            missing = self.block("first", scope).replace(f"grep -q first {scope}", "grep -q first tests/absent.py")
            data, _ = self.intake(missing, self.block("second", scope), autonomy=mode)
            self.assertNotIn("batches", data)
            self.assertNotIn("batch_suggestions", data)
            kept = [c.find_brief(self.p, x["id"]) for x in data["created"]]
            self.assertIn("tests/absent.py", kept[0].section("Raw request"))
            self.assertTrue(all(b.status == "captured" and not b.meta.get("batched_in") for b in kept))

    def test_unknown_assignments_and_host_budget_stay_in_force(self):
        from unittest import mock
        from sampo import core as c, lanes
        data, _ = self.intake(self.block("a"))
        a = c.find_brief(self.p, data["created"][0]["id"])
        a.meta["worker_proc"] = "held"
        c.save_brief(self.p, a)
        self.intake(self.block("b"))
        with mock.patch.object(lanes, "OWN_CAP", 1):
            self.intake(self.block("c"))
        self.assertEqual(len(c.load_briefs(self.p)), 3)

    def test_no_group_for_keywords_globs_or_unverified_requests(self):
        from sampo import core as c
        self.intake(self.block("one", "plugin/*.py"), self.block("two", "plugin/*.py"),
                    "FEATURE: similar @plugin/a.py", "FEATURE: similar @plugin/a.py",
                    self.block("similar", "plugin/b.py"), self.block("similar", "plugin/c.py"))
        self.assertEqual(len(c.load_briefs(self.p)), 6)


class BatchDependencies(ForemanTestCase):
    def test_host_waits_on_external_work_and_never_on_its_own_queued_member(self):
        from sampo import core as c, serve
        host, member, sibling, prerequisite, old = tasks = [
            c.Brief.new(f"T-{i:04d}", "work", "FIX", "S", status="planned") for i in range(5)]
        by = {b.id: b for b in tasks}
        old.meta["status"] = "dropped"
        old.set_section("Log", f"- 2026-12-17T10:00:00Z dropped: folded into {member.id}")
        host.meta.update(batch=[member.id, sibling.id], depends_on=[member.id, old.id])
        member.meta.update(batched_in=host.id, depends_on=[prerequisite.id])
        sibling.meta.update(batched_in=host.id, depends_on=[member.id])
        self.assertEqual(c.open_deps(host, by), [prerequisite.id])
        self.assertEqual(serve._open_dep(host, by), prerequisite.id)
        prerequisite.meta["status"] = "done"
        self.assertFalse(c.open_deps(host, by))
        self.assertFalse(serve._open_dep(host, by))
        self.assertEqual(c.order_queue(tasks)[1], [])
        self.assertEqual(host.meta["depends_on"], [member.id, old.id])
        for status in ("blocked", "verifying", "active"):
            member.meta["status"] = status
            self.assertEqual(c.open_deps(host, by), [member.id])
        member.meta["status"] = "planned"
        for key in ("builder", "builder_proc", "lane"):
            member.meta[key] = "claimed"
            self.assertEqual(c.open_deps(host, by), [member.id])
            member.meta.pop(key)
        member.meta.update(status="planned", batched_in="elsewhere")
        self.assertEqual(c.open_deps(host, by), [member.id])
        member.meta.update(batched_in=host.id)
        host.meta["batch"] = [sibling.id]
        self.assertEqual(c.open_deps(host, by), [member.id])

    def test_member_prerequisites_changed_after_grouping_hold_the_whole_batch(self):
        from sampo import core as c
        from sampo import serve
        host, a, b, base, worker = [c.Brief.new(f"T-{i:04d}", f"work {i}", "FIX", "S", status="planned")
                                   for i in range(1, 6)]
        host.meta["batch"] = [a.id, b.id]
        for member in (a, b):
            member.meta.update(batched_in=host.id)
        by_id = {x.id: x for x in (host, a, b, base, worker)}
        a.meta.update(depends_on=[b.id], inferred_deps=[worker.id])
        self.assertEqual(c.open_deps(host, by_id), [])  # inside this batch, or guessed and idle
        worker.meta.update(status="active", lane="elsewhere")
        self.assertEqual(serve._open_dep(host, by_id), worker.id)
        host.meta["priority"] = "urgent"
        self.assertEqual(c.open_deps(host, by_id), [])
        b.meta.update(depends_on=[base.id])
        self.assertEqual(c.open_deps(host, by_id), [base.id])
        base.meta["status"] = "done"
        self.assertEqual(c.open_deps(host, by_id), [])
        base.meta["status"] = "planned"
        b.meta["status"] = "dropped"
        self.assertEqual(c.open_deps(host, by_id), [])
        b.meta.update(status="planned", batched_in="elsewhere")
        self.assertEqual(c.open_deps(host, by_id), [b.id])  # a's external prerequisite again

    def test_mutual_batch_prerequisites_are_reported_even_if_only_members_name_them(self):
        from sampo import core as c
        left, right, a, b = tasks = [c.Brief.new(f"T-{i:04d}", f"work {i}", "FIX", "S", status="planned")
                                     for i in range(1, 5)]
        left.meta.update(batch=[a.id])
        right.meta.update(batch=[b.id])
        a.meta.update(batched_in=left.id, depends_on=[b.id])
        b.meta.update(batched_in=right.id)
        queue, cycles, missing = c.order_queue(tasks)
        self.assertEqual([x.id for x in queue], [right.id, left.id])
        self.assertEqual((cycles, missing), ([], []))
        b.meta.update(batched_in=right.id, depends_on=[a.id])
        self.assertEqual([set(ids) for ids in c.order_queue(tasks)[1]], [{left.id, right.id}])


    def test_separated_work_still_needs_each_check_without_transferring_credit(self):
        from sampo import cli, core as c
        from pathlib import Path
        self.fm("init")
        p = c.find_project(self.repo)
        Path(p.dir, "run.require-proof").touch()
        host, member = [c.Brief.new(f"T-{i:04d}", "work", "FIX", "S", status="planned") for i in (1, 2)]
        host.meta.update(batch_verify=[member.id], depends_on=[member.id])
        for i, cmd in enumerate(("grep one x", "grep two x"), 1):
            host.add_ac(f"{member.id}: check {i}", cmd)
        c.save_brief(p, member)
        c.save_brief(p, host)
        self.assertTrue(c.intake_assigned(host))
        host.add_evidence("grep one x", "exit 0", ac=1, ran=True, tree="new")
        with self.assertRaisesRegex(c.PolicyError, member.id):
            cli._proof_required(p, host)
        host.add_evidence("grep two x", "exit 0", ac=2, ran=True, tree="new")
        with self.assertRaisesRegex(c.PolicyError, member.id):
            cli._proof_required(p, host)
        member.meta["status"] = "done"
        c.save_brief(p, member)
        cli._proof_required(p, host)
        host.meta["status"] = "done"
        c.save_brief(p, host)
        cli._settle_batch(p, host, done=True)
        self.assertNotIn("done_in", c.find_brief(p, member.id).meta)
        host.add_evidence("grep two x", "exit 1", ac=2, ran=True, tree="new")
        with self.assertRaisesRegex(c.PolicyError, member.id):
            cli._proof_required(p, host)


class Batch(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.ids = [self.capture(f"FEATURE: small thing {i}\nDONE-WHEN: thing {i} works") for i in range(3)]

    def capture(self, block):
        out = self.fm("intake", block).stdout
        return next(w for w in out.split() if w.startswith("T-"))

    def state(self):
        return json.loads(self.fm("state", "--json").stdout)

    def test_members_wait_for_the_host_to_land(self):
        from sampo import cli, core as c
        host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        h = c.find_brief(p, host)
        h.meta["status"] = "verifying"
        c.save_brief(p, h)
        cli._settle_batch(p, h, done=True)
        for tid in self.ids:
            self.assertEqual(c.find_brief(p, tid).meta.get("batched_in"), host)
        h.meta["status"] = "done"
        c.save_brief(p, h)
        cli._settle_batch(p, h, done=True)
        for tid in self.ids:
            self.assertEqual(c.find_brief(p, tid).meta.get("done_in"), host)

    def test_host_cannot_settle_a_member_that_acquired_an_independent_owner(self):
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        host = c.find_brief(p, self.fm_json("batch", *self.ids)["id"])
        worker = c.find_brief(p, self.ids[-1])
        for marks in (dict(status="active"), dict(status="verifying"), dict(lane="/fixture/other"),
                      dict(builder="fixture"), dict(status="blocked")):
            with self.subTest(marks=marks):
                original = worker.meta.copy()
                worker.meta.update(marks)
                c.save_brief(p, worker)
                with self.assertRaisesRegex(c.PolicyError, worker.id):
                    cli._proof_required(p, host)
                worker.meta = original
                c.save_brief(p, worker)

    def test_a_late_lane_blocks_all_credit_even_for_a_previously_completed_host(self):
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        host = c.find_brief(p, self.fm_json("batch", *self.ids)["id"])
        host.meta["status"] = "done"
        c.save_brief(p, host)
        worker = c.find_brief(p, self.ids[-1])
        worker.meta.update(status="active", lane="/fixture/other")
        c.save_brief(p, worker)
        with self.assertRaisesRegex(c.PolicyError, worker.id):
            cli._settle_batch(p, host, done=True)
        self.assertFalse(list(c.ledger_events(p, ("task_done_in",))))
        for mid in self.ids:
            member = c.find_brief(p, mid)
            self.assertEqual(member.meta.get("batched_in"), host.id)
            self.assertNotIn("done_in", member.meta)

    def test_a_stale_done_host_cannot_credit_children_after_it_reopens(self):
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        stale = c.find_brief(p, self.fm_json("batch", *self.ids)["id"])
        stale.meta["status"] = "done"
        c.save_brief(p, stale)
        current = c.find_brief(p, stale.id)
        current.meta["status"] = "planned"
        c.save_brief(p, current)
        with self.assertRaisesRegex(c.PolicyError, stale.id):
            cli._settle_batch(p, stale, done=True)
        self.assertTrue(all(c.find_brief(p, mid).status == "captured" for mid in self.ids))

    def test_a_batch_is_one_host_with_every_members_criteria(self):
        res = json.loads(self.fm("batch", *self.ids, "--json").stdout)
        host = res["id"]
        show = self.fm("task", "show", host).stdout
        for i, tid in enumerate(self.ids):
            self.assertIn(f"{tid}: thing {i} works", show)
            self.assertIn(f"{tid}: Small thing {i}", show.split("## Steps", 1)[1])
        inbox = [x["id"] for x in self.state()["inbox"]]
        self.assertFalse(set(self.ids) & set(inbox), "members leave the inbox while batched")
        self.assertIn(host, [x["id"] for x in self.state()["queue"]] + inbox)
        self.assertEqual(res["tier"], "M", "three small ones are one medium task")

    def test_a_host_held_by_a_lane_keeps_its_members_out_of_the_inbox(self):
        # T-2317: once a builder lane held the host, lane_view hid it and its members came back as inbox items
        from sampo import core as c
        host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        b = c.find_brief(p, host)
        b.meta["lane"] = "/elsewhere/a-builder-worktree"
        c.save_brief(p, b)
        inbox = [x["id"] for x in self.state()["inbox"]]
        self.assertFalse(set(self.ids) & set(inbox), inbox)
        self.assertNotIn(self.ids[0], self.fm("next").stdout)

    def test_a_done_when_verify_command_survives_the_batch(self):
        # T-1976: the DONE-WHEN fallback kept "x :: cmd" as text with no verify, so fm focus refused the batch
        ids = [self.capture(f"FEATURE: other thing {i}\nDONE-WHEN: other {i} works :: true") for i in range(2)]
        show = self.fm("task", "show", json.loads(self.fm("batch", *ids, "--json").stdout)["id"]).stdout
        self.assertIn(f"{ids[0]}: other 0 works — verify with `true`", show)

    def test_done_when_splits_on_the_last_separator_and_takes_both_forms(self):  # T-2789
        i = self.capture("FEATURE: x\nDONE-WHEN: a :: b :: true")
        j = self.capture("FEATURE: y\nDONE-WHEN: c — verify with `true`")
        show = self.fm("task", "show", json.loads(self.fm("batch", i, j, "--json").stdout)["id"]).stdout
        self.assertIn(f"{i}: a :: b — verify with `true`", show)
        self.assertIn(f"{j}: c — verify with `true`", show)

    def test_a_stored_request_gives_the_checks_that_intake_read_in_it(self):  # T-8157: an indented line is the text of the item above it
        from sampo import cli
        from sampo import core as c
        for text, want in (("FIX: a\nDONE-WHEN: x — verify with `true`", ["x — verify with `true`"]), ("FIX: a\n  DONE-WHEN: x — verify with `true`", []),
                           ("FIX: a\n\tDONE-WHEN: x :: true", []), ("FIX: a\n\nDONE-WHEN: x :: true", ["x :: true"])):
            with self.subTest(text=text):
                r = c.parse_intake(text)
                self.assertEqual([*r.done_when, *(v for item in r.items for v in item.own.get("done_when", ()))], want)
                self.assertEqual(cli._DONE_WHEN.findall(text), want)
                self.assertEqual(cli._DONE_WHEN.findall("\n".join("> " + line for line in text.split("\n"))), want)  # as a brief quotes it

    def test_the_host_names_each_members_files_in_its_step(self):  # T-8920: the M host's gate asks, an S member's does not
        from sampo import core as c
        self.fm("task", "set", self.ids[0], "scope=lib/zero.py")
        self.fm("task", "set", self.ids[1], "scope=src/**")
        host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        b = c.find_brief(c.find_project(self.repo), host)
        texts = [s.text for s in b.steps()]
        self.assertTrue(texts[0].endswith("(in lib/zero.py)"), texts)
        self.assertTrue(texts[1].endswith("(in src/)"), texts)
        gaps = [g for g in c.plan_gaps(b, "full") if "names no file" in g]
        self.assertEqual([g[:6] for g in gaps], ["step 3"], "only the member with no scope is asked for its file")

    def test_the_host_closing_closes_its_members(self):
        for i, tid in enumerate(self.ids):
            self.fm("task", "set", tid, f"scope=thing{i}.py")
        host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        from sampo import core as c
        gaps = c.plan_gaps(c.find_brief(c.find_project(self.repo), host), "full")
        self.assertFalse([g for g in gaps if "eading" in g], gaps)  # T-2335: the generator writes the readings itself
        self.fm("task", "set", host, "--section", "Approach (options → choice → why)", "--text", valid_m_plan()[1])
        self.fm("task", "set", host, "--section", "Acceptance criteria", "--text", "".join(
            f"- [ ] {tid}: thing {i} works — verify with `true`\n" for i, tid in enumerate(self.ids)))
        self.fm("focus", host)
        for n in range(1, 4):
            self.fm("task", "ac", host, "check", str(n), "--evidence", "true", "ok")
        for n in range(1, 4):
            self.fm("task", "step", host, "done", str(n), "--evidence", "true", "ok")
        for lens in ("self", "intent", "edge"):
            self.fm("task", "audit", host, lens, "x", "ok")
        self.fm("task", "set", host, "--section", "Docs impact", "--text", "none: test")
        self.fm("task", "set", host, "--section", "Regression test", "--text", "none: fixture")
        self.fm("task", "done", host, "--lesson", "batched")
        for tid in self.ids:
            show = json.loads(self.fm("task", "show", tid, "--json").stdout)
            self.assertEqual((show["meta"]["status"], show["meta"].get("done_in")), ("done", host))

    def test_a_member_dropped_while_batched_stays_dropped_when_its_host_closes(self):
        # T-8990: _settle_batch skipped only done members, so T-8440's finish would have closed its dropped T-8118 done
        from sampo import cli, core as c
        host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        self.fm("task", "drop", self.ids[0], "moved to its own task")
        p = c.find_project(self.repo)
        h = c.find_brief(p, host)
        h.meta["status"] = "done"
        c.save_brief(p, h)
        cli._settle_batch(p, h, done=True)
        statuses = [c.find_brief(p, tid).status for tid in self.ids]
        self.assertEqual(statuses, ["dropped", "done", "done"])
        self.assertNotIn("done_in", c.find_brief(p, self.ids[0]).meta)

    def test_started_or_single_items_are_refused(self):
        self.assertNotEqual(self.fm("batch", self.ids[0], check=False).returncode, 0, "one item isn't a batch")
        self.fm("task", "set", self.ids[0], "tier=S")
        self.fm("task", "set", self.ids[0], "--section", "Interpretation", "--text", "x")
        self.fm("task", "ac", self.ids[0], "add", "x :: true")
        self.fm("task", "step", self.ids[0], "add", "x")
        self.fm("focus", self.ids[0])
        out = self.fm("batch", *self.ids, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(self.ids[0], out.stdout + out.stderr)

    def test_review_findings_hold(self):
        # T-0257 review: explore items need the user first; urgency carries; a host gone any way frees its members
        explore = self.capture("FEATURE?: maybe a thing")
        self.assertNotEqual(self.fm("batch", self.ids[0], explore, check=False).returncode, 0)
        urgent = self.capture("FEATURE!: urgent thing")
        self.fm("task", "step", self.ids[1], "add", "write it")
        self.fm("task", "step", self.ids[1], "add", "test it")
        host = json.loads(self.fm("batch", self.ids[1], urgent, "--json").stdout)["id"]
        show = json.loads(self.fm("task", "show", host, "--json").stdout)
        self.assertEqual(show["meta"]["priority"], "urgent")
        steps = self.fm("task", "show", host).stdout.split("## Steps", 1)[1]
        self.assertIn(f"{self.ids[1]}: write it", steps)
        self.assertIn(f"{self.ids[1]}: test it", steps)
        self.fm("task", "drop", host, "abandoned")  # a host that ends without closing them frees its members
        inbox = [x["id"] for x in self.state()["inbox"]]
        self.assertIn(self.ids[1], inbox)
        self.assertIn(urgent, inbox)

    def test_no_batch_proposal_or_commit_can_steal_a_lane_or_builder_assignment(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        owned = c.find_brief(p, self.ids[-1])
        for key in ("lane", "builder"):
            with self.subTest(key=key):
                owned.meta.pop("lane", None)
                owned.meta[key] = "existing"
                c.save_brief(p, owned)
                groups = json.loads(self.fm("batch", "--suggest", "--json").stdout)["groups"]
                self.assertEqual(groups, [self.ids[:2]])
                self.assertNotIn(owned.id, c._next_for(p, c.load_briefs(p))[2])
                attempt = self.fm("batch", *self.ids, check=False)
                self.assertNotEqual(attempt.returncode, 0)
                self.assertIn(owned.id, attempt.stderr)
                self.assertEqual(len(c.load_briefs(p)), 3)
                self.assertTrue(all(not x.meta.get("batched_in") for x in c.load_briefs(p)))

    def test_small_unrelated_fallback_still_respects_builder_reservations(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        items = [c.Brief.new(tid, title, "FEATURE", "S", status="captured")
                 for tid, title in zip(self.ids, ("Albums", "Taxonomy", "Snowfall"))]
        self.assertIn("sampo batch", c._next_for(p, items)[2])
        items[-1].meta["builder"] = "reserved"
        self.assertNotIn("sampo batch", c._next_for(p, items)[2])

    def test_manual_batch_cannot_take_a_builder_reserved_after_suggestion(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        owned = c.find_brief(p, self.ids[1])
        owned.meta.update(status="planned", builder="existing")
        c.save_brief(p, owned)
        self.assertNotEqual(self.fm("batch", *self.ids, check=False).returncode, 0)
        self.assertNotIn("batched_in", c.find_brief(p, owned.id).meta)

    def test_batch_cannot_collapse_two_ends_of_an_external_dependency_chain(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        first, last = self.ids[:2]
        via = self.capture("FIX: middle stage")
        self.fm("task", "set", first, "depends_on=" + via)
        self.fm("task", "set", via, "depends_on=" + last)
        # Members grouped on similar names would now have to wait on their own host.
        self.assertEqual(json.loads(self.fm("batch", "--suggest", "--json").stdout)["groups"], [])
        self.assertNotIn("sampo batch", self.fm("next").stdout)
        attempt = self.fm("batch", first, last, check=False)
        self.assertNotEqual(attempt.returncode, 0)
        self.assertIn("cycle", attempt.stderr)
        self.assertIn(via, attempt.stderr)
        self.assertTrue(all(not b.meta.get("batched_in") for b in c.load_briefs(p)))
        self.assertEqual(len(c.load_briefs(p)), 4)
        # The entire chain can be handled together.
        self.assertEqual(self.fm("batch", first, via, last).returncode, 0)

    def test_later_edits_cannot_make_two_hosts_wait_on_each_other(self):
        from sampo import core as c
        a, b, x = self.ids
        y = self.capture("FIX: upstream")
        left = json.loads(self.fm("batch", a, b, "--json").stdout)["id"]
        right = json.loads(self.fm("batch", x, y, "--json").stdout)["id"]
        self.fm("task", "set", a, "depends_on=" + x)
        self.fm("task", "set", y, "depends_on=" + x)  # intra-batch work stays possible
        p = c.find_project(self.repo)
        before = c.find_brief(p, y).render()
        for args in (("set", y, "depends_on+=" + b),
                     ("new", "Update", "--from", y, "--type", "FIX", "--tier", "S", "--depends", b)):
            result = self.fm("task", *args, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("cycle", result.stderr)
            self.assertIn(left, result.stderr)
            self.assertIn(right, result.stderr)
            self.assertEqual(c.find_brief(p, y).render(), before)
        self.fm("task", "set", a, "depends_on-=" + x)
        self.fm("task", "set", y, "depends_on+=" + b)  # removing the earlier wait really does free it

    def test_a_close_audit_cannot_be_the_prerequisite_of_the_work_it_checks(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        left, right, audit = self.ids
        check = c.find_brief(p, audit)
        check.add_ac("both must close", f"for t in {left} {right}; do sampo task show $t | grep -q '^status: done' || exit 1; done")
        c.save_brief(p, check)
        host = self.capture("FIX: collect the backlog proofs")
        for dropped, waiter, prerequisite in [(False, left, audit), (True, right, audit), (True, left, host)]:
            if dropped and check.status != "dropped":
                check.meta["status"] = "dropped"
                check.append_log(f"dropped: folded into {host}")
                c.save_brief(p, check)
            before = c.find_brief(p, waiter).render()
            with self.subTest(waiter=waiter, via=prerequisite):
                result = self.fm("task", "set", waiter, "depends_on=" + prerequisite, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("cycle", result.stderr)
                self.assertIn(waiter, result.stderr)
                self.assertEqual(c.find_brief(p, waiter).render(), before)
        check.append_log("dropped: obsolete")
        c.save_brief(p, check)
        self.fm("task", "set", left, "depends_on=" + host)

    def test_only_a_literal_closure_command_extends_the_dependency_walk(self):
        from sampo import core as c
        first, second, third = self.ids
        by = {b.id: b for b in c.load_briefs(c.find_project(self.repo))}
        by[second].meta["depends_on"] = [third]
        command = f"fm task show {first} | grep -q '^status: done'"
        by[third].add_ac("mention " + first, "echo " + command)
        by[third].add_ac("ancestor", f"git merge-base --is-ancestor foreman/{first} foreman/build")
        self.assertEqual(c.wait_cycle(by[first], [second], by), "")
        by[third].add_ac("closed", command)
        self.assertIn(first, c.wait_cycle(by[first], [second], by))
        self.assertEqual(c.open_deps(by[third], by), [])

    def test_task_set_cannot_remove_independent_completion_while_retaining_its_checks(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        host, member, other = self.ids
        h = c.find_brief(p, host)
        h.meta.update(batch_verify=[member], depends_on=[member, other], status="planned")
        c.save_brief(p, h)
        self.fm("task", "set", host, "depends_on-=" + other)
        result = self.fm("task", "set", host, "depends_on-=" + member, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(member, result.stderr)
        self.assertEqual(c.find_brief(p, host).meta["depends_on"], [member])

    def test_suggested_groups_are_safe_together_before_apply(self):
        a, b, _ = self.ids
        x = self.capture("FIX: repair duplicated tokens east")
        y = self.capture("FIX: repair duplicated tokens west")
        self.fm("task", "set", a, "depends_on=" + x)
        self.fm("task", "set", y, "depends_on=" + b)
        # Both potential groups are acyclic on their own. Combining them creates a cycle.
        preview = json.loads(self.fm("batch", "--suggest", "--json").stdout)
        self.assertEqual(preview["groups"], [self.ids])
        result = json.loads(self.fm("batch", "--suggest", "--apply", "--json").stdout)
        self.assertEqual([row["members"] for row in result["batches"]], preview["groups"])

    def test_batch_rechecks_joins_through_an_already_batched_prerequisite(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        a, b, x = self.ids
        y = self.capture("FIX: upstream")
        self.fm("task", "set", a, "depends_on=" + x)
        self.fm("task", "set", y, "depends_on=" + b)
        upstream = json.loads(self.fm("batch", x, y, "--json").stdout)["id"]
        attempt = self.fm("batch", a, b, check=False)
        self.assertNotEqual(attempt.returncode, 0)
        self.assertIn(upstream, attempt.stderr)
        self.assertEqual(len(c.load_briefs(p)), 5)
        self.assertTrue(all(not c.find_brief(p, t).meta.get("batched_in") for t in (a, b)))

    def test_next_suggests_a_batch_of_small_ones(self):
        for tid in self.ids:
            self.fm("task", "set", tid, "tier=S")
        self.assertIn(f"sampo batch {' '.join(self.ids)}", self.fm("next").stdout)


class BriefReadyBatches(ForemanTestCase):
    """T-5478: `lane brief --ready` hands related small tasks (the same files) to one builder as one batch."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("lane", "max", "5")

    def mk(self, title, scope, type_="FEATURE", tier="S"):
        tid = json.loads(self.fm("task", "new", title, "--type", type_, "--tier", tier, "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        self.fm("task", "set", tid, f"scope={scope}")
        return tid

    def ready(self):
        return json.loads(self.fm("lane", "brief", "--ready", "--json").stdout)

    def test_brief_ready_does_not_batch_past_the_brief_cap(self):  # T-9058: the auto-batch never makes an oversize host
        ids = []
        for w in ("one", "two", "three"):
            tid = self.mk(f"Gamma {w}", "plugin/lib/sampo/gamma.py")
            self.fm("task", "set", tid, "--section", "Raw request", "--text", ("words " * 500).strip())  # 3000 chars each
            ids.append(tid)
        out = self.ready()
        self.assertEqual(out["batched"], [], out)
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        for tid in ids:
            self.assertIsNone(c.find_brief(p, tid).meta.get("batched_in"), f"{tid} stays a task of its own")

    def test_brief_ready_batches_related_s(self):
        import os
        from sampo import core as c
        ids = [self.mk(f"Alpha {w}", "plugin/lib/sampo/lanes.py") for w in ("one", "two", "three")]
        out = self.ready()
        self.assertEqual(len(out["briefed"]), 1, out)
        host = out["briefed"][0]["id"]
        self.assertNotIn(host, ids)
        self.assertEqual(out["batched"], [{"host": host, "members": ids}])
        self.assertEqual(out["skipped"], [], "the members are not listed as skipped: the host replaced them")
        audits = os.path.join(c.find_project(self.repo).dir, "audits")
        self.assertTrue(os.path.exists(os.path.join(audits, f"{host}.builder.md")))
        for tid in ids:
            self.assertFalse(os.path.exists(os.path.join(audits, f"{tid}.builder.md")), "no per-member brief")

    def test_brief_ready_text_says_what_it_batched(self):
        ids = [self.mk(f"Beta {w}", "docs/x.md") for w in ("one", "two")]
        text = self.fm("lane", "brief", "--ready").stdout
        host = next(w for w in text.split() if w.startswith("T-") and w.rstrip(":") not in ids).rstrip(":")
        self.assertIn(f"batched 2 into {host} ({', '.join(ids)})", text)

    def test_brief_ready_leaves_unrelated(self):
        ids = [self.mk(f"Gamma {i}", f"plugin/lib/sampo/mod{i}.py") for i in range(3)]
        out = self.ready()
        self.assertEqual({x["id"] for x in out["briefed"]}, set(ids))
        self.assertEqual(out["batched"], [])

    def test_brief_ready_batch_is_capped_at_four(self):
        ids = [self.mk(f"Delta {i}", "plugin/a.py") for i in range(5)]
        out = self.ready()
        self.assertEqual(len(out["batched"]), 1, out)
        self.assertEqual(len(out["batched"][0]["members"]), 4)
        host = out["batched"][0]["host"]
        self.assertEqual([x["id"] for x in out["briefed"]], [host])
        self.assertEqual({x["id"]: x["reason"] for x in out["skipped"]}, {ids[4]: f"scope overlaps {host}"})

    def test_brief_ready_adapts_members_per_host_independently_of_builder_slots(self):
        ids = [self.mk(f"Rate {i}", "plugin/t.py") for i in range(6)]
        out = self.ready_in_process({("lanes", "recorded_batch_cap"): lambda p, briefs: 8,
                                     ("lanes", "builders_cap"): lambda p: 1})
        self.assertEqual([x["members"] for x in out["batched"]], [ids])
        self.assertEqual(len(out["briefed"]), 1)

    def test_brief_ready_batch_of_tasks_with_no_verify_is_not_made(self):
        a = json.loads(self.fm("task", "new", "Eps a", "--type", "FEATURE", "--tier", "S", "--ac", "ok",
                               "--step", "s", "--json").stdout)["id"]
        b = json.loads(self.fm("task", "new", "Eps b", "--type", "FEATURE", "--tier", "S", "--ac", "ok",
                               "--step", "s", "--json").stdout)["id"]
        for t in (a, b):
            self.fm("task", "set", t, "scope=plugin/e.py")
        out = self.ready()
        self.assertEqual(out["batched"], [])
        self.assertNotIn("batched_in", json.loads(self.fm("task", "show", a, "--json").stdout)["meta"])


    def ready_in_process(self, patches):
        import argparse
        import contextlib
        import io
        import unittest.mock
        from sampo import cli, core as c, lanes as slanes
        buf, stack = io.StringIO(), contextlib.ExitStack()
        for (mod, name), fn in patches.items():
            stack.enter_context(unittest.mock.patch.object({"cli": cli, "c": c, "lanes": slanes}[mod], name, side_effect=fn))
        with stack, contextlib.redirect_stdout(buf):
            slanes.brief_ready(c.find_project(self.repo), argparse.Namespace(limit=None, json=True))
        return json.loads(buf.getvalue())

    def test_brief_ready_batch_does_not_take_a_file_from_an_urgent_task(self):  # T-5478 review: a host sits at its members' rank
        a, b = self.mk("Zeta a", "plugin/z.py"), self.mk("Zeta b", "plugin/z.py")
        urgent = self.mk("Zeta urgent", "plugin/z.py", type_="FIX")
        self.fm("task", "set", urgent, "priority=urgent")
        out = self.ready()
        self.assertEqual([x["id"] for x in out["briefed"]], [urgent], out)
        self.assertEqual(out["batched"], [], "the host that lost the file is not reported as batched")
        self.assertEqual({x["id"] for x in out["skipped"]} & {a, b}, set(), "its members are under the host")
        self.assertTrue([x for x in out["skipped"] if x["reason"] == f"scope overlaps {urgent}"], out)

    def test_brief_ready_no_batch_holds_the_second_task_back_as_before(self):
        a, b = self.mk("Eta a", "plugin/h.py"), self.mk("Eta b", "plugin/h.py")
        out = json.loads(self.fm("lane", "brief", "--ready", "--no-batch", "--json").stdout)
        self.assertEqual([x["id"] for x in out["briefed"]], [a])
        self.assertEqual(out["batched"], [])
        self.assertEqual({x["id"]: x["reason"] for x in out["skipped"]}, {b: f"scope overlaps {a}"})

    def test_brief_ready_a_host_the_plan_gate_refuses_is_never_made_and_burns_no_id(self):
        from sampo import core as c
        a, b = self.mk("Theta a", "plugin/t.py"), self.mk("Theta b", "plugin/t.py")
        p = c.find_project(self.repo)
        real, before = c.plan_gaps, c.read_meta(p)["next_id"]
        out = self.ready_in_process({("c", "plan_gaps"): lambda t, *a, **k: ["a gap"] if t.id == "T-0000" else real(t, *a, **k)})
        self.assertEqual(out["batched"], [])
        self.assertEqual([x["id"] for x in out["briefed"]], [a], "the tasks stay tasks of their own")
        self.assertEqual(c.read_meta(p)["next_id"], before, "no task id was taken for the refused host")
        self.assertEqual(len(c.load_briefs(p)), 2)
        self.assertNotIn("batched_in", c.find_brief(p, b).meta)

    def test_brief_ready_a_group_make_batch_refuses_or_crashes_leaves_the_other_groups(self):
        from sampo import cli
        a = [self.mk(f"Iota {i}", "plugin/i.py") for i in range(2)]
        b = [self.mk(f"Kappa {i}", "plugin/k.py") for i in range(2)]
        real, calls = cli._make_batch, []

        def flaky(*args, **kw):
            calls.append(args[1])
            if len(calls) == 1:
                raise RuntimeError("lock timeout")  # a LockTimeout or any crash: this group is skipped, not the run
            return real(*args, **kw)
        out = self.ready_in_process({("cli", "_make_batch"): flaky})
        self.assertEqual([x["members"] for x in out["batched"]], [b])
        self.assertEqual({x["id"] for x in out["briefed"]} & set(a), {a[0]}, "the failed group is briefed one by one")

    def test_brief_ready_a_host_builder_brief_refuses_is_not_reported_as_batched(self):
        from sampo import core as c, lanes as slanes
        a, b = self.mk("Lambda a", "plugin/l.py"), self.mk("Lambda b", "plugin/l.py")
        real = slanes.builder_brief

        def refuse(p, t, args, *rest, **kw):
            if t.meta.get("batch"):
                raise c.PolicyError("no")
            return real(p, t, args, *rest, **kw)
        out = self.ready_in_process({("lanes", "builder_brief"): refuse})
        self.assertEqual((out["batched"], out["briefed"]), ([], []))
        self.assertEqual([x["reason"] for x in out["skipped"]], ["no"])


class Related(ForemanTestCase):
    """T-0670: related items of any size are offered as one batch; the brief says how to verify it cheaply."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        cap = lambda block: next(w for w in self.fm("intake", block).stdout.split() if w.startswith("T-"))
        tail = "\nCONTEXT: from the frontier brainstorm, first version and value noted"
        self.guard = [cap(f"SECURITY: guard escape: a heredoc inside backticks hides rm {i}{tail}") for i in range(3)]
        self.other = cap(f"FEATURE: dark mode toggle for the settings page{tail}")
        for t in self.guard + [self.other]:
            self.fm("task", "set", t, "tier=M")

    def test_suggest_groups_related_items_only(self):
        out = self.fm("batch", "--suggest").stdout
        self.assertIn(f"sampo batch {' '.join(self.guard)}", out)
        self.assertNotIn(self.other, out)

    def test_next_offers_the_related_group_for_any_tier(self):
        self.assertIn(f"sampo batch {' '.join(self.guard)}", self.fm("next").stdout)

    def test_apply_creates_the_batches_and_their_brief_says_verify_once(self):
        res = self.fm("batch", "--suggest", "--apply").stdout
        host = next(w for w in res.split() if w.startswith("T-") and w not in self.guard + [self.other])
        show = self.fm("task", "show", host).stdout
        self.assertIn("full gates", show)
        self.assertIn("own new tests", show)


class BatchMemberVerify(ForemanTestCase):  # T-6976: a member with no verify gets one from its scope's own test module
    def setUp(self):
        super().setUp()
        self.fm("init")

    def member(self, title, scope, ac="ok"):
        tid = json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", ac, "--step", "s",
                                 "--json").stdout)["id"]
        self.fm("task", "set", tid, f"scope={scope}")
        return tid

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_a_batch_member_with_no_verify_gets_its_scope_test_module_as_member_verify(self):
        self.write("plugin/tests/run.py", "# the suite runner\n")
        self.write("plugin/tests/test_zeta.py", "def test_zeta():\n    assert True\n")
        ids = [self.member(f"Zeta {i}", "plugin/lib/sampo/zeta.py") for i in range(2)]
        res = json.loads(self.fm("batch", *ids, "--json").stdout)
        show = self.fm("task", "show", res["id"]).stdout
        self.assertIn("verify with `python3 plugin/tests/run.py test_zeta`", show,
                      "the host's criteria carry the drafted verify, so the plan gate passes with no lead turn")

    def test_a_batch_member_verify_draft_is_only_used_when_the_file_holds_a_test(self):
        self.write("plugin/tests/test_eta.py", "# no test in here yet\n")
        ids = [self.member(f"Eta {i}", "plugin/lib/sampo/eta.py") for i in range(2)]
        out = json.loads(self.fm("batch", *ids, "--json").stdout)
        self.assertNotIn("test_eta", self.fm("task", "show", out["id"]).stdout,
                         "a module that collects no test is not a verify: the member is named as before")

    def test_a_page_a_linked_test_covers_gets_the_linked_check(self):  # T-8599: any scope the project's own command tests
        self.write("web/page.html", "<h1>x</h1>\n")
        self.write("web/bare.html", "<h1>y</h1>\n")
        self.write("tests/test_layout.py", "# map-links: web/page.html\ndef test_layout():\n    assert True\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        page, bare = self.member("Page", "web/page.html"), self.member("Bare", "web/bare.html")
        out = json.loads(self.fm("batch", page, bare, "--json").stdout)
        self.assertEqual(out["unverified"], [bare], "no test covers bare.html: a check that tests nothing is no proof")
        self.assertIn(f"{page}: ok — verify with `sampo check --affected`", self.fm("task", "show", out["id"]).stdout)

    def test_a_member_with_no_drafted_verify_is_listed_by_batch(self):  # T-8599: the lead adds it before the plan gate
        self.write("plugin/tests/test_zeta.py", "def test_zeta():\n    assert True\n")
        bare = [self.member(f"Docs {i}", f"docs/guide{i}.md") for i in range(2)]
        out = json.loads(self.fm("batch", *bare, "--json").stdout)
        self.assertEqual(out["unverified"], sorted(bare), out)
        text = self.fm("batch", *[self.member(f"Docs more {i}", f"docs/more{i}.md") for i in range(2)]).stdout
        self.assertIn("no verify yet for", text)
        drafted = [self.member(f"Zeta {i}", "plugin/lib/sampo/zeta.py") for i in range(2)]
        out = json.loads(self.fm("batch", *drafted, "--json").stdout)
        self.assertEqual(out["unverified"], [], "a member with a drafted verify is not listed")

    def test_a_draft_never_takes_an_absolute_scope(self):  # the scope is joined into a shell command: only relative ones
        self.write("plugin/tests/test_theta.py", "def test_theta():\n    assert True\n")
        ids = [self.member(f"Theta {i}", os.path.join(self.repo, "plugin/lib/sampo/theta.py")) for i in range(2)]
        out = json.loads(self.fm("batch", *ids, "--json").stdout)
        self.assertNotIn("test_theta", self.fm("task", "show", out["id"]).stdout,
                         "an absolute scope drafts no verify: the member is named as before")


class BatchSplitAndDrop(ForemanTestCase):  # T-9058: an oversize batch splits by shared file; --drop takes one member back
    def setUp(self):
        super().setUp()
        self.fm("init")

    def member(self, title, scope, chars=3000):
        tid = json.loads(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", f"{title} works :: true",
                                 "--step", "s", "--json").stdout)["id"]
        self.fm("task", "set", tid, f"scope={scope}")
        self.fm("task", "set", tid, "--section", "Raw request", "--text", ("words " * (chars // 6)).strip())
        return tid

    def state(self):
        return json.loads(self.fm("state", "--json").stdout)

    def test_split_oversize_batch_splits_into_groups_by_shared_file(self):
        a1, a2 = self.member("Alpha one", "plugin/lib/sampo/a.py"), self.member("Alpha two", "plugin/lib/sampo/a.py")
        b1, b2 = self.member("Beta one", "plugin/lib/sampo/b.py"), self.member("Beta two", "plugin/lib/sampo/b.py")
        res = json.loads(self.fm("batch", a1, a2, b1, b2, "--json").stdout)  # 4 x 3000 chars: past the 8000 cap
        self.assertEqual(sorted(sorted(x["members"]) for x in res["batches"]), sorted([sorted([a1, a2]), sorted([b1, b2])]))
        self.assertEqual(res["alone"], [])
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        for x in res["batches"]:
            self.assertLessEqual(lanes.own_chars(c.find_brief(p, x["id"])), lanes.OWN_CAP)

    def test_partial_wave_over_the_cap_opens_a_host_and_an_independent_singleton(self):
        first, second, lone = [self.member(name, file) for name, file in
                               (("First", "a.py"), ("Second", "a.py"), ("Other", "b.py"))]
        data = self.fm_json("batch", "--take-what-it-can", "--lane", first, second, lone)
        self.assertEqual(data["alone"], [lone])
        self.assertEqual([b["members"] for b in data["batches"]], [[first, second]])
        self.assertEqual([lane["id"] for lane in data["lanes"]], [data["batches"][0]["id"], lone])

    def test_split_oversize_batch_leaves_a_member_with_no_shared_file_as_its_own_task(self):
        a1, a2 = self.member("Alpha one", "plugin/lib/sampo/a.py"), self.member("Alpha two", "plugin/lib/sampo/a.py")
        g1 = self.member("Gamma", "plugin/lib/sampo/g.py")  # 3 x 3000 chars: past the cap, no file shared with the others
        res = json.loads(self.fm("batch", a1, a2, g1, "--json").stdout)
        self.assertEqual([sorted(x["members"]) for x in res["batches"]], [sorted([a1, a2])])
        self.assertEqual(res["alone"], [g1])
        self.assertNotIn("batched_in", json.loads(self.fm("task", "show", g1, "--json").stdout)["meta"])

    def test_drop_member_takes_one_member_back_to_the_queue(self):
        ids = [self.member(f"Delta {i}", "plugin/lib/sampo/d.py", chars=300) for i in range(3)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        out = self.fm("batch", host, "--drop", ids[1], "--json")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        from sampo import core as c
        h = c.find_brief(c.find_project(self.repo), host)
        self.assertEqual(h.meta["batch"], [ids[0], ids[2]])
        self.assertEqual([a.text.split(": ", 1)[0] for a in h.acceptance()], [ids[0], ids[2]])
        self.assertNotIn(ids[1], h.section("Raw request") + h.section("Steps") + h.section("Acceptance criteria"))
        self.assertNotIn("batched_in", json.loads(self.fm("task", "show", ids[1], "--json").stdout)["meta"])
        self.assertIn(ids[1], [x["id"] for x in self.state()["inbox"]] + [x["id"] for x in self.state()["queue"]])

    def test_failed_drop_keeps_every_member_and_the_previous_contract(self):
        from unittest import mock
        from sampo import cli, core as c
        ids = [self.member(f"Delta {i}", "plugin/lib/sampo/d.py", chars=300) for i in range(3)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        p = c.find_project(self.repo)

        def snapshot():
            return [c.find_brief(p, tid).render() for tid in [host, *ids]]

        before = snapshot()
        for target, name in ((cli, "_fill_host"), (c, "save_brief")):
            with self.subTest(failure=name), mock.patch.object(target, name, side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    cli._drop_member(p, host, ids[1])
                self.assertEqual(snapshot(), before)

    def test_failed_member_save_restores_the_original_host_contract(self):
        from unittest import mock
        from sampo import cli, core as c
        ids = [self.member(f"Delta {i}", "plugin/lib/sampo/d.py", chars=300) for i in range(3)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        before = c.find_brief(p, host)
        save = c.save_brief

        def fail_member(p, b, **kwargs):
            if b.id == ids[1]:
                c.find_brief(p, host).append_log("concurrent note")
                raise OSError("member save failed")
            return save(p, b, **kwargs)

        with mock.patch.object(c, "save_brief", side_effect=fail_member):
            with self.assertRaisesRegex(OSError, "member save failed"):
                cli._drop_member(p, host, ids[1])
        restored = c.find_brief(p, host)
        self.assertEqual(restored.meta["batch"], ids)
        for name in ("Acceptance criteria", "Steps", "Raw request"):
            self.assertEqual(restored.section(name), before.section(name))
        self.assertEqual(c.find_brief(p, ids[1]).meta["batched_in"], host)
        self.assertIn("concurrent note", restored.section("Log"))

    def test_drop_member_refuses_when_fewer_than_two_would_remain(self):
        ids = [self.member(f"Epsilon {i}", "plugin/lib/sampo/e.py", chars=300) for i in range(2)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        out = self.fm("batch", host, "--drop", ids[0], check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(f"sampo task drop {host}", out.stdout + out.stderr, "the host is dropped instead, which hands both back")

    def test_drop_member_refuses_a_task_that_is_not_in_the_batch(self):
        ids = [self.member(f"Zeta {i}", "plugin/lib/sampo/z.py", chars=300) for i in range(3)]
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        other = self.member("Outside", "plugin/lib/sampo/o.py", chars=300)
        out = self.fm("batch", host, "--drop", other, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(f"{other} is not a member of {host}", out.stdout + out.stderr)

    def test_drop_member_keeps_the_host_verify_and_the_dropped_members_dependency(self):  # T-9058 review round
        from sampo import core as c
        ids = [self.member(f"Delta {w}", "plugin/lib/sampo/d.py", chars=300) for w in ("one", "two", "three")]
        self.fm("task", "set", ids[1], f"depends_on={ids[0]}")  # a kept member waits on the one dropped
        host = json.loads(self.fm("batch", *ids, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        h = c.find_brief(p, host)
        h.meta["plan_verify"] = ["make verify-d"]
        c.save_brief(p, h)
        self.fm("batch", host, "--drop", ids[0])
        h = c.find_brief(p, host)
        self.assertEqual(h.meta.get("plan_verify"), ["make verify-d"], "the host's planned verify survives the drop")
        self.assertIn(ids[0], h.meta.get("depends_on") or [], "the host waits on the dropped member a kept one waits on")

    def test_split_suggest_apply_splits_past_the_cap(self):  # T-9058 review round: --suggest --apply obeys the cap too
        from sampo import core as c, lanes
        ids = [self.member(f"Eta {w}", "plugin/lib/sampo/eta.py") for w in ("one", "two", "three")]  # 3 x 3000 chars
        res = json.loads(self.fm("batch", "--suggest", "--apply", "--json").stdout)
        p = c.find_project(self.repo)
        for b in res["batches"]:
            self.assertLessEqual(lanes.own_chars(c.find_brief(p, b["id"])), lanes.OWN_CAP, b["id"])
        self.assertTrue(all(len(b["members"]) < 3 for b in res["batches"]), res)  # three x 3000 chars never fit one host


class MemberOpenUntilHost(ForemanTestCase):  # T-10607: a batched member is done only while its host is done
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.ids = [self.capture(f"FEATURE: member {i}\nDONE-WHEN: member {i} works") for i in range(2)]
        self.host = json.loads(self.fm("batch", *self.ids, "--json").stdout)["id"]
        from sampo import core as c
        self.c, self.p = c, c.find_project(self.repo)

    def capture(self, block):
        return next(w for w in self.fm("intake", block).stdout.split() if w.startswith("T-"))

    def member(self, tid):
        return self.c.find_brief(self.p, tid)

    def close_host(self):  # the host's own close gates are the Batch class's business: this takes its status and settles
        from sampo import cli
        h = self.c.find_brief(self.p, self.host)
        h.meta["status"] = "done"
        self.c.save_brief(self.p, h)
        cli._settle_batch(self.p, h, done=True)

    def test_a_member_stays_open_while_its_host_is_blocked(self):
        self.fm("task", "block", self.host, "waiting on a decision")
        for tid in self.ids:
            self.assertNotEqual(self.member(tid).status, "done", tid)
            self.assertEqual(self.member(tid).meta.get("batched_in"), self.host)
        inbox = [x["id"] for x in json.loads(self.fm("state", "--json").stdout)["inbox"]]
        self.assertFalse(set(self.ids) & set(inbox), "a batched member is held by its host, not an inbox item")

    def test_the_host_closing_done_closes_its_members_in_it(self):
        self.close_host()
        for tid in self.ids:
            self.assertEqual((self.member(tid).status, self.member(tid).meta.get("done_in")), ("done", self.host))

    def test_a_host_reopened_puts_its_members_back_to_batched(self):
        self.close_host()
        self.fm("task", "set", self.host, "status=planned")
        for tid in self.ids:
            m = self.member(tid)
            self.assertNotEqual(m.status, "done", tid)
            self.assertNotIn("done_in", m.meta)
            self.assertEqual(m.meta.get("batched_in"), self.host)
            self.assertIn(f"reopened with {self.host}", m.section("Log"))

    def test_a_host_blocked_after_a_reopen_keeps_its_members_open_and_closing_again_closes_them(self):
        self.close_host()
        self.fm("task", "set", self.host, "status=planned")
        self.fm("task", "block", self.host, "stuck")
        self.assertEqual({self.member(t).status for t in self.ids} & {"done"}, set())
        self.fm("task", "set", self.host, "status=planned")
        self.close_host()
        self.assertEqual({self.member(t).status for t in self.ids}, {"done"})

    def test_a_member_dropped_while_batched_stays_dropped_when_its_host_reopens(self):
        self.fm("task", "drop", self.ids[0], "moved out")
        self.close_host()
        self.fm("task", "set", self.host, "status=planned")
        self.assertEqual(self.member(self.ids[0]).status, "dropped")
        self.assertNotEqual(self.member(self.ids[1]).status, "done")

    def test_state_repairs_a_member_left_done_under_an_open_host(self):
        # the shape T-9047 was found in: done in a host that is blocked today (the host left done by a path that
        # never touched its members)
        self.close_host()
        h = self.c.find_brief(self.p, self.host)
        h.meta["status"] = "blocked"
        self.c.save_brief(self.p, h)
        self.assertEqual(self.member(self.ids[0]).status, "done")
        self.fm("state")
        for tid in self.ids:
            self.assertNotEqual(self.member(tid).status, "done", tid)
            self.assertEqual(self.member(tid).meta.get("batched_in"), self.host)

    def test_state_leaves_a_member_done_in_a_host_by_hand(self):
        other = self.capture("FEATURE: lone\nDONE-WHEN: lone works")
        m = self.member(other)
        m.meta["status"], m.meta["done_in"] = "done", self.host
        m.append_log(f"done in {self.host}", close=True)  # sampo task drop --done-in by hand: no "(batch)" mark
        self.c.save_brief(self.p, m)
        self.fm("state")
        self.assertEqual(self.member(other).status, "done")


class BatchLanePlan(ForemanTestCase):
    """T-8680. Preview connected lease footprints before deciding whether a host is appropriate."""
    def setUp(self):
        super().setUp()
        self.fm("init")

    def member(self, name, *paths):
        return self.fm_json("task", "new", name, "--type", "FIX", "--tier", "S",
                            *(arg for path in paths for arg in ("--scope", path)))["id"]

    def forecast(self, *ids):
        return self.fm_json("batch", "--plan-lanes", *ids)

    def test_three_disjoint_scopes_offer_three_groups_without_any_write_or_launch(self):
        from sampo import core as c
        ids = [self.member(f"Update {n}", f"plugin/fan{n}.py") for n in range(3)]
        p = c.find_project(self.repo)
        before = {b.id: b.meta for b in c.load_briefs(p)}
        got = self.forecast(*ids)
        self.assertEqual(got["lanes"], [[x] for x in ids])
        self.assertEqual(got["launched"], 0)
        self.assertEqual({b.id: b.meta for b in c.load_briefs(p)}, before)

    def test_apply_opens_one_member_lane_per_disjoint_member_and_none_on_a_repeat(self):  # T-8689
        from sampo import core as c
        ids = [self.member(f"Update {n}", f"plugin/fan{n}.py") for n in range(3)]
        got = self.fm_json("batch", "--plan-lanes", "--apply", *ids)
        self.assertEqual((got["opened"], got["launched"]), (ids, 3))
        p = c.find_project(self.repo)
        self.assertTrue(all(c.find_brief(p, tid).meta.get("lane") for tid in ids))
        again = self.fm("batch", "--plan-lanes", "--apply", *ids, check=False)  # the members now hold lanes: refused, none opened
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("already assigned", again.stderr)

    def test_apply_gives_members_that_share_files_one_lane_together(self):  # T-8689 (T-8680): overlapping ones share a lane
        from sampo import core as c
        ids = [self.member("First", "lib/a.py"), self.member("Second", "lib/a.py"), self.member("Third", "other.py")]
        got = self.fm_json("batch", "--plan-lanes", "--apply", *ids)
        (host, mids), = got["shared"].items()
        self.assertEqual((mids, got["opened"], got["not_opened"]), (ids[:2], [host, ids[2]], []))
        p = c.find_project(self.repo)
        self.assertTrue(c.find_brief(p, host).meta.get("lane"))
        for tid in ids[:2]:
            b = c.find_brief(p, tid)
            self.assertEqual((b.meta.get("batched_in"), b.meta.get("lane")), (host, None), "no second lane on the same file")

    def test_apply_opens_no_shared_lane_on_an_uncertain_scope(self):  # T-8689: unknown is not shared
        ids = [self.member("First", "lib/a.py"), self.member("Second")]
        got = self.fm_json("batch", "--plan-lanes", "--apply", *ids)
        self.assertEqual((got["opened"], got["not_opened"]), ([], [ids]))

    def test_T8689_a_refused_lane_is_reported_and_the_lanes_opened_before_it_stay_named(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, core as c, lanes
        ids = [self.member(f"Update {n}", f"plugin/fan{n}.py") for n in range(3)]
        p = c.find_project(self.repo)
        real, seen = lanes.open_lane, []

        def load_refuses_the_second(p_, b, main, expected=None):
            seen.append(b.id)
            if len(seen) == 2:
                raise c.PolicyError("the machine is too loaded to open a lane")
            return real(p_, b, main, expected=expected)
        args = SimpleNamespace(ids=ids, suggest=False, apply=True, title=None, drop=None, sweep=None, to=None, glob=None,
                               expect=None, only_shape=None)
        with mock.patch.object(cli, "resolve", return_value=p), \
                mock.patch.object(lanes, "open_lane", load_refuses_the_second), mock.patch.object(cli, "out") as out:
            rc = cli._batch_lane_plan(args)
        data = out.call_args.args[1]
        self.assertEqual(rc, 1)
        self.assertEqual(data["opened"], [ids[0], ids[2]], "the lanes opened around the refusal are named")
        self.assertEqual(list(data["refused"]), [ids[1]])
        self.assertIn("too loaded", data["refused"][ids[1]])
        self.assertTrue(c.find_brief(p, ids[0]).meta.get("lane"))
        self.assertFalse(c.find_brief(p, ids[1]).meta.get("lane"))

    def test_T8689_a_member_waiting_on_an_open_task_outside_the_batch_gets_no_lane(self):
        from sampo import core as c
        outside = self.member("Outside work")
        waiting = self.fm_json("task", "new", "Waits on outside", "--type", "FIX", "--tier", "S",
                               "--scope", "plugin/fan9.py", "--depends", outside)["id"]
        free = self.member("Free work", "plugin/fan10.py")
        got = self.fm_json("batch", "--plan-lanes", "--apply", waiting, free)
        self.assertEqual(got["opened"], [free])
        self.assertIn([waiting], got["not_opened"])
        self.assertFalse(c.find_brief(c.find_project(self.repo), waiting).meta.get("lane"))

    def test_late_bridge_and_directory_overlap_coalesce_in_request_order(self):
        ids = [self.member("First", "lib/a.py"), self.member("Second", "docs"), self.member("Third", "other.py"),
               self.member("Last", "docs/index.md", "lib/a.py")]
        self.assertEqual(self.forecast(*ids)["lanes"], [[ids[0], ids[1], ids[3]], [ids[2]]])

    def test_unknown_or_glob_scope_never_implies_disjoint_work(self):
        ids = [self.member("First", "lib/a.py"), self.member("Second", "lib/b.py")]
        for extra in (self.member("Unknown"), self.member("Everything", "lib/*.py")):
            self.assertEqual(self.forecast(*ids, extra)["lanes"], [[*ids, extra]])

    def test_function_leases_and_prerequisites_match_current_queue(self):
        from sampo import core as c
        ids = [self.member(f"Function {n}", "app.py") for n in range(3)]
        p = c.find_project(self.repo)
        for name, tid in zip(("one", "two", "three"), ids):
            b = c.find_brief(p, tid)
            b.meta["functions"] = [f"app.py::{name}"]
            c.save_brief(p, b)
        self.assertEqual(self.forecast(*ids)["lanes"], [[x] for x in ids])
        dep = self.member("Dependency", "other.py")
        b = c.find_brief(p, ids[2])
        b.meta["depends_on"] = [ids[0], dep]
        c.save_brief(p, b)
        got = self.forecast(*ids)
        self.assertEqual(got["lanes"], [[ids[0], ids[2]], [ids[1]]])
        self.assertEqual(got["waiting_on"], [dep])

    def test_members_batched_or_in_focus_are_still_ineligible(self):
        ids = [self.member(f"Work {n}", f"file{n}.py") for n in range(3)]
        self.fm("batch", *ids[:2])
        result = self.fm("batch", "--plan-lanes", *ids, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not batched", result.stderr)


class BatchAvailable(ForemanTestCase):  # T-13555
    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.ids = [self.fm_json("task", "new", f"Repair {i}", "--type", "FIX", "--tier", "S")["id"]
                    for i in range(4)]

    def change(self, tid, **kw):
        from sampo import core as c
        b = c.find_brief(self.p, tid)
        b.meta.update(kw)
        c.save_brief(self.p, b)
        return b.render()

    def test_mixed_wave_names_each_skip_and_only_batches_eligible_ids_once(self):
        from sampo import core as c
        a, b, x, y = self.ids
        before = {a: self.change(a, status="active"), b: self.change(b, explore=True)}
        self.assertNotEqual(self.fm("batch", *self.ids, check=False).returncode, 0)
        r = self.fm_json("batch", "--take-what-it-can", *self.ids, x.lower())
        self.assertEqual(r["members"], [x, y])
        self.assertEqual(r["lanes"], [])
        skipped = {item["id"]: item["reason"] for item in r["skipped"]}
        self.assertIn("active", skipped[a])
        self.assertIn("user", skipped[b])
        for tid, body in before.items():
            self.assertEqual(c.find_brief(self.p, tid).render(), body)
        again = self.fm("batch", "--take-what-it-can", "--lane", *self.ids).stdout
        self.assertIn("No eligible", again)
        for tid in [x, y]:
            self.assertIn(tid, again)
        self.assertIn(r["id"], again)
        self.assertEqual(len(c.load_briefs(self.p)), 5)

    def test_single_survivor_can_take_its_own_lane_without_an_empty_host(self):
        from sampo import core as c
        a, b = self.ids[:2]
        self.change(a, builder="busy")
        one = self.fm_json("batch", "--take-what-it-can", a, b)
        self.assertEqual(one["alone"], [b])
        self.assertFalse(c.find_brief(self.p, b).meta.get("lane"))
        result = self.fm_json("batch", "--take-what-it-can", "--lane", a, b)
        self.assertEqual(result["batches"], [])
        self.assertEqual([lane["id"] for lane in result["lanes"]], [b])
        self.assertTrue(os.path.isdir(result["lanes"][0]["path"]))
        self.assertEqual(c.find_brief(self.p, b).meta["lane"], result["lanes"][0]["path"])
        self.assertEqual(len(c.load_briefs(self.p)), 4)

    def test_lane_goes_to_host_only_and_its_members_are_still_open(self):
        from sampo import core as c
        result = self.fm_json("batch", "--take-what-it-can", "--lane", *self.ids[:2])
        self.assertEqual([lane["id"] for lane in result["lanes"]], [result["id"]])
        for tid in self.ids[:2]:
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.meta["batched_in"], result["id"])
            self.assertFalse(b.meta.get("lane"))
            self.assertNotIn(b.status, c.CLOSED)

    def test_bad_ids_and_conflicting_modes_are_never_silently_skipped(self):
        from sampo import core as c
        for args in [("T-9999999",), ("--suggest",), ("--plan-lanes",), ("--sweep", "x"), ("--apply",)]:
            with self.subTest(args=args):
                self.assertNotEqual(self.fm("batch", "--take-what-it-can", *self.ids, *args, check=False).returncode, 0)
        self.assertEqual(len(c.load_briefs(self.p)), 4)

    def test_changed_assignment_during_checkout_keeps_the_new_owner(self):
        from unittest import mock
        from sampo import cli, core as c, lanes
        a = self.ids[0]
        def changed(*args):
            self.change(a, builder="new-owner")
        args = cli.build_parser().parse_args(["batch", "--take-what-it-can", "--lane", a])
        with mock.patch.object(lanes, "_automation_step", side_effect=changed), \
             mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out") as output:
            self.assertNotEqual(cli.cmd_batch(args), 0)
        data = output.call_args.args[1]
        self.assertFalse(data["lanes"])
        self.assertIn("unbound", data["refused"][a])
        b = c.find_brief(self.p, a)
        self.assertEqual(b.meta["builder"], "new-owner")
        self.assertFalse(b.meta.get("lane"))

    def test_project_pause_refuses_before_making_a_batch(self):
        from sampo import core as c
        self.fm("pause", "on", "-p", self.p.slug)
        r = self.fm("batch", "--take-what-it-can", "--lane", *self.ids, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("paus", r.stderr.lower())
        self.assertEqual(len(c.load_briefs(self.p)), 4)
