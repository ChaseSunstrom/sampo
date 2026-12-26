"""fm which --instruments (T-0701): zero-token typed tools. Each answers a read, failure, log, data or trace question from a
small fixed fixture (real unittest, python and node runs; seeded logs and data) in a few capped lines that keep the
root cause, so the model reads that instead of the raw bytes."""
import argparse
import os
import re
import shutil
import sqlite3
import subprocess

from helpers import ForemanTestCase, read_text

FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "instruments")
CAPS = {"sym": 40, "fail": 15, "logs": 40, "data": 40, "trace": 30}


class Case(ForemanTestCase):
    def with_repo(self):
        """The fixture project (shop, prices, a cart in JS) committed in the scratch repo under a task id."""
        shutil.copytree(os.path.join(FIX, "repo"), self.repo, dirs_exist_ok=True)
        for args in (["add", "-A"], ["commit", "-qm", "Shop, prices and cart (T-0042)"]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def tool(self, name, *args, input=None):
        out = self.fm(name, *args, input=input).stdout
        self.assertLessEqual(len(out.splitlines()), CAPS[name], out)
        self.assertEqual(self.fm(name, *args, input=input).stdout, out, "stable output")
        return out


class Registry(Case):
    def test_lists_the_five_tools_with_schemas_and_caps(self):
        reg = self.fm_json("which", "--instruments")["instruments"]
        self.assertEqual([t["name"] for t in reg], list(CAPS))
        for t in reg:
            with self.subTest(tool=t["name"]):
                self.assertEqual(t["cap"], CAPS[t["name"]])
                self.assertTrue(t["summary"] and t["usage"].startswith(f"fm {t['name']}"))
                s = t["input_schema"]
                self.assertEqual((s["type"], s["additionalProperties"]), ("object", False))
                self.assertLessEqual(set(s["required"]), set(s["properties"]))
                for prop in s["properties"].values():
                    self.assertIn(prop["type"], ("string", "integer", "boolean"))
                    self.assertTrue(prop["description"])
        text = self.fm("which", "--instruments").stdout
        for name, cap in CAPS.items():
            self.assertRegex(text, rf"(?m)^  {name} .*≤{cap} lines")

    def test_each_schema_is_its_commands_arguments(self):
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        for t in self.fm_json("which", "--instruments")["instruments"]:
            dests = {a.dest for a in sub.choices[t["name"]]._actions} - {"help", "json", "project"}
            self.assertEqual(dests, set(t["input_schema"]["properties"]), t["name"])


class Sym(Case):
    def setUp(self):
        super().setUp()
        self.with_repo()

    def test_a_method_and_its_one_hop_neighbourhood_never_the_whole_file(self):
        out = self.tool("sym", "shop.py:Cart.total")
        self.assertIn("shop.py:33-36", out)
        self.assertIn("return net + net * TAX_RATE * 100", out)  # the root cause: the rate is already a fraction
        for used in ("apply_discount", "shop.py:7", "TAX_RATE", "shop.py:4", "subtotal", "shop.py:30"):
            self.assertIn(used, out)
        self.assertRegex(out, r"checkout\.py:6 in checkout: .*cart\.total\(\)")  # its caller
        self.assertIn("callers (1):", out)  # not the mention in a string on checkout.py:13
        self.assertNotIn("report row", out)  # another function's body

    def test_other_languages_by_braces(self):
        out = self.tool("sym", "web/cart.js:cartTotal")
        self.assertIn("web/cart.js:9-12", out)
        self.assertIn("cart.tax.rate", out)
        self.assertIn("applyDiscount", out)
        self.assertIn("web/cart.js:1", out)
        self.assertRegex(out, r"web/cart\.js:17\b.*cartTotal\(")
        self.assertNotIn("require.main", out.split("callers")[0])  # the body ends at its closing brace

    def test_an_unknown_name_says_what_is_there(self):
        p = self.fm("sym", "shop.py:Cart.totl", check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("Cart.total", p.stderr)


class Fail(Case):
    def setUp(self):
        super().setUp()
        self.with_repo()

    def test_a_real_unittest_failure_becomes_a_few_lines_with_the_right_source(self):
        out = self.tool("fail", input=read_text(os.path.join(FIX, "unittest_run.txt")))
        self.assertIn("tests.price_test.PriceTest.test_vat_on_standard", out.splitlines()[0])
        self.assertIn("KeyError: 'std'", out)
        self.assertRegex(out, r"(?m)^price\.py:6 in rate_for: return RATES\[kind\]")  # mapped from the CI path
        self.assertRegex(out, r"(?m)^price\.py:10 in with_vat")
        self.assertRegex(out, r"(?m)^  > +6 +return RATES\[kind\]")  # the deepest frame in the repo, in context
        self.assertIn("test_refund_of_a_refund", out)  # the other failure is named
        self.assertIn("FAILED (failures=1, errors=1)", out)
        self.assertNotIn("/home/runner", out)
        self.assertNotIn("catalogue item", out)

    def test_a_file_argument_reads_the_same(self):
        path = os.path.join(FIX, "unittest_run.txt")
        self.assertEqual(self.tool("fail", path), self.tool("fail", input=read_text(path)))


class Logs(Case):
    def test_a_log_becomes_templates_with_counts_errors_first(self):
        out = self.tool("logs", os.path.join(FIX, "bad.log"))
        self.assertRegex(out.splitlines()[0], r"240 lines → \d+ templates")
        self.assertLessEqual(len(out.splitlines()), 12)
        self.assertRegex(out, r"(?m)^ +3  ERROR db: connection refused to db-primary:5432 after <\*> retries")
        self.assertRegex(out, r"INFO http GET /api/items/<\*>")
        self.assertLess(out.index("connection refused"), out.index("INFO"))

    def test_whats_new_since_the_good_run(self):
        out = self.tool("logs", os.path.join(FIX, "bad.log"), "--since-good", os.path.join(FIX, "good.log"))
        rows = out.splitlines()[1:]
        new = [r for r in rows if r.startswith("new ")]
        self.assertTrue(new and "connection refused" in new[0], out)  # first seen of the new ones: the cause
        self.assertTrue(any("ERROR http POST /api/checkout" in r for r in new))
        self.assertFalse([r for r in rows if "GET" in r and r.startswith("new ")])
        self.assertEqual(rows[:len(new)], new, "new templates lead")

    def test_its_review_numeric_lines_fold_errors_lead_and_secrets_are_redacted(self):
        # T-0701 review: a mostly-numeric line never reached the 0.5 similarity, so 1000 access lines became 1000
        # templates; new INFO templates pushed a new ERROR past the cap; a token in a line was printed as it was
        good = os.path.join(self.tmp, "good.log")
        bad = os.path.join(self.tmp, "bad.log")
        with open(good, "w") as f:
            f.write("".join(f"2024-01-01 12:00:{i % 60:02} GET /health 200 {i % 9}ms\n" for i in range(1000)))
        with open(bad, "w") as f:
            f.write("".join(f"2024-01-01 12:00:{i % 60:02} GET /health 200 {i % 9}ms\n" for i in range(1000)))
            f.write("".join(f"INFO step{k} started\n" for k in range(45)))
            f.write("ERROR auth failed with token sk-ant-api03-" + "z" * 40 + "\n")
        out = self.tool("logs", bad)
        self.assertRegex(out, r"(?m)^ +1000  GET /health")
        out = self.tool("logs", bad, "--since-good", good)
        self.assertTrue(out.splitlines()[1].startswith("new") and "ERROR auth failed" in out.splitlines()[1], out)
        self.assertNotIn("z" * 20, out)
        self.assertNotIn("z" * 20, self.fm("logs", bad, "--json").stdout)


class Data(Case):
    def test_a_csv_as_schema_stats_and_samples(self):
        out = self.tool("data", os.path.join(FIX, "orders.csv"))
        self.assertIn("csv, 120 rows, 6 columns", out.splitlines()[0])
        col = {ln.split()[0]: ln for ln in out.splitlines() if ln.startswith("  ") and len(ln.split()) > 1}
        self.assertIn("number", col["amount"])
        self.assertIn("'N/A'×2", col["amount"])  # the root cause of a failing sum
        self.assertIn("3 empty", col["email"])
        self.assertIn("date", col["created"])
        self.assertIn("5 distinct", col["country"])
        self.assertIn("1,Customer 36,c1@example.com,183.69,SE,2026-09-15", out)
        self.assertNotIn("c6@example.com", out)  # 5 sample rows, not the file

    def test_jsonl_flattens_nested_keys_and_counts_missing_ones(self):
        out = self.tool("data", os.path.join(FIX, "events.jsonl"))
        self.assertIn("jsonl, 30 rows, 5 columns", out.splitlines()[0])
        col = {ln.split()[0]: ln for ln in out.splitlines() if ln.startswith("  ") and len(ln.split()) > 1}
        self.assertIn("1 empty", col["ms"])
        self.assertIn("bool", col["user.beta"])

    def test_sqlite_tables_with_their_columns(self):
        db = os.path.join(self.tmp, "shop.db")
        rows = [ln.split(",") for ln in read_text(os.path.join(FIX, "orders.csv")).splitlines()[1:]]
        with sqlite3.connect(db) as con:
            con.execute("CREATE TABLE orders (id INTEGER, customer TEXT, email TEXT, amount REAL, country TEXT, "
                        "created TEXT)")
            con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", rows)
        con.close()
        out = self.tool("data", db)
        self.assertIn("sqlite, 1 table", out.splitlines()[0])
        self.assertIn("orders: 120 rows, 6 columns", out)
        self.assertIn("'N/A'×2", next(ln for ln in out.splitlines() if ln.split()[:1] == ["amount"]))

    def test_its_review_bad_bytes_huge_numbers_and_long_files(self):
        # T-0701 review: one non-UTF-8 sqlite value lost the file, an int over 1e308 crashed, jsonl was read whole
        db = os.path.join(self.tmp, "bad.db")
        with sqlite3.connect(db) as con:
            con.execute("CREATE TABLE t (name TEXT)")
            con.execute("INSERT INTO t VALUES (CAST(X'FF61' AS TEXT))")
            con.execute("INSERT INTO t VALUES ('ok')")
        con.close()
        self.assertIn("t: 2 rows", self.tool("data", db))
        big = os.path.join(self.tmp, "big.jsonl")
        with open(big, "w") as f:
            f.write('{"n": 1' + "0" * 400 + ', "key": "sk-ant-api03-' + "q" * 40 + '"}\n' + '{"n": 2}\n' * 5)
        out = self.tool("data", big)
        self.assertIn("jsonl, 6 rows", out.splitlines()[0])
        self.assertNotIn("q" * 20, out)


class Sql(Case):
    """T-5628: `fm data FILE --sql SELECT` answers one read-only query over a csv, jsonl or sqlite file."""

    def csv(self, rows):
        path = os.path.join(self.tmp, "x.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("id,amount\n" + "".join(f"{i},{i * 10}\n" for i in range(1, rows + 1)))
        return path

    def test_sql_answers_a_count_on_a_csv(self):
        out = self.tool("data", self.csv(120), "--sql", "select count(*) from x")
        self.assertEqual(out.splitlines()[-1], "120", out)

    def test_sql_a_bom_prefixed_csv_names_its_first_column_id_as_fm_data_does(self):
        path = os.path.join(self.tmp, "excel.csv")
        with open(path, "w", encoding="utf-8-sig") as f:  # Excel writes a byte order mark before the header
            f.write("id,amount\n1,10\n")
        self.assertEqual(self.tool("data", path, "--sql", "select id from excel").splitlines()[-1], "1")  # the table is the file's name

    def test_sql_refuses_a_write_with_the_authorizer_message_and_leaves_the_file(self):
        path = self.csv(3)
        before = read_text(path)
        r = self.fm("data", path, "--sql", "drop table x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only a read-only SELECT runs", r.stdout + r.stderr)
        self.assertIn("not authorized", r.stdout + r.stderr)
        self.assertEqual(read_text(path), before)

    def test_sql_a_word_inside_a_string_is_not_a_vacuum_statement(self):  # T-8128 review: the check reads SQL words only
        path = self.csv(3)
        out = self.tool("data", path, "--sql", "select count(*) from x where 'vacuum' = 'vacuum'")
        self.assertEqual(out.splitlines()[-1], "3", out)

    def test_sql_a_csv_with_a_repeated_header_name_loads_with_suffixed_columns(self):  # T-8128 review: id,id
        path = os.path.join(self.tmp, "dup.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("id,id\n1,2\n")
        self.assertEqual(self.tool("data", path, "--sql", "select id_2 from dup").splitlines()[-1], "2")

    def test_sql_a_csv_field_over_the_csv_limit_is_a_usage_error_not_a_traceback(self):
        path = os.path.join(self.tmp, "big.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("id,note\n1," + "x" * 140000 + "\n")  # csv.Error: a field over 131072 characters
        r = self.fm("data", path, "--sql", "select count(*) from x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertIn("can't read", r.stdout + r.stderr)

    def test_sql_a_jsonl_line_holding_a_bare_value_is_a_row_not_a_traceback(self):
        path = os.path.join(self.tmp, "bare.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"a": 1}\n42\n')  # fm data shows the bare 42 as a value; --sql must read it the same way
        r = self.fm("data", path, "--sql", "select count(*) from bare", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertIn("2", r.stdout)

    def test_sql_a_csv_blank_line_is_no_record(self):  # T-6815 review: a blank line made an all-NULL row
        path = os.path.join(self.tmp, "blank.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("id,a\n1,2\n\n3,4\n")
        r = self.fm("data", path, "--sql", "select count(*) from blank", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "2", r.stdout)  # the file has 2 records: 1,2 and 3,4

    def test_sql_a_csv_whose_first_line_is_blank_takes_the_next_line_as_its_header(self):
        path = os.path.join(self.tmp, "lead.csv")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\nid,a\n1,2\n")
        r = self.fm("data", path, "--sql", "select id from lead", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "1", r.stdout)

    def test_sql_a_jsonl_with_a_bom_counts_every_record(self):  # T-6815 review: the BOM made line one unreadable
        path = os.path.join(self.tmp, "bom.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write('﻿{"a": 1}\n{"a": 2}\n')
        r = self.fm("data", path, "--sql", "select count(*) from bom", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "2", r.stdout)

    def test_sql_a_jsonl_integer_beyond_64_bits_is_kept_as_text_not_a_traceback(self):
        path = os.path.join(self.tmp, "bigid.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"id": 12345678901234567890}\n{"id": 2}\n')
        r = self.fm("data", path, "--sql", "select count(*) from bigid", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "2", r.stdout)

    def test_sql_a_corrupt_database_says_it_cannot_be_read_not_that_the_select_was_refused(self):
        path = os.path.join(self.tmp, "corrupt.db")
        with open(path, "wb") as f:
            f.write(b"this is not a sqlite database " * 100)
        r = self.fm("data", path, "--sql", "select count(*) from t", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("can't read", r.stdout + r.stderr)
        self.assertNotIn("refused", r.stdout + r.stderr)

    def test_sql_reads_a_jsonl_and_a_sqlite_file(self):
        jl = os.path.join(self.tmp, "events.jsonl")
        with open(jl, "w", encoding="utf-8") as f:
            f.write('{"id": 1, "user": {"beta": true}}\n{"id": 2}\n')
        self.assertEqual(self.tool("data", jl, "--sql", "select count(*) from events").splitlines()[-1], "2")
        db = os.path.join(self.tmp, "shop.db")
        with sqlite3.connect(db) as con:
            con.execute("CREATE TABLE orders (id INTEGER, amount REAL)")
            con.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 2.5), (2, 4.0)])
        con.close()
        self.assertEqual(self.tool("data", db, "--sql", "select sum(amount) from orders").splitlines()[-1], "6.5")

    def test_sql_refuses_vacuum_into_a_file_and_writes_nothing(self):  # T-8128 review: the authorizer never sees VACUUM
        db = os.path.join(self.tmp, "shop.db")
        with sqlite3.connect(db) as con:
            con.execute("CREATE TABLE orders (id INTEGER)")
        con.close()
        for n, sql in enumerate((f"VACUUM INTO '{{}}'", f"/* x */ vacuum into '{{}}'"), 1):  # a comment can't hide it
            victim = os.path.join(self.tmp, f"victim{n}.db")
            r = self.fm("data", db, "--sql", sql.format(victim), check=False)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(os.path.exists(victim))

    def test_dataproof_not_a_read_refuses_vacuum_and_passes_a_select(self):  # T-8128 review: the read-only gate
        from sampo import dataproof
        self.assertTrue(dataproof.not_a_read("VACUUM INTO 'x.db'"))
        self.assertFalse(dataproof.not_a_read("select 1"))
        self.assertTrue(dataproof.not_a_read("/* leading */" * 64 + "drop table x"))
        self.assertFalse(dataproof.not_a_read("/* leading */ -- next\n SELECT 1"))

    def test_sql_with_write_is_refused_by_the_connection_authorizer_and_empty_sql_does_not_fall_back(self):
        path = self.csv(2)
        before = read_text(path)
        r = self.fm("data", path, "--sql", "WITH y AS (SELECT 1) DELETE FROM x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not authorized", r.stdout + r.stderr)
        self.assertNotEqual(self.fm("data", path, "--sql", "", check=False).returncode, 0)
        self.assertEqual(read_text(path), before)

    def test_sql_cap_limits_structured_rows_too_and_treats_uri_punctuation_as_part_of_a_filename(self):
        db = os.path.join(self.tmp, "shop?.db")
        with sqlite3.connect(db) as con:
            con.execute("create table events (id integer)")
            con.executemany("insert into events values (?)", [(n,) for n in range(43)])
        con.close()
        got = self.fm_json("data", db, "--sql", "select id from events order by id")
        self.assertEqual(got, {"columns": ["id"], "rows": [[n] for n in range(40)], "total": 43})

    def test_sql_cap_cuts_at_40_rows_and_says_how_many_more(self):
        r = self.fm("data", self.csv(61), "--sql", "select id from x order by cast(id as integer)")
        lines = r.stdout.splitlines()
        self.assertEqual(lines[1:41], [str(i) for i in range(1, 41)], r.stdout)
        self.assertEqual(lines[-1], "(21 more rows)", r.stdout)


class Trace(Case):
    def setUp(self):
        super().setUp()
        self.with_repo()

    def frames(self, out):
        return [ln for ln in out.splitlines() if re.match(r"[\w./]+:\d+ ", ln)]

    def test_a_python_trace_mapped_to_repo_lines_age_and_task(self):
        out = self.tool("trace", input=read_text(os.path.join(FIX, "python_trace.txt")))
        self.assertEqual(out.splitlines()[0], "KeyError: 'std'")
        frames = self.frames(out)
        self.assertTrue(frames[0].startswith("price.py:6 in rate_for"), out)  # deepest first
        self.assertRegex(frames[0], r"\d{4}-\d\d-\d\d [0-9a-f]{7,} T-0042")
        self.assertIn("    return RATES[kind]", out)
        self.assertEqual([f.split()[0] for f in frames], ["price.py:6", "price.py:10", "app.py:7", "app.py:7",
                                                          "app.py:11"])
        self.assertIn("3 frames outside the repo", out)
        self.assertNotIn("/home/runner", out)

    def test_a_node_trace_and_uncommitted_lines(self):
        path = os.path.join(self.repo, "web", "cart.js")
        src = read_text(path).replace("console.log(cartTotal(", "console.info(cartTotal(")
        with open(path, "w") as f:
            f.write(src)
        out = self.tool("trace", os.path.join(FIX, "node_trace.txt"))
        self.assertEqual(out.splitlines()[0], "TypeError: Cannot read properties of undefined (reading 'rate')")
        frames = self.frames(out)
        self.assertTrue(frames[0].startswith("web/cart.js:11 in cartTotal"), out)
        self.assertIn("T-0042", frames[0])
        self.assertTrue(frames[1].startswith("web/cart.js:17 in Object.<anonymous>"), out)
        self.assertIn("uncommitted", frames[1])
        self.assertIn("    return net * (1 + cart.tax.rate);", out)
        self.assertIn("7 frames outside the repo", out)


if __name__ == "__main__":
    import unittest
    unittest.main()
