"""fm batch (T-0257): related small requests worked as one host task — one plan, one gate run, one review, one commit —
each still closed honestly, done in the host."""
import json
import os

from helpers import ForemanTestCase, valid_m_plan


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

    def test_the_host_closing_closes_its_members(self):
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
        cli._settle_batch(p, c.find_brief(p, host), done=True)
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
        m.append_log(f"done in {self.host}")  # sampo task drop --done-in by hand: no "(batch)" mark
        self.c.save_brief(self.p, m)
        self.fm("state")
        self.assertEqual(self.member(other).status, "done")
