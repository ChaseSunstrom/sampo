"""T-5224. A concern receives one result for each time the Stop hook held it."""
# map-links: plugin/lib/sampo/holdscore.py
import json
import os
import time

from test_concerns_hold import Case
from sampo import concerns, core as c, holdscore


class HoldScore(Case):
    def setUp(self):
        super().setUp()
        self.now = int(time.time())
        self.start = self.now - 7200

    def put(self, name, at=None, repeat=None):
        return self.book(name, "private " + name, at=c.iso(at or self.start - 60), repeat_of=repeat)

    def hold_at(self, when, *ids):
        c.log_event(self.p, "concern_hold", session="sess-1", ts=c.iso(when), data={"concerns": list(ids)})

    def action(self, cid, event, at):
        c.append_line(os.path.join(self.p.dir, concerns.CONCERNS),
                      json.dumps(dict(event=event, concern=cid, ts=c.iso(at), proof="private proof")))

    def test_mixed_hold_includes_split_prior_answer_pending_and_unheld(self):
        shown, answered, cut, ignored, young = (self.put(name) for name in ("shown", "answered", "cut", "ignored", "young"))
        self.put("unheld")
        self.put("recent", self.now - 50)
        self.action(answered, "answer", self.start - 10)
        self.hold_at(self.start, shown, answered, cut, ignored, ignored)
        self.hold_at(self.now - 3599, young)
        self.action(cut, "split", self.start + 10)
        self.action(shown, "show", self.start + 3600)
        self.action(ignored, "answer", self.start + 3601)
        got = holdscore.score(self.p, 1, self.now)
        self.assertEqual({k: v for k, v in got.items() if k != "rows"},
                         dict(held=5, acted=1, ignored=1, false=2, unheld=1, pending=1))
        self.assertEqual({r["concern"]: r["outcome"] for r in got["rows"]},
                         {shown: "acted", answered: "false", cut: "false", ignored: "ignored", young: "pending"})
        self.assertNotIn("private", json.dumps(got))

    def test_task_creation_before_or_after_hold_and_hour_cutoff(self):
        before, after, late = (self.put(name) for name in ("before", "after", "late"))
        self.hold_at(self.start, before, after, late)
        for cid, offset in ((before, -5), (after, 10), (late, 3601)):
            tid = self.make_task(f"follow up {cid}")
            b = c.find_brief(self.p, tid)
            b.meta["created"] = c.iso(self.start + offset)
            c.save_brief(self.p, b)
        got = holdscore.score(self.p, 1, self.now)
        self.assertEqual({r["concern"]: r["outcome"] for r in got["rows"]},
                         {before: "false", after: "acted", late: "ignored"})

    def test_a_new_saying_after_an_answer_can_be_held_again(self):
        cid = self.put("first")
        self.hold_at(self.start, cid)
        self.action(cid, "answer", self.start + 20)
        self.put("second", self.start + 3000, repeat=cid)
        self.hold_at(self.now - 3600, cid)
        self.assertEqual([r["outcome"] for r in holdscore.score(self.p, 1, self.now)["rows"]], ["acted", "ignored"])

    def test_holds_outside_the_window_and_invalid_payloads_are_excluded(self):
        cid = self.put("first", self.now - 90000)
        self.hold_at(self.now - 86401, cid)
        self.hold_at(self.now + 60, cid)
        self.hold_at(self.now - 7200, None, {}, "private malformed data")
        c.log_event(self.p, "concern_hold", ts=c.iso(self.start), data={"concerns": cid})
        got = holdscore.score(self.p, 1, self.now)
        self.assertEqual((got["held"], got["unheld"], got["rows"]), (0, 0, []))
