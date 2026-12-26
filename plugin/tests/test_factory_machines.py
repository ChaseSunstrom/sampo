"""Sampo Factory machines (T-10510): enrollment tokens, machine tokens that can only report, reports, presence.

The clock is injected, so a machine's silence is measured in fake seconds and the 90 s offline rule runs in no time."""
import json
import os
import shutil
import tempfile
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import machines as mc
from sampo.factory import store as st

ORG = "org0000000001"


class FakeClock:
    def __init__(self, now=None):
        # the real time now: the api's routes build their own Machines with the real clock, so tokens minted here must
        # be live on it too (a 1970 token reads expired there)
        self.now = time.time() if now is None else now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


REPORT = {
    "sessions": [{"id": "s-1", "task": "T-1", "model": "opus"}],
    "lanes": [{"task": "T-1", "title": "building"}, {"task": "T-2", "title": "parked"}],
    "tasks": {"queued": 4, "active": 1, "done": 17},
}


class FactoryMachines(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-machines-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.path = os.path.join(self.tmp, "factory.db")
        self.clock = FakeClock()
        self.store = st.Store(self.path)
        self.addCleanup(self.store.close)
        self.hub = mc.Machines(self.store, clock=self.clock)

    def enroll(self, name="box-a"):
        """Issue an enrollment token for ORG and enroll one machine with it; returns (machine_id, machine_token)."""
        token = self.hub.issue_enrollment(ORG)
        got = self.hub.enroll(token, name)
        return got["machine_id"], got["token"]

    def route(self, method, path, params, body, bearer=None):
        """Call the machine route as the api serves it (api_routes: the production table, the one copy of the handlers)."""
        ctx = types.SimpleNamespace(store=self.store, bearer=None if bearer is None else "Bearer " + bearer)
        table = {(m, p): fn for m, p, _scope, fn in mc.api_routes()}
        return table[(method, path)](ctx, params, body)

    def test_rotate_ends_the_old_token_and_gives_the_same_machine_a_new_one(self):  # T-11170
        machine_id, old = self.enroll()
        new = self.hub.rotate(ORG, machine_id)
        with self.assertRaises(mc.Denied):
            self.hub.authenticate(old)
        self.assertEqual(self.hub.authenticate(new).machine_id, machine_id)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'machine.rotate'"), [(1,)])

    def test_rotate_refuses_a_revoked_machine_and_another_org(self):  # T-11170
        machine_id, _ = self.enroll()
        with self.assertRaises(ValueError):
            self.hub.rotate("org-other", machine_id)
        self.hub.revoke(ORG, machine_id)
        with self.assertRaises(ValueError):
            self.hub.rotate(ORG, machine_id)

    def test_an_enrolled_machine_is_registered_to_its_org_for_the_inbox(self):  # T-14163
        mid, _ = self.enroll()
        self.assertEqual(self.store.query("SELECT org_id FROM machine_orgs WHERE machine_id = ?", (mid,)), [(ORG,)])

    def test_enroll_gives_machine_token_that_can_only_report(self):
        machine_id, token = self.enroll()
        actor = self.hub.authenticate(token)
        self.assertEqual(actor.machine_id, machine_id)
        self.assertEqual(actor.org_id, ORG)
        self.assertEqual(set(actor.scopes), {"machines:report"})
        # the secret is kept as a hash: the raw token is in no file of the store
        self.store.close()
        for name in os.listdir(self.tmp):
            with open(os.path.join(self.tmp, name), "rb") as f:
                self.assertNotIn(token.encode("ascii"), f.read(), name)

    def test_enrollment_token_is_single_use(self):
        token = self.hub.issue_enrollment(ORG)
        self.hub.enroll(token, "box-a")
        with self.assertRaises(mc.Denied):
            self.hub.enroll(token, "box-b")

    def test_never_reported_machine_is_pending_then_offline_after_90_seconds(self):
        machine_id, token = self.enroll()
        self.assertEqual(self.hub.list(ORG)[0]["state"], "pending")  # never reported: not online yet
        self.clock.advance(89)
        self.assertEqual(self.hub.events(ORG), [])
        self.clock.advance(1)  # silent since enrollment for 90 s: offline, and that change is an event
        self.assertEqual(self.hub.list(ORG)[0]["state"], "offline")
        self.assertEqual(self.hub.events(ORG), [("machine.offline", machine_id)])
        self.hub.report(token, machine_id, REPORT)
        self.assertEqual(self.hub.events(ORG), [("machine.offline", machine_id), ("machine.online", machine_id)])

    def again(self, machine_id, proof, name="box-a", org=ORG):
        token = self.hub.issue_enrollment(org)
        return self.hub.enroll(token, name, {"machine_id": machine_id, "proof": proof(token)})

    def test_a_box_that_enrolls_again_keeps_its_one_row(self):  # T-13982
        machine_id, old = self.enroll()
        self.hub.report(old, machine_id, REPORT)
        self.clock.advance(mc.MACHINE_TTL + 1)  # the 30-day token ran out: every monthly renewal left a dead row behind
        got = self.again(machine_id, lambda t: mc.renewal_proof(old, machine_id, t), name="box-b")
        self.assertEqual(got["machine_id"], machine_id)
        self.assertEqual([(m["id"], m["name"], m["state"]) for m in self.hub.list(ORG)], [(machine_id, "box-b", "pending")])
        self.hub.report(got["token"], machine_id, REPORT)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "online")
        with self.assertRaises(mc.Denied):
            self.hub.authenticate(old)

    def test_a_machine_is_renewed_only_for_the_box_that_held_it(self):  # T-13982
        machine_id, old = self.enroll()
        # the challenge route answers anyone: neither its answer nor a renewal nonce sent to it may pass as the box's proof
        got = self.again(machine_id, lambda t: self.hub.challenge(machine_id, t))
        self.assertNotEqual(got["machine_id"], machine_id)
        with self.assertRaises(ValueError):
            self.hub.challenge(machine_id, "renew:" + self.hub.issue_enrollment(ORG))
        good = lambda t: mc.renewal_proof(old, machine_id, t)
        self.assertNotEqual(self.again(machine_id, good, org="org-other")["machine_id"], machine_id)
        self.assertEqual(self.hub.authenticate(old).machine_id, machine_id, "a failed claim leaves the machine alone")
        self.hub.revoke(ORG, machine_id)
        self.assertNotEqual(self.again(machine_id, good)["machine_id"], machine_id, "a revoked machine does not come back")

    def test_a_report_with_an_empty_usage_list_is_taken_and_a_repeated_one_counts_once(self):  # T-12349
        machine_id, token = self.enroll()
        row = {"id": "u1", "project": "p", "provider": "x", "account": None, "model": "m", "tokens_in": 1, "tokens_out": 1,
               "cost_usd": 0.5}
        for usage, stored in (([], 0), ([row], 1), ([row], 1), ([], 1)):
            self.hub.report(token, machine_id, dict(REPORT, usage=usage))
            self.assertEqual(self.store.query("SELECT COUNT(*) FROM usage_rows")[0][0], stored)

    def test_a_machine_that_misses_four_ticks_does_not_flap_offline(self):  # T-13981
        from sampo.factory import agent
        machine_id, token = self.enroll()
        for _ in range(3):  # each time four ticks are lost and the fifth gets through
            self.hub.report(token, machine_id, REPORT)
            self.clock.advance(5 * agent.INTERVAL_S)
            self.assertEqual(self.hub.list(ORG)[0]["state"], "online")
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id)])

    def test_a_train_that_starts_or_ends_is_a_report_event_the_trains_page_reads(self):  # T-14063
        from sampo.factory import events
        events.ensure(self.store)
        machine_id, token = self.enroll()
        counts = []
        for trains in ([], [{"id": "p-1", "state": "running"}], [{"id": "p-1", "state": "running", "started": 5}], []):
            self.hub.report(token, machine_id, dict(REPORT, trains=trains))
            counts.append(self.store.query("SELECT COUNT(*) FROM events WHERE type = 'machine.report'")[0][0])
        self.assertEqual([b - a for a, b in zip(counts, counts[1:])], [1, 0, 1])

    def test_a_read_with_no_presence_change_due_takes_no_write_transaction(self):  # T-14049
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, REPORT)
        with mock.patch.object(self.store, "tx", side_effect=AssertionError("a page's poll queued behind the writers")):
            self.assertEqual(self.hub.list(ORG)[0]["state"], "online")
            self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id)])
        self.clock.advance(mc.ONLINE_WINDOW)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "offline", "a due change is still recorded by the read")

    def test_events_are_bounded_by_since_and_limit_and_keep_the_newest(self):  # T-14049
        machine_id, token = self.enroll()
        for _ in range(3):  # three flaps
            self.hub.report(token, machine_id, REPORT)
            last = self.clock.now
            self.clock.advance(mc.ONLINE_WINDOW)
            self.hub.list(ORG)
        self.assertEqual(len(self.hub.events(ORG)), 6)
        self.assertEqual(self.hub.events(ORG, limit=1), [("machine.offline", machine_id)])
        self.assertEqual(self.hub.events(ORG, since=last + 1), [("machine.offline", machine_id)])
        with mock.patch.object(mc, "EVENTS_MAX", 2):
            self.assertEqual(len(self.hub.events(ORG, limit=10 ** 9)), 2)

    def test_denied_report_cannot_change_presence_or_publish_events_during_a_sweep(self):
        from sampo.factory import events
        events.ensure(self.store)
        peer, peer_token = self.enroll("peer")
        self.hub.report(peer_token, peer, dict(REPORT))
        self.clock.advance(mc.ONLINE_WINDOW)
        for reason in ("revoked", "expired", "replaced"):
            with self.subTest(reason=reason):
                machine_id, token = self.enroll(reason)
                auth = self.hub.authenticate
                before = {}

                def snapshot():
                    return (self.store.query("SELECT id, presence, report FROM machines ORDER BY id"),
                            self.store.query("SELECT COUNT(*) FROM machine_events"),
                            self.store.query("SELECT COUNT(*) FROM events"))

                def changed(tok):
                    actor = auth(tok)
                    if reason == "expired":
                        self.clock.advance(mc.MACHINE_TTL)
                    elif reason == "revoked":
                        self.hub.revoke(ORG, machine_id)
                    else:
                        with self.store.tx() as db:
                            db.execute("UPDATE machines SET token_hash = ? WHERE id = ?", ("replacement", machine_id))
                    before["state"] = snapshot()
                    return actor

                self.hub.authenticate = changed
                try:
                    with self.assertRaises(mc.Denied):
                        self.hub.report(token, machine_id, dict(REPORT))
                finally:
                    self.hub.authenticate = auth
                self.assertEqual(snapshot(), before["state"])
                self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action='machine.refused' "
                                                  "AND target=?", (machine_id,))[0][0], 1)

    def test_report_racing_a_revoke_leaves_the_machine_revoked(self):
        machine_id, token = self.enroll()
        real_authenticate = self.hub.authenticate

        def revoked_mid_request(tok):
            actor = real_authenticate(tok)  # the token is valid here...
            self.hub.revoke(ORG, machine_id)  # ...and the operator revokes before the write lands
            return actor

        self.hub.authenticate = revoked_mid_request
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT))
        del self.hub.authenticate
        self.assertEqual(self.hub.list(ORG)[0]["state"], "revoked")
        with self.assertRaises(mc.Denied):
            self.hub.authenticate(token)
        self.assertEqual(len(self.store.query("SELECT 1 FROM audit WHERE action = 'machine.refused'")), 1)

    def test_a_lane_whose_stage_is_not_a_string_does_not_refuse_the_report(self):
        # the adversary/edge pass: LANE_STAGE.get() on a list or dict raised TypeError inside the report transaction,
        # so one odd lane refused the whole report (a 500 to the machine)
        machine_id, token = self.enroll()
        odd = dict(REPORT, lanes=[{"task": "T-1", "stage": ["x"]}, {"task": "T-2", "stage": {"a": 1}}])
        self.hub.report(token, machine_id, odd)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "online")

    def test_an_oversized_task_or_train_id_does_not_refuse_the_report(self):
        # the adversary pass's MEDIUM: an event's data is capped at 64 KiB, and a 40,000-character task id put the lane
        # event past it, so the report's transaction raised ValueError and the machine's report was refused every time
        machine_id, token = self.enroll()
        big = "A" * 40000
        odd = dict(REPORT, lanes=[{"task": big, "stage": "executing"},
                                  {"task": "T-9", "stage": "executing", "train": {"id": big}}])
        self.hub.report(token, machine_id, odd)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "online")

    def test_events_past_the_keep_window_are_cut_but_the_newest_stay(self):
        # the operator pass's MEDIUM: lane events accumulated without bound (a stage flipped on every report); the event
        # log now keeps EVENT_KEEP_DAYS, never fewer than EVENT_KEEP_MIN newest rows
        from sampo.factory import events as ev
        ev.ensure(self.store)
        with self.store.tx() as db:
            for _ in range(5):
                db.execute("INSERT INTO events (at, org_id, type, data) VALUES (?, 'o', 'a.b', '{}')",
                           ("2000-01-01T00:00:00.000000Z",))
            for _ in range(3):
                db.execute("INSERT INTO events (at, org_id, type, data) VALUES (?, 'o', 'a.b', '{}')", (st.now(),))
        self.assertEqual(self.store.prune_events(keep_days=30, keep_min=10), 0, "the newest keep_min rows always stay")
        self.assertEqual(self.store.prune_events(keep_days=30, keep_min=3), 5)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM events")[0][0], 3)
        self.assertEqual(self.store.prune_events(keep_days=30, keep_min=3), 0)

    def test_junk_tokens_cannot_hide_a_real_machines_refusal(self):
        # the security pass's MEDIUM: one global hourly cap let anonymous junk use it up and hide a real token's refusal.
        # Budgets are per reason and per known machine (or the shared unknown bucket), and a refusal of a token that
        # belongs to a real row is capped in its own budget, so it is still audited after junk fills the others
        machine_id, token = self.enroll()
        self.hub.revoke(ORG, machine_id)
        for _ in range(mc.REFUSAL_AUDIT_PER_HOUR + 50):
            with self.assertRaises(mc.Denied):
                self.hub.report("junk-%d" % _, "no-such-machine", dict(REPORT))
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT))  # the revoked machine's own token
        real = self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'machine.refused' AND target = ?",
                                (machine_id,))[0][0]
        self.assertEqual(real, 1, "a real token's refusal is audited even after junk filled the unknown bucket")

    def test_a_window_that_drops_refusals_writes_one_suppressed_row_with_the_count(self):
        # the rows past the cap are counted in the window's budget; the next window's first refusal writes one
        # machine.refused.suppressed row naming the count dropped in the window before it
        for _ in range(mc.REFUSAL_AUDIT_PER_HOUR + 1):
            with self.assertRaises(mc.Denied):
                self.hub.report("junk", "no-such-machine", dict(REPORT))
        with self.store.tx() as db:
            db.execute("UPDATE refusal_budget SET window = '2000-01-01T00' WHERE window != '2000-01-01T00'")
        with self.assertRaises(mc.Denied):
            self.hub.report("junk", "no-such-machine", dict(REPORT))
        rows = self.store.query("SELECT detail FROM audit WHERE action = 'machine.refused.suppressed'")
        self.assertEqual(len(rows), 1)
        self.assertEqual(json.loads(rows[0][0])["dropped"], 1)

    def test_refused_machine_writes_audit_at_most_a_capped_number_an_hour(self):
        # the adversary pass's MEDIUM: every bad-token report wrote one audit row, so a token guess loop grew the chain
        # without bound; each refusal is still refused, and the rows an hour are capped
        machine_id, token = self.enroll()
        for _ in range(mc.REFUSAL_AUDIT_PER_HOUR + 25):
            with self.assertRaises(mc.Denied):
                self.hub.report("not-a-token", machine_id, dict(REPORT))
        rows = self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'machine.refused'")[0][0]
        self.assertEqual(rows, mc.REFUSAL_AUDIT_PER_HOUR)

    def test_the_eleventh_report_in_a_minute_is_refused_as_429_and_the_machine_keeps_its_enrollment(self):  # T-14049
        machine_id, token = self.enroll()
        for _ in range(mc.REPORTS_PER_MINUTE):
            self.hub.report(token, machine_id, dict(REPORT))
        with self.assertRaises(mc.RateLimited):
            self.hub.report(token, machine_id, dict(REPORT))
        # over the route: 429, not 401 (a verified hub's 401 makes the agent drop its enrollment)
        status, body = self.route("POST", mc.REPORT_PATH, {"id": machine_id}, dict(REPORT), bearer=token)
        self.assertEqual(status, 429, body)
        self.assertEqual(body["error"]["code"], "rate_limited")
        refused = self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'machine.refused' AND target = ?",
                                   (machine_id,))[0][0]
        self.assertEqual(refused, 2)  # both refusals are audited, the reason is the rate limit
        self.clock.advance(60)  # a minute on, the same token reports again: refused by the limit, not by the enrollment
        self.hub.report(token, machine_id, dict(REPORT))
        self.assertEqual(self.hub.authenticate(token).machine_id, machine_id)

    def test_a_stored_report_with_nan_reads_as_no_report(self):
        # a report stored before the parser refused NaN still holds it: the list must not 500 for the whole org
        machine_id, token = self.enroll()
        with self.store.tx() as db:
            db.execute("UPDATE machines SET report = ? WHERE id = ?",
                       ('{"lanes": [{"task": "T-1", "x": NaN}], "sessions": []}', machine_id))
        row = self.hub.list(ORG)[0]
        self.assertEqual(row["lanes"], [])
        self.assertEqual(row["sessions"], [])

    def test_stream_failure_rolls_back_the_report_usage_and_both_event_logs(self):
        from unittest import mock
        mid, token = self.enroll()
        mc.events.ensure(self.store)
        usage = {"id": "u1", "project": "sampo", "provider": "anthropic", "tokens_in": 1,
                 "tokens_out": 1, "cost_usd": 0.01}
        sessions = [{"id": "s-1", "task": "T-1", "model": "opus"}]  # the shape the worker events read (T-14063)

        def state():
            return [self.store.query("SELECT * FROM " + table)
                    for table in ("machines", "machine_events", "events", "usage_rows")]

        emit = mc.events.emit

        def fail_after_append(*args, **kwargs):
            emit(*args, **kwargs)
            raise RuntimeError("failed after append")

        original = state()
        with mock.patch.object(mc.events, "emit", fail_after_append), self.assertRaisesRegex(RuntimeError, "append"):
            self.hub.report(token, mid, dict(REPORT, sessions=sessions, usage=[usage]))
        self.assertEqual(state(), original)
        self.hub.report(token, mid, dict(REPORT, sessions=sessions, usage=[usage]))
        active = state()
        # the first report is machine.online, one machine.report (its sessions and lanes are new to the viewer) and
        # the worker.start of its one session (T-14063)
        self.assertEqual([len(rows) for rows in active], [1, 1, 3, 1])
        self.assertEqual(self.log(), [("machine.online", {"org": ORG, "id": mid}),
                                      ("machine.report", {"machine": mid, "name": "box-a"}),
                                      ("worker.start", {"worker": "s-1", "lane": "T-1", "machine": mid,
                                                        "model": "opus"})])
        with mock.patch.object(mc.events, "emit", fail_after_append), self.assertRaisesRegex(RuntimeError, "append"):
            self.hub.revoke(ORG, mid)
        self.assertEqual(state(), active)
        self.clock.advance(1)
        self.hub.report(token, mid, dict(REPORT, sessions=sessions, usage=[usage]))
        self.assertEqual(state()[1:], active[1:])
        self.assertEqual(self.store.query("SELECT last_seen FROM machines")[0][0], self.clock.now)

    def test_revoking_twice_records_one_event(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.hub.revoke(ORG, machine_id)
        self.hub.revoke(ORG, machine_id)
        self.assertEqual(self.hub.events(ORG).count(("machine.revoked", machine_id)), 1)

    def test_lone_surrogate_token_is_refused_and_audited(self):
        machine_id, _ = self.enroll()
        with self.assertRaises(mc.Denied):
            self.hub.report("\ud800", machine_id, dict(REPORT))
        self.assertEqual(len(self.store.query("SELECT 1 FROM audit WHERE action = 'machine.refused'")), 1)

    def test_refused_audit_target_keeps_control_bytes_out(self):
        with self.assertRaises(mc.Denied):
            self.hub.report("not-a-token", "x\x1b[2Jy", dict(REPORT))
        target = self.store.query("SELECT target FROM audit WHERE action = 'machine.refused'")[0][0]
        self.assertNotIn("\x1b", target)

    def test_offline_event_is_stamped_when_the_silence_began(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        last_seen = self.clock.now
        self.clock.advance(500)
        self.hub.list(ORG)  # the sweep finds it silent; the event says when the silence began
        at = self.store.query("SELECT at FROM machine_events WHERE kind = 'machine.offline'")[0][0]
        self.assertEqual(at, last_seen + mc.ONLINE_WINDOW)

    def test_negative_task_counts_are_refused(self):
        machine_id, token = self.enroll()
        with self.assertRaises(ValueError):
            self.hub.report(token, machine_id, {"sessions": [], "lanes": [], "tasks": {"open": -1}})

    def test_route_report_without_an_id_is_refused_not_raised(self):
        machine_id, token = self.enroll()
        status, _ = self.route("POST", "/api/v1/machines/{id}/report", {}, dict(REPORT), token)
        self.assertEqual(status, 401)

    def test_report_lists_sessions_lanes_and_task_counts(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        rows = self.hub.list(ORG)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["id"], machine_id)
        self.assertEqual(row["name"], "box-a")
        self.assertEqual(row["state"], "online")
        self.assertEqual(row["sessions"], REPORT["sessions"])
        self.assertEqual(row["lanes"], REPORT["lanes"])
        self.assertEqual(row["tasks"], REPORT["tasks"])

    def test_every_write_is_in_the_audit_chain(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.assertEqual(self.store.verify_chain(), (True, None))
        actions = [r[0] for r in self.store.query("SELECT action FROM audit ORDER BY seq")]
        self.assertIn("machine.enroll", actions)
        self.assertNotIn("machine.report", actions)  # a heartbeat is not an audit row: presence changes are events

    def test_silent_machine_reads_offline_after_90_seconds(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(89)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "online")
        self.clock.advance(2)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "offline")

    def test_events_alone_show_a_silent_machine_going_offline(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(91)
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id), ("machine.offline", machine_id)])

    def test_exactly_90_seconds_of_silence_reads_offline(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(90)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "offline")

    def test_report_after_silence_records_offline_then_online_without_a_read(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(200)
        self.hub.report(token, machine_id, dict(REPORT))  # nobody read the list in between
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id), ("machine.offline", machine_id),
                                                ("machine.online", machine_id)])

    def log(self):
        """The hub's event log (what the live stream and the work tree read), as (type, data) in order."""
        import json
        return [(t, json.loads(d)) for t, d in self.store.query("SELECT type, data FROM events WHERE org_id = ? ORDER BY seq", (ORG,))]

    def test_presence_changes_reach_the_event_log_the_stream_reads(self):
        # T-11346 (audit B9): the live stream carried nothing: flips went to machine_events only
        machine_id, token = self.enroll("box-a")
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(91)
        self.hub.list(ORG)
        self.hub.report(token, machine_id, dict(REPORT))
        # a presence event names its machine as "id": machines._event emits {"org", "id"}
        flips = [(t, d) for t, d in self.log() if t.startswith("machine.") and t != "machine.report"]
        presence = {"org": ORG, "id": machine_id}
        self.assertEqual(flips, [("machine.online", presence), ("machine.offline", presence), ("machine.online", presence)])

    def test_a_changed_report_is_one_machine_report_event_and_a_heartbeat_with_nothing_new_is_none(self):
        machine_id, token = self.enroll("box-a")
        body = {"sessions": [{"id": "s1", "seen": 1}], "lanes": [], "tasks": {"active": 1}}
        self.hub.report(token, machine_id, body)
        self.clock.advance(15)
        self.hub.report(token, machine_id, {"sessions": [{"id": "s1", "seen": 16}], "lanes": [], "tasks": {"active": 1}})  # only a clock moved
        reports = [d for t, d in self.log() if t == "machine.report"]
        self.assertEqual(reports, [{"machine": machine_id, "name": "box-a"}], "the first report, not the heartbeat")
        self.clock.advance(15)
        self.hub.report(token, machine_id, {"sessions": [{"id": "s1", "seen": 31}], "lanes": [], "tasks": {"active": 2}})
        self.assertEqual(len([1 for t, _ in self.log() if t == "machine.report"]), 2, "a task count moved")

    def test_a_feed_that_moved_is_a_machine_report_event_and_one_that_only_ticked_is_none(self):
        """T-13761: the Overview's feeds refetch on machine.report: a landing, a new focus or a dollar spent is news; the
        hourly cents or the week's tenth of a percent moving is not."""
        machine_id, token = self.enroll("box-a")
        feeds = {"landed": {"lanes": 3, "trains": 1, "left_out": 0, "landings": []}, "focus": {"id": "T-1", "stage": "executing"},
                 "spend_day": {"usd": 10.2, "cap": 100.0, "pooled": 1, "hourly": [1.0]}, "allowance": {"used": 28.1, "series": []}}
        base = {"sessions": [], "lanes": [], "tasks": {"active": 1}}
        count = lambda: len([1 for t, _ in self.log() if t == "machine.report"])  # noqa: E731
        self.hub.report(token, machine_id, dict(base, **feeds))
        self.clock.advance(15)
        self.hub.report(token, machine_id, dict(base, **dict(feeds, spend_day=dict(feeds["spend_day"], usd=10.4, hourly=[1.2]),
                                                             allowance={"used": 28.3, "series": [28.3]})))
        self.assertEqual(count(), 1, "cents and tenths that do not change what the page shows make no event")
        self.clock.advance(15)
        self.hub.report(token, machine_id, dict(base, **dict(feeds, landed=dict(feeds["landed"], lanes=4))))
        self.assertEqual(count(), 2, "a lane landed")
        self.clock.advance(15)  # text where a figure goes is plain data the feed check keeps: the print must not fail on it
        self.hub.report(token, machine_id, dict(base, **dict(feeds, spend_day={"usd": "ten"}, allowance={"used": [1]})))
        self.assertEqual(count(), 3, "the spend and the week changed shape: news, and no failed report")

    def test_lane_changes_in_reports_become_the_lane_events_the_work_tree_folds(self):
        machine_id, token = self.enroll("box-a")

        def send(*lanes):
            self.clock.advance(15)
            self.hub.report(token, machine_id, {"sessions": [], "lanes": list(lanes), "tasks": {}})

        send({"task": "T-1", "project": "api", "stage": "executing"}, {"task": "T-2", "stage": "blocked"})
        send({"task": "T-1", "project": "api", "stage": "executing"})  # nothing moved
        send({"task": "T-1", "project": "api", "stage": "closing", "train": {"id": "tr-9"}})
        send()  # the lane in its train is gone: it landed
        lane = [(t, d) for t, d in self.log() if t.startswith("lane.")]
        self.assertEqual(lane, [
            ("lane.new", {"lane": "T-1", "task": "T-1", "project": "api", "machine": machine_id, "stage": "build"}),
            ("lane.stage", {"lane": "T-1", "stage": "train", "train": "tr-9", "machine": machine_id}),
            ("lane.land", {"lane": "T-1", "machine": machine_id})])

    def test_a_moved_lane_tip_becomes_a_lane_commit_the_work_tree_folds(self):  # T-10619
        machine_id, token = self.enroll("box-a")

        def send(*lanes):
            self.clock.advance(15)
            self.hub.report(token, machine_id, {"sessions": [], "lanes": list(lanes), "tasks": {}})

        first, second = "a" * 40, "b" * 40
        send({"task": "T-1", "project": "api", "stage": "executing", "head": first})
        send({"task": "T-1", "project": "api", "stage": "executing", "head": second})
        send({"task": "T-1", "project": "api", "stage": "executing", "head": "not a sha"})  # no tip, no commit
        lane = [(t, d) for t, d in self.log() if t.startswith("lane.")]
        self.assertEqual(lane, [
            ("lane.new", {"lane": "T-1", "task": "T-1", "project": "api", "machine": machine_id, "stage": "build"}),
            ("lane.commit", {"lane": "T-1", "sha": second, "machine": machine_id})])

    def test_session_changes_in_reports_become_the_worker_events_the_map_reads(self):
        machine_id, token = self.enroll("box-a")

        def send(*sessions):
            self.clock.advance(15)
            self.hub.report(token, machine_id, {"sessions": list(sessions), "lanes": [], "tasks": {}})

        send({"id": "s1", "task": "T-1", "model": "opus"})
        send({"id": "s1", "task": "T-1", "model": "opus"}, {"id": "s2", "task": "T-2", "model": "haiku"})
        send({"id": "s2", "task": "T-2", "model": "haiku"})  # s1 is gone: it stopped
        workers = [(t, d) for t, d in self.log() if t.startswith("worker.")]
        self.assertEqual(workers, [
            ("worker.start", {"worker": "s1", "lane": "T-1", "machine": machine_id, "model": "opus"}),
            ("worker.start", {"worker": "s2", "lane": "T-2", "machine": machine_id, "model": "haiku"}),
            ("worker.stop", {"worker": "s1", "machine": machine_id})])

    def test_a_lane_that_leaves_before_its_train_is_dropped_once(self):
        machine_id, token = self.enroll("box-a")

        def send(*lanes):
            self.clock.advance(15)
            self.hub.report(token, machine_id, {"sessions": [], "lanes": list(lanes), "tasks": {}})

        send({"task": "T-1", "project": "api", "stage": "executing"})
        send()  # the lane is gone before any train: dropped, not landed
        send()
        lane = [(t, d) for t, d in self.log() if t.startswith("lane.")]
        self.assertEqual(lane[1:], [("lane.drop", {"lane": "T-1", "machine": machine_id})], lane)

    def test_a_session_that_moves_to_another_task_is_started_again_on_it(self):
        machine_id, token = self.enroll("box-a")

        def send(*sessions):
            self.clock.advance(15)
            self.hub.report(token, machine_id, {"sessions": list(sessions), "lanes": [], "tasks": {}})

        send({"id": "s1", "task": "T-1", "model": "opus"})
        send({"id": "s1", "task": "T-2", "model": "opus"})  # the same id on another task: the map moves the worker
        starts = [d for t, d in self.log() if t == "worker.start"]
        self.assertEqual([d["lane"] for d in starts], ["T-1", "T-2"], starts)

    def test_a_machine_back_from_offline_starts_its_sessions_again(self):
        machine_id, token = self.enroll("box-a")
        report = {"sessions": [{"id": "s1", "task": "T-1", "model": "opus"}], "lanes": [], "tasks": {}}
        self.hub.report(token, machine_id, report)
        self.clock.advance(mc.ONLINE_WINDOW + 1)  # silent past the window: the next report sweeps it offline first
        self.hub.report(token, machine_id, report)
        self.assertIn(("machine.offline", {"org": ORG, "id": machine_id}), self.log())
        starts = [d["worker"] for t, d in self.log() if t == "worker.start"]
        self.assertEqual(starts, ["s1", "s1"], "the offline machine's worker is started again when it reports")

    def test_worker_events_carry_the_server_machine_id_and_page_past_the_cap(self):
        mid, token = self.enroll("box-a")
        sessions = [{"id": f"s{i:03d}", "task": "T-1", "model": "opus"} for i in range(250)]
        report = {"sessions": sessions, "lanes": [], "tasks": {}}
        self.hub.report(token, mid, report)
        starts = [d for t, d in self.log() if t == "worker.start"]
        self.assertEqual(len(starts), 200)
        self.assertEqual({d["machine"] for d in starts}, {mid})
        self.hub.report(token, mid, report)  # the same report again drains the rest of the burst, once
        starts = [d for t, d in self.log() if t == "worker.start"]
        self.assertEqual(len({d["worker"] for d in starts}), 250)
        self.assertEqual(len(starts), 250)
        self.assertFalse(self.store.query("SELECT 1 FROM machine_session_page"))

    def test_a_session_id_that_is_not_a_short_string_makes_no_event(self):
        mid, token = self.enroll("box-a")
        bad = [{"id": 5}, {"id": ""}, {"id": "x" * 65}, {"task": "T-9"}, {"id": "ok", "task": "T-1", "model": "haiku"}]
        self.hub.report(token, mid, {"sessions": bad, "lanes": [], "tasks": {}})
        self.assertEqual([d["worker"] for t, d in self.log() if t == "worker.start"], ["ok"])

    def lane_log(self):
        return [(kind, data) for kind, data in self.log() if kind.startswith("lane.")]

    def test_large_report_replays_the_remainder_once_across_restart(self):
        from unittest import mock
        mid, token = self.enroll()
        lanes = [{"task": f"T-{i}", "stage": "executing", "project": "api"} for i in range(250)]
        report = {"lanes": lanes, "tasks": {}, "verify_store": True}
        self.assertTrue(self.hub.report(token, mid, report))
        self.assertEqual(len(self.lane_log()), 200)
        self.assertEqual(self.hub.list(ORG)[0]["lanes"], lanes)
        self.store.close()
        self.store = st.Store(self.path)
        self.addCleanup(self.store.close)
        self.hub = mc.Machines(self.store, clock=self.clock)
        with mock.patch.object(mc.events, "emit", side_effect=RuntimeError("interrupted")), self.assertRaises(RuntimeError):
            self.hub.report(token, mid, report)
        self.assertTrue(self.hub.report(token, mid, report))
        self.assertEqual(self.lane_log(), mc.lane_events(mid, [], lanes))
        self.hub.report(token, mid, report)
        self.assertEqual(len(self.lane_log()), 250)
        self.assertEqual(sum(t == "machine.report" for t, _ in self.log()), 1)
        self.assertFalse(self.store.query("SELECT 1 FROM machine_lane_page"))

    def test_stages_growth_and_landings_follow_their_deferred_lane_creations(self):
        mid, token = self.enroll()
        before = [{"task": f"T-{i}", "stage": "building"} for i in range(250)]
        after = [dict(lane, stage="in train", train={"id": "tr-1"}) for lane in before]
        after.append({"task": "extra", "stage": "ready"})
        expected = []
        prior = []
        for index, lanes in enumerate((before, after, [], [], []), 1):
            expected += mc.lane_events(mid, prior, lanes)
            self.hub.report(token, mid, {"lanes": lanes})
            self.assertEqual(self.hub.list(ORG)[0]["lanes"], lanes)
            self.assertEqual(self.lane_log(), expected[:index * 200])
            prior = lanes
        self.assertEqual(self.lane_log(), expected)
        # the extra lane leaves from "ready", before its train: one lane.drop (it was silent before lane.drop existed)
        self.assertEqual(len(expected), 752)

    def test_lane_catch_up_splits_train_pairs_and_coalesces_to_the_latest_report(self):
        from unittest import mock
        mid, token = self.enroll()
        start = [{"task": f"T-{i}", "stage": "closing", "train": {"id": "tr-1"}} for i in range(5)]
        latest = [dict(start[0], train={"id": "tr-2"}), {"task": "extra", "stage": "executing"}]
        expected = mc.lane_events(mid, [], start) + mc.lane_events(mid, start, latest)
        with mock.patch.object(mc, "LANE_EVENTS_MAX", 3):
            for index, lanes in enumerate((start, [], latest, latest, latest, latest, latest), 1):
                self.hub.report(token, mid, {"lanes": lanes})
                self.assertEqual(self.lane_log(), expected[:index * 3])
            self.assertEqual(self.lane_log(), expected)

    def test_only_one_private_lane_page_per_machine_and_none_after_revocation_or_deletion(self):
        from unittest import mock
        first, second = self.enroll(), self.enroll("box-b")
        rows = [{"task": f"T-{i}", "stage": "executing", "notes": "report only"} for i in range(10)]
        with mock.patch.object(mc, "LANE_EVENTS_MAX", 2):
            for mid, token in (first, second):
                for size in (10, 8, 6):
                    self.hub.report(token, mid, {"lanes": rows[:size]})
        pages = self.store.query("SELECT machine_id, src, dst, sent FROM machine_lane_page")
        self.assertEqual(len(pages), 2)
        self.assertEqual({(mid, sent) for mid, _, _, sent in pages}, {(first[0], 6), (second[0], 6)})
        self.assertNotIn("report only", str(pages))
        self.hub.revoke(ORG, first[0])
        self.assertEqual(self.store.query("SELECT machine_id FROM machine_lane_page"), [(second[0],)])
        with self.store.tx() as db:
            db.execute("DELETE FROM machines WHERE id = ?", (second[0],))
        self.assertEqual(self.store.query("SELECT machine_id FROM machine_lane_page"), [])

    def test_a_lane_that_vanishes_before_its_train_is_not_called_landed(self):
        machine_id, token = self.enroll("box-a")
        self.hub.report(token, machine_id, {"lanes": [{"task": "T-1", "stage": "executing"}]})
        self.clock.advance(15)
        self.hub.report(token, machine_id, {"lanes": []})
        self.assertEqual([t for t, _ in self.log() if t == "lane.land"], [])

    def test_going_offline_is_one_event_and_coming_back_is_another(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(91)
        self.hub.list(ORG)
        self.hub.list(ORG)  # reading again does not repeat the change
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id), ("machine.offline", machine_id)])
        self.hub.report(token, machine_id, dict(REPORT))
        self.assertEqual(self.hub.list(ORG)[0]["state"], "online")
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id), ("machine.offline", machine_id),
                                                ("machine.online", machine_id)])

    def test_report_with_another_machines_token_is_refused(self):
        a_id, a_token = self.enroll("box-a")
        b_id, b_token = self.enroll("box-b")
        self.hub.report(a_token, a_id, dict(REPORT))
        with self.assertRaises(mc.Denied):
            self.hub.report(b_token, a_id, {"sessions": [], "lanes": [], "tasks": {"open": 0}})
        # the refused report changed nothing: box-a still shows its first report
        row = next(r for r in self.hub.list(ORG) if r["id"] == a_id)
        self.assertEqual(row["sessions"], REPORT["sessions"])

    def test_enrollment_token_cannot_report(self):
        machine_id, _ = self.enroll()
        token = self.hub.issue_enrollment(ORG)
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT))

    def test_unknown_token_cannot_report_and_refusal_is_audited(self):
        machine_id, _ = self.enroll()
        with self.assertRaises(mc.Denied):
            self.hub.report("not-a-token", machine_id, dict(REPORT))
        rows = self.store.query("SELECT action FROM audit WHERE action = 'machine.refused'")
        self.assertEqual(len(rows), 1)

    def test_expired_enrollment_token_is_refused(self):
        token = self.hub.issue_enrollment(ORG, ttl=60)
        self.clock.advance(61)
        with self.assertRaises(mc.Denied):
            self.hub.enroll(token, "late-box")
        self.assertEqual(self.hub.list(ORG), [])

    def test_an_enrollment_proof_only_for_an_unused_unexpired_token(self):  # T-13545
        nonce = "abcdefghijklmnop"
        live = self.hub.issue_enrollment(ORG)
        self.assertEqual(self.hub.enroll_challenge(mc.enroll_ref(live), nonce),
                         mc.proof(live, mc.ENROLL_MAC_ID, nonce))
        status, payload = self.route("POST", mc.ENROLL_CHALLENGE_PATH, {},
                                     {"ref": mc.enroll_ref(live), "nonce": nonce})
        self.assertEqual(status, 200)
        self.assertEqual(payload["proof"], mc.proof(live, mc.ENROLL_MAC_ID, nonce))
        spent = self.hub.issue_enrollment(ORG)
        self.hub.enroll(spent, "box-spent")
        with self.assertRaises(mc.Denied):
            self.hub.enroll_challenge(mc.enroll_ref(spent), nonce)
        short = self.hub.issue_enrollment(ORG, ttl=60)
        self.clock.advance(61)
        with self.assertRaises(mc.Denied):
            self.hub.enroll_challenge(mc.enroll_ref(short), nonce)
        with self.assertRaises(mc.Denied):
            self.hub.enroll_challenge("0" * 32, nonce)  # unknown
        self.assertEqual(self.route("POST", mc.ENROLL_CHALLENGE_PATH, {},
                                    {"ref": "0" * 32, "nonce": nonce})[0], 401)
        with self.assertRaises(ValueError):
            self.hub.enroll_challenge("G" * 32, nonce)
        with self.assertRaises(ValueError):
            self.hub.enroll_challenge(mc.enroll_ref(live), "short")

    def test_the_list_carries_each_machines_queue_in_run_order_and_none_when_it_sent_none(self):  # T-12452
        machine_id, token = self.enroll()
        queue = [{"id": "T-1", "title": "first", "type": "FIX", "tier": "S", "status": "queued", "step": "0/1",
                  "stage": "ready"}]
        self.assertEqual(self.hub.list(ORG)[0]["queue"], [])
        self.hub.report(token, machine_id, dict(REPORT, queue=queue))
        self.assertEqual(self.hub.list(ORG)[0]["queue"], queue)

    def test_bad_report_fields_are_refused_and_keep_the_last_report(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        with self.assertRaises(ValueError):
            self.hub.report(token, machine_id, {"sessions": "many", "lanes": [], "tasks": {}})
        self.assertEqual(self.hub.list(ORG)[0]["sessions"], REPORT["sessions"])

    def test_malformed_rows_and_control_text_cannot_replace_a_good_machine_report(self):
        machine_id, token = self.enroll()
        good = dict(REPORT, lanes=[{"task": "T-1", "title": "café ☕", "train": {"id": "lane-1"}}])
        self.hub.report(token, machine_id, good)
        for bad in ({"sessions": ["a string"]}, {"lanes": [None]}, {"trains": [3]},
                    {"lanes": [{"train": {"id": "\x1b[31m"}}]}, {"tasks": {"bad\u202ekey": 1}},
                    {"sessions": [{"id": "\ud800"}]}, {"sessions": [{"age": float("nan")}]}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.hub.report(token, machine_id, bad)
            self.assertEqual(self.hub.list(ORG)[0]["lanes"], good["lanes"])

    def test_report_cap_includes_the_optional_fields_and_preserves_the_last_snapshot(self):
        import json
        from unittest import mock
        machine_id, token = self.enroll()
        base = dict(REPORT, trains=[], usage=[])
        exact = len(json.dumps(base))
        changed = dict(base, sessions=[dict(base["sessions"][0], id="s-2")])
        with mock.patch.object(mc, "MAX_REPORT_BYTES", exact):
            self.hub.report(token, machine_id, base)
            for key in ("os", "version"):
                with self.subTest(field=key), self.assertRaisesRegex(ValueError, "report over"):
                    self.hub.report(token, machine_id, dict(changed, **{key: "é"}))
                self.assertEqual(self.hub.list(ORG)[0]["sessions"], REPORT["sessions"])
            self.hub.report(token, machine_id, dict(base, version="ignored" * 20))
        self.assertEqual(self.hub.list(ORG)[0]["sessions"], REPORT["sessions"])

    def test_routes_refuse_a_non_object_body(self):
        self.assertEqual(self.route("POST", "/api/v1/enroll", {}, ["not", "an", "object"])[0], 400)
        self.assertEqual(self.route("POST", "/api/v1/enroll", {}, None)[0], 400)
        machine_id, machine_token = self.enroll()
        self.hub.report(machine_token, machine_id, dict(REPORT))
        status, _ = self.route("POST", "/api/v1/machines/{id}/report", {"id": machine_id}, None, machine_token)
        self.assertEqual(status, 400)
        self.assertEqual(self.hub.list(ORG)[0]["sessions"], REPORT["sessions"])  # the last report stands

    def test_report_has_no_usage_field(self):
        machine_id, token = self.enroll()
        usage_row = {"id": "u9", "project": "sampo", "provider": "anthropic", "tokens_in": 1, "tokens_out": 1,
                     "cost_usd": 0.01}
        self.hub.report(token, machine_id, dict(REPORT, usage=[usage_row]))
        row = self.hub.list(ORG)[0]
        self.assertNotIn("usage", row)
        self.assertEqual(set(row), {"id", "name", "state", "last_seen", "sessions", "lanes", "tasks", "queue"})  # T-13545

    def test_revoked_mid_report_stores_no_usage_rows(self):
        machine_id, token = self.enroll()
        real_authenticate = self.hub.authenticate

        def revoked_mid_request(tok):
            actor = real_authenticate(tok)  # the token is valid here...
            self.hub.revoke(ORG, machine_id)  # ...and the operator revokes before the report is written
            return actor

        usage_row = {"id": "u-race", "project": "sampo", "provider": "anthropic", "tokens_in": 1, "tokens_out": 1,
                     "cost_usd": 0.01}
        self.hub.authenticate = revoked_mid_request
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT, usage=[usage_row]))
        del self.hub.authenticate
        rows = self.store.query("SELECT COUNT(*) FROM usage_rows WHERE org = ? AND machine = ?", (ORG, machine_id))
        self.assertEqual(rows[0][0], 0)

    def test_control_bytes_in_a_name_are_refused(self):
        token = self.hub.issue_enrollment(ORG)
        for bad in ["box\x1b[2Jx", "box\x00", "bo\u202ex", "box\x7f"]:
            with self.assertRaises(ValueError):
                self.hub.enroll(token, bad)
        self.assertEqual(self.hub.list(ORG), [])
        got = self.hub.enroll(token, "box-ok")
        self.assertTrue(got["token"])

    def test_revoked_machine_token_cannot_report_and_reads_revoked(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        with self.assertRaises(ValueError):
            self.hub.revoke("org0000000002", machine_id)  # another org's machine: refused
        self.hub.revoke(ORG, machine_id)
        self.assertEqual(self.hub.list(ORG)[0]["state"], "revoked")
        self.assertEqual(self.hub.events(ORG)[-1], ("machine.revoked", machine_id))
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT))

    def test_enrollment_and_report_require_a_live_token_at_write_time(self):
        token = self.hub.issue_enrollment(ORG, ttl=10)
        self.clock.advance(10)
        with self.assertRaises(mc.Denied):
            self.hub.enroll(token, "late")
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(mc.MACHINE_TTL - 1)
        authenticate = self.hub.authenticate

        def expiring(tok):
            actor = authenticate(tok)
            self.clock.advance(1)
            return actor

        self.hub.authenticate = expiring
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT, tasks={"done": 9}))
        self.assertEqual(self.hub.list(ORG)[0]["tasks"], REPORT["tasks"])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action='machine.refused' AND target=?",
                                          (machine_id,))[0][0], 1)

    def test_machine_token_expires_and_a_new_enrollment_mints_another(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.advance(mc.MACHINE_TTL + 1)
        with self.assertRaises(mc.Denied):
            self.hub.report(token, machine_id, dict(REPORT))
        new_id, new_token = self.enroll("box-a2")
        self.hub.report(new_token, new_id, dict(REPORT))

    def test_clock_stepping_back_reads_offline_not_online(self):
        machine_id, token = self.enroll()
        self.hub.report(token, machine_id, dict(REPORT))
        self.clock.now -= 30  # the wall clock stepped back: the silence is unknown, so it fails closed
        self.assertEqual(self.hub.list(ORG)[0]["state"], "offline")
        self.assertEqual(self.hub.events(ORG), [("machine.online", machine_id), ("machine.offline", machine_id)])

    def test_refused_audit_target_is_capped(self):
        with self.assertRaises(mc.Denied):
            self.hub.report("not-a-token", "x" * 5000, dict(REPORT))
        target = self.store.query("SELECT target FROM audit WHERE action = 'machine.refused'")[0][0]
        self.assertLessEqual(len(target), 64)

    def test_routes_enroll_then_report_with_the_machine_token(self):
        token = self.hub.issue_enrollment(ORG)
        status, got = self.route("POST", "/api/v1/enroll", {}, {"enrollment_token": token, "name": "box-r"})
        self.assertEqual(status, 200)
        status, body = self.route("POST", "/api/v1/machines/{id}/report", {"id": got["machine_id"]}, dict(REPORT),
                                  got["token"])
        self.assertEqual((status, body), (200, {"ok": True, "machine_id": got["machine_id"]}))  # T-12236: the ack names it
        status, body = self.route("POST", "/api/v1/machines/{id}/report", {"id": got["machine_id"]}, dict(REPORT),
                                  token)
        self.assertEqual(status, 401)
