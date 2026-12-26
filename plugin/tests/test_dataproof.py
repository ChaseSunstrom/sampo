"""T-7276. Implicit input discovery must establish uniqueness before a data command runs."""
# map-links: plugin/lib/sampo/dataproof.py, plugin/lib/sampo/prove.py
import sqlite3
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import dataproof as proof, migrate


class BoundedDiscovery(SampoTestCase):
    def test_directory_budget_is_local_and_keeps_preference_and_ambiguity(self):
        root = Path(self.tmp, "work")
        for name in ("one", "two"):
            directory = root / name
            directory.mkdir(parents=True)
            (directory / "sample.csv").touch()
        db = root / "one" / "items.sqlite"
        db.touch()
        with mock.patch.object(proof, "DIR_LIMIT", 2, create=True):
            self.assertEqual(proof._db(str(root), None), str(db))
            (root / "two" / "other.db").touch()
            with self.assertRaisesRegex(proof.Nothing, "2 db files"):
                proof._db(str(root), None)

    def test_every_directory_in_the_copy_counts_including_a_build_named_one(self):
        root = Path(self.tmp, "work")
        directory = root / "target"
        directory.mkdir(parents=True)
        db = directory / "items.sqlite"
        db.touch()
        self.assertEqual(proof._db(str(root), None), str(db))

    def test_incomplete_search_never_runs_or_awards_proof_and_explicit_db_still_works(self):
        root = Path(self.tmp, "project")
        data = root / "data"
        data.mkdir(parents=True)
        (data / "items.csv").write_text("id\n1\n")
        (data / "notes").touch()
        with mock.patch.object(proof, "DIR_LIMIT", 1, create=True), mock.patch.object(migrate, "_exec", return_value=("", "", 0, None)) as run:
            result = proof.prove(str(root), "true", ["SELECT id FROM items WHERE id IS NULL"], True)
            run.assert_not_called()
            self.assertEqual(result["verdict"], "nothing")
            self.assertIn("--db", result["why"])
            self.assertEqual(proof._db(str(root), "data/items.csv"), str(data / "items.csv"))



class CsvProof(SampoTestCase):
    def test_query_only_and_statement_authorizer_both_apply_after_loading(self):
        data = Path(self.tmp, "items.csv")
        data.write_text("id\n1\n")
        sql = "WITH ids AS (SELECT id FROM items) SELECT id FROM ids"
        self.assertEqual(proof._look(str(data), [sql], float("inf"))[1], [(1, [["1"]])])
        with sqlite3.connect(":memory:") as db:
            self.addCleanup(db.close)
            conn = mock.Mock(wraps=db)
            flags = []
            def install(decide):
                flags.append(db.execute("PRAGMA query_only").fetchone())
                db.set_authorizer(decide)
            conn.set_authorizer.side_effect = install
            proof._readonly(conn, float("inf"))
            decide = conn.set_authorizer.call_args.args[0]
            self.assertEqual(decide(sqlite3.SQLITE_SELECT), sqlite3.SQLITE_OK)
            for op in (sqlite3.SQLITE_DELETE, sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE):
                self.assertEqual(decide(op), sqlite3.SQLITE_DENY)
            self.assertEqual(flags, [(1,)])

    def test_unavailable_query_only_closes_the_connection_without_running_a_check(self):
        conn = mock.Mock()
        conn.execute.return_value.fetchone.return_value = None
        with self.assertRaisesRegex(proof.Nothing, "query-only"):
            proof._readonly(conn, float("inf"))
        conn.close.assert_called_once_with()

    def test_repeat_headers_preserve_explicit_names_and_nullable_short_rows(self):
        data = Path(self.tmp, "items.csv")
        data.write_text("\ufeffID,id,ID_2,,c4,word\n1,second,original,missing,explicit\n")
        _, result = proof._look(str(data), ["SELECT ID, id_3, ID_2, c4_2, c4, word FROM items"], float("inf"))
        self.assertEqual(result, [(1, [["1", "second", "original", "missing", "explicit", None]])])
        self.assertEqual(proof._csv_columns(["x"] * 100, 100)[-1], "x_100")
        with self.assertRaisesRegex(proof.Nothing, "columns"):
            proof._csv_columns(["x"] * 101, 100)

    def test_csv_has_a_deadline_and_a_malformed_file_cannot_start_a_data_command(self):
        root = Path(self.tmp, "project")
        root.mkdir()
        data = root / "items.csv"
        data.write_text("id\n1\n")
        with self.assertRaisesRegex(proof.Nothing, "deadline"):
            proof._open(str(data), 0)
        data.write_text("id\n")
        with mock.patch.object(proof.time, "time", side_effect=[1, 3]), self.assertRaisesRegex(proof.Nothing, "deadline"):
            proof._open(str(data), 2)
        for bad in ('id\n"unfinished', 'id\n1,unverified\n', 'na\0me\nvalue\n'):
            data.write_text(bad)
            with self.subTest(bad=bad), mock.patch.object(migrate, "_exec") as run:
                result = proof.prove(str(root), "true", ["SELECT id FROM items"], True)
                run.assert_not_called()
                self.assertEqual(result["verdict"], "nothing")

    def test_a_check_that_writes_a_file_is_refused_before_it_runs(self):  # T-8128: VACUUM INTO is no authorizer action
        data = Path(self.tmp) / "items.csv"
        data.write_text("id\n1\n", encoding="utf-8")
        out = Path(self.tmp) / "written.db"
        with self.assertRaises(proof.Nothing):
            proof._look(str(data), [f"VACUUM INTO '{out}'"], float("inf"))
        self.assertFalse(out.exists())

    def test_csv_input_goes_to_sqlite_before_reading_the_last_record(self):
        data = Path(self.tmp, "items.csv")
        data.touch()
        seen = []
        sink = mock.Mock(spec=["execute", "executemany"])

        def rows():
            yield ["ID"]
            yield ["1"]
            self.assertEqual(seen, [["1"]])
            yield ["2"]

        sink.executemany.side_effect = lambda query, records: seen.extend(records)
        with mock.patch.object(proof.csv, "reader", return_value=rows()):
            proof._load_csv(sink, str(data), float("inf"))
        self.assertEqual(seen, [["1"], ["2"]])
