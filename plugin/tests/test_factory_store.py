"""Sampo Factory store (T-10505): one SQLite file with a schema registry and a hash-chained audit table."""
import os
import re
import shutil
import sqlite3
import tempfile
import threading
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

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


if __name__ == "__main__":
    unittest.main()
