"""T-5184 (child k8 of T-4338, Moons at scale): moondraw.draw hands a Kalevala generation up to n kept moons graded new or
partial by moonground, family leads before variants, each group best tier then wildest, the user and sampo grids taken in
turn; it logs one moons_drawn event with block gen-N under draw_lock (a flock on moons/.draw.lock), which the store lock
never blocks, and a dry run records nothing."""
# map-links: plugin/lib/sampo/moondraw.py plugin/lib/sampo/moonscale.py plugin/lib/sampo/moonground.py
import fcntl
import json
import os
from unittest import mock

from helpers import ForemanTestCase

USER, SAMPO = "user", "sampo"


def moon(title):
    return {"title": title, "today": "Today you can't tell which failing test a change broke without a morning of reading.",
            "with_this": "With this, you can see which change broke which test before the review starts.",
            "what": "It maps each failing test to the commit that first made it fail.",
            "kill": "Run it on 20 known failures in one repo for a day; if it names fewer than 15 culprits, it is dead.",
            "prior_art": "bisect", "tier": "high"}


class _Draw(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c, moondraw, moonscale
        self.c, self.md, self.ms = c, moondraw, moonscale
        self.p = c.find_project(self.repo)

    def seed(self, specs):
        """specs: [(key, grid, tier, wild, state)] in write order; state is the grounding grade, None for no row at all.
        Returns {key: moon id}."""
        ids = {}
        for key, grid, tier, wild, state in specs:
            cell = {"problem": "failing tests", "source": "pain", "kind": "bugs", "mechanism": "biology", "scale": "file",
                    "surface": "terminal", **({"grid": "sampo"} if grid == SAMPO else {})}
            ((i, _, _),) = self.ms.add(self.p, [moon(f"Bisect failing test {key} to its first commit")], cell, "haiku", 1)
            ids[key] = i
            self.c.append_line(os.path.join(self.ms._dir(self.p), self.ms.FUNNEL), json.dumps(
                {"id": i, "at": "2026-11-03T00:00:00Z", "stage": "novelty", "verdict": "kept", "reason": "",
                 "model": "jarvis", "tier": tier, "wild": wild}))
            if state:
                self.c.append_line(os.path.join(self.ms._dir(self.p), "grounding.jsonl"), json.dumps(
                    {"id": i, "state": state, "evidence": "", "digest": "d", "mark": "", "at": "2026-11-03T00:00:00Z"}))
        return ids

    def families(self, *groups):
        """Each group is [lead key, variant keys...]; writes moons/families.json for the ids the seed gave."""
        out = []
        for g in groups:
            lead, *var = [self.ids[k] for k in g]
            out.append({"id": "F-" + lead.split("-", 1)[-1], "lead": lead, "variants": var, "size": len(g),
                        "kinds": [], "mechanisms": []})
        with open(os.path.join(self.ms._dir(self.p), self.ms.FAMILIES), "w", encoding="utf-8") as f:
            json.dump(out, f)

    def keys(self, r):
        by = {i: k for k, i in self.ids.items()}
        return [by[d["id"]] for d in r["draws"]]

    def drawn_events(self):
        return [e["data"] for e in self.c.ledger_events(self.p, ["moons_drawn"])]


class Pick(_Draw):
    def setUp(self):
        super().setUp()
        self.ids = self.seed([
            ("U1", USER, "high", 5, "new"), ("U2", USER, "medium", 3, "partial"), ("U3", USER, "high", 5, "new"),
            ("S1", SAMPO, "high", 2, "new"), ("S2", SAMPO, "low", 4, "partial"), ("S3", SAMPO, "high", 4, "new"),
        ])
        self.families(["U1", "U3"], ["U2"], ["S1", "S3"], ["S2"])

    def test_leads_first_each_group_best_tier_then_wildest_grids_taking_turns(self):
        r = self.md.draw(self.p, 1, 6, dry_run=True)
        self.assertEqual(self.keys(r), ["U1", "S1", "U2", "S2", "U3", "S3"],
                         "the four leads by grid in turn, then the two variants by grid in turn")

    def test_up_to_n_and_the_first_n_of_that_order(self):
        self.assertEqual(self.keys(self.md.draw(self.p, 1, 3, dry_run=True)), ["U1", "S1", "U2"])
        self.assertEqual(self.keys(self.md.draw(self.p, 1, 0, dry_run=True)), [])
        self.assertEqual(len(self.md.draw(self.p, 1, 99, dry_run=True)["draws"]), 6, "never more than the pool holds")

    def test_negative_n_is_refused(self):
        with self.assertRaises(ValueError):
            self.md.draw(self.p, 1, -1, dry_run=True)

class Runout(_Draw):
    def test_a_grid_that_runs_out_gives_way_to_the_other(self):
        self.ids = self.seed([("U1", USER, "high", 5, "new"), ("S1", SAMPO, "high", 2, "new"),
                              ("U2", USER, "medium", 3, "new"), ("U3", USER, "low", 1, "new")])
        self.families(["U1"], ["S1"], ["U2"], ["U3"])
        self.assertEqual(self.keys(self.md.draw(self.p, 1, 9, dry_run=True)), ["U1", "S1", "U2", "U3"],
                         "the sampo grid has one lead: the user grid's leads go on after it")


class Eligible(_Draw):
    def test_a_built_moon_or_one_with_no_grounding_row_is_never_drawn(self):
        self.ids = self.seed([("N", USER, "high", 5, "new"), ("B", USER, "high", 5, "built"),
                              ("X", SAMPO, "high", 5, None)])
        self.families(["N"], ["B"], ["X"])
        self.assertEqual(self.keys(self.md.draw(self.p, 1, 9, dry_run=True)), ["N"])

    def test_a_moon_in_no_family_is_a_lead_of_its_own(self):
        self.ids = self.seed([("A", USER, "low", 1, "new"), ("B", USER, "high", 5, "new")])
        self.families()  # families.json with no groups: every moon leads itself
        self.assertEqual(self.keys(self.md.draw(self.p, 1, 2, dry_run=True)), ["B", "A"])


class Record(_Draw):
    def setUp(self):
        super().setUp()
        self.ids = self.seed([("U1", USER, "high", 5, "new"), ("S1", SAMPO, "high", 2, "partial"),
                              ("U2", USER, "medium", 3, "new"), ("S2", SAMPO, "low", 4, "new")])
        self.families(["U1"], ["S1"], ["U2"], ["S2"])

    def test_a_draw_logs_one_moons_drawn_event_with_its_gen_block(self):
        self.md.draw(self.p, 3, 2)
        self.assertEqual(self.drawn_events(), [{"gen": 3, "draws": [
            {"id": self.ids["U1"], "block": "gen-3"}, {"id": self.ids["S1"], "block": "gen-3"}]}])
        self.assertEqual(self.ms._drawn(self.p), {self.ids["U1"]: "gen-3", self.ids["S1"]: "gen-3"},
                         "moonscale._drawn, and so promote, skips them")

    def test_a_second_draw_skips_every_moon_the_first_took(self):
        self.md.draw(self.p, 1, 2)
        r = self.md.draw(self.p, 2, 9)
        self.assertEqual(self.keys(r), ["U2", "S2"])
        self.assertEqual({i: b for i, b in self.ms._drawn(self.p).items() if b == "gen-2"},
                         {self.ids["U2"]: "gen-2", self.ids["S2"]: "gen-2"})

    def test_a_dry_run_records_nothing_and_a_real_draw_picks_the_same(self):
        lock = os.path.join(self.ms._dir(self.p), ".draw.lock")
        dry = self.md.draw(self.p, 4, 2, dry_run=True)
        self.assertEqual(self.drawn_events(), [], "a dry run logs no event")
        self.assertEqual(self.ms._drawn(self.p), {})
        self.assertFalse(os.path.exists(lock), "a dry run takes no lock and creates no file")
        real = self.md.draw(self.p, 4, 2)
        self.assertEqual(self.keys(real), self.keys(dry))
        self.assertTrue(real["draws"] and all(d["block"] == "gen-4" for d in self.drawn_events()[0]["draws"]))

    def test_a_draw_past_the_ledger_list_cap_is_recorded_in_full_and_not_drawn_again(self):
        with mock.patch.object(self.c, "LEDGER_LIST_CAP", 1):
            r = self.md.draw(self.p, 5, 3)
        self.assertEqual(len(r["draws"]), 3)
        self.assertEqual([[d["id"] for d in e["draws"]] for e in self.drawn_events()],
                         [[self.ids["U1"]], [self.ids["S1"]], [self.ids["U2"]]], "one event per chunk, none cut")
        self.assertEqual(self.keys(self.md.draw(self.p, 6, 9)), ["S2"], "the three taken are never drawn again")

    def test_a_draw_that_picks_nothing_logs_nothing(self):
        self.md.draw(self.p, 1, 9)
        n = len(self.drawn_events())
        self.assertEqual(self.md.draw(self.p, 2, 9)["draws"], [])
        self.assertEqual(len(self.drawn_events()), n)


class Locks(_Draw):
    def setUp(self):
        super().setUp()
        self.ids = self.seed([("U1", USER, "high", 5, "new"), ("S1", SAMPO, "high", 2, "new")])
        self.families(["U1"], ["S1"])

    def test_a_draw_completes_while_another_process_holds_the_store_lock(self):
        os.makedirs(self.ms._dir(self.p), exist_ok=True)
        fd = os.open(os.path.join(self.ms._dir(self.p), ".funnel.lock"), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(self.ms.Busy):
                with self.ms.store_lock(self.p):
                    pass
            with mock.patch.object(self.ms, "store_lock", side_effect=AssertionError("a draw took the store lock")):
                r = self.md.draw(self.p, 1, 2)
            self.assertEqual(len(r["draws"]), 2)
        finally:
            os.close(fd)

    def test_promotion_never_truncates_a_linked_lock_target(self):
        target = os.path.join(self.tmp, "untouched")
        with open(target, "w") as f:
            f.write("keep")
        lock = os.path.join(self.ms._dir(self.p), ".promote.lock")
        for link in (os.symlink, os.link):
            with self.subTest(link=link.__name__):
                link(target, lock)
                with self.assertRaises(OSError), self.md.promotion(self.p):
                    self.fail("followed a linked promotion lock")
                with open(target) as f:
                    self.assertEqual(f.read(), "keep")
                os.unlink(lock)

    def test_the_draw_lock_is_a_flock_on_moons_draw_lock(self):
        with self.md.draw_lock(self.p):
            path = os.path.join(self.ms._dir(self.p), ".draw.lock")
            self.assertTrue(os.path.exists(path))
            fd = os.open(path, os.O_RDWR)
            try:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finally:
                os.close(fd)
        fd = os.open(os.path.join(self.ms._dir(self.p), ".draw.lock"), os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # released on exit
        finally:
            os.close(fd)

    def test_a_draw_holds_the_draw_lock_while_it_records(self):
        held = []
        real = self.c.log_event

        def spy(*a, **k):
            fd = os.open(os.path.join(self.ms._dir(self.p), ".draw.lock"), os.O_RDWR)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                held.append("free")
                fcntl.flock(fd, fcntl.LOCK_UN)
            except BlockingIOError:
                held.append("held")
            finally:
                os.close(fd)
            return real(*a, **k)
        with mock.patch.object(self.c, "log_event", side_effect=spy):
            self.md.draw(self.p, 1, 2)
        self.assertEqual(held, ["held"])
