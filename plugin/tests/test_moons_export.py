"""T-5189. Catalogue fields and evidence are checked with synthetic rows."""
# map-links: plugin/lib/sampo/moonscale.py plugin/lib/sampo/moondraw.py plugin/lib/sampo/moonground.py
import json
import os
import threading
from unittest import mock

import test_moons_scale as T


class Export(T._Funnel):
    SAMPO_CELL = {"kind": "memory", "scale": "one task", "surface": "", "grid": "sampo", "problem": "a missed ask"}

    def store(self):
        """Three kept moons: a user one, a Sampo-grid one, and one the user's grid with a family; plus their grades."""
        user = self.seed(T.FLAKY)[0]
        sampo = [i for i, _, _ in self.ms.add(self.p, [T.DEPLOY], self.SAMPO_CELL, "haiku", 2)][0]
        third = self.seed(T.SECRET)[0]
        ids = [user, sampo, third]
        lines = [json.dumps({"id": i, "at": "2026-11-03T00:00:00Z", "stage": "novelty", "verdict": "kept", "reason": "",
                             "model": "m", "tier": "high", "wild": 3}) for i in ids]
        self.c.append_line(os.path.join(self.ms._dir(self.p), self.ms.FUNNEL), "\n".join(lines))
        grades = [(user, "built", "T-0101: Catch a flaky test"), (sampo, "partial", "module core: the ledger"),
                  (third, "new", "")]
        from sampo import moonground
        hashes = {row["id"]: moonground.digest(row) for row in self.ms.rows(self.p)}
        with open(os.path.join(self.ms._dir(self.p), "grounding.jsonl"), "w") as f:
            for i, state, ev in grades:
                f.write(json.dumps({"id": i, "state": state, "evidence": ev, "digest": hashes[i], "mark": "", "at": "t"}) + "\n")
        self.c.log_event(self.p, "moons_drawn", data={"gen": 4, "draws": [{"id": third, "block": "gen-4"}]})
        self.c.log_event(self.p, "moons_drawn", data={"draws": [{"id": user, "block": "M-07"}]})
        return ids

    def cat(self, out):
        with open(os.path.join(out, "moons-catalogue.json")) as f:
            idx = json.load(f)
        rows = []
        for s in idx["shards"]:
            with open(os.path.join(out, s["file"])) as f:
                rows += json.load(f)
        return idx, {r["id"]: r for r in rows}

    def test_a_row_takes_its_grid_ground_evidence_and_drawn_block(self):
        user, sampo, third = self.store()
        out = os.path.join(self.tmp, "site")
        self.ms.export(self.p, out)
        idx, by = self.cat(out)
        self.assertEqual((by[user]["grid"], by[sampo]["grid"], by[third]["grid"]), ("user", "sampo", "user"))
        self.assertEqual((by[user]["ground"], by[sampo]["ground"], by[third]["ground"]), ("built", "partial", "new"))
        self.assertEqual(by[user]["evidence"], "T-0101: Catch a flaky test")
        self.assertEqual(by[sampo]["evidence"], "module core: the ledger")
        self.assertEqual((by[user]["drawn"], by[third]["drawn"], by[sampo]["drawn"]), ("M-07", "gen-4", None))

    def test_stale_evidence_is_not_attached_to_a_changed_proposal(self):
        user, sampo, _ = self.store()
        rows = self.ms.rows(self.p)
        for row in rows:
            if row["id"] == user:
                row["title"] = "A different proposal"
            elif row["id"] == sampo:
                row["grid"] = "user"  # a cell takes precedence over the legacy field
        by = {x["id"]: x for x in self.ms.catalogue(self.p, rs=rows)}
        self.assertEqual((by[user]["ground"], by[user]["evidence"]), ("", ""))
        self.assertEqual(by[sampo]["grid"], "sampo")

    def test_the_index_counts_each_ground_state(self):
        self.store()
        out = os.path.join(self.tmp, "site")
        self.ms.export(self.p, out)
        idx, _ = self.cat(out)
        self.assertEqual(idx["ground"], {"built": 1, "partial": 1, "new": 1})

    def test_a_moon_never_graded_has_no_state_and_is_counted_apart(self):
        ids = self.seed(T.FLAKY)
        self.c.append_line(os.path.join(self.ms._dir(self.p), self.ms.FUNNEL), json.dumps(
            {"id": ids[0], "at": "t", "stage": "novelty", "verdict": "kept", "reason": "", "model": "m", "tier": "high", "wild": 3}))
        out = os.path.join(self.tmp, "site")
        self.ms.export(self.p, out)
        idx, by = self.cat(out)
        self.assertEqual((by[ids[0]]["ground"], by[ids[0]]["evidence"]), ("", ""))
        self.assertEqual(idx["ground"], {"": 1})

    def test_the_evidence_goes_through_the_scrub_like_every_other_string(self):
        self.store()
        out = os.path.join(self.tmp, "site")
        def scrub(x):  # the shards are lists of rows, the index a dict: it walks both, as core's redact_obj does
            if isinstance(x, str):
                return x.replace("T-0101", "T-XXXX")
            if isinstance(x, list):
                return [scrub(v) for v in x]
            return {k: scrub(v) for k, v in x.items()} if isinstance(x, dict) else x
        self.ms.export(self.p, out, scrub=scrub)
        self.assertIn("T-XXXX", json.dumps(self.cat(out)[1]))


class PromoteLock(T._Funnel):
    reply = ("Kill: Run it on 10 repos for one day; if it catches fewer than 3 real bugs, it is dead.\n"
             "Better by: no tool does it\nNovelty: 5\nNeeds: none\n")

    def setUp(self):
        super().setUp()
        from sampo import rune
        self.rune = rune
        rune.init(self.p, T.GEN0_CAPS.encode())
        with open(os.path.join(rune.home(self.p), "moonshot.md"), "w") as f:
            f.write("# Moonshot catalogue\n\n### M-01 · Market for lane time\n- Tier: high\n")

    def promote(self):
        from sampo import ideas

        def child(feature, system, prompt, model, timeout, project=None, **k):
            if feature == "genesis-read":
                return "CLEAN"
            if feature == "moonshot-rate":
                return "\n".join(f"{i}: massive | wild 5 | bold" for i in range(1, 30))
            return self.reply
        with mock.patch.object(self.rune, "REVIEW_MODELS", ("haiku", "opus-x")), \
                mock.patch.object(ideas, "run_child", side_effect=child):
            return self.ms.promote(self.p)

    def families(self):
        ids = T.Families.survive(self, (T.Families.MUTATE, "massive", 5), (T.DEPLOY, "extreme", 4))
        T.Families.build(self)
        return ids

    def test_promote_runs_while_a_keep_run_holds_the_store(self):
        ids = self.families()
        held, done = threading.Event(), threading.Event()

        def keep_run():  # another funnel or keep run holds the store lock from its own thread
            with self.ms.store_lock(self.p):
                held.set()
                done.wait(60)
        t = threading.Thread(target=keep_run)
        t.start()
        try:
            held.wait(30)
            r = self.promote()
        finally:
            done.set()
            t.join()
        self.assertEqual(r["error"], "")
        self.assertEqual(len(r["blocks"]), 2, r)
        self.assertEqual(sorted(self.ms._drawn(self.p)), sorted(ids))

    def test_promote_takes_the_draw_lock_not_the_store_lock(self):
        from sampo import moondraw
        self.families()
        taken = []
        real = moondraw.draw_lock

        def watch(p):
            taken.append("draw")
            return real(p)
        with mock.patch.object(moondraw, "draw_lock", side_effect=watch), \
                mock.patch.object(self.ms, "store_lock", side_effect=AssertionError("promote took the store lock")):
            r = self.promote()
        self.assertEqual(taken, ["draw"])
        self.assertEqual(len(r["blocks"]), 2, r)

    def test_a_moon_a_draw_already_took_is_never_promoted(self):
        ids = self.families()
        self.c.log_event(self.p, "moons_drawn", data={"gen": 1, "draws": [{"id": ids[0], "block": "gen-1"}]})
        r = self.promote()
        self.assertEqual(len(r["blocks"]), 1, r)
        d = {x["id"]: x["block"] for e in self.c.ledger_events(self.p, ["moons_drawn"]) for x in e["data"]["draws"]}
        self.assertEqual(d[ids[0]], "gen-1", "the draw's block stands")
        self.assertEqual(d[ids[1]], "M-02")

    def test_slow_inference_reserves_only_its_pick_and_failure_releases_it(self):
        import fcntl
        from sampo import moondraw, moonground
        ids = set(self.families())
        grades = {i: {"state": "new"} for i in ids}

        def slow_call(*args, **kwargs):
            # A nonblocking probe catches a lock held across the call without hanging the test.
            with open(os.path.join(self.ms._dir(self.p), moondraw.DRAW_LOCK)) as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            claimed = moondraw._reserved(self.p)
            self.assertEqual(len(claimed), 1)
            self.assertIn("another promotion", self.ms.promote(self.p)["error"])
            self.assertEqual(moondraw._reserved(self.p), claimed)
            picks = moondraw.draw(self.p, 4, 2)["draws"]
            self.assertEqual({row["id"] for row in picks}, ids - claimed)
            raise ValueError("model offline")

        with mock.patch.object(moonground, "state", return_value=grades), \
                mock.patch.object(self.ms, "_ask", side_effect=slow_call):
            self.assertEqual(self.ms.promote(self.p, max_n=1)["error"], "model offline")
            self.assertEqual(moondraw._reserved(self.p), set())
            picks = moondraw.draw(self.p, 5, 2)["draws"]
            self.assertEqual(len(picks), 1)
            self.assertEqual(set(self.ms._drawn(self.p)), ids)
