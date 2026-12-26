"""Sampo Factory store (T-10505): one SQLite file with a schema registry and a hash-chained audit table."""
import contextlib
import datetime
import json
import os
import re
import shutil
import sqlite3
import tempfile
import threading
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import events
from sampo.factory import store as st

SQL = "CREATE TABLE orgs (id TEXT PRIMARY KEY, name TEXT NOT NULL);"


class FactoryStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-store-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.path = os.path.join(self.tmp, "factory.db")

    def open(self):
        s = st.Store(self.path)
        self.addCleanup(s.close)
        return s

    def test_package_init_imports_nothing(self):
        init = os.path.join(os.path.dirname(st.__file__), "__init__.py")
        with open(init) as f:
            body = [ln for ln in f.read().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
        self.assertFalse([ln for ln in body if re.match(r"\s*(import|from)\s", ln)], body)

    def test_failed_store_bootstrap_closes_the_connection_immediately(self):
        with open(self.path, "wb") as f:
            f.write(b"not a database")
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        with mock.patch.object(sqlite3, "connect", return_value=db):
            with self.assertRaises(sqlite3.DatabaseError):
                st.Store(self.path)
        with self.assertRaises(sqlite3.ProgrammingError):
            _ = db.in_transaction

    def test_pragmas_wal_foreign_keys(self):
        s = self.open()
        self.assertEqual(s.query("PRAGMA journal_mode")[0][0], "wal")
        self.assertEqual(s.query("PRAGMA foreign_keys")[0][0], 1)

    def test_reopen_keeps_rows(self):
        s = self.open()
        s.ensure("orgs", 1, SQL)
        with s.tx() as db:
            db.execute("INSERT INTO orgs VALUES (?, ?)", ("a", "Acme"))
        s.audit("u1", "org.create", "a", {"name": "Acme"})
        s.close()
        s2 = self.open()
        self.assertEqual(s2.query("SELECT id, name FROM orgs"), [("a", "Acme")])
        self.assertEqual(s2.query("SELECT COUNT(*) FROM audit")[0][0], 1)
        self.assertEqual(s2.verify_chain(), (True, None))

    def test_ensure_applies_once(self):
        s = self.open()
        self.assertTrue(s.ensure("orgs", 1, SQL))
        with s.tx() as db:
            db.execute("INSERT INTO orgs VALUES ('a', 'Acme')")
        # the same module and version again would fail on CREATE TABLE if it ran; it must be a no-op
        self.assertFalse(s.ensure("orgs", 1, SQL))
        s.close()
        s2 = self.open()
        self.assertFalse(s2.ensure("orgs", 1, SQL))
        self.assertEqual(s2.query("SELECT name FROM orgs"), [("Acme",)])
        self.assertEqual(s2.query("SELECT module, version FROM schema_registry WHERE module = 'orgs'"),
                         [("orgs", 1)])

    def test_ensure_upgrade_and_downgrade(self):
        s = self.open()
        s.ensure("orgs", 1, SQL)
        self.assertTrue(s.ensure("orgs", 2, "ALTER TABLE orgs ADD COLUMN slug TEXT;"))
        self.assertEqual(s.query("SELECT version FROM schema_registry WHERE module = 'orgs'"), [(2,)])
        with self.assertRaises(st.StoreError):
            s.ensure("orgs", 1, SQL)

    def test_ensure_failure_is_atomic(self):
        s = self.open()
        bad = "CREATE TABLE ok_t (id TEXT);\nCREATE TABLE ok_t (id TEXT);"
        with self.assertRaises(sqlite3.Error):
            s.ensure("m", 1, bad)
        self.assertEqual(s.query("SELECT COUNT(*) FROM schema_registry WHERE module = 'm'")[0][0], 0)
        self.assertEqual(s.query("SELECT COUNT(*) FROM sqlite_master WHERE name = 'ok_t'")[0][0], 0)
        # a corrected schema then applies cleanly
        self.assertTrue(s.ensure("m", 1, "CREATE TABLE ok_t (id TEXT);"))

    def test_ensure_multi_statement_with_trigger(self):
        s = self.open()
        sql = ("CREATE TABLE t (a INT);\nCREATE TABLE log (n INT);\n"
               "CREATE TRIGGER t_ins AFTER INSERT ON t BEGIN INSERT INTO log VALUES (new.a); END;")
        s.ensure("m", 1, sql)
        with s.tx() as db:
            db.execute("INSERT INTO t VALUES (7)")
        self.assertEqual(s.query("SELECT n FROM log"), [(7,)])

    def test_ensure_semicolon_in_string_and_no_trailing_semicolon(self):
        s = self.open()
        s.ensure("m", 1, "CREATE TABLE t (a TEXT); INSERT INTO t VALUES ('x;y'); ;\nCREATE TABLE u (b INT)")
        self.assertEqual(s.query("SELECT a FROM t"), [("x;y",)])
        self.assertEqual(s.query("SELECT COUNT(*) FROM u")[0][0], 0)

    def test_tx_rolls_back_on_exception(self):
        s = self.open()
        s.ensure("orgs", 1, SQL)
        with self.assertRaises(ZeroDivisionError):
            with s.tx() as db:
                db.execute("INSERT INTO orgs VALUES ('a', 'Acme')")
                1 / 0
        self.assertEqual(s.query("SELECT COUNT(*) FROM orgs")[0][0], 0)
        with s.tx() as db:
            db.execute("INSERT INTO orgs VALUES ('b', 'Beta')")
        self.assertEqual(s.query("SELECT id FROM orgs"), [("b",)])

    def test_tx_nested_joins_the_outer(self):
        s = self.open()
        s.ensure("orgs", 1, SQL)
        with self.assertRaises(RuntimeError):
            with s.tx() as db:
                db.execute("INSERT INTO orgs VALUES ('a', 'Acme')")
                with s.tx() as db2:
                    db2.execute("INSERT INTO orgs VALUES ('b', 'Beta')")
                raise RuntimeError("outer fails")
        self.assertEqual(s.query("SELECT COUNT(*) FROM orgs")[0][0], 0)

    def test_nested_tx_that_raises_rolls_back_only_its_own_writes(self):
        # a caller that catches the nested failure (the API's _guard does) keeps the outer tx's writes, and the
        # nested tx's partial writes do not survive it
        s = self.open()
        s.ensure("orgs", 1, SQL)
        with s.tx() as db:
            db.execute("INSERT INTO orgs VALUES ('a', 'Acme')")
            with self.assertRaises(RuntimeError):
                with s.tx() as db2:
                    db2.execute("INSERT INTO orgs VALUES ('b', 'Beta')")
                    raise RuntimeError("refused")
            db.execute("INSERT INTO orgs VALUES ('c', 'Gamma')")
        self.assertEqual(s.query("SELECT id FROM orgs ORDER BY id"), [("a",), ("c",)])

    def test_nested_tx_whose_savepoint_is_gone_raises_its_own_error(self):
        # SQLite can end the whole transaction itself, which takes the savepoint with it: the nested tx's rollback must
        # not replace the caller's own error with "no such savepoint"
        s = self.open()
        s.ensure("orgs", 1, SQL)
        seen = []
        with contextlib.suppress(sqlite3.Error):  # the outer commit finds no transaction left: not what this checks
            with s.tx() as db:
                try:
                    with s.tx() as db2:
                        db2.execute("ROLLBACK")
                        raise RuntimeError("refused")
                except RuntimeError as err:
                    seen.append(err)
        self.assertEqual(len(seen), 1)

    def test_foreign_keys_enforced(self):
        s = self.open()
        s.ensure("m", 1, "CREATE TABLE p (id TEXT PRIMARY KEY);"
                         "CREATE TABLE c (pid TEXT REFERENCES p(id));")
        with self.assertRaises(sqlite3.IntegrityError):
            with s.tx() as db:
                db.execute("INSERT INTO c VALUES ('nope')")

    def test_audit_chain_intact(self):
        s = self.open()
        self.assertEqual(s.verify_chain(), (True, None))
        for i in range(4):
            s.audit("u1", "thing.do", "t%d" % i, {"i": i})
        s.audit("u2", "thing.bare", "x")
        rows = s.query("SELECT seq, prev_hash, hash FROM audit ORDER BY seq")
        self.assertEqual([r[0] for r in rows], [1, 2, 3, 4, 5])
        for prev, row in zip(rows, rows[1:]):
            self.assertEqual(row[1], prev[2])
        self.assertEqual(s.verify_chain(), (True, None))

    def test_audit_walk_does_not_hold_the_store_lock(self):
        s = self.open()
        for i in range(3):
            s.audit("u1", "a", "t%d" % i)
        entered, release, result = threading.Event(), threading.Event(), {}
        real_row_hash = st.row_hash

        def paused(*args):  # the walk stops after its first row until the test lets it go (the writer's own hash passes)
            if not entered.is_set():
                entered.set()
                release.wait(10)
            return real_row_hash(*args)

        with mock.patch.object(st, "row_hash", side_effect=paused):
            walk = threading.Thread(target=lambda: result.setdefault("v", s.verify_chain()))
            walk.start()
            self.assertTrue(entered.wait(10))
            writer = threading.Thread(target=s.audit, args=("u1", "a", "during"))
            writer.start()
            writer.join(5)
            finished = not writer.is_alive()
            release.set()
            walk.join(10)
        self.assertTrue(finished, "audit() waited for the whole chain walk")
        self.assertEqual(result["v"], (True, None))
        self.assertEqual(len(s.query("SELECT seq FROM audit")), 4)

    def test_audit_changed_row_is_named(self):
        s = self.open()
        for i in range(5):
            s.audit("u1", "thing.do", "t%d" % i, {"i": i})
        raw = sqlite3.connect(self.path)
        raw.execute("UPDATE audit SET actor = 'mallory' WHERE seq = 3")
        raw.commit()
        raw.close()
        self.assertEqual(s.verify_chain(), (False, 3))

    def test_audit_changed_hash_chain_link_is_named(self):
        s = self.open()
        for i in range(4):
            s.audit("u1", "a", "t%d" % i)
        raw = sqlite3.connect(self.path)
        raw.execute("UPDATE audit SET detail = '{\"i\":9}' WHERE seq = 2")
        raw.commit()
        raw.close()
        ok, bad = s.verify_chain()
        self.assertFalse(ok)
        self.assertEqual(bad, 2)

    def test_audit_deleted_row_is_named(self):
        s = self.open()
        for i in range(5):
            s.audit("u1", "a", "t%d" % i)
        raw = sqlite3.connect(self.path)
        raw.execute("DELETE FROM audit WHERE seq = 3")
        raw.commit()
        raw.close()
        ok, bad = s.verify_chain()
        self.assertFalse(ok)
        self.assertEqual(bad, 4)

    def test_a_chains_tail_cut_from_under_the_others_rows_is_named(self):  # the fourth reading: each chain alone still fitted
        s = self.open()
        for action in ("member.add", "authz.denied", "member.add", "member.remove", "authz.denied"):
            s.audit("u1", action, "t")
        self.assertEqual(s.prune_audit(keep_days=1, keep_min=1), 0)
        with s.tx() as db:
            db.execute("DELETE FROM audit WHERE seq IN (3, 4)")
        self.assertEqual(s.verify_chain(), (False, 5))

    def test_a_chains_tail_cut_from_under_the_others_prune_is_named(self):  # its hole lies under the row that prune cut to
        for cut, kept in (("authz.denied", "member.add"), ("member.add", "authz.denied")):
            with self.subTest(cut=cut):
                s = self.open()
                self.addCleanup(s.close)
                with mock.patch.object(st, "now", return_value="2020-01-01T00:00:00.000000Z"):
                    for action in (kept, cut, kept, kept):
                        s.audit("u1", action, "t")
                self.assertGreater(s.prune_audit(keep_days=30, keep_min=1), 0)
                self.assertEqual(s.verify_chain(), (True, None))
                with s.tx() as db:
                    db.execute("DELETE FROM audit WHERE seq = 2")
                self.assertEqual(s.verify_chain(), (False, 5), "the prune row, which says where the other chain ended")
                for _ in range(2):  # a prune that cuts that row, or passes over a hole, says that the check had failed before it
                    for action in (cut, kept, kept):
                        s.audit("u1", action, "t")
                    with mock.patch.object(st, "_days_before", return_value=st.now()):
                        self.assertGreater(s.prune_audit(keep_min=1), 0)
                    self.assertFalse(s.verify_chain()[0])
                self.assertIsNone(s.query("SELECT 1 FROM audit WHERE seq = 5") or None, "the row that named it first is cut")
                with s.tx() as db:
                    db.execute("DELETE FROM audit")
                    for table in st._ANCHORS.values():
                        db.execute("DELETE FROM %s" % table)

    def test_the_cap_of_the_routine_chain_ends_no_report_either(self):
        s = self.open()
        for action in ("member.add", "authz.denied", "member.add", "authz.denied"):
            s.audit("u1", action, "t")
        with s.tx() as db:
            db.execute("DELETE FROM audit WHERE seq = 3")
        self.assertEqual(s.verify_chain(), (False, 4))
        with mock.patch.object(st, "ROUTINE_CAP", 1), mock.patch.object(st, "ROUTINE_TRIM_EVERY", 3):
            for _ in range(6):
                s.audit("u1", "authz.denied", "t")
        self.assertGreater(s.query("SELECT seq FROM audit_routine_anchor")[0][0], 4, "the hole lies before what was cut")
        self.assertFalse(s.verify_chain()[0])

    def test_a_pruned_chain_leaves_no_hole_that_is_named(self):
        s = self.open()
        with mock.patch.object(st, "now", return_value="2020-01-01T00:00:00.000000Z"):
            for action in ("authz.denied", "member.add", "authz.denied", "authz.denied", "member.add", "authz.denied"):
                s.audit("u1", action, "t")
        with mock.patch.object(st, "ROUTINE_CAP", 1):
            s.prune_audit(keep_days=36500, keep_min=1)
        self.assertEqual([r[0] for r in s.query("SELECT seq FROM audit WHERE action != 'audit.prune'")], [2, 5, 6])
        self.assertEqual(s.verify_chain(), (True, None))
        for _ in range(3):  # and each later prune, of either chain, over what the one before it noted
            for action in ("member.add", "authz.denied", "authz.denied"):
                s.audit("u1", action, "t")
            with mock.patch.object(st, "ROUTINE_CAP", 1), mock.patch.object(st, "_days_before", return_value=st.now()):
                self.assertGreater(s.prune_audit(keep_min=1), 0)
            self.assertEqual(s.verify_chain(), (True, None))

    def test_what_waits_for_a_commit_runs_after_it_and_not_after_a_rollback(self):
        s, ran = self.open(), []
        with s.tx():
            with s.tx():
                s.after_commit(lambda: ran.append(s._db.in_transaction))
            self.assertEqual(ran, [])
        self.assertEqual(ran, [False])
        with self.assertRaises(ZeroDivisionError), s.tx():
            s.after_commit(lambda: ran.append("rolled back"))
            1 / 0
        with s.tx():
            pass
        self.assertEqual(ran, [False])

    def test_audit_rewritten_row_with_fixed_own_hash_still_named(self):
        # an editor who recomputes only the edited row's hash breaks the next row's prev link
        s = self.open()
        for i in range(3):
            s.audit("u1", "a", "t%d" % i)
        row = s.query("SELECT seq, at, actor, action, target, detail, prev_hash FROM audit WHERE seq = 1")[0]
        forged = st.row_hash(row[6], row[0], row[1], "mallory", row[3], row[4], row[5])
        raw = sqlite3.connect(self.path)
        raw.execute("UPDATE audit SET actor = 'mallory', hash = ? WHERE seq = 1", (forged,))
        raw.commit()
        raw.close()
        self.assertEqual(s.verify_chain(), (False, 2))

    def test_audit_detail_roundtrip_and_validation(self):
        s = self.open()
        s.audit("u1", "a", "t", {"b": 2, "a": [1, "é"]})
        self.assertEqual(s.query("SELECT detail FROM audit")[0][0], '{"a":[1,"\\u00e9"],"b":2}')
        with self.assertRaises(TypeError):
            s.audit("u1", "a", "t", {"bad": object()})
        self.assertEqual(s.query("SELECT COUNT(*) FROM audit")[0][0], 1)

    def test_audit_inside_tx_rolls_back_with_it(self):
        s = self.open()
        with self.assertRaises(RuntimeError):
            with s.tx():
                s.audit("u1", "a", "t")
                raise RuntimeError("x")
        self.assertEqual(s.query("SELECT COUNT(*) FROM audit")[0][0], 0)
        self.assertEqual(s.verify_chain(), (True, None))

    def test_audit_threads_and_two_handles_keep_one_chain(self):
        a, b = self.open(), self.open()
        errs = []

        def work(store, who):
            try:
                for i in range(15):
                    store.audit(who, "w", str(i))
            except Exception as e:  # pragma: no cover - reported below
                errs.append(e)

        ts = [threading.Thread(target=work, args=(s, w)) for s, w in ((a, "a1"), (a, "a2"), (b, "b1"))]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(errs, [])
        self.assertEqual(a.query("SELECT COUNT(*) FROM audit")[0][0], 45)
        self.assertEqual(a.verify_chain(), (True, None))

    def test_closed_store_refuses(self):
        s = self.open()
        s.close()
        s.close()
        for call in (lambda: s.query("SELECT 1"), s.verify_chain, lambda: s.audit("u", "a", "t")):
            with self.assertRaises(st.StoreError):
                call()

    def test_new_id_shape_and_spread(self):
        ids = {st.new_id() for _ in range(500)}
        self.assertEqual(len(ids), 500)
        for i in ids:
            self.assertRegex(i, r"^[a-z2-7]{12}$")

    # --- audit retention (T-11171, audit B11) ---

    def aged(self, store, days_ago, n, action="x.did"):
        """n audit rows stamped days_ago days in the past (the clock the rows read is st.now)."""
        then = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_ago)
                ).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        with mock.patch.object(st, "now", return_value=then):
            for i in range(n):
                store.audit("u1", action, "t%d" % i, {"i": i})

    def test_prune_audit_drops_old_rows_and_the_chain_still_verifies(self):
        s = self.open()
        self.aged(s, 200, 30)
        self.aged(s, 1, 5)
        removed = s.prune_audit(keep_days=90, keep_min=3)
        self.assertEqual(removed, 30)
        seqs = [r[0] for r in s.query("SELECT seq FROM audit ORDER BY seq")]
        self.assertEqual(seqs, [31, 32, 33, 34, 35, 36], "the 5 young rows and the audit.prune row that names the cut")
        last = s.query("SELECT action, detail FROM audit ORDER BY seq DESC LIMIT 1")[0]
        self.assertEqual(last[0], "audit.prune")
        self.assertEqual(json.loads(last[1]), {"removed": 30, "through_seq": 30, "keep_days": 90, "other": [0, st.GENESIS], "broken_at": None})
        self.assertEqual(s.verify_chain(), (True, None))
        s.close()
        self.assertEqual(self.open().verify_chain(), (True, None), "a reopened store verifies from its anchor too")

    def test_prune_audit_never_goes_below_keep_min_rows(self):
        s = self.open()
        self.aged(s, 400, 12)
        self.assertEqual(s.prune_audit(keep_days=30, keep_min=5), 7)
        self.assertEqual(s.query("SELECT COUNT(*) FROM audit")[0][0], 5 + 1)  # the newest 5 and the prune row
        self.assertEqual(s.verify_chain(), (True, None))

    def test_prune_audit_with_nothing_old_changes_nothing(self):
        s = self.open()
        self.aged(s, 1, 10)
        self.assertEqual(s.prune_audit(keep_days=90, keep_min=1), 0)
        self.assertEqual(s.query("SELECT COUNT(*) FROM audit")[0][0], 10, "no audit.prune row for a no-op")
        self.assertEqual(s.query("SELECT COUNT(*) FROM audit_anchor")[0][0], 0)

    def test_audit_goes_on_after_a_prune_and_a_second_prune_adds_to_the_anchor(self):
        s = self.open()
        self.aged(s, 300, 10)
        self.assertEqual(s.prune_audit(keep_days=90, keep_min=1), 9)
        s.audit("u1", "x.did", "fresh")
        self.assertEqual(s.verify_chain(), (True, None))
        later = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=200)
                 ).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        with mock.patch.object(st, "now", return_value=later):  # 200 days on: everything so far is old
            self.assertEqual(s.prune_audit(keep_days=90, keep_min=1), 2)
        self.assertEqual(s.verify_chain(), (True, None))
        self.assertEqual(s.query("SELECT pruned FROM audit_anchor")[0][0], 11, "the anchor counts every row cut")

    def test_a_pruned_chain_still_names_tampering(self):
        s = self.open()
        self.aged(s, 200, 6)
        self.aged(s, 1, 6)
        s.prune_audit(keep_days=90, keep_min=1)
        self.assertEqual(s.verify_chain(), (True, None))
        with s.tx() as db:
            db.execute("UPDATE audit SET target = 'edited' WHERE seq = 9")
        self.assertEqual(s.verify_chain(), (False, 9))

    def test_rows_cut_from_the_head_without_the_anchor_are_named(self):
        s = self.open()
        self.aged(s, 1, 6)
        with s.tx() as db:  # what an editor with the file open would do: it cannot also forge the anchor's hash
            db.execute("DELETE FROM audit WHERE seq <= 3")
        self.assertEqual(s.verify_chain(), (False, 4))

    def test_a_prune_leaves_presence_and_other_tables_alone(self):
        # T-11171: the policy cuts the audit chain only; presence events (and every other table) are kept
        s = self.open()
        events.ensure(s)
        for i in range(5):
            events.emit(s, "org1", "machine.online", {"i": i})
        self.aged(s, 200, 8)
        s.prune_audit(keep_days=90, keep_min=1)
        self.assertEqual(s.query("SELECT COUNT(*) FROM events")[0][0], 5)

    def test_prune_audit_refuses_a_bad_policy(self):
        s = self.open()
        for days, keep in ((0, 1), (-3, 1), (True, 1), (2.5, 1), (30, 0), (30, "x")):
            with self.subTest(days=days, keep=keep), self.assertRaises(st.StoreError):
                s.prune_audit(keep_days=days, keep_min=keep)

    def test_now_is_public_and_the_factory_modules_use_it(self):
        self.assertRegex(st.now(), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$")
        factory = os.path.dirname(st.__file__)
        users = []
        for name in sorted(os.listdir(factory)):
            if name.endswith(".py") and name != "store.py":
                with open(os.path.join(factory, name)) as f:
                    if re.search(r"\bst\._now\b|\bstore\._now\b", f.read()):
                        users.append(name)
        self.assertEqual(users, [], "these call the private store._now; use now()")


class TwoAuditChains(unittest.TestCase):
    """The third Factory reading: a flood of refusals filled the audit table, and a cap on it would have pushed out the record
    of what changed. Refusals have a chain and a cap of their own."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-audit-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.path = os.path.join(self.tmp, "factory.db")

    def open(self):
        store = st.Store(self.path)
        self.addCleanup(store.close)
        return store

    def held(self, store, chain):
        return [r[0] for r in store.query("SELECT action FROM audit WHERE chain = ? ORDER BY seq", (chain,))]

    def test_no_number_of_refusals_takes_a_change_out_of_the_record(self):
        store = self.open()
        changes = ["authz.issue", "authz.revoke", "member.update", "deploy.create", "http.post"]
        with mock.patch.object(st, "ROUTINE_CAP", 20), mock.patch.object(st, "ROUTINE_TRIM_EVERY", 5):
            for action in changes:
                store.audit("u", action, "t", {"status": 201} if action.startswith("http.") else {})
                for n in range(60):
                    store.audit("anonymous", "authz.denied", "t", {"n": n})
                    store.audit("u", "http.post", "t", {"status": 400 + n})
        routine = self.held(store, st.ROUTINE)
        self.assertEqual(self.held(store, st.CHANGES), changes)
        self.assertTrue(20 <= len(routine) <= 26, len(routine))
        self.assertIn('"status":459', store.query("SELECT detail FROM audit WHERE action = 'http.post' ORDER BY seq DESC LIMIT 1")[0][0])
        self.assertEqual(store.verify_chain(), (True, None))
        store.close()

    def test_a_row_edited_taken_out_or_put_aside_is_seen_in_either_chain(self):
        for chain, action in ((st.CHANGES, "member.add"), (st.ROUTINE, "authz.denied")):
            for change in ("UPDATE audit SET actor = 'x' WHERE seq = ?", "DELETE FROM audit WHERE seq = ?",
                           "UPDATE audit SET chain = 'none' WHERE seq = ?"):
                with self.subTest(chain=chain, change=change):
                    self.path = os.path.join(self.tmp, "%d.db" % len(os.listdir(self.tmp)))
                    store = self.open()
                    for _ in range(3):
                        store.audit("u", "member.add", "t")
                        store.audit("u", "authz.denied", "t")
                    seq = store.query("SELECT seq FROM audit WHERE action = ? ORDER BY seq LIMIT 1 OFFSET 1", (action,))[0][0]
                    with store.tx() as db:
                        db.execute(change, (seq,))
                    self.assertFalse(store.verify_chain()[0])

    def test_a_store_of_an_older_build_goes_on_in_its_own_chain(self):
        db = sqlite3.connect(self.path)
        db.execute("CREATE TABLE audit (seq INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, "
                   "target TEXT NOT NULL, detail TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL)")
        prev = st.GENESIS
        for seq, action in ((1, "authz.issue"), (2, "authz.denied"), (3, "member.add")):
            row = (seq, "2026-01-01T00:00:00.000000Z", "u", action, "t", "{}")
            db.execute("INSERT INTO audit VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (*row, prev, st.row_hash(prev, *row)))
            prev = st.row_hash(prev, *row)
        db.commit()
        db.close()
        store = self.open()
        self.assertEqual(store.verify_chain(), (True, None))
        self.assertEqual([store.audit("u", a, "t") for a in ("authz.denied", "member.add", "authz.denied")], [4, 5, 6])
        self.assertEqual(self.held(store, st.CHANGES), ["authz.issue", "authz.denied", "member.add", "member.add"])
        self.assertEqual(store.verify_chain(), (True, None))
        self.assertEqual(store.prune_audit(keep_days=1, keep_min=1), 3)
        self.assertEqual((self.held(store, st.CHANGES), self.held(store, st.ROUTINE)), (["member.add", "audit.prune"], ["authz.denied"] * 2))
        self.assertEqual(store.verify_chain(), (True, None))


class FairShares(unittest.TestCase):
    """The third Factory reading: the caps were the org's, so one machine's flood took the other machines' rows."""

    def test_a_level_keeps_the_small_whole_and_cuts_the_large(self):
        for counts, cap, kept in (([5], 10, [5]), ([5, 50], 20, [5, 15]), ([50, 50], 20, [10, 10]), ([1, 2, 90, 90], 23, [1, 2, 10, 10]),
                                  ([], 5, []), ([3, 3], 6, [3, 3]), ([4, 4, 4], 8, [2, 2, 2])):
            level = st.fair_level(counts, cap)
            self.assertEqual([min(n, level) for n in counts], kept, (counts, cap))

    def test_one_machines_flood_cuts_only_its_own_rows(self):
        from sampo.factory import usage
        tmp = tempfile.mkdtemp(prefix="factory-fair-")
        self.addCleanup(shutil.rmtree, tmp, True)
        store = st.Store(os.path.join(tmp, "factory.db"))
        self.addCleanup(store.close)
        usage.install(store)

        def report(machine, first, n):
            usage.record_report(store, "o", machine, [{"id": str(i), "project": "p", "provider": "x", "tokens_in": 1, "tokens_out": 1,
                                                       "cost_usd": 1} for i in range(first, first + n)])
            for i in range(first, first + n):
                events.emit(store, "o", "lane.stage", {"machine": machine, "lane": "T-%d" % i})

        def rows(table):
            return dict(store.query("SELECT machine, COUNT(*) FROM %s GROUP BY machine" % table))
        with mock.patch.dict(st.ROW_CAPS, usage_rows=("org", 20, "machine"), events=("org_id", 20, "machine")), \
                mock.patch.object(st, "TRIM_EVERY", 10):
            report("quiet", 0, 6)
            events.emit(store, "o", "team.created", {"team": "t"})
            for i in range(20):
                report("loud", i * 10, 10)
            store.prune_rows()
        self.assertEqual(rows("usage_rows"), {"quiet": 6, "loud": 14})
        self.assertEqual(rows("events"), {"quiet": 6, "loud": 13, None: 1})
        self.assertEqual(store.query("SELECT MAX(CAST(id AS INTEGER)), MIN(CAST(id AS INTEGER)) FROM usage_rows WHERE machine = 'loud'"),
                         [(199, 186)], "the newest of the loud one's stay")


class ReconcileColumns(unittest.TestCase):
    """T-12237: a table that exists without a column its declared CREATE names gets the column before the statements
    that index it run, and a column an existing table cannot take is refused by name."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-store-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.path = os.path.join(self.tmp, "factory.db")
        self.s = st.Store(self.path)
        self.addCleanup(self.s.close)

    def test_old_tokens_table_gains_the_parent_column_and_its_index(self):
        from sampo.factory import authz
        with self.s.tx() as db:  # the shape before `parent` was declared, with a row already in it
            db.execute("CREATE TABLE tokens (id TEXT PRIMARY KEY, member_id TEXT NOT NULL, org_id TEXT, scopes TEXT NOT NULL, "
                       "salt TEXT NOT NULL, hash TEXT NOT NULL, issued_at INTEGER NOT NULL, expires_at INTEGER NOT NULL, "
                       "revoked INTEGER NOT NULL DEFAULT 0)")
            db.execute("INSERT INTO tokens (id, member_id, scopes, salt, hash, issued_at, expires_at) "
                       "VALUES ('t1', 'm1', '[]', 's', 'h', 1, 2)")
        self.assertTrue(self.s.ensure("authz", authz.SCHEMA_VERSION, authz.SCHEMA))
        self.assertIn("parent", [row[1] for row in self.s.query("PRAGMA table_info(tokens)")])
        self.assertEqual(self.s.query("SELECT COUNT(*) FROM sqlite_master WHERE name = 'tokens_parent'")[0][0], 1)
        self.assertEqual(self.s.query("SELECT id, parent FROM tokens"), [("t1", None)])

    def test_a_not_null_column_with_a_default_is_added_as_declared(self):
        with self.s.tx() as db:
            db.execute("CREATE TABLE widgets (id TEXT PRIMARY KEY)")
            db.execute("INSERT INTO widgets VALUES ('w1')")
        self.assertTrue(self.s.ensure("widgets", 1, "CREATE TABLE IF NOT EXISTS widgets (id TEXT PRIMARY KEY, "
                                                    "flag INTEGER NOT NULL DEFAULT 0, note TEXT REFERENCES widgets (id));"))
        cols = {row[1]: row for row in self.s.query("PRAGMA table_info(widgets)")}
        self.assertEqual((cols["flag"][3], cols["flag"][4]), (1, "0"))
        self.assertEqual(self.s.query("SELECT id, flag, note FROM widgets"), [("w1", 0, None)])
        self.assertEqual(self.s.query("PRAGMA foreign_key_list(widgets)")[0][2], "widgets")

    def test_a_column_an_existing_table_cannot_take_is_named(self):
        with self.s.tx() as db:
            db.execute("CREATE TABLE widgets (id TEXT PRIMARY KEY)")
        with self.assertRaises(st.StoreError) as caught:
            self.s.ensure("widgets", 1, "CREATE TABLE IF NOT EXISTS widgets (id TEXT PRIMARY KEY, owner TEXT NOT NULL);")
        self.assertIn(self.path, str(caught.exception))
        self.assertIn("owner", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
