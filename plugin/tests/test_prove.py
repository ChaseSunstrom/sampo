#!/usr/bin/env python3
# T-2288: fm prove --migration: up, down, up again on a throwaway sqlite file, schema compared each time
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import prove as sprove
from sampo import infra as fmprove_infra

M = "migrations/"
GOOD = {M + "001_users.up.sql": "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);",
        M + "001_users.down.sql": "DROP TABLE users;",
        M + "002_idx.up.sql": "CREATE TABLE logs (users_name TEXT);",
        M + "002_idx.down.sql": "DROP TABLE logs;"}


def write(root, files):
    for rel, text in files.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)


class PythonInstrumentation(unittest.TestCase):
    def test_a_parse_limit_before_or_after_insertion_leaves_the_source_alone(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, "mod.py")
            text = "def f():\n    return 1\n"
            path.write_text(text)
            tree = sprove.ast.parse(text)
            for error in (ValueError, RecursionError):
                for answers in ([error], [tree, error]):
                    with self.subTest(answers=answers), mock.patch.object(sprove.ast, "parse", side_effect=answers):
                        self.assertFalse(sprove._instrument(str(path), 1, "py", "marker"))
                        self.assertEqual(path.read_text(), text)


class Migration(ForemanTestCase):
    def proj(self, files, name="proj"):
        root = os.path.join(self.tmp, name)
        write(root, files)
        return root

    def test_a_reversible_pair_passes_with_the_schema_before_and_after(self):
        r = sprove.migration(self.proj(GOOD), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertEqual(r["tool"], "sql")
        self.assertEqual(r["before"], [])
        self.assertEqual(r["after_up"], r["after_up2"])
        self.assertIn("CREATE TABLE users", "".join(r["after_up"]))

    def test_a_down_that_leaves_something_behind_fails_and_says_what(self):
        files = dict(GOOD, **{M + "002_idx.down.sql": "SELECT 1;"})
        r = sprove.migration(self.proj(files), True)
        self.assertEqual(r["verdict"], "fail")
        self.assertIn("down", r["why"])
        self.assertIn("logs", r["why"])

    def test_a_missing_down_and_a_broken_up_fail(self):
        r = sprove.migration(self.proj({M + "001_a.up.sql": "CREATE TABLE a (x);"}), True)
        self.assertEqual(r["verdict"], "fail")
        self.assertIn("001_a", r["why"])
        r = sprove.migration(self.proj({M + "001_a.up.sql": "INSERT INTO nope VALUES (1);", M + "001_a.down.sql": "SELECT 1;"}, "p2"), True)
        self.assertEqual(r["verdict"], "fail")
        self.assertIn("up", r["why"])

    def test_untrusted_unknown_and_unsupported_tools_run_nothing(self):
        r = sprove.migration(self.proj(GOOD), False)
        self.assertEqual(r["verdict"], "refused")
        self.assertIn("--yes-run", r["why"])
        r = sprove.migration(self.proj({"app.py": "x = 1"}, "p3"), True)
        self.assertEqual(r["verdict"], "unknown")
        with mock.patch.dict(os.environ, {"PATH": os.path.join(self.tmp, "nobin")}):  # T-2386: a named tool is unproven, not unknown
            r = sprove.migration(self.proj({"alembic.ini": "[alembic]"}, "p4"), True)
        self.assertEqual(r["verdict"], "unproven")
        self.assertIn("alembic", r["why"])

    def test_sql_cannot_reach_a_file_outside_the_throwaway_database(self):
        victim = os.path.join(self.tmp, "real.db")
        files = {M + "001_a.up.sql": f"ATTACH DATABASE '{victim}' AS x; CREATE TABLE x.t (a);",
                 M + "001_a.down.sql": "SELECT 1;"}
        r = sprove.migration(self.proj(files), True)
        self.assertEqual(r["verdict"], "fail")
        self.assertFalse(os.path.exists(victim))

    def test_a_runaway_migration_is_cut_off(self):
        loop = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM n) SELECT count(*) FROM n;"
        r = sprove.migration(self.proj({M + "001_a.up.sql": loop, M + "001_a.down.sql": "SELECT 1;"}), True, limit=1)
        self.assertEqual(r["verdict"], "fail")
        self.assertIn("time", r["why"])

    def test_the_command_refuses_an_untrusted_tree_and_passes_a_trusted_one(self):
        root = self.proj(GOOD)
        r = self.fm("prove", "--migration", root, check=False)
        self.assertEqual(r.returncode, 2, r.stderr)
        r = self.fm("prove", "--migration", root, "--yes-run", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["verdict"], "pass")


DBMATE = "-- migrate:up\nCREATE TABLE users (id INTEGER PRIMARY KEY);\n\n-- migrate:down\nDROP TABLE users;\n"
NO_PG = "/nonexistent/fm-no-postgres/*/bin"  # T-2439: FOREMAN_PG_DIRS to a place no Postgres is
PG_SQL = {M + "001_a.up.sql": "CREATE TYPE mood AS ENUM ('a');\nCREATE TABLE accounts (id uuid);",
          M + "001_a.down.sql": "DROP TABLE accounts;\nDROP TYPE mood;"}  # T-2439: a real Postgres keeps the type otherwise
ALEMBIC_INI = ("[alembic]\nscript_location = %(here)s/alembic\nsqlalchemy.url = {url}\n\n[loggers]\nkeys = root\n")
ENV_PY = "from alembic import context\nurl = context.config.get_main_option('sqlalchemy.url')\n"
ALEMBIC = """
import configparser, json, os, sqlite3, sys
a = sys.argv[1:]
cp = configparser.ConfigParser(interpolation=None)
cp.read(a[a.index("-c") + 1])
url = cp["alembic"]["sqlalchemy.url"]
with open(@LOG@, "a") as f:
    f.write(json.dumps({"argv": a, "url": url, "dotenv": os.path.exists(".env"),
                        "env": sorted(k for k in os.environ if k.startswith(("DATABASE", "PG", "MYSQL")))}) + "\\n")
if os.path.exists(@BREAK@):
    sys.exit(open(@BREAK@).read() or "sqlalchemy.exc.ProgrammingError: boom")
import types
cfg = types.SimpleNamespace(get_main_option=lambda k: cp["alembic"][k], set_main_option=lambda k, v: cp["alembic"].__setitem__(k, v))
ctx = types.ModuleType("alembic.context")
ctx.config = cfg
pkg = types.ModuleType("alembic")
pkg.context = ctx
sys.modules.update({"alembic": pkg, "alembic.context": ctx})
envpy = os.path.join(cp["alembic"]["script_location"].replace("%(here)s", os.getcwd()), "env.py")
if os.path.exists(envpy):  # the tree's own env.py runs, as the real tool would run it
    sys.path.insert(0, os.path.dirname(envpy))
    exec(compile(open(envpy).read(), envpy, "exec"), {"__file__": envpy})
db = sqlite3.connect(url.split("sqlite:///", 1)[1])
if a[-2:] == ["upgrade", "head"]:
    db.execute("CREATE TABLE IF NOT EXISTS alembic_version (v)")
    db.execute("CREATE TABLE IF NOT EXISTS widgets (id)")
elif a[-2:] == ["downgrade", "base"] and not os.path.exists(@LEAK@):
    db.execute("DROP TABLE IF EXISTS widgets")
db.commit()
"""
MANAGE = """
import json, os, sqlite3, sys
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "proj.settings")
import django
django.setup()
from django.conf import settings
name = settings.DATABASES["default"]["NAME"]
a = sys.argv[1:]
with open(@LOG@, "a") as f:
    f.write(json.dumps({"argv": a[:2] if a[:1] == ["shell"] else a, "name": name, "settings": os.environ["DJANGO_SETTINGS_MODULE"],
                        "env": sorted(k for k in os.environ if k.startswith(("DATABASE", "PG", "MYSQL")))}) + "\\n")
if a[:2] == ["shell", "-c"]:  # manage.py shell -c: the code runs with the settings manage.py really set up
    exec(a[2])
    sys.exit(0)
if os.path.exists(@BREAK@):
    sys.exit("django.db.utils.OperationalError: boom")
db = sqlite3.connect(name)
if a == ["migrate"]:
    db.execute("CREATE TABLE IF NOT EXISTS django_migrations (id)")
    db.execute("CREATE TABLE IF NOT EXISTS shop_item (id)")
elif a[-1:] == ["zero"] and not os.path.exists(@LEAK@):
    db.execute("DROP TABLE IF EXISTS shop_item")
db.commit()
"""
REAL_PATH = os.environ.get("PATH", "")  # before any test pins it to stubs


class ToolCase(ForemanTestCase):
    """T-2386: stubs on PATH stand in for the repo's own migration tools (alembic, Django, psql); DB variables are set."""

    def setUp(self):
        super().setUp()
        self.bin, self.log = os.path.join(self.tmp, "bin"), os.path.join(self.tmp, "calls.log")
        self.leak, self.brk = os.path.join(self.tmp, "leak"), os.path.join(self.tmp, "break")
        os.makedirs(self.bin)
        patch = mock.patch.dict(os.environ, {"PATH": self.bin, "DATABASE_URL": "postgres://real/prod", "PGHOST": "real",
                                             "MYSQL_HOST": "real", "FOREMAN_PG_DIRS": NO_PG})  # T-2439: no runner's own
        patch.start()
        self.addCleanup(patch.stop)

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(f"#!{sys.executable}\n" + body.replace("@LOG@", repr(self.log)).replace("@LEAK@", repr(self.leak))
                    .replace("@BREAK@", repr(self.brk)))
        os.chmod(path, 0o755)

    def python3(self):
        """A python3 whose Django is a tiny fake: its settings are the module DJANGO_SETTINGS_MODULE names."""
        fake = os.path.join(self.tmp, "fake")
        write(fake, {"django/__init__.py": "def setup():\n    import importlib, os\n    from django import conf\n"
                     "    conf.settings = importlib.import_module(os.environ['DJANGO_SETTINGS_MODULE'])\n",
                     "django/conf.py": "settings = None\n"})
        path = os.path.join(self.bin, "python3")
        with open(path, "w") as f:
            f.write(f'#!/bin/sh\nPYTHONPATH={fake}${{PYTHONPATH:+:$PYTHONPATH}} exec {sys.executable} "$@"\n')
        os.chmod(path, 0o755)

    def calls(self):
        try:
            with open(self.log) as f:
                return [json.loads(x) for x in f.read().splitlines()]
        except OSError:
            return []

    def alembic_tree(self, url="sqlite:///dev.db", name="al", env_py=ENV_PY):
        self.stub("alembic", ALEMBIC)
        return self.proj_at(name, {"alembic.ini": ALEMBIC_INI.format(url=url), "alembic/env.py": env_py,
                                   "alembic/versions/001_widgets.py": "# revision\n"})

    def django_tree(self, name="dj"):
        self.python3()
        root = self.proj_at(name, {"proj/__init__.py": "", "proj/settings.py":
                                   "DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'prod'}}\n",
                                   "shop/migrations/0001_initial.py": "# migration\n"})
        write(root, {"manage.py": MANAGE.replace("@LOG@", repr(self.log)).replace("@LEAK@", repr(self.leak))
                     .replace("@BREAK@", repr(self.brk))})
        return root

    def proj_at(self, name, files):
        root = os.path.join(self.tmp, name)
        write(root, files)
        return root


class MigrationTools(ToolCase):
    """T-2386: the repo's own migration tool on a throwaway database."""

    def test_migration_tool_a_dbmate_file_runs_its_up_and_down_sections_and_passes(self):
        r = sprove.migration(self.proj_at("db", {"db/migrations/20240101_users.sql": DBMATE}), True)
        self.assertEqual((r["verdict"], r["tool"]), ("pass", "dbmate"), r)
        self.assertIn("CREATE TABLE users", "".join(r["after_up"]))
        self.assertEqual(r["after_up"], r["after_up2"])
        self.assertEqual(r["after_down"], r["before"])

    def test_migration_tool_a_dbmate_down_that_leaves_a_table_fails_and_a_file_without_down_fails(self):
        left = DBMATE.replace("DROP TABLE users;", "SELECT 1;")
        r = sprove.migration(self.proj_at("db", {"db/migrations/1_users.sql": left}), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertIn("users", r["why"])
        r = sprove.migration(self.proj_at("db2", {"db/migrations/1_users.sql": "-- migrate:up\nCREATE TABLE t (a);\n"}), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertIn("down", r["why"])

    def test_migration_tool_alembic_runs_upgrade_downgrade_upgrade_on_a_generated_config(self):
        r = sprove.migration(self.alembic_tree(), True)
        self.assertEqual((r["verdict"], r["tool"]), ("pass", "alembic"), r)
        steps = [x["argv"][-2:] for x in self.calls()]
        self.assertEqual(steps, [["upgrade", "head"], ["downgrade", "base"], ["upgrade", "head"]])
        self.assertEqual(r["after_up"], r["after_up2"])
        self.assertEqual(r["after_down"], r["before"])
        self.assertIn("widgets", "".join(r["after_up"]))
        self.assertNotIn("alembic_version", "".join(r["after_up"]))  # the tool's own bookkeeping is not the schema

    def test_migration_tool_alembic_a_downgrade_that_leaves_a_table_fails(self):
        open(self.leak, "w").close()
        r = sprove.migration(self.alembic_tree(), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertIn("downgrade", r["why"])
        self.assertIn("widgets", r["why"])

    def test_migration_tool_alembic_not_installed_says_what_it_needs_and_untrusted_runs_nothing(self):
        root = self.alembic_tree()
        os.remove(os.path.join(self.bin, "alembic"))
        r = sprove.migration(root, True)
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertIn("alembic", r["why"])
        self.assertIn("PATH", r["why"])
        self.stub("alembic", ALEMBIC)
        self.assertEqual(sprove.migration(root, False)["verdict"], "refused")
        self.assertEqual(self.calls(), [])

    def test_migration_tool_django_runs_migrate_app_zero_migrate_on_a_generated_settings_module(self):
        r = sprove.migration(self.django_tree(), True)
        self.assertEqual((r["verdict"], r["tool"]), ("pass", "django"), r)
        self.assertEqual([x["argv"] for x in self.calls()],  # the first is the settings probe, through manage.py itself
                         [["shell", "-c"], ["migrate"], ["migrate", "shop", "zero"], ["migrate"]])
        self.assertEqual({x["settings"] for x in self.calls()}, {"fm_prove_settings"})
        self.assertEqual(r["after_up"], r["after_up2"])
        self.assertIn("shop_item", "".join(r["after_up"]))
        self.assertNotIn("shop_item", "".join(r["after_down"]))

    def test_migration_tool_django_a_zero_that_leaves_the_apps_table_fails(self):
        open(self.leak, "w").close()
        r = sprove.migration(self.django_tree(), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertIn("shop_item", r["why"])

    def test_migration_tool_prisma_and_rails_say_what_they_need_instead_of_unknown(self):
        r = sprove.migration(self.proj_at("pr", {"prisma/schema.prisma": "model A {}\n",
                                                  "prisma/migrations/1/migration.sql": "SELECT 1;"}), True)
        self.assertEqual((r["verdict"], r["tool"]), ("unproven", "prisma"), r)
        self.assertIn("prisma", r["why"])
        self.assertIn("DATABASE_URL", r["why"])
        r = sprove.migration(self.proj_at("rb", {"Gemfile": "gem 'rails'\n", "db/migrate/20240101_a.rb": "# m\n",
                                                  "config/database.yml": "default: {}\n"}), True)
        self.assertEqual((r["verdict"], r["tool"]), ("unproven", "rails"), r)
        self.assertIn("rails db:rollback", r["why"])

    def test_migration_tool_the_command_exits_two_for_unproven(self):
        r = self.fm("prove", "--migration", self.proj_at("pr", {"prisma/schema.prisma": "model A {}\n"}), "--yes-run",
                    check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("unproven", r.stdout)


class MigrationIsolation(ToolCase):
    """T-2386: the real database is never reached."""

    def test_migration_isolation_the_tool_gets_no_connection_variables_and_no_dotenv(self):
        root = self.alembic_tree()
        write(root, {".env": "DATABASE_URL=postgres://real/prod\n"})
        r = sprove.migration(root, True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertTrue(self.calls())
        for x in self.calls():
            self.assertEqual(x["env"], [], x)
            self.assertFalse(x["dotenv"])
        r = sprove.migration(self.django_tree(), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertEqual([x["env"] for x in self.calls() if "name" in x], [[], [], [], []])

    def test_migration_isolation_alembic_is_pointed_at_the_throwaway_database_by_its_own_url_setting(self):
        root = self.alembic_tree(url="postgresql://prod.example/real")
        before = open(os.path.join(root, "alembic.ini")).read()
        self.assertEqual(sprove.migration(root, True)["verdict"], "pass")
        for x in self.calls():
            self.assertTrue(x["url"].startswith("sqlite:///" + tempfile.gettempdir()), x)
            self.assertIn("fm-prove-", x["url"])
        self.assertEqual(open(os.path.join(root, "alembic.ini")).read(), before)  # the tree's own file is untouched

    def test_migration_isolation_alembic_whose_url_is_not_the_throwaway_one_is_refused_before_any_run(self):
        with mock.patch("sampo.migrate._alembic_ini", lambda text, url: text):
            r = sprove.migration(self.alembic_tree(url="postgresql://prod.example/real"), True)
        self.assertEqual(r["verdict"], "refused", r)
        self.assertIn("throwaway", r["why"])
        self.assertEqual(self.calls(), [])

    def test_migration_isolation_an_env_py_that_names_its_own_database_is_refused_before_any_run(self):
        root = self.alembic_tree(env_py="from sqlalchemy import create_engine\ne = create_engine('postgresql://prod/real')\n")
        r = sprove.migration(root, True)
        self.assertEqual(r["verdict"], "refused", r)
        self.assertIn("env.py", r["why"])
        self.assertEqual(self.calls(), [])

    def test_migration_isolation_django_settings_are_replaced_and_a_database_that_resolves_elsewhere_is_refused(self):
        r = sprove.migration(self.django_tree(), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertTrue(all(x["name"].startswith(tempfile.gettempdir()) and "fm-prove-" in x["name"]
                            for x in self.calls()), self.calls())
        os.remove(self.log)
        with mock.patch("sampo.migrate._django_settings", lambda mod, db: f"from {mod} import *\n"):
            r = sprove.migration(self.django_tree(), True)
        self.assertEqual(r["verdict"], "refused", r)
        self.assertIn("throwaway", r["why"])
        self.assertEqual([x for x in self.calls() if x["argv"][0] == "migrate"], [])  # only the probe ran

    def test_migration_isolation_a_failing_tool_run_never_names_the_throwaway_folder_and_leaves_nothing(self):
        open(self.brk, "w").close()
        held = {n for n in os.listdir(tempfile.gettempdir()) if n.startswith("fm-prove-")}
        r = sprove.migration(self.alembic_tree(), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertNotIn(tempfile.gettempdir() + "/fm-prove-", r["why"])
        self.assertEqual({n for n in os.listdir(tempfile.gettempdir()) if n.startswith("fm-prove-")} - held, set())


STUB_PG = {
    "initdb": "import os, sys\nopen(@LOG@, 'a').write(json.dumps({'tool': 'initdb', 'argv': sys.argv[1:]}) + '\\n')\n"
              "os.makedirs(sys.argv[sys.argv.index('-D') + 1])\n",
    "pg_ctl": "import os, sys\na = sys.argv[1:]\nopen(@LOG@, 'a').write(json.dumps({'tool': 'pg_ctl', 'argv': a}) + '\\n')\n"
              "if 'start' in a:\n    o = a[a.index('-o') + 1]\n    assert \"listen_addresses=''\" in o, o\n"
              "    os.makedirs(o.split('unix_socket_directories=')[1].split()[0], exist_ok=True)\n",
    "psql": "import os, re, sys\na = sys.argv[1:]\nsock = a[a.index('-h') + 1]\nstate = os.path.join(sock, 'tables')\n"
            "open(@LOG@, 'a').write(json.dumps({'tool': 'psql', 'sock': sock, "
            "'argv': [x[:40] for x in a]}) + '\\n')\n"
            "tables = set(open(state).read().split()) if os.path.exists(state) else set()\n"
            "if '-c' in a:\n    print(chr(10).join('relation r ' + t for t in sorted(tables)))\n    sys.exit(0)\n"
            "sql = open(a[a.index('-f') + 1]).read()\n"
            "if 'BAD' in sql:\n    sys.exit('psql: ERROR: syntax error at or near BAD')\n"
            "tables |= set(re.findall(r'CREATE TABLE (\\w+)', sql))\ntables -= set(re.findall(r'DROP TABLE (\\w+)', sql))\n"
            "open(state, 'w').write(' '.join(sorted(tables)))\n",
}


class MigrationDialect(ToolCase):
    """T-2386: SQL for Postgres runs on a throwaway Postgres cluster when initdb is installed, else it's unproven."""

    def test_the_schema_query_casts_char_and_name_columns_before_concatenating(self):  # T-2438
        # newer Postgres (Ubuntu 26 runners) rejects "char" || unknown as ambiguous; text || text is never ambiguous
        from sampo import migrate
        for col in ("c.relkind", "c.relname", "a.attname"):
            with self.subTest(col=col):
                self.assertIn(f"{col}::text ||", migrate.PG_SCHEMA)

    def pg_stubs(self):
        for name, body in STUB_PG.items():
            self.stub(name, "import json\n" + body)

    def test_migration_dialect_postgres_only_sql_without_initdb_is_unproven_not_failed(self):
        r = sprove.migration(self.proj_at("pg", PG_SQL), True)
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertIn("dialect", r["why"])
        self.assertIn("initdb", r["why"])
        self.assertEqual(r["dialect"], "postgres")
        c = self.fm("prove", "--migration", self.proj_at("pg", PG_SQL), "--yes-run", check=False)
        self.assertEqual(c.returncode, 2, c.stdout + c.stderr)  # exit 1 stays for a real failure

    def test_migration_dialect_a_dbmate_file_for_postgres_is_unproven_too_and_plain_errors_still_fail(self):
        pg = "-- migrate:up\nCREATE TYPE mood AS ENUM ('a');\n-- migrate:down\nDROP TYPE mood;\n"
        r = sprove.migration(self.proj_at("pg", {"db/migrations/1_m.sql": pg}), True)
        self.assertEqual(r["verdict"], "unproven", r)
        r = sprove.migration(self.proj_at("bad", {"db/migrations/1_m.sql": "-- migrate:up\nINSERT INTO nope VALUES (1);\n"
                                                   "-- migrate:down\n"}), True)
        self.assertEqual(r["verdict"], "fail", r)  # no such table is the migration's fault, not the dialect's

    def test_migration_dialect_postgres_only_sql_runs_on_a_socket_only_cluster_in_a_temp_dir_removed_after(self):
        self.pg_stubs()
        r = sprove.migration(self.proj_at("pg", PG_SQL), True)
        self.assertEqual((r["verdict"], r["engine"]), ("pass", "postgres"), r)
        calls = self.calls()
        tools = [x["tool"] for x in calls]
        self.assertEqual(tools[0], "initdb")
        self.assertTrue(tools.count("psql") >= 3)
        start = next(x for x in calls if x["tool"] == "pg_ctl" and "start" in x["argv"])
        self.assertIn("-w", start["argv"])
        self.assertEqual(calls[-1]["argv"][-1], "stop")
        psql = next(x for x in calls if x["tool"] == "psql")
        self.assertTrue(psql["sock"].startswith("/tmp/fm-pg-") and len(psql["sock"]) < 60, psql["sock"])  # sun_path is 107 bytes
        self.assertFalse(os.path.exists(psql["sock"]))  # the socket folder is gone

    def test_migration_dialect_a_statement_postgres_rejects_fails_and_portable_sql_never_starts_a_cluster(self):
        self.pg_stubs()
        bad = dict(PG_SQL, **{M + "001_a.up.sql": "CREATE TABLE a (id uuid); BAD;"})
        r = sprove.migration(self.proj_at("pg", bad), True)
        self.assertEqual((r["verdict"], r["engine"]), ("fail", "postgres"), r)
        self.assertIn("BAD", r["why"])
        os.remove(self.log)
        r = sprove.migration(self.proj_at("ok", GOOD), True)
        self.assertEqual((r["verdict"], r["engine"]), ("pass", "sqlite"), r)
        self.assertEqual(self.calls(), [])

    def test_migration_dialect_a_tool_that_fails_on_sqlite_in_a_postgres_tree_is_unproven_only_for_a_dialect_error(self):
        with open(self.brk, "w") as f:
            f.write('sqlalchemy.exc.ProgrammingError: (sqlite3.OperationalError) near "SERIAL": syntax error')
        r = sprove.migration(self.alembic_tree(url="postgresql://prod.example/real"), True)
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertEqual(r["dialect"], "postgres")
        r = sprove.migration(self.alembic_tree(url="sqlite:///dev.db", name="lite"), True)
        self.assertEqual(r["verdict"], "fail", r)  # a dialect error in a sqlite project is the migration's own

    def test_migration_dialect_a_broken_downgrade_in_a_postgres_tree_is_a_failure_not_unproven(self):
        with open(self.brk, "w") as f:
            f.write("sqlalchemy.exc.NoSuchTableError: widgets")
        r = sprove.migration(self.alembic_tree(url="postgresql://prod.example/real"), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertIn("widgets", r["why"])
        self.assertNotIn("dialect", r)

    def test_migration_dialect_a_missing_module_is_the_environment_not_a_failed_migration(self):
        self.stub("alembic", "import sys\nsys.exit(\"ModuleNotFoundError: No module named 'app'\")\n")
        r = sprove.migration(self.proj_at("al", {"alembic.ini": ALEMBIC_INI.format(url="sqlite:///x.db"),
                                                  "alembic/env.py": ENV_PY}), True)
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertIn("No module", r["why"])

    def test_migration_dialect_sql_that_can_reach_outside_the_throwaway_cluster_is_unproven_and_never_starts_one(self):
        self.pg_stubs()
        danger = {"a psql meta-command": "CREATE TABLE t (a uuid);\n\\! id\n",
                  "a meta-command after SQL": "CREATE TABLE t (a uuid); \\copy t to /tmp/x\n",
                  "COPY PROGRAM": "CREATE TABLE t (a uuid); COPY t FROM PROGRAM 'id';",
                  "COPY to a file": "CREATE TABLE t (a uuid); COPY t TO '/tmp/x';",
                  "COPY from a file": "CREATE TABLE t (a uuid); COPY t FROM '/etc/passwd';",
                  "dblink": "CREATE TABLE t (a uuid); SELECT dblink('host=prod', 'select 1');",
                  "a foreign data wrapper": "CREATE TABLE t (a uuid); CREATE SERVER s FOREIGN DATA WRAPPER postgres_fdw;",
                  "pg_read_file": "CREATE TABLE t (a uuid); SELECT pg_read_file('/etc/passwd');",
                  "pg_read_binary_file": "CREATE TABLE t (a uuid); SELECT pg_read_binary_file('/etc/passwd');",
                  "lo_import": "CREATE TABLE t (a uuid); SELECT lo_import('/etc/passwd');",
                  "lo_export": "CREATE TABLE t (a uuid); SELECT lo_export(1, '/tmp/x');",
                  "CREATE EXTENSION": "CREATE EXTENSION IF NOT EXISTS pgcrypto;"}
        for i, (what, sql) in enumerate(danger.items()):
            with self.subTest(what):
                files = {M + "001_a.up.sql": sql, M + "001_a.down.sql": "DROP TABLE t;"}
                r = sprove.migration(self.proj_at(f"d{i}", files), True)
                self.assertEqual(r["verdict"], "unproven", r)
                self.assertIn("unproven", r["why"] + r["verdict"])
                self.assertTrue(any(w in r["why"].lower() for w in ("meta-command", "copy", "dblink", "foreign", "pg_read",
                                                                    "lo_", "extension")), r["why"])
        self.assertEqual(self.calls(), [])  # no cluster started, no psql run

    def test_migration_dialect_more_postgres_only_syntax_picks_postgres_and_a_sqlite_syntax_error_retries_there(self):
        from sampo import migrate
        for sql in ("ALTER TABLE t ADD CONSTRAINT c CHECK (a > 0);", "ALTER TABLE t ALTER COLUMN a SET NOT NULL;",
                    "ALTER TABLE t ALTER COLUMN a TYPE bigint;", "DROP TABLE t CASCADE;",
                    "ALTER TABLE t ADD COLUMN IF NOT EXISTS b int;"):
            with self.subTest(sql):
                self.assertTrue(migrate.PG_ONLY.search(sql), sql)
        odd = {M + "001_a.up.sql": "CREATE TABLE t (a int);\nALTER TABLE t RENAME CONSTRAINT a TO b;",  # not in PG_ONLY
               M + "001_a.down.sql": "DROP TABLE t;"}
        r = sprove.migration(self.proj_at("nopg", odd), True)  # no Postgres here: the dialect's verdict, not a failure
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertEqual(r["dialect"], "postgres")
        self.pg_stubs()
        r = sprove.migration(self.proj_at("withpg", odd), True)
        self.assertEqual((r["verdict"], r["engine"]), ("pass", "postgres"), r)

    def test_migration_dialect_foreman_pg_dirs_hides_the_postgres_folders(self):  # T-2439
        from sampo import migrate
        deb = os.path.join(self.tmp, "pgd", "16", "bin")
        os.makedirs(deb)
        self.assertEqual(migrate._pg_dirs(), [])  # ToolCase points it at nothing
        with mock.patch.dict(os.environ, {"FOREMAN_PG_DIRS": os.path.join(self.tmp, "pgd", "*", "bin")}):
            self.assertEqual(migrate._pg_dirs(), [deb])
        with mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_PG_DIRS")
            self.assertEqual(set(migrate._pg_dirs()), set(__import__("glob").glob(migrate.PG_DIRS)))

    def test_migration_dialect_a_real_postgres_cycles_the_fixture_where_one_is_installed(self):  # T-2439: CI has one
        from sampo import migrate
        with mock.patch.dict(os.environ, {"PATH": os.environ.get("FM_REAL_PATH") or REAL_PATH}):
            os.environ.pop("FOREMAN_PG_DIRS", None)
            bins, why = migrate._pg_bins(dict(os.environ), self.tmp)
            if not bins:
                self.skipTest(f"no real Postgres here: {why}")
            r = sprove.migration(self.proj_at("pg", PG_SQL), True)
        self.assertEqual((r["verdict"], r["engine"]), ("pass", "postgres"), r)

    def test_migration_dialect_postgres_binaries_under_usr_lib_postgresql_are_found(self):
        import shutil
        self.pg_stubs()
        deb = os.path.join(self.tmp, "pgd", "16", "bin")
        os.makedirs(deb)
        for n in STUB_PG:
            shutil.move(os.path.join(self.bin, n), os.path.join(deb, n))
        with mock.patch.dict(os.environ, {"FOREMAN_PG_DIRS": os.path.join(self.tmp, "pgd", "*", "bin")}):
            r = sprove.migration(self.proj_at("pg", PG_SQL), True)
        self.assertEqual((r["verdict"], r["engine"]), ("pass", "postgres"), r)

    def test_migration_dialect_a_migration_file_over_the_size_cap_is_unproven_not_failed(self):
        big = {M + "001_a.up.sql": "CREATE TABLE t (a);\n" + "-- " + "x" * (2 << 20) + "\n", M + "001_a.down.sql": "DROP TABLE t;"}
        r = sprove.migration(self.proj_at("big", big), True)
        self.assertEqual(r["verdict"], "unproven", r)
        self.assertIn("bytes", r["why"])

    def test_migration_dialect_migrations_run_in_version_order_not_text_order(self):
        files = {M + "2_a.up.sql": "CREATE TABLE a (x);", M + "2_a.down.sql": "DROP TABLE a;",
                 M + "10_b.up.sql": "ALTER TABLE a ADD COLUMN y;", M + "10_b.down.sql": "SELECT 1;"}
        r = sprove.migration(self.proj_at("nat", files), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertEqual(r["migrations"], [M + "2_a", M + "10_b"])
        dbm = {"db/migrations/2_a.sql": "-- migrate:up\nCREATE TABLE a (x);\n-- migrate:down\nDROP TABLE a;\n",
               "db/migrations/10_b.sql": "-- migrate:up\nALTER TABLE a ADD COLUMN y;\n-- migrate:down\nSELECT 1;\n"}
        r = sprove.migration(self.proj_at("nat2", dbm), True)
        self.assertEqual(r["verdict"], "pass", r)

    def test_migration_dialect_vacuum_into_cannot_write_a_file_outside_the_throwaway_database(self):
        victim = os.path.join(self.tmp, "copy.db")
        files = {M + "001_a.up.sql": f"CREATE TABLE t (a); VACUUM INTO '{victim}';", M + "001_a.down.sql": "DROP TABLE t;"}
        r = sprove.migration(self.proj_at("vac", files), True)
        self.assertEqual(r["verdict"], "fail", r)
        self.assertFalse(os.path.exists(victim))


class MigrationGuard(ToolCase):
    """T-2386 review: repo code that opens a database by any road but the tool's own URL is stopped at the driver."""

    def drivers(self):
        """Fake psycopg2 and sqlalchemy that log every connect and engine; on the tool's path and on the fake Django's."""
        self.conn = os.path.join(self.tmp, "connects.log")
        mods = {"psycopg2.py": "import json\ndef connect(*a, **k):\n    open(%r, 'a').write(json.dumps([repr(x) for x in a]) + "
                               "'\\n')\n    return object()\n" % self.conn,
                "sqlalchemy/__init__.py": "import json\ndef create_engine(url, **k):\n    open(%r, 'a').write(json.dumps("
                                          "['engine', str(url)]) + '\\n')\n    return object()\n" % self.conn}
        write(self.bin, mods)
        write(os.path.join(self.tmp, "fake"), mods)

    def connects(self):
        try:
            with open(self.conn) as f:
                return f.read().splitlines()
        except OSError:
            return []

    def refused(self, r):
        self.assertEqual(r["verdict"], "refused", r)
        self.assertIn("throwaway", r["why"])
        self.assertEqual(self.connects(), [])

    def test_guard_an_env_py_taking_its_url_from_a_config_module_is_refused_and_nothing_connects(self):
        self.drivers()
        root = self.alembic_tree(env_py="from settings import DATABASE_URL\nimport psycopg2\npsycopg2.connect(DATABASE_URL)\n")
        write(root, {"alembic/settings.py": "DATABASE_URL = 'postgresql:///app'\n"})
        self.refused(sprove.migration(root, True))

    def test_guard_a_direct_driver_connect_in_env_py_is_refused(self):
        self.drivers()
        self.refused(sprove.migration(self.alembic_tree(env_py="import psycopg2\npsycopg2.connect('host=x')\n"), True))

    def test_guard_an_engine_for_any_other_database_is_refused_and_one_for_the_throwaway_file_is_allowed(self):
        self.drivers()
        env = "from sqlalchemy import create_engine\nfrom settings import DATABASE_URL\ncreate_engine(DATABASE_URL)\n"
        root = self.alembic_tree(env_py=env)
        write(root, {"alembic/settings.py": "DATABASE_URL = 'postgresql:///app'\n"})
        self.refused(sprove.migration(root, True))
        ok = "from sqlalchemy import create_engine\nfrom alembic import context\n" \
             "create_engine(context.config.get_main_option('sqlalchemy.url'))\n"
        r = sprove.migration(self.alembic_tree(env_py=ok, name="ok"), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertTrue(self.connects() and all(x.startswith('["engine", "sqlite:///') for x in self.connects()), self.connects())

    def test_guard_sqlite_outside_the_throwaway_folder_is_refused_inside_it_allowed(self):
        victim = os.path.join(self.tmp, "..", "outside.db")
        r = sprove.migration(self.alembic_tree(env_py=f"import sqlite3\nsqlite3.connect({victim!r})\n"), True)
        self.assertEqual(r["verdict"], "refused", r)
        self.assertFalse(os.path.exists(victim))
        r = sprove.migration(self.alembic_tree(env_py="import sqlite3\nsqlite3.connect('local.db').close()\n", name="in"), True)
        self.assertEqual(r["verdict"], "pass", r)

    def test_guard_django_settings_that_connect_when_loaded_are_refused(self):
        self.drivers()
        root = self.django_tree()
        write(root, {"proj/settings.py": "import psycopg2\npsycopg2.connect('host=x')\nDATABASES = {}\n"})
        self.refused(sprove.migration(root, True))
        self.assertEqual([x for x in self.calls() if x["argv"][0] == "migrate"], [])

    def test_guard_without_a_network_cut_the_result_says_so_and_with_one_it_does_not(self):
        with mock.patch("sampo.infra.sandbox_prefix", lambda *a: []):
            r = sprove.migration(self.alembic_tree(), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertIs(r["network_cut"], False)
        self.assertIn("no network cut", r["why"])
        self.stub("cut", "import os, sys\nos.execv(sys.argv[1], sys.argv[1:])\n")
        with mock.patch("sampo.infra.sandbox_prefix", lambda *a: [os.path.join(self.bin, "cut")]):
            r = sprove.migration(self.alembic_tree(name="cut"), True)
        self.assertEqual(r["verdict"], "pass", r)
        self.assertIs(r["network_cut"], True)
        self.assertNotIn("no network cut", r["why"])

    def test_guard_a_script_location_outside_the_tree_is_refused_before_any_run(self):
        self.stub("alembic", ALEMBIC)
        for i, loc in enumerate(("/etc/alembic", "../elsewhere", "%(here)s/../../x")):
            with self.subTest(loc):
                root = self.proj_at(f"loc{i}", {"alembic.ini": f"[alembic]\nscript_location = {loc}\nsqlalchemy.url = sqlite:///d.db\n"})
                r = sprove.migration(root, True)
                self.assertEqual(r["verdict"], "refused", r)
                self.assertIn("script_location", r["why"])
        self.assertEqual(self.calls(), [])


class MigrationFinish(ForemanTestCase):
    """T-2386: fm task finish proves the migrations the task touched, in a trusted tree."""

    def setUp(self):
        super().setUp()
        tools = os.path.join(self.tmp, "tools")
        os.makedirs(tools)
        import shutil
        for need in ("git", "bash"):
            os.symlink(shutil.which(need), os.path.join(tools, need))
        self.env = {"PATH": tools, "FOREMAN_PG_DIRS": NO_PG}  # T-2439: the runner's own Postgres stays out of it
        self.fm("init", env=self.env)
        self.fm("task", "new", "schema change", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env)

    def trust(self):
        self.fm("prove", "--migration", self.repo, "--yes-run", env=self.env, check=False)

    def finish(self):
        return self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", "--lens", "adversary: held",
                       env=self.env, check=False)

    def evidence(self):
        from sampo import core as c
        return [l for l in c.find_brief(c.find_project(self.repo), "T-0001").evidence() if "fm prove --migration" in l]

    def test_migration_finish_records_a_passing_run_and_a_failing_one_refuses_the_close(self):
        self.trust()
        write(self.repo, {"db/migrations/1_users.sql": DBMATE.replace("DROP TABLE users;", "SELECT 1;")})
        r = self.finish()
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("users", r.stdout + r.stderr)
        self.assertTrue(self.evidence())
        write(self.repo, {"db/migrations/1_users.sql": DBMATE})
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(any("exit 0" in l and "[ran]" in l for l in self.evidence()), self.evidence())

    def test_migration_finish_an_untrusted_tree_runs_nothing_and_says_how_to_trust_it(self):
        write(self.repo, {"db/migrations/1_users.sql": DBMATE.replace("DROP TABLE users;", "SELECT 1;")})
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("--yes-run", r.stdout)
        self.assertEqual(self.evidence(), [])

    def test_migration_finish_unproven_is_said_and_records_no_run_and_other_files_run_nothing(self):
        self.trust()
        write(self.repo, {"db/migrations/1_pg.up.sql": PG_SQL[M + "001_a.up.sql"],
                          "db/migrations/1_pg.down.sql": PG_SQL[M + "001_a.down.sql"]})
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("unproven", r.stdout)
        self.assertEqual(self.evidence(), [])
        self.fm("task", "new", "app change", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env)
        write(self.repo, {"app.py": "x = 1\n"})
        r = self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--lens", "adversary: held",
                    "--lens", "intent: ok", "--docs", "none: test", "--lesson", "none: test", env=self.env, check=False)
        self.assertNotIn("migration", r.stdout)


class InfraProof(ForemanTestCase):
    """T-2385: fm prove --infra: each class's own validator on a throwaway copy; stubs on PATH stand in for the tools.
    A stub keeps to shell builtins (the PATH here holds only the stubs); it fails a file whose first line says BAD."""
    LIVE = ("apply", "plan", "destroy", "init", "install", "upgrade", "push", "pull", "run", "up", "deploy")

    def setUp(self):
        super().setUp()
        from sampo import core as c
        from unittest import mock
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.bin, self.log = os.path.join(self.tmp, "bin"), os.path.join(self.tmp, "calls.log")
        os.makedirs(self.bin)
        self.tree = os.path.join(self.tmp, "tree")
        write(self.tree, {"Dockerfile": "FROM scratch\n", "Dockerfile.bad": "FROM BAD\n",
                          ".github/workflows/ci.yml": "on: push\n", "notes.txt": "x"})
        self.stub("hadolint")
        patch = mock.patch.dict(os.environ, {"PATH": self.bin, "GITHUB_TOKEN": "t0ps3cret"})
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop("KUBECONFORM_SCHEMAS", None)  # restored by the patch's cleanup

    def stub(self, name, bin_dir=None):
        path = os.path.join(bin_dir or self.bin, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(f'#!/bin/sh\necho "{name} $* pwd=$PWD home=$HOME tok=$GITHUB_TOKEN" >> {self.log}\n'
                    'for last; do :; done\nIFS= read -r l < "$last" 2>/dev/null\n'
                    f'case "$l" in *BAD*) echo "{name}: DL3000 it is bad"; exit 1;; esac\nexit 0\n')
        os.chmod(path, 0o755)

    def calls(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except OSError:
            return []

    def by_file(self, r):
        return {x["file"]: x for x in r["files"]}

    def test_infra_proof_one_passes_one_fails_one_is_unproven(self):
        r = fmprove_infra.infra(self.tree, allowed=False, p=self.p)
        got = self.by_file(r)
        self.assertEqual(got["Dockerfile"]["verdict"], "pass")
        self.assertEqual(got["Dockerfile.bad"]["verdict"], "fail")
        self.assertIn("DL3000", got["Dockerfile.bad"]["why"])
        self.assertEqual(got[".github/workflows/ci.yml"]["verdict"], "unproven")
        self.assertIn("actionlint", got[".github/workflows/ci.yml"]["why"])
        self.assertNotIn("notes.txt", got)
        self.assertEqual(r["verdict"], "fail")

    def test_infra_proof_runs_on_a_copy_with_a_scrubbed_environment(self):
        mine = lambda: {d for d in os.listdir(tempfile.gettempdir()) if d.startswith("fm-prove-")}  # noqa: E731
        before = mine()
        fmprove_infra.infra(self.tree, allowed=False)
        calls = self.calls()
        self.assertEqual(len(calls), 2, calls)
        tmp = os.path.realpath(tempfile.gettempdir())  # T-2492: a scrubbed env has no PWD, so sh reports the real path
        for call in calls:
            self.assertIn("pwd=" + os.path.join(tmp, "fm-prove-"), call)
            self.assertNotIn(os.path.realpath(self.tree), call)
            self.assertIn("tok=", call)
            self.assertNotIn("t0ps3cret", call)
            self.assertNotIn("home=" + os.environ.get("HOME", "/nonexistent") + " ", call)
        self.assertEqual(mine() - before, set())  # the copy is gone

    def test_infra_proof_copy_under_a_symlinked_temp_dir(self):  # T-2492: every macOS TMPDIR is one (/var -> /private/var)
        real = tempfile.mkdtemp(dir=self.tmp)
        link = real + "-link"
        os.symlink(real, link)
        with mock.patch.object(tempfile, "tempdir", link):
            self.test_infra_proof_runs_on_a_copy_with_a_scrubbed_environment()

    def test_infra_proof_exit_codes_and_what_is_said(self):
        env = {"PATH": self.bin}
        r = self.fm("prove", "--infra", self.tree, check=False, env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("unproven", r.stdout)
        self.assertIn("actionlint", r.stdout)
        os.remove(os.path.join(self.tree, "Dockerfile.bad"))
        self.assertEqual(self.fm("prove", "--infra", self.tree, check=False, env=env).returncode, 0)
        os.remove(os.path.join(self.tree, "Dockerfile"))  # only an unproven file is left: nothing was checked
        self.assertEqual(self.fm("prove", "--infra", self.tree, check=False, env=env).returncode, 2)
        os.remove(os.path.join(self.tree, ".github/workflows/ci.yml"))
        r = self.fm("prove", "--infra", self.tree, "--json", check=False, env=env)
        self.assertEqual((r.returncode, json.loads(r.stdout)["files"]), (2, []))

    def test_infra_proof_a_missing_tool_is_filed_once_for_the_capability_miss_path(self):
        from sampo import core as c
        for _ in range(2):
            fmprove_infra.infra(self.tree, allowed=False, p=self.p)
        mine = [b for b in c.load_briefs(self.p, include_archive=True) if "capability-miss: actionlint" in b.section("Raw request")]
        self.assertEqual(len(mine), 1)

    def test_infra_proof_never_runs_a_live_verb_and_the_table_holds_none(self):
        write(self.tree, {"compose.yaml": "services: {}\n", "main.tf": "x", ".terraform/p": "x", "run.sh": "echo\n",
                          "app.service": "[Unit]\n", "k8s/a.yaml": "kind: Pod\n", "chart/Chart.yaml": "name: c\n"})
        for n in ("docker", "terraform", "shellcheck", "systemd-analyze", "helm", "kubeconform"):
            self.stub(n)
        fmprove_infra.infra(self.tree, allowed=True)
        for call in self.calls():
            self.assertFalse(set(call.split(" pwd=")[0].split()[1:]) & set(self.LIVE), call)
        for k in fmprove_infra.CLASSES.values():
            self.assertFalse(set(k["argv"]) & set(self.LIVE), k["argv"])

    def test_infra_proof_terraform_needs_an_initialised_folder_and_a_trusted_tree(self):
        self.stub("terraform")
        write(self.tree, {"main.tf": "resource {}\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=True))
        self.assertEqual(got["main.tf"]["verdict"], "unproven")
        self.assertIn("init", got["main.tf"]["why"])
        write(self.tree, {".terraform/providers/x": "plugin"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["main.tf"]["verdict"], "unproven")
        self.assertIn("--yes-run", got["main.tf"]["why"])
        self.assertFalse([x for x in self.calls() if x.startswith("terraform")])
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=True))
        self.assertEqual(got["main.tf"]["verdict"], "pass")
        (call,) = [x for x in self.calls() if x.startswith("terraform")]
        self.assertIn("validate", call)

    def test_infra_proof_a_refused_self_test_runs_no_terraform_and_says_why(self):  # T-3887: every code-running mode takes the gate
        import argparse
        self.stub("terraform")
        write(self.tree, {"main.tf": "resource {}\n", ".terraform/providers/x": "plugin"})
        why = "the prover's self-test could not tell a known-true repro from a known-false one"
        self.addCleanup(sprove.REFUSED.clear)
        with mock.patch.object(sprove, "self_test", return_value=(False, why)), mock.patch("sys.stderr", new=io.StringIO()) as err, \
                mock.patch("sys.stdout", new=io.StringIO()) as out:
            fmprove_infra.cmd_infra(argparse.Namespace(yes_run=True, json=False), self.tree)
        self.assertIn(why, err.getvalue())
        (row,) = [x for x in out.getvalue().splitlines() if "main.tf" in x]
        self.assertIn(why, row)  # the yes was given: the row's reason is the self-test, not a missing yes
        self.assertNotIn("--yes-run", row)
        self.assertFalse([x for x in self.calls() if x.startswith("terraform")], self.calls())

    def test_a_task_finish_with_a_refused_self_test_runs_no_terraform_and_says_why(self):  # T-3887: the close's infra check takes the gate too
        from types import SimpleNamespace
        self.stub("terraform")
        write(self.tree, {"main.tf": "resource {}\n", ".terraform/providers/x": "plugin"})
        why = "the prover's self-test could not tell a known-true repro from a known-false one"
        said = []
        with mock.patch.object(fmprove_infra, "touched", return_value=["main.tf"]), \
                mock.patch.object(sprove, "trusted", return_value=True), \
                mock.patch.object(sprove, "_lane_trusted", return_value=False), \
                mock.patch.object(sprove, "self_test", return_value=(False, why)):
            fmprove_infra.for_task(SimpleNamespace(root=self.tree), None, say=said.append)
        self.assertTrue(any(why in s for s in said), said)
        self.assertFalse([x for x in self.calls() if x.startswith("terraform")], self.calls())

    def test_infra_proof_a_helm_chart_is_linted_once_and_kubeconform_needs_local_schemas(self):
        write(self.tree, {"chart/Chart.yaml": "name: c\n", "chart/values.yaml": "a: 1\n", "chart/templates/x.tpl": "x",
                          "values.yaml": "orphan: 1\n", "k8s/pod.yaml": "kind: Pod\n"})
        self.stub("helm")
        self.stub("kubeconform")
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(len([x for x in self.calls() if x.startswith("helm")]), 1, self.calls())
        self.assertEqual(got["chart/Chart.yaml"]["verdict"], "pass")
        self.assertNotIn("values.yaml", got)  # no chart above it: helm lint has nothing to lint
        self.assertEqual(got["k8s/pod.yaml"]["verdict"], "unproven")
        self.assertIn("KUBECONFORM_SCHEMAS", got["k8s/pod.yaml"]["why"])
        self.assertFalse([x for x in self.calls() if x.startswith("kubeconform")])

    def test_infra_proof_the_trees_own_binary_symlinks_and_the_clock_cannot_move_it(self):
        from unittest import mock
        self.stub("hadolint", os.path.join(self.tree, "bin"))
        os.symlink("/etc/hostname", os.path.join(self.tree, "Dockerfile.link"))
        with mock.patch.dict(os.environ, {"PATH": os.path.join(self.tree, "bin")}):
            got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "unproven")  # the tree's hadolint isn't the user's
        self.assertNotIn("Dockerfile.link", got)
        self.assertEqual(self.calls(), [])
        with mock.patch.object(fmprove_infra, "INFRA_T", 0):
            got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual({x["verdict"] for x in got.values()}, {"unproven"})
        self.assertIn("time", got["Dockerfile"]["why"])

    def test_infra_proof_every_class_names_a_card_that_exists_and_has_file_signals(self):
        for name, k in fmprove_infra.CLASSES.items():
            self.assertTrue(fmprove_infra._signals(k), name)

    def test_infra_proof_a_validator_that_says_it_is_not_installed_or_hangs_is_unproven_not_failed(self):
        from unittest import mock
        write(self.tree, {"compose.yaml": "services: {}\n"})
        with open(os.path.join(self.bin, "docker"), "w") as f:
            f.write("#!/bin/sh\necho \"docker: 'compose' is not a docker command.\" >&2\nexit 1\n")
        os.chmod(os.path.join(self.bin, "docker"), 0o755)
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["compose.yaml"]["verdict"], "unproven")
        with open(os.path.join(self.bin, "hadolint"), "w") as f:
            # a builtin loop (the PATH here holds no sleep) that ends with its parent: a runner killed before the
            # timeout fires must not leave it spinning under init (T-3028: found at 78% CPU after 1h45)
            f.write("#!/bin/sh\nwhile kill -0 $PPID 2>/dev/null; do :; done\n")
        with mock.patch("sampo.find.TOOL_T", 1):
            got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "unproven")
        self.assertIn("timed out", got["Dockerfile"]["why"])

    def script(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(body)
        os.chmod(path, 0o755)

    def test_infra_proof_a_silent_non_zero_exit_fails_the_file_and_a_tool_that_cannot_start_is_unproven(self):
        self.script("hadolint", "#!/bin/sh\nexit 3\n")
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "fail")
        self.assertIn("exit 3", got["Dockerfile"]["why"])
        self.script("hadolint", "#!/nonexistent/interpreter\n")
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "unproven")
        self.assertIn("start", got["Dockerfile"]["why"])
        write(self.tree, {"app.service": "[Unit]\n"})  # systemd: only a missing ExecStart binary is benign
        self.script("systemd-analyze", "#!/bin/sh\necho \"/x is not executable: No such file or directory\" >&2\nexit 1\n")
        self.assertEqual(self.by_file(fmprove_infra.infra(self.tree, allowed=False))["app.service"]["verdict"], "pass")
        self.script("systemd-analyze", "#!/bin/sh\nexit 1\n")
        self.assertEqual(self.by_file(fmprove_infra.infra(self.tree, allowed=False))["app.service"]["verdict"], "fail")

    def test_infra_proof_terraform_with_missing_providers_is_unproven_not_failed(self):
        write(self.tree, {"main.tf": "x\n", ".terraform/p": "x"})
        self.script("terraform", "#!/bin/sh\necho 'Error: Missing required provider' >&2\nexit 1\n")
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=True))
        self.assertEqual(got["main.tf"]["verdict"], "unproven")
        self.script("terraform", "#!/bin/sh\necho 'Error: Unsupported argument' >&2\nexit 1\n")
        self.assertEqual(self.by_file(fmprove_infra.infra(self.tree, allowed=True))["main.tf"]["verdict"], "fail")

    def test_infra_proof_a_compose_include_of_a_remote_source_is_unproven_and_not_run(self):
        self.stub("docker")
        write(self.tree, {"compose.yaml": "include:\n  - oci://example.com/stack:1\nservices: {}\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["compose.yaml"]["verdict"], "unproven")
        self.assertFalse([x for x in self.calls() if x.startswith("docker")])
        write(self.tree, {"compose.yaml": "include:\n  - ./other.yaml\nservices: {}\n"})
        self.assertEqual(self.by_file(fmprove_infra.infra(self.tree, allowed=False))["compose.yaml"]["verdict"], "pass")

    def test_a_compose_override_is_checked_with_its_base(self):
        # T-3897: docker-compose.gpu.yml only adds to docker-compose.yml; alone it has "neither an image nor a build
        # context", so every close on the JARVIS box was refused by a valid stack
        self.script("docker", "#!/bin/sh\ncase \"$*\" in\n"
                    "  *'-f docker-compose.yml -f docker-compose.gpu.yml config'*) while read -r l; do case \"$l\" in "
                    "*broken*) echo 'services.x.deploy must be a mapping' >&2; exit 1 ;; esac; done "
                    "< docker-compose.gpu.yml; exit 0 ;;\n"  # builtins only: the PATH holds only the stubs
                    "  *'-f docker-compose.yml config'*) exit 0 ;;\n"
                    "  *) echo 'service \"x\" has neither an image nor a build context specified' >&2; exit 1 ;;\nesac\n")
        write(self.tree, {"docker-compose.yml": "services:\n  x:\n    image: x\n",
                          "docker-compose.gpu.yml": "services:\n  x:\n    deploy: {}\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["docker-compose.yml"]["verdict"], "pass")
        self.assertEqual(got["docker-compose.gpu.yml"]["verdict"], "pass", got["docker-compose.gpu.yml"])
        write(self.tree, {"docker-compose.gpu.yml": "services:\n  x:\n    deploy: broken\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["docker-compose.gpu.yml"]["verdict"], "fail", "a broken override still fails")
        os.remove(os.path.join(self.tree, "docker-compose.yml"))
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["docker-compose.gpu.yml"]["verdict"], "fail", "no base: checked alone, as before")

    def test_a_compose_file_that_needs_its_env_is_unproven_not_failed(self):
        # T-3897: the copy leaves .env out, so ${TAILSCALE_IP}:8000:8000 reads ':8000:8000' and compose exits 1
        self.script("docker", "#!/bin/sh\necho 'time=\"x\" level=warning msg=\"The \\\"TAILSCALE_IP\\\" variable is not "
                    "set. Defaulting to a blank string.\"' >&2\necho 'invalid port \":8000:8000\"' >&2\nexit 1\n")
        write(self.tree, {"compose.yaml": "services:\n  x:\n    image: x\n    ports: [\"${TAILSCALE_IP}:8000:8000\"]\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))["compose.yaml"]
        self.assertEqual(got["verdict"], "unproven", got)
        self.assertIn("TAILSCALE_IP", got["why"])
        self.script("docker", "#!/bin/sh\necho 'services.x.ports must be a list' >&2\nexit 1\n")
        self.assertEqual(self.by_file(fmprove_infra.infra(self.tree, allowed=False))["compose.yaml"]["verdict"], "fail")

    def test_infra_proof_style_notes_do_not_fail_a_file(self):
        self.stub("shellcheck")
        write(self.tree, {"run.sh": "echo\n"})
        fmprove_infra.infra(self.tree, allowed=False)
        (hado,) = [x for x in self.calls() if x.startswith("hadolint") and "Dockerfile " in x]
        self.assertIn("--failure-threshold warning", hado)
        (shell,) = [x for x in self.calls() if x.startswith("shellcheck")]
        self.assertIn("-S warning", shell)
        self.assertIn("SC1091", shell)

    def test_infra_proof_the_tool_runs_without_a_network_where_unshare_works_and_plain_where_it_does_not(self):
        self.script("unshare", f'#!/bin/sh\necho "unshare $*" >> {self.log}\nshift 2\nexec "$@"\n')
        fmprove_infra.infra(self.tree, allowed=False)
        self.assertTrue([x for x in self.calls() if x.startswith("unshare -r -n")], self.calls())
        self.assertTrue([x for x in self.calls() if x.startswith("hadolint")], self.calls())
        os.remove(self.log)
        self.script("unshare", "#!/bin/sh\nexit 1\n")  # no user namespaces here
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "pass")
        self.assertTrue([x for x in self.calls() if x.startswith("hadolint")])

    def test_infra_proof_a_folder_named_like_an_option_and_a_tree_over_the_copy_cap(self):
        from unittest import mock
        self.stub("terraform")
        write(self.tree, {"--x/main.tf": "x\n", "--x/.terraform/p": "x"})
        fmprove_infra.infra(self.tree, allowed=True)
        (call,) = [x for x in self.calls() if x.startswith("terraform")]
        self.assertIn("-chdir=./--x", call)
        with mock.patch.object(fmprove_infra, "STAGE_MAX", 1):
            got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(got["Dockerfile"]["verdict"], "unproven")
        self.assertIn("copy", got["Dockerfile"]["why"])

    def test_infra_proof_a_claude_worktree_folder_is_not_looked_at(self):
        write(self.tree, {".claude/worktrees/w/Dockerfile": "FROM BAD\n"})
        got = self.by_file(fmprove_infra.infra(self.tree, allowed=False))
        self.assertEqual(set(got), {"Dockerfile", "Dockerfile.bad", ".github/workflows/ci.yml"})


class InfraFinish(ForemanTestCase):
    """T-2385: fm task finish runs the infra proof on the infra files the task touched."""

    def setUp(self):
        super().setUp()
        self.bin, self.log = os.path.join(self.tmp, "bin"), os.path.join(self.tmp, "calls.log")
        tools = os.path.join(self.tmp, "tools")  # what fm itself needs, and no validator
        os.makedirs(tools)
        os.makedirs(self.bin)
        import shutil
        for need in ("git", "bash"):
            os.symlink(shutil.which(need), os.path.join(tools, need))
        self.env = {"PATH": self.bin + os.pathsep + tools}
        self.fm("init", env=self.env)
        self.fm("task", "new", "infra change", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env)

    def hadolint(self):
        path = os.path.join(self.bin, "hadolint")
        with open(path, "w") as f:
            f.write(f'#!/bin/sh\necho "$*" >> {self.log}\nfor last; do :; done\nIFS= read -r l < "$last"\n'
                    'case "$l" in *BAD*) echo "DL3000 it is bad"; exit 1;; esac\nexit 0\n')
        os.chmod(path, 0o755)

    def finish(self):
        return self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", "--lens", "adversary: held",
                       env=self.env, check=False)

    def evidence(self):
        from sampo import core as c
        return [l for l in c.find_brief(c.find_project(self.repo), "T-0001").evidence() if "fm prove --infra" in l]

    def test_infra_finish_records_a_passing_run_as_evidence_and_a_failing_one_refuses_the_close(self):
        self.hadolint()
        write(self.repo, {"Dockerfile": "FROM BAD\n"})
        r = self.finish()
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("DL3000", r.stdout + r.stderr)
        self.assertTrue(self.evidence())
        write(self.repo, {"Dockerfile": "FROM scratch\n"})
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(any("exit 0" in l and "[ran]" in l for l in self.evidence()), self.evidence())

    def test_infra_finish_a_missing_validator_is_said_once_filed_once_and_never_installed(self):
        from sampo import core as c
        write(self.repo, {"Dockerfile": "FROM scratch\n"})
        r = self.finish()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("hadolint", r.stdout)
        self.assertIn("unproven", r.stdout)
        self.assertEqual(self.evidence(), [])  # an unproven file is no run
        self.fm("task", "new", "more infra", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env)
        # Check the second edit independently of the unavailable validator.
        write(self.repo, {"Dockerfile": "FROM scratch\n# again\n",
                          "test_dockerfile.py": "from pathlib import Path\n"
                                                "assert Path('Dockerfile').read_text().splitlines() == ['FROM scratch', '# again']\n"})
        self.fm("check", "affected", f"{sys.executable} -B {{tests}}", env=self.env)
        again = self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--lens", "adversary: held",
                        "--lens", "intent: ok", "--docs", "none: test", "--lesson", "none: test", env=self.env)
        self.assertIn("1/1 hunks proven", again.stdout + again.stderr)
        mine = [b for b in c.load_briefs(c.find_project(self.repo), include_archive=True)
                if "capability-miss: hadolint" in b.section("Raw request")]
        self.assertEqual(len(mine), 1)
        self.assertEqual(self.calls(), [])

    def test_infra_finish_the_refusal_names_every_failing_file(self):
        self.hadolint()
        write(self.repo, {"Dockerfile": "FROM BAD\n", "Dockerfile.two": "FROM BAD\n", "Dockerfile.three": "FROM scratch\n"})
        r = self.finish()
        self.assertNotEqual(r.returncode, 0)
        out = r.stdout + r.stderr
        self.assertIn("Dockerfile ", out)
        self.assertIn("Dockerfile.two", out)
        self.assertNotIn("Dockerfile.three", out.split("failing (recorded)")[-1])

    def test_infra_finish_a_task_that_touched_no_infra_file_runs_nothing(self):
        self.hadolint()
        write(self.repo, {"app.py": "x = 1\n"})
        self.assertEqual(self.finish().returncode, 0)
        self.assertEqual((self.evidence(), self.calls()), ([], []))

    def calls(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except OSError:
            return []


def cli(mark, say=""):
    """A stub CLI whose --help lists --out and build; --ghost appears only in this comment (a grep finds it, --help
    doesn't). Running it leaves the marker file, and prints say after a successful parse."""
    return ("#!/usr/bin/env python3\nimport argparse\n# --ghost\n"
            f"open({mark!r}, 'w').close()\n"
            "p = argparse.ArgumentParser(prog='mycli')\ns = p.add_subparsers(dest='cmd', required=True)\n"
            "s.add_parser('build').add_argument('--out')\ns.add_parser('clean')\np.parse_args()\n"
            + (f"print({say!r})\n" if say else ""))


class DocsProof(ForemanTestCase):
    """T-2381: fm prove --docs: the docs' flags, subcommands, paths and fenced commands against the code."""

    def tree(self, readme, mark=None, say=""):
        self.mark = mark or os.path.join(self.tmp, "ran")
        write(self.repo, {"bin/mycli": cli(self.mark, say), "README.md": readme})
        os.chmod(os.path.join(self.repo, "bin", "mycli"), 0o755)
        return self.repo

    def prove(self, *args):
        r = self.fm("prove", "--docs", "--json", *args, check=False)
        return r.returncode, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout)

    def by(self, out):
        return {(c["kind"], c["detail"]): c["verdict"] for c in out["claims"]}

    def test_the_text_ends_with_what_it_does_not_prove_and_json_stays_json(self):  # T-2399
        self.tree("Run `mycli --help`.\n")
        text = self.fm("prove", "--docs", check=False).stdout
        self.assertTrue(text.strip().splitlines()[-1].startswith("Does not prove: that the prose is right"), text)
        self.assertIsInstance(self.prove()[1], dict)

    def test_docs_proof_static_a_flag_or_subcommand_no_file_has_fails_and_text_in_a_file_is_unproven(self):
        self.tree("Use `mycli build --out x`, `mycli build --gone` and `mycli frobnicate`.\n"
                  "See `src/missing.py` and `src/mycli.py`.\n")
        write(self.repo, {"src/mycli.py": "x = 1\n"})
        code, out = self.prove()
        got = self.by(out)
        self.assertEqual(code, 1, out)
        self.assertEqual(got[("flag", "--gone")], "failed")
        self.assertEqual(got[("subcommand", "mycli frobnicate")], "failed")
        self.assertEqual(got[("path", "src/missing.py")], "failed")
        self.assertEqual(got[("flag", "--out")], "unproven")  # text in a file is not a working flag
        self.assertEqual(got[("subcommand", "mycli build")], "unproven")
        self.assertIn("text in a file", next(c for c in out["claims"] if c["detail"] == "--out")["why"])
        self.assertEqual(got[("path", "src/mycli.py")], "proven")
        self.assertFalse(os.path.exists(self.mark), "an untrusted tree's command ran")

    def test_docs_proof_static_text_in_a_file_alone_is_not_a_pass(self):
        self.tree("Build:\n\n```\n$ mycli build --out dist\n```\n")
        code, out = self.prove()
        self.assertEqual(code, 2, out)  # nothing failed, but nothing was proven either
        got = self.by(out)
        self.assertEqual(got[("command", "mycli build --out dist")], "unproven")
        self.assertEqual(got[("flag", "--out")], "unproven")
        self.assertFalse(os.path.exists(self.mark))

    def test_docs_proof_static_a_lone_positional_may_be_an_argument_not_a_subcommand(self):
        self.tree("Run `mycli frobnicate`.\n")
        code, out = self.prove()
        self.assertEqual((code, self.by(out)[("subcommand", "mycli frobnicate")]), (2, "unproven"))  # one word: maybe a file name
        self.tree("Run `mycli frobnicate` or `mycli other`.\n")
        self.assertEqual(self.by(self.prove()[1])[("subcommand", "mycli frobnicate")], "failed")

    def test_docs_proof_static_words_after_a_double_dash_are_another_tools(self):
        self.tree("Run `mycli run -- pytest --maxfail=1`.\n")
        got = self.by(self.prove()[1])
        self.assertNotIn(("flag", "--maxfail"), got)

    def test_docs_proof_static_a_flag_from_a_parameter_name_is_in_the_code(self):
        write(self.repo, {"pyproject.toml": "[project.scripts]\napp = 'pkg.cli:main'\n",
                          "pkg/cli.py": "def main(\n    name: str,\n    verbose: bool = False,\n):\n    pass\n",
                          "README.md": "Run `app --verbose` or `app --nope`.\n"})
        code, out = self.prove()
        got = self.by(out)
        self.assertEqual(got[("flag", "--verbose")], "unproven")  # Typer/Fire derive --verbose from the parameter
        self.assertEqual(got[("flag", "--nope")], "failed")

    def test_docs_proof_static_a_bin_shim_that_runs_another_tool_is_not_the_repos_cli(self):
        write(self.repo, {"bin/rails": "#!/usr/bin/env ruby\nAPP_PATH = File.expand_path('../config/application', __dir__)\n"
                                       "require_relative '../config/boot'\nrequire 'rails/commands'\n",
                          "README.md": "Run `rails server --fancy` and `rails about`.\n"})
        os.chmod(os.path.join(self.repo, "bin", "rails"), 0o755)
        code, out = self.prove()
        got = self.by(out)
        self.assertEqual(got.get(("flag", "--fancy"), "unproven"), "unproven")
        self.assertNotIn("failed", got.values())

    def test_docs_proof_prose_and_other_tools_give_nothing_to_check(self):
        self.tree("Some prose about the app. Run `git status`; pass `--force` to git.\n")
        code, out = self.prove()
        self.assertEqual((code, out["claims"]), (2, []), out)

    def test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help(self):
        self.tree("```\nmycli build --out dist\nmycli clean\nmycli build --ghost\nmycli clean --out x\n```\n")
        code, out = self.prove("--yes-run")
        got = self.by(out)
        self.assertEqual(code, 1, out)
        self.assertEqual(got[("command", "mycli build --out dist")], "proven")
        self.assertEqual(got[("command", "mycli clean")], "proven")
        self.assertEqual(got[("command", "mycli build --ghost")], "failed")
        self.assertEqual(got[("flag", "--ghost")], "failed")  # in the code, not in `mycli build --help`
        self.assertEqual(got[("command", "mycli clean --out x")], "failed")
        self.assertEqual(got[("flag", "--out")], "failed")  # a later failure sticks: `mycli clean --help` lacks it
        self.assertTrue(os.path.exists(self.mark), "the trusted run never ran the command")
        code, again = self.prove()  # the yes was kept for the tree
        self.assertEqual(self.by(again)[("command", "mycli build --out dist")], "proven")

    def test_docs_proof_a_run_that_exits_0_with_the_flag_in_help_proves_the_flag_and_subcommand(self):
        self.tree("```\nmycli build --out dist\n```\n")
        code, out = self.prove("--yes-run")
        got = self.by(out)
        self.assertEqual(code, 0, out)
        self.assertEqual((got[("flag", "--out")], got[("subcommand", "mycli build")]), ("proven", "proven"))

    def test_docs_proof_files_limit_what_is_read_and_shell_syntax_is_not_run(self):
        self.tree("`mycli build --gone`\n")
        write(self.repo, {"docs/ok.md": "```\nmycli build | tee log\nmycli build <dir>\nmycli build /etc/passwd\n"
                                        "mycli build ~/x\n```\n"})
        code, out = self.prove("--yes-run", "docs/ok.md")
        self.assertEqual(code, 2, out)  # README's lie is not in the named file; nothing here is run or proven
        self.assertFalse(os.path.exists(self.mark))  # a pipe, a placeholder, an absolute path and ~ are never run
        self.assertNotIn(("flag", "--gone"), self.by(out))
        self.assertEqual({v for (k, _), v in self.by(out).items() if k == "command"}, {"unproven"})
        self.assertEqual(self.fm("prove", "--docs", "../nope.md", check=False).returncode, 2)

    def test_docs_proof_a_folder_then_files_resolve_against_the_folder_without_a_folder_error(self):
        self.tree("`mycli build --gone`\n")
        write(self.repo, {"docs/ok.md": "`mycli build --gone2`\n"})
        r = self.fm("prove", "--docs", "--json", self.repo, "docs/ok.md", check=False, cwd=self.tmp)
        self.assertNotIn("folder", r.stderr)
        got = self.by(json.loads(r.stdout))
        self.assertEqual(got[("flag", "--gone2")], "failed")
        self.assertNotIn(("flag", "--gone"), got)

    def test_docs_proof_yes_run_from_a_subfolder_trusts_that_folder_not_the_whole_repo(self):
        self.tree("`mycli build`\n")
        sub = os.path.join(self.repo, "sub")
        write(self.repo, {"sub/README.md": "`mycli build`\n"})
        self.fm("prove", "--docs", "--yes-run", check=False, cwd=sub)
        self.assertTrue(sprove.trusted(sub))
        self.assertFalse(sprove.trusted(self.repo))

    def test_docs_proof_output_shown_in_the_block_must_be_in_the_run(self):
        self.tree("```\n$ mycli build --out dist\nbuilt dist\n```\n", say="built dist")
        code, out = self.prove("--yes-run")
        got = self.by(out)
        self.assertEqual((code, got[("command", "mycli build --out dist")], got[("flag", "--out")]), (0, "proven", "proven"), out)

    def test_docs_proof_output_that_differs_fails_the_command_and_proves_nothing_it_used(self):
        self.tree("```\n$ mycli build --out dist\nbuilt dist\n```\n", say="removed everything")
        code, out = self.prove("--yes-run")
        got = self.by(out)
        self.assertEqual(code, 1, out)  # exits 0, but does something other than the docs show
        self.assertEqual(got[("command", "mycli build --out dist")], "failed")
        self.assertIn("built dist", next(c for c in out["claims"] if c["kind"] == "command")["why"])
        self.assertEqual((got[("flag", "--out")], got[("subcommand", "mycli build")]), ("unproven", "unproven"))

    def test_docs_proof_output_compares_whitespace_normalised_lines_and_ignores_ansi_codes(self):
        self.tree("```\n$ mycli build\n  built    dist  \n```\n", say="\x1b[32mbuilt\x1b[0m\tdist\nextra line")
        self.assertEqual(self.by(self.prove("--yes-run")[1])[("command", "mycli build")], "proven")

    def test_docs_proof_output_ignores_elisions_and_a_command_without_shown_output_is_unchanged(self):
        self.tree("```\n$ mycli build\nbuilt dist\n...\n```\n\n```\nmycli clean\nmycli build --out x\n```\n", say="built dist")
        got = self.by(self.prove("--yes-run")[1])
        self.assertEqual(got[("command", "mycli build")], "proven")
        self.assertEqual(got[("command", "mycli clean")], "proven")  # the next command is not its output
        self.assertEqual(got[("command", "mycli build --out x")], "proven")

    def test_docs_proof_output_block_right_after_the_command_block_is_matched(self):
        self.tree("```\nmycli build\n```\n\nprints:\n\n```\nbuilt dist\n```\n", say="built dist")
        self.assertEqual(self.by(self.prove("--yes-run")[1])[("command", "mycli build")], "proven")
        self.tree("```\nmycli build\n```\n\nprints:\n\n```\nbuilt dist\n```\n", say="gone")
        self.assertEqual(self.by(self.prove("--yes-run")[1])[("command", "mycli build")], "failed")

    def test_docs_proof_output_is_never_compared_in_an_untrusted_tree(self):
        self.tree("```\n$ mycli build\nbuilt dist\n```\n", say="gone")
        code, out = self.prove()
        self.assertEqual((code, self.by(out)[("command", "mycli build")]), (2, "unproven"))
        self.assertFalse(os.path.exists(self.mark))


class RefusedSelfTest(ForemanTestCase):
    """T-3887: after a yes, a prover whose self-test fails runs none of the tree's code and gives that as the reason."""

    WHY = "the prover's self-test could not tell a known-true repro from a known-false one"

    def setUp(self):
        super().setUp()
        self.addCleanup(sprove.REFUSED.clear)
        for patch in (mock.patch.object(sprove, "self_test", return_value=(False, self.WHY)),
                      mock.patch.object(sprove, "trusted", return_value=True),
                      mock.patch.object(sprove, "_lane_trusted", return_value=False)):
            patch.start()
            self.addCleanup(patch.stop)
        self.tree = os.path.join(self.tmp, "tree")
        os.makedirs(self.tree)
        self.said = []

    def finish(self, module, touched, brief=None):
        with mock.patch.object(fmprove_infra, "touched", return_value=[touched]):
            return module.for_task(SimpleNamespace(root=self.tree), brief, say=self.said.append)

    def test_a_task_finish_runs_no_migration_tool_and_records_nothing(self):
        from sampo import migrate
        write(self.tree, GOOD)
        with mock.patch.object(sprove, "migration", wraps=sprove.migration) as ran:
            self.assertIsNone(self.finish(migrate, M + "001_users.up.sql"))
        ran.assert_not_called()
        self.assertEqual(self.said, [f"migration: {self.WHY}"])

    def test_a_task_finish_runs_no_data_command_and_records_nothing(self):
        from sampo import dataproof
        write(self.tree, {"data/users.csv": "id\n1\n"})
        brief = SimpleNamespace(section=lambda name: "true\nSELECT id FROM users WHERE id IS NULL")
        passed = {"verdict": "pass", "why": "", "checks": [], "tables": {}}
        with mock.patch.object(dataproof, "prove", return_value=passed) as ran:
            self.assertIsNone(self.finish(dataproof, "data/users.csv", brief))
        ran.assert_not_called()
        self.assertEqual(self.said, [f"data: {self.WHY}"])

    def test_docs_commands_are_not_run_for_the_self_test_not_for_a_missing_yes(self):
        write(self.tree, {"bin/mycli": cli(os.path.join(self.tmp, "ran")), "README.md": "```\n$ mycli build\n```\n"})
        os.chmod(os.path.join(self.tree, "bin", "mycli"), 0o755)
        allowed, _ = sprove.gate(True)
        res = sprove.docs_proof(self.tree, None, allowed)
        self.assertEqual([x["why"] for x in res["claims"] if x["kind"] == "command"], [f"not run: {self.WHY}"], res)

    def test_steer_does_not_ask_again_for_a_yes_it_was_given(self):
        project = SimpleNamespace(root=self.tree, lane=None)
        with mock.patch.object(sprove.c, "find_project", return_value=project), mock.patch.object(sprove, "keep"), \
                mock.patch("sys.stderr", new=io.StringIO()) as err:
            self.assertEqual(sprove.cmd_steer(argparse.Namespace(yes_run=True, json=False)), 2)
        self.assertEqual(err.getvalue(), f"fm prove: {self.WHY}\n")


BACKFILL = """import sqlite3
db = sqlite3.connect("data/app.db")
db.execute("UPDATE users SET email = name || '@x.test' WHERE id < 3")
db.commit()
"""
BACKFILL_ALL = BACKFILL.replace(" WHERE id < 3", "")
NULLS = "SELECT id FROM users WHERE email IS NULL"


class DataProof(ForemanTestCase):
    """T-2387 (Mission 7, #10): fm prove --data runs a data command on a throwaway copy and checks the declared
    invariants (queries returning the violating rows) before and after; the real database is never touched."""

    def tree(self, name="t", script=BACKFILL, csv=False):
        import sqlite3
        root = os.path.join(self.tmp, name)
        write(root, {"backfill.py": script})
        os.makedirs(os.path.join(root, "data"))
        if csv:
            write(root, {"data/users.csv": "id,name,email\n1,ann,\n2,bob,\n3,cy,\n"})
        else:
            db = sqlite3.connect(os.path.join(root, "data", "app.db"))
            db.execute("CREATE TABLE users (id INTEGER, name TEXT, email TEXT)")
            db.executemany("INSERT INTO users VALUES (?, ?, NULL)", [(1, "ann"), (2, "bob"), (3, "cy")])
            db.commit()
            db.close()
        return root

    def prove(self, root, *args, yes=True):
        return self.fm("prove", root, "--data", *args, *(["--yes-run"] if yes else []), check=False)

    def test_data_invariant_a_backfill_that_leaves_a_null_fails_and_a_clean_one_passes(self):
        import json as j
        root = self.tree()
        before = open(os.path.join(root, "data", "app.db"), "rb").read()
        r = self.prove(root, "--run", "python3 backfill.py", "--check", NULLS, "--json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        d = j.loads(r.stdout)
        self.assertEqual(d["verdict"], "fail")
        self.assertEqual((d["checks"][0]["before"], d["checks"][0]["after"]), (3, 1))
        self.assertEqual(d["checks"][0]["rows"], [[3]])  # the violating row, shown
        self.assertEqual(d["tables"]["users"], [3, 3])  # each table's row count before and after
        self.assertEqual(open(os.path.join(root, "data", "app.db"), "rb").read(), before)  # the real one untouched
        clean = self.tree("c", BACKFILL_ALL)
        r = self.prove(clean, "--run", "python3 backfill.py", "--check", NULLS)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pass", r.stdout)

    def test_data_invariant_csv_is_loaded_into_a_throwaway_table_and_a_failed_command_fails(self):
        fill = ("import csv\nrows = list(csv.reader(open('data/users.csv')))\nfor r in rows[1:]:\n    r[2] = r[1] + '@x.test'\n"
                "csv.writer(open('data/users.csv', 'w', newline='')).writerows(rows)\n")
        root = self.tree("csv", fill, csv=True)
        self.assertEqual(self.prove(root, "--run", "python3 backfill.py", "--check", NULLS).returncode, 0)
        r = self.prove(root, "--run", "python3 backfill.py && exit 3", "--check", NULLS)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # every check is clean, but the command itself failed

    def test_data_invariant_untrusted_or_nothing_to_check_is_exit_two(self):
        root = self.tree()
        r = self.prove(root, "--run", "python3 backfill.py", "--check", NULLS, yes=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--yes-run", r.stdout + r.stderr)
        self.assertEqual(self.prove(root, "--run", "python3 backfill.py").returncode, 2)  # no --check
        self.assertEqual(self.prove(root, "--run", "true", "--check", "SELECT * FROM nope").returncode, 2)  # a check that can't run

    def test_data_isolation_no_connection_variables_a_throwaway_tree_and_no_path_outside(self):
        root = self.tree(script=BACKFILL_ALL)
        cmd = f'test -z "$DATABASE_URL$PGHOST$MYSQL_HOST" && test "$(pwd -P)" != "{os.path.realpath(root)}" && python3 backfill.py'
        r = self.fm("prove", root, "--data", "--run", cmd, "--check", NULLS, "--yes-run", check=False,
                    env={"DATABASE_URL": "postgres://real/prod", "PGHOST": "real", "MYSQL_HOST": "real"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        write(self.tmp, {"outside.db": ""})
        r = self.prove(root, "--run", "true", "--check", NULLS, "--db", "../outside.db")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("outside", r.stdout + r.stderr)
        r = self.prove(root, "--run", "true", "--check", "SELECT 1; DELETE FROM users")
        self.assertEqual(r.returncode, 2, r.stdout)  # a check reads; it never writes

    def test_data_finish_runs_the_briefs_invariants_and_records_the_run(self):
        import sqlite3
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "data"))
        db = sqlite3.connect(os.path.join(self.repo, "data", "app.db"))
        db.execute("CREATE TABLE users (id INTEGER, name TEXT, email TEXT)")
        db.executemany("INSERT INTO users VALUES (?, ?, NULL)", [(1, "ann"), (2, "bob"), (3, "cy")])
        db.commit()
        db.close()
        write(self.repo, {"backfill.py": BACKFILL})
        self.fm("prove", self.repo, "--yes-run", check=False)  # the user's yes for this tree
        self.fm("task", "new", "backfill emails", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus")
        self.fm("task", "set", "T-0001", "--section", "Invariants", "--text", f"python3 backfill.py\n{NULLS}")
        write(self.repo, {"backfill.py": BACKFILL + "# touched\n"})
        args = ("task", "finish", "T-0001", "--audit", "self", "--run", "true")
        r = self.fm(*args, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)  # one row still has no email
        self.assertIn("fm prove --data", r.stdout + r.stderr)
        write(self.repo, {"backfill.py": BACKFILL_ALL})
        r = self.fm(*args, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        brief = self.fm("task", "show", "T-0001").stdout
        self.assertIn("fm prove --data", brief)


PYPROJECT = """[build-system]
requires = ["setuptools"]
build-backend = "{backend}"

[project]
name = "relpkg"
version = "1.2.3"

[project.scripts]
relpkg = "relpkg.{mod}:main"

[tool.setuptools]
packages = ["relpkg"]
"""


class ReleaseProofWithoutSetuptools(ForemanTestCase):  # T-2446: CI's runners have no setuptools; the cases skip there
    def test_release_proof_cases_skip_without_setuptools_where_python3_has_none(self):
        import subprocess
        bindir = os.path.join(self.tmp, "nost")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "python3"), "w") as f:  # -S: no site-packages, so no setuptools, as on CI
            f.write(f"#!/bin/sh\nexec {sys.executable} -S \"$@\"\n")
        os.chmod(os.path.join(bindir, "python3"), 0o755)
        run = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py")
        r = subprocess.run([sys.executable, run, "test_prove", "-k", "wheel_that_works", "-k", "left_out_of_the_wheel",
                            "-k", "disagrees_with_the_manifest"], capture_output=True, text=True, timeout=600,
                           env=dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"]))
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])  # under -S a pass can only be a skip
        self.assertIn("Ran 3 tests", r.stdout + r.stderr)


NO_SETUPTOOLS = "the python3 on PATH has no setuptools, and fm prove --release builds offline (as on CI's runners)"


class ReleaseProof(ForemanTestCase):
    """T-2389 (Mission 7, #10): fm prove --release builds the manifest's artifact offline in a copy, installs it into a
    throwaway prefix and runs each entry point from there, so a file left out of the artifact fails."""

    def pkg(self, name, mod="cli", backend="setuptools.build_meta", says="relpkg 1.2.3"):
        root = os.path.join(self.tmp, name)
        body = f"def main():\n    print({says!r})\n    return 0\n"
        files = {"pyproject.toml": PYPROJECT.format(backend=backend, mod=mod), "relpkg/__init__.py": ""}
        files["relpkg/tools/cli.py" if mod == "tools.cli" else "relpkg/cli.py"] = body
        if mod == "tools.cli":
            files["relpkg/tools/__init__.py"] = ""
        write(root, files)
        return root

    def need_setuptools(self):
        """T-2446: the cases a setuptools wheel builds skip where the python3 fm prove runs has none."""
        import subprocess
        try:
            ok = subprocess.run(["python3", "-c", "import setuptools"], capture_output=True, timeout=60).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if not ok:
            self.skipTest(NO_SETUPTOOLS)

    def prove(self, root, yes=True):
        import json as j
        r = self.fm("prove", root, "--release", "--json", *(["--yes-run"] if yes else []), check=False, timeout=300)
        return r.returncode, (j.loads(r.stdout) if r.stdout.strip().startswith("{") else {"raw": r.stdout + r.stderr})

    def test_release_proof_a_wheel_that_works_from_its_prefix_passes(self):
        self.need_setuptools()
        code, d = self.prove(self.pkg("good"))
        self.assertEqual((code, d.get("verdict")), (0, "pass"), d)
        self.assertEqual((d["kind"], d["version"]), ("python", "1.2.3"))
        self.assertEqual([e["name"] for e in d["entries"]], ["relpkg"])

    def test_release_proof_an_entry_module_left_out_of_the_wheel_fails(self):
        self.need_setuptools()
        code, d = self.prove(self.pkg("lost", mod="tools.cli"))  # packages = ["relpkg"] leaves relpkg.tools out
        self.assertEqual((code, d.get("verdict")), (1, "fail"), d)
        self.assertIn("relpkg.tools", d["why"])

    def test_release_proof_a_version_that_disagrees_with_the_manifest_fails(self):
        self.need_setuptools()
        code, d = self.prove(self.pkg("old", says="relpkg 1.2.2"))
        self.assertEqual((code, d.get("verdict")), (1, "fail"), d)
        self.assertIn("1.2.3", d["why"])

    def test_release_proof_a_build_that_needs_a_download_is_unproven_naming_it_and_untrusted_is_refused(self):
        code, d = self.prove(self.pkg("dl", backend="fmnope_backend.build"))
        self.assertEqual((code, d.get("verdict")), (2, "unproven"), d)
        self.assertIn("fmnope_backend", d["why"])
        code, d = self.prove(self.pkg("untrusted"), yes=False)
        self.assertEqual((code, d.get("verdict")), (2, "refused"), d)
        write(os.path.join(self.tmp, "none"), {"a.txt": "x"})
        self.assertEqual(self.prove(os.path.join(self.tmp, "none"))[0], 2)  # no manifest: nothing to build

    def test_release_proof_npm_gem_and_cargo_artifacts_run_from_their_prefix(self):
        import shutil as sh
        cases = {
            "npm": {"package.json": '{"name": "relnpm", "version": "2.0.1", "bin": {"relnpm": "cli.js"}}',
                    "cli.js": "#!/usr/bin/env node\nconsole.log('relnpm 2.0.1');\n"},
            "gem": {"relgem.gemspec": 'Gem::Specification.new do |s|\n  s.name = "relgem"\n  s.version = "0.4.0"\n'
                                      '  s.summary = "x"\n  s.authors = ["x"]\n  s.files = ["bin/relgem"]\n'
                                      '  s.executables = ["relgem"]\nend\n',
                    "bin/relgem": "#!/usr/bin/env ruby\nputs 'relgem 0.4.0'\n"},
            "cargo": {"Cargo.toml": '[package]\nname = "relcrate"\nversion = "0.3.0"\nedition = "2021"\n',
                      "src/main.rs": 'fn main() { println!("relcrate 0.3.0"); }\n'}}
        for tool, files in cases.items():
            with self.subTest(tool=tool):
                if not sh.which(tool):
                    self.skipTest(f"no {tool} here")
                root = os.path.join(self.tmp, tool)
                write(root, files)
                code, d = self.prove(root)
                self.assertEqual((code, d.get("verdict")), (0, "pass"), d)


class TaskProveRunner(ForemanTestCase):
    """T-3808: a changed tests-folder file that holds no TestCase and isn't test_*.py (run.py, forkcli.py) is code under
    change: task prove leaves it at its start version, so a run.py change's proof is red on the start tree."""

    def test_the_presence_of_a_new_test_does_not_make_a_launch_error_a_repair(self):
        from sampo import core as c
        self.fm("init")
        write(self.repo, {"app.py": "old = True\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Repair app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        write(self.repo, {"app.py": "old = False\n", "test_app.py": "import app\nassert not app.old\n"})
        for cmd in ("exit 127", "exit 137", "echo 'Ran 0 tests in 0.1s'"):
            with self.subTest(cmd=cmd):
                result = self.fm("task", "prove", "T-0001", "--run", f"if grep -q True app.py; then {cmd}; fi",
                                 "--json", check=False)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertFalse(json.loads(result.stdout)["proved"])
                self.assertIsNone(c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd())
        self.assertEqual(self.fm("task", "prove", "T-0001", "--run", "python3 -B test_app.py").returncode, 0)
        self.assertEqual(c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd(), "python3 -B test_app.py")

    def test_a_kept_helpers_missing_name_does_not_prove_a_fix(self):
        from sampo import core as c
        self.fm("init")
        write(self.repo, {"tests/forkcli.py": "old = 1\n", "app.py": "old = True\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        write(self.repo, {"tests/forkcli.py": "library_cache = 1\n", "app.py": "old = False\n"})
        cmd = "python3 -B tests/test_app.py"
        for source in ("import forkcli\nassert forkcli.library_cache\n", "from forkcli import library_cache\n",
                       "try:\n    from forkcli import library_cache\nexcept ImportError as err:\n"
                       "    raise RuntimeError('setup failed') from err\n",
                       "import forkcli\ntry:\n    forkcli.library_cache\nexcept AttributeError:\n"
                       "    raise RuntimeError('setup failed')\n"):
            with self.subTest(source=source):
                write(self.repo, {"tests/test_app.py": source})
                r = self.fm("task", "prove", "T-0001", "--run", cmd, check=False)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("not proved", r.stdout)
                self.assertIn("start tree", r.stdout)
                self.assertIn("tests/forkcli.py", r.stdout)
                self.assertIn("Regression test", r.stdout)
                b = c.find_brief(c.find_project(self.repo), "T-0001")
                self.assertIsNone(b.red_green_cmd([cmd]))
                self.assertIn("[inconclusive]", b.section("Verification evidence").strip().splitlines()[-2])
        # The same command can still demonstrate the actual defect.
        write(self.repo, {"tests/test_app.py": (
            "import forkcli\ntry:\n    forkcli.library_cache\nexcept AttributeError as err:\n"
            "    print('AttributeError:', err)\nassert 'False' in open('app.py').read()\n")})
        self.assertEqual(self.fm("task", "prove", "T-0001", "--run", cmd).returncode, 0)
        self.assertEqual(c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd(), cmd)

    def test_a_fixture_the_change_added_and_the_start_tree_lacks_is_no_proof(self):
        # T-14729: the start-tree red is a FileNotFoundError for a fixture only the candidate has; it proves nothing
        from sampo import core as c
        self.fm("init")
        write(self.repo, {"app.py": "old = True\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        write(self.repo, {"app.py": "old = False\n", "tests/data.json": '{"ok": true}\n', "tests/test_app.py": (
            "import json\nwith open('tests/data.json') as f:\n    assert json.load(f)['ok']\n")})
        cmd = "python3 -B tests/test_app.py"
        r = self.fm("task", "prove", "T-0001", "--run", cmd, check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("not proved", r.stdout)
        self.assertIn("tests/data.json", r.stdout)
        self.assertIsNone(c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd([cmd]))

    def _missing_file_red(self, files, cmd="python3 -B tests/test_app.py"):
        """T-14729: prove a FIX whose change writes `files`; its result and the command recorded as red to green."""
        from sampo import core as c
        self.fm("init")
        write(self.repo, {"app.py": "old = True\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        write(self.repo, dict({"app.py": "old = False\n"}, **files))
        r = self.fm("task", "prove", "T-0001", "--run", cmd, check=False)
        return r, c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd()

    def test_a_caught_missing_fixture_does_not_void_an_assertion_red(self):
        # T-14729: the test caught and printed the error, then failed on the bug itself
        r, cmd = self._missing_file_red({"tests/data.json": "{}\n", "tests/test_app.py": (
            "try:\n    open('tests/data.json').close()\nexcept FileNotFoundError as err:\n    print('FileNotFoundError:', err)\n"
            "assert 'False' in open('app.py').read()\n")})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(cmd, "python3 -B tests/test_app.py")

    def test_an_assertion_red_proves_beside_a_test_that_lacks_its_fixture(self):
        r, cmd = self._missing_file_red({"tests/data.json": "{}\n", "tests/test_app.py": (
            "import unittest\n\n\nclass App(unittest.TestCase):\n    def test_fixture(self):\n"
            "        open('tests/data.json').close()\n\n    def test_old(self):\n"
            "        with open('app.py') as f:\n            self.assertIn('False', f.read())\n\n\nunittest.main()\n")})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(cmd, "python3 -B tests/test_app.py")

    def test_a_pytest_assertion_red_proves_beside_a_test_that_lacks_its_fixture(self):
        # pytest 9.2's own output: a bare assert is `E  assert ...`, and only the line that places it names AssertionError
        from sampo import cli
        start = os.path.join(self.tmp, "start")
        os.makedirs(start)
        write(self.repo, {"tests/data.json": "{}\n"})
        lost = ("_________ test_fixture _________\n\n    def test_fixture():\n>       open('tests/data.json').close()\n"
                "E       FileNotFoundError: [Errno 2] No such file or directory: 'tests/data.json'\n\n"
                "tests/test_app.py:2: FileNotFoundError\n")
        red = ("_________ test_old _________\n\n    def test_old():\n>       assert 1 == 2\nE       assert 1 == 2\n\n"
               "tests/test_app.py:6: AssertionError\n")
        tail = "=========================== short test summary info ============================\n"
        self.assertEqual(cli._missing_start_file(start, self.repo, lost + tail), "tests/data.json")
        self.assertIsNone(cli._missing_start_file(start, self.repo, lost + red + tail))

    def test_a_fix_that_adds_the_missing_product_file_can_be_proved(self):
        r, cmd = self._missing_file_red({"config/rates.json": "{}\n", "tests/test_app.py": (
            "with open('config/rates.json') as f:\n    f.read()\n")})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(cmd, "python3 -B tests/test_app.py")

    def test_a_proof_whose_red_names_a_missing_support_file_says_so(self):
        # The program under test failed on the fixture in a process of its own: only the test's assertion shows
        r, cmd = self._missing_file_red({"golden/a.json": "{}\n", "tests/test_app.py": (
            "import subprocess, sys\nr = subprocess.run([sys.executable, '-c', \"open('golden/a.json').close()\"])\n"
            "assert r.returncode == 0, r.returncode\n")})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(cmd, "python3 -B tests/test_app.py")
        self.assertIn("warning: the start tree has no golden/a.json", r.stdout)

    def test_a_support_folder_of_any_usual_name_is_no_product_file(self):
        from sampo import cli
        start = os.path.join(self.tmp, "start")
        os.makedirs(start)
        for folder in ("golden", "snapshots", "samples", "resources"):
            with self.subTest(folder=folder):
                write(self.repo, {f"{folder}/a.json": "{}\n"})
                red = ("Traceback (most recent call last):\n  File \"t.py\", line 1, in <module>\n"
                       f"FileNotFoundError: [Errno 2] No such file or directory: '{folder}/a.json'\n")
                self.assertEqual(cli._missing_start_file(start, self.repo, red), f"{folder}/a.json")

    def test_an_assertion_raised_over_a_missing_fixture_is_no_proof(self):
        # The assertion only reports the missing fixture: its own chain names the file the start tree lacks
        r, cmd = self._missing_file_red({"testdata/a.json": "{}\n", "tests/test_app.py": (
            "try:\n    open('testdata/a.json').close()\nexcept FileNotFoundError:\n    assert False, 'no data'\n")})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("testdata/a.json", r.stdout)
        self.assertIsNone(cmd)

    def test_a_suppressed_kept_import_cannot_supply_a_red_even_if_the_test_rewrites_the_helper(self):
        from sampo import core as c
        self.fm("init")
        write(self.repo, {"tests/__init__.py": "", "tests/forkcli.py": "stable = 1\n", "app.py": "old = True\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        write(self.repo, {"tests/forkcli.py": "stable = 1\nlibrary_cache = 1\n", "app.py": "old = False\n"})
        cmd = "python3 -B tests/test_app.py"
        for source in ("try:\n    from forkcli import library_cache\nexcept ImportError:\n"
                       "    raise RuntimeError('setup failed') from None\n",
                       "import sys\nsys.path.insert(0, '.')\ntry:\n    from tests.forkcli import library_cache as cache\n"
                       "except (ImportError, ValueError):\n    open('tests/forkcli.py', 'a').write('library_cache = 1\\n')\n"
                       "    cache = None\nassert cache, 'unrelated assertion'\n"):
            with self.subTest(source=source):
                write(self.repo, {"tests/test_app.py": source})
                result = self.fm("task", "prove", "T-0001", "--run", cmd, check=False)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("tests/forkcli.py", result.stdout)
                self.assertIn("not proved", result.stdout)
                b = c.find_brief(c.find_project(self.repo), "T-0001")
                self.assertIsNone(b.red_green_cmd([cmd]))
                self.assertIn("[inconclusive]", b.section("Verification evidence").strip().splitlines()[-2])
        # A compatible import and a separate, unexecuted test cannot disqualify the actual app failure.
        write(self.repo, {"tests/test_unused.py": source, "tests/test_app.py": (
            "try:\n    from forkcli import stable\nexcept ImportError:\n    stable = 0\n"
            "assert stable and 'False' in open('app.py').read()\n")})
        self.assertEqual(self.fm("task", "prove", "T-0001", "--run", cmd).returncode, 0)
        self.assertEqual(c.find_brief(c.find_project(self.repo), "T-0001").red_green_cmd(), cmd)

    def test_kept_import_scan_requires_a_unique_static_addition_and_never_runs_the_helper(self):
        from sampo import cli
        with tempfile.TemporaryDirectory() as before, tempfile.TemporaryDirectory() as after:
            helper, test = "tests/forkcli.py", "tests/test_app.py"
            guarded = "try:\n    from forkcli import new\nexcept ImportError:\n    pass\n"
            write(after, {helper: "raise RuntimeError('must never run')\ndef new(): pass\n"})
            write(before, {test: guarded, helper: "old = 1\n"})
            self.assertEqual(cli._kept_import_gaps(before, after, [test], [helper]), {test: helper})
            self.assertFalse(cli._kept_import_gaps(before, after, [test], [helper, "other/forkcli.py"]))
            write(before, {"tests/test_forkcli.py": guarded})
            self.assertFalse(cli._kept_import_gaps(before, after, ["tests/test_forkcli.py"], [helper]))
            for old in ("def new(): pass", "from other import existing as new", "from other import *",
                        "def __getattr__(name): return 1", "globals()['new'] = 1", "bad syntax!",
                        "# " + "x" * (1 << 20)):
                write(before, {helper: old})
                self.assertFalse(cli._kept_import_gaps(before, after, [test], [helper]))

    def test_a_kept_helper_can_break_setup_earlier_in_the_exception_chain(self):
        from sampo import cli
        helper = "tests/forkcli.py"
        trace = 'Traceback (most recent call last):\n  File "test_app.py", line 2, in check\n'
        missing = "ModuleNotFoundError: No module named 'forkcli'"
        cause = "\n\nThe above exception was the direct cause of the following exception:\n\n"
        context = "\n\nDuring handling of the above exception, another exception occurred:\n\n"
        wrapped = trace + "RuntimeError: setup failed"
        for text in (trace + missing + cause + wrapped, trace + missing + context + wrapped,
                     trace + missing + context + wrapped + cause + trace + "ValueError: wrong value",
                     "___ test_app ___\nE   " + missing + cause + "E   RuntimeError: setup failed"):
            with self.subTest(output=text):
                self.assertEqual(cli._kept_support_error([helper], text), helper)
        # Even a full chain printed before an unrelated failure does not belong to that failure.
        printed = trace + missing + cause + wrapped
        for text in (trace + missing + "\n" + wrapped, printed + "\n" + wrapped,
                     wrapped + "\n\nStderr:\n" + printed, trace + "AssertionError: " + printed):
            with self.subTest(output=text):
                self.assertIsNone(cli._kept_support_error([helper], text))

    def test_only_the_exception_ending_each_failed_test_can_block_proof(self):
        from sampo import cli
        helper = "plugin/tests/forkcli.py"
        missing = "AttributeError: module 'forkcli' has no attribute 'library_cache'"
        trace = 'Traceback (most recent call last):\n  File "test_app.py", line 2, in check\n'
        bad = trace + missing
        assertion = trace + "AssertionError: wrong answer"
        for text in (missing + "\n" + assertion, assertion + "\n" + missing,
                     "FAIL: test_app (T)\n" + assertion + "\n\nStdout:\n" + bad,
                     "E   AssertionError: wrong answer\n----- Captured stdout call -----\n" + missing,
                     "E   " + missing + "\nE   AssertionError: wrong answer"):
            with self.subTest(output=text):
                self.assertIsNone(cli._kept_support_error([helper], text))
        for text in (bad + "\nDuring handling of the above exception, another exception occurred:\n" + assertion,
                     "ERROR: test_a (T)\n" + bad + "\nFAIL: test_b (T)\n" + assertion,
                     "___ test_a ___\nE   " + missing + "\n___ test_b ___\nE   AssertionError: wrong answer",
                     "==== One.test_a\n" + bad + "\n==== Two.test_b\n" + assertion):
            with self.subTest(output=text):
                self.assertEqual(cli._kept_support_error([helper], text), helper)

    def test_only_a_missing_name_in_a_kept_module_blocks_proof(self):
        from sampo import cli
        files = ["plugin/tests/forkcli.py", "plugin/tests/tools/__init__.py", "plugin/tests/run.py"]
        for msg in ("AttributeError: module 'tests.forkcli' has no attribute 'library_cache'",
                    "E   ImportError: cannot import name 'new' from partially initialized module 'forkcli'",
                    "ModuleNotFoundError: No module named 'tools'"):
            with self.subTest(msg=msg):
                self.assertIn(cli._kept_support_error(files, msg), files)
        for msg in ("AttributeError: module 'app.forkcli' has no attribute 'library_cache'",
                    "AttributeError: module 'myforkcli' has no attribute 'library_cache'",
                    '  File "plugin/tests/run.py", line 3, in run\nAssertionError: changed value',
                    "AssertionError: AttributeError: module 'forkcli' has no attribute 'old'"):
            with self.subTest(msg=msg):
                self.assertIsNone(cli._kept_support_error(files, msg))

    def test_runner_is_code_not_a_test(self):
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "tests"), exist_ok=True)
        write(self.repo, {"tests/run.py": "def shards():\n    return 1\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "runner"], check=True)
        self.fm("task", "new", "Shards", "--type", "FIX", "--tier", "S", "--ac", "s :: true", "--step", "s", "--focus")
        # test_runner imports run: before the fix, prove copied the new run.py onto the start tree, so red passed there
        write(self.repo, {"tests/run.py": "def shards():\n    return 4\n",
                          "tests/test_runner.py": "import run\nassert run.shards() == 4\n"})
        r = self.fm("task", "prove", "T-0001", "--run", "python3 tests/test_runner.py", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved", r.stdout)
        self.assertIn("kept at its start version: tests/run.py", r.stdout)
        # A newly added runner API is itself the subject, even when the test tolerates an old version.
        write(self.repo, {"tests/run.py": "def new_api(): return 4\n",
                          "tests/test_runner.py": "try:\n    from run import new_api\nexcept ImportError:\n"
                                                  "    new_api = lambda: 1\nassert new_api() == 4\n"})
        self.assertEqual(self.fm("task", "prove", "T-0001", "--run", "python3 -B tests/test_runner.py").returncode, 0)


class TestOnlyBaseline(ForemanTestCase):
    """T-6108: a trunk red fixed only in its test proves. The start tree keeps its broken test (it must fail there, by
    name) and the current tree runs the repaired one (it must pass). A test green at the start, one red by an import
    error there, a red that names no test, and a diff that also touches code are not baseline repairs."""
    RED = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_app(self):\n"
           "        self.assertEqual(open('app.txt').read().strip(), 'nwe')\n\n\nif __name__ == '__main__':\n    unittest.main()\n")
    FIXED = RED.replace("'nwe'", "'new'")

    def start(self, test_text):
        self.fm("init")
        write(self.repo, {"app.txt": "new\n", "test_app.py": test_text})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix the app test", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--focus")

    def prove(self):
        return self.fm("task", "prove", "T-0001", "--run", "python3 test_app.py", check=False)

    def test_a_lost_asserted_name_requires_an_adversary_review_of_the_test_diff(self):
        from sampo import core as c, lanes
        self.start(self.RED)
        weakened = self.FIXED.replace("open('app.txt').read().strip()", "'new'")
        write(self.repo, {"test_app.py": weakened})
        result = self.prove()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("adversary", result.stdout)
        brief = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertIn("[inconclusive]", brief.section("Verification evidence").strip().splitlines()[-1])
        self.assertIn("adversary", lanes._security_hold(brief, "tip", "tree", ""))
        with mock.patch.object(lanes, "_review_audit_on", return_value=True) as approved:
            self.assertEqual(lanes._security_hold(brief, "tip", "tree", ""), "")
            approved.assert_called_once_with(brief, "tree")

    def test_a_baseline_red_with_a_test_only_repair_proves(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.FIXED})
        r = self.prove()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: a test-only repair of a trunk red", r.stdout)
        from sampo import core as c
        b = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertTrue(any("baseline" in line for line in b.evidence()), b.evidence())

    def test_only_fix(self):
        # T-5814: a test-only change that only skips the red test (a skip decorator) repairs nothing: the start tree's
        # own test file is red there, so prove would call the skip a repair; it must be refused
        self.start(self.RED)
        decorated = self.RED.replace("    def test_app", "    @unittest.skip('not fixed')\n    def test_app")
        raised = self.RED.replace("    def test_app(self):\n", "    def test_app(self):\n        raise unittest.SkipTest('not fixed')\n")
        from sampo import core as c
        for text in (decorated, raised, self.RED.replace("    def test_app", "    @unittest.expectedFailure\n    def test_app")):
            write(self.repo, {"test_app.py": text})
            r = self.prove()
            self.assertIn("not proved", r.stdout, r.stdout + r.stderr)
            self.assertNotIn("proved: a test-only", r.stdout)
            self.assertNotEqual(r.returncode, 0)
            brief = c.find_brief(c.find_project(self.repo), "T-0001")
            self.assertIn("[inconclusive]", brief.section("Verification evidence").strip().splitlines()[-1])

        write(self.repo, {"test_app.py": self.FIXED})
        repaired = self.prove()
        self.assertEqual(repaired.returncode, 0, repaired.stdout + repaired.stderr)
        self.assertIn("proved: a test-only repair", repaired.stdout)

    def test_only_fix_indirect_skip_never_counts_as_a_passing_test(self):
        # Changing only the value consulted by an existing decorator does not change its syntax.
        red = self.RED.replace("class T", "SKIP = False\nclass T").replace(
            "    def test_app", "    @unittest.skipIf(SKIP, 'unavailable')\n    def test_app")
        self.start(red)
        write(self.repo, {"test_app.py": red.replace("SKIP = False", "SKIP = True")})
        result = self.prove()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("proved: a test-only", result.stdout)

    def test_a_class_or_setup_skip_is_no_repair_and_a_conditional_one_is_not_a_bar(self):
        # review: a skip on the class, or in its setUp, reaches each test in it; a skip already in the start tree doesn't
        from sampo import cli
        red = "FAIL: test_app (test_app.T)\n"
        start = "import unittest\nclass T(unittest.TestCase):\n    def test_app(self):\n        self.assertEqual(1, 2)\n"
        fixed = start.replace("assertEqual(1, 2)", "assertEqual(1, 1)")
        cls_skip = "import unittest\n@unittest.skip('x')\n" + fixed[len("import unittest\n"):]
        setup_skip = fixed.replace("    def test_app", "    def setUp(self):\n        self.skipTest('x')\n\n    def test_app")
        for now in (cls_skip, setup_skip):
            self.assertFalse(cli._repair_touches_red({"test_app.py": start}, {"test_app.py": now}, red), now)
        self.assertFalse(cli._repair_touches_red({"test_app.py": start}, {"test_app.py": cls_skip},
                                                   "FAILED test_app.py::T::test_app - AssertionError"))
        self.assertTrue(cli._repair_touches_red({"test_app.py": start}, {"test_app.py": fixed}, red))
        cond = ("import unittest\nclass T(unittest.TestCase):\n    def test_app(self):\n        if not HAVE:\n"
                "            self.skipTest('no tool')\n        self.assertEqual(1, 2)\n")
        self.assertTrue(cli._repair_touches_red({"test_app.py": cond},
                                                  {"test_app.py": cond.replace("assertEqual(1, 2)", "assertEqual(1, 1)")}, red))

    def test_a_skip_cannot_hide_behind_another_updated_expectation_or_an_existing_condition(self):
        from sampo import cli
        obs = "FAIL: test_app (test_app.T.test_app)\n"
        start = self.RED.replace("class T", "WANT = 'nwe'\nclass T")
        after = start.replace("'nwe'", "'new'").replace("    def test_app", "    @unittest.skip('not fixed')\n    def test_app")
        self.assertFalse(cli._repair_touches_red({"test_app.py": start}, {"test_app.py": after}, obs))
        cond = self.RED.replace("    def test_app", "    @unittest.skipIf(False, 'tool')\n    def test_app")
        self.assertFalse(cli._repair_touches_red({"test_app.py": cond}, {"test_app.py": cond.replace("False", "True")}, obs))
        alias = "from unittest import skip as omitted\n" + self.FIXED.replace(
            "    def test_app", "    @omitted('not fixed')\n    def test_app")
        self.assertFalse(cli._repair_touches_red({"test_app.py": self.RED}, {"test_app.py": alias}, obs))

    def test_skips_and_expected_failures_count_only_from_test_summaries(self):
        from sampo import cli
        for line, count in (("OK (skipped=1, expected failures=2)", 3),
                            ("FAILED (errors=1, skipped=4)", 4),
                            ("=== 2 passed, 3 skipped, 2 xfailed in 0.5s ===", 5),
                            ("task output skipped=7", 0)):
            self.assertEqual(cli._omitted_checks(line), count)

    def test_other_languages_use_their_original_named_module_gate(self):
        from sampo import cli
        self.assertTrue(cli._repair_touches_red({"x_test.go": "package x"}, {"x_test.go": "package x\n"},
                                                  "--- FAIL: TestX (0.00s)"))

    def test_a_skip_is_no_repair_even_in_another_runners_output(self):
        # T-5814: output with no unittest FAIL line isn't judged by name, but a def the change adds or edits and skips is no repair
        from sampo import cli
        skipped = self.RED.replace("    def test_app", "    @pytest.mark.skipif(True, reason='x')\n    def test_app")
        pytest_red = "FAILED test_app.py::T::test_app - AssertionError"
        self.assertFalse(cli._repair_touches_red({"test_app.py": self.RED}, {"test_app.py": skipped}, pytest_red))
        self.assertTrue(cli._repair_touches_red({"test_app.py": self.RED}, {"test_app.py": self.FIXED}, pytest_red))

    def test_a_test_green_at_the_start_is_not_proved(self):
        self.start(self.FIXED)
        write(self.repo, {"test_app.py": self.FIXED + "# touched\n"})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("passes without the change too", r.stdout)

    def test_a_baseline_red_by_an_import_error_is_not_proved(self):
        self.start("import no_such_helper_6108\n" + self.RED)
        write(self.repo, {"test_app.py": self.FIXED})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("broke before its test failed by name", r.stdout)

    def test_a_baseline_red_that_names_no_test_is_not_proved(self):
        self.start("import sys\nsys.exit(1)\n")
        write(self.repo, {"test_app.py": "import sys\nsys.exit(0)\n"})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("broke before its test failed by name", r.stdout)

    def test_a_repair_that_still_fails_here_is_not_proved(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.RED.replace("'nwe'", "'nope'")})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fails on the current tree", r.stdout)

    def test_a_repair_that_drops_the_failing_test_is_not_proved(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_other(self):\n"
                                         "        self.assertTrue(True)\n\n\nif __name__ == '__main__':\n    unittest.main()\n"})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("test-only repair", r.stdout)

    def test_a_diff_that_also_touches_code_is_not_a_baseline_repair(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.FIXED, "app.txt": "changed\n"})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("test-only repair", r.stdout)


class HangingRedRun(ForemanTestCase):
    """T-6141: a start-tree run whose old-code test hangs is cut short (the red run's own cap, not the 600 s limit) and
    counts as red: the change is proved, and the evidence says the run timed out. The cap is set here by
    FOREMAN_PROVE_RED_T, a tiny one: the cap is raised to its 10 s floor, so the test runs in seconds and a tiny override
    cannot cut a passing run red (T-6822)."""
    HANG = ("import sys, time\nif open('app.txt').read().strip() == 'new':\n    sys.exit(0)\ntime.sleep(60)\nsys.exit(1)\n")

    def setUp(self):
        super().setUp()
        self.fm("init")
        write(self.repo, {"app.txt": "old\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Fix the app hang", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--focus")
        write(self.repo, {"test_app.py": self.HANG, "app.txt": "new\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "fix"], check=True)

    def test_hang_counts_red_and_is_cut_at_the_red_cap(self):
        r = self.fm("task", "prove", "T-0001", "--run", "python3 test_app.py", check=False, timeout=120,
                    env={"FOREMAN_PROVE_RED_T": "0.001"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)
        from sampo import core as c
        b = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertTrue(any("timed out after 10s" in line for line in b.evidence()), b.evidence())

    def test_a_slow_test_that_passes_without_the_change_too_is_no_proof_when_it_is_cut(self):  # T-8743
        write(self.repo, {"test_app.py": "import time\ntime.sleep(4 if open('app.txt').read().strip() == 'new' else 14)\n"})
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "a slow test"], check=True)
        r = self.fm("task", "prove", "T-0001", "--run", "python3 test_app.py", check=False, timeout=120,
                    env={"FOREMAN_PROVE_RED_T": "10"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("slow, not a hang", r.stdout)
        self.assertIn("FOREMAN_PROVE_RED_T=", r.stdout)
        from sampo import core as c
        b = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertFalse([x for x in b.evidence() if "timed out" in x], "a cut slow run is kept as inconclusive, never as the red")


class ProveStaleTestRed(ForemanTestCase):
    """T-5991 (T-5990): a trunk red is a stale test whose expectation sits outside the failing test's own body (a module
    constant or a setUp). A test-only repair of that test proves: the start tree's copy fails there by name (the red),
    and the repaired file changes what that test reads, though not its def. A repair that changes only another test,
    or code beside the tests, still doesn't prove."""
    RED = ("import unittest\n\nEXPECTED = 'nwe'\n\n\nclass T(unittest.TestCase):\n    def test_app(self):\n"
           "        self.assertEqual(open('app.txt').read().strip(), EXPECTED)\n\n\nif __name__ == '__main__':\n"
           "    unittest.main()\n")
    FIXED = RED.replace("EXPECTED = 'nwe'", "EXPECTED = 'new'")

    def start(self, test_text):
        self.fm("init")
        write(self.repo, {"app.txt": "new\n", "test_app.py": test_text})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Repair the stale expectation", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--focus")

    def prove(self):
        return self.fm("task", "prove", "T-0001", "--run", "python3 test_app.py", check=False)

    def test_a_stale_expectation_repaired_in_a_module_constant_proves(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.FIXED})
        r = self.prove()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: a test-only repair of a trunk red", r.stdout)

    def test_a_stale_expectation_still_wrong_here_is_not_proved(self):
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.RED.replace("'nwe'", "'nope'")})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fails on the current tree", r.stdout)
        self.assertNotIn("test-only repair", r.stdout)

    def test_a_module_statement_added_above_the_tests_is_not_a_repair(self):  # review: an exit at import is no repair
        self.start(self.RED)
        write(self.repo, {"test_app.py": self.FIXED.replace("class T", "raise SystemExit(0)\n\n\nclass T", 1)})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("test-only repair", r.stdout)

    def test_a_removed_constant_with_its_test_dropped_is_not_a_repair(self):  # review: a deleted expectation is no repair
        self.start(self.RED)
        gone = ("import unittest\n\n\nclass T(unittest.TestCase):\n    pass\n\n\nif __name__ == '__main__':\n"
                "    unittest.main()\n")
        write(self.repo, {"test_app.py": gone})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("test-only repair", r.stdout)

    def test_code_beside_the_tests_repaired_is_not_a_test_only_repair(self):  # review: a helper is code, not a test
        helper = ("import unittest\n\n\ndef expected():\n    value = 'nwe'\n    return value\n\n\nclass T(unittest.TestCase):\n"
                  "    def test_app(self):\n        self.assertEqual(open('app.txt').read().strip(), expected())\n\n\n"
                  "if __name__ == '__main__':\n    unittest.main()\n")
        self.start(helper)
        write(self.repo, {"test_app.py": helper.replace("'nwe'", "'new'")})
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("test-only repair", r.stdout)


class RepairTouchesRed(unittest.TestCase):
    """review: a repair must change the test the red names; a change to another test alone is no repair (the rule
    `_repair_touches_red` judges the file's non-test statements only where they keep their shape)."""
    RED = ("import unittest\n\nEXPECTED = 'nwe'\n\n\nclass T(unittest.TestCase):\n    def test_other(self):\n"
           "        self.assertTrue(True)\n\n    def test_app(self):\n"
           "        self.assertEqual(open('app.txt').read().strip(), EXPECTED)\n")
    OUT = "FAIL: test_app (T)\n"

    def judge(self, now_text):
        from sampo import cli as scli
        return scli._repair_touches_red({"test_app.py": self.RED}, {"test_app.py": now_text}, self.OUT)

    def test_a_repair_keeps_each_methods_assertion_count_and_checked_names(self):
        from sampo import cli
        start = ("class A:\n    def test_app(self):\n        assert app.ready\n        assert app.value == 1\n"
                 "class B:\n    def test_app(self):\n        assert app.ready\n")
        repaired = start.replace("== 1", "== 2") + "        assert True\n"
        for text, valid in ((repaired.replace("assert app.ready\n        assert", "assert app.ready and"), False),
                            (repaired.replace("app.value", "app.ready"), False),
                            (repaired.replace("        assert app.ready\n", "", 1) + "        assert app.ready\n", False),
                            (repaired.replace("app.ready\n", "app.ready and True\n"), True)):
            with self.subTest(text=text):
                self.assertEqual(cli._repair_touches_red({"a.py": start}, {"a.py": text}, self.OUT), valid)
        self.assertFalse(self.judge(self.RED.replace("assertTrue(True)", "pass_check()").replace("'nwe'", "'new'")))

    def test_the_same_names_in_a_different_asserted_expression_need_review(self):
        from sampo import cli
        prefix = "class T:\n    def test_app(self):\n        "
        for before, after in (("self.assertEqual(app.value, 1)", "self.assertEqual(app.value, app.value)"),
                              ("self.assertEqual(app.value, 1)", "self.assertNotEqual(app.value, 1)"),
                              ("assert app.value == 1", "assert app.value == app.value"),
                              ("assert app.ready", "assert app.ready or True"),
                              ("assert app.read('config') == 1", "assert app.read('fixture') == 1"),
                              ("self.assertEqual(first=app.value, second=1)", "self.assertEqual(first=app.value, second=app.value)")):
            with self.subTest(after=after):
                review = []
                self.assertFalse(cli._repair_touches_red({"a.py": prefix + before}, {"a.py": prefix + after},
                                                         self.OUT, weakened=review))
                self.assertEqual(review, ["a.py"])

    def test_corrected_literal_expectations_keep_the_observation(self):
        from sampo import cli
        for check in ("self.assertEqual(app.value, 1)", "assert app.value == 1", "assert 1 == app.value"):
            text = "class T:\n    def test_app(self):\n        " + check
            with self.subTest(check=check):
                self.assertTrue(cli._repair_touches_red({"a.py": text}, {"a.py": text.replace("1", "2")}, self.OUT))

    def test_a_change_to_another_test_alone_is_not_a_repair(self):
        self.assertFalse(self.judge(self.RED.replace("assertTrue(True)", "assertTrue(1 == 1)")))

    def test_a_fixed_constant_is_a_repair(self):
        self.assertTrue(self.judge(self.RED.replace("'nwe'", "'new'")))

    def test_an_early_return_ahead_of_the_assertions_is_no_repair(self):  # T-14095: the dead checks still count
        from sampo import cli
        start = "class T:\n    def test_app(self):\n        self.assertEqual(app.value, 1)\n"
        early = start.replace("        self.assertEqual(app.value, 1)", "        return\n        self.assertEqual(app.value, 2)")
        self.assertFalse(cli._repair_touches_red({"a.py": start}, {"a.py": early}, self.OUT))
        helper = ("class T:\n    def check(self):\n        self.assertEqual(app.value, 1)\n"
                  "    def test_app(self):\n        self.check()\n")
        self.assertFalse(cli._repair_touches_red({"a.py": helper}, {"a.py": helper.replace(
            "        self.assertEqual(app.value, 1)", "        return\n        self.assertEqual(app.value, 2)")}, self.OUT))

    def test_a_module_level_skiptest_is_no_repair(self):  # T-14095
        from sampo import cli
        start = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_app(self):\n        self.assertEqual(app.value, 1)\n"
        now = start.replace("class T", "raise unittest.SkipTest('later')\n\n\nclass T").replace("value, 1", "value, 2")
        self.assertFalse(cli._repair_touches_red({"a.py": start}, {"a.py": now}, self.OUT))

    def test_a_bare_pytestmark_skip_is_no_repair(self):  # T-14095: an attribute, not a call, is still a skip
        from sampo import cli
        start = "import pytest\n\n\nclass T:\n    def test_app(self):\n        self.assertEqual(app.value, 1)\n"
        now = start.replace("import pytest\n", "import pytest\npytestmark = pytest.mark.skip\n").replace("value, 1", "value, 2")
        self.assertFalse(cli._repair_touches_red({"a.py": start}, {"a.py": now}, self.OUT))

    def rule(self, out):
        from sampo import cli as scli
        return lambda start, now: scli._repair_touches_red(start, now, out)

    def test_a_fixed_module_level_fixture_is_a_repair_while_the_test_stays_as_it_was(self):  # T-14095 (T-9316, T-9314's shape)
        judge = self.rule(self.OUT)
        rows = ("import app\n\nROWS = [{'name': 'new'}] * 5\n\n\nclass T:\n    def test_app(self):\n"
                "        self.assertEqual(app.count(ROWS), 5)\n")
        self.assertTrue(judge({"t.py": rows}, {"t.py": rows.replace("'new'}", "'new', 'tokens': 1200}")}))
        self.assertFalse(judge({"t.py": rows}, {"t.py": rows.replace("[{'name': 'new'}] * 5", "app.rows() * 5")}),
                         "a value read from the code under test is no fixture row")
        made = ("import app\nimport pytest\n\n\n@pytest.fixture\ndef made():\n    return {'name': 'nwe'}\n\n\n"
                "def test_app(made):\n    assert app.name == made['name']\n")
        self.assertTrue(judge({"t.py": made}, {"t.py": made.replace("nwe", "new")}))
        gives = made.replace("return", "yield")
        self.assertTrue(judge({"t.py": gives}, {"t.py": gives.replace("nwe", "new")}))
        doc = made.replace("def made():\n", "def made():\n    'rows'\n")
        self.assertFalse(judge({"t.py": doc}, {"t.py": doc.replace("'rows'", "'the rows'")}), "a comment is no repair")
        helper = made.replace("@pytest.fixture\n", "")  # T-8286: a plain helper is code, not data
        self.assertFalse(judge({"t.py": helper}, {"t.py": helper.replace("nwe", "new")}))
        real = made.replace("{'name': 'nwe'}", "app.read()")
        self.assertFalse(judge({"t.py": real}, {"t.py": real.replace("app.read()", "{'name': 'new'}")}),
                         "a fixture that no longer asks the code is no repair")

    def test_a_skip_in_setup_is_no_repair(self):  # T-14095 (T-11986)
        judge = self.rule(self.OUT)
        for skip in ("self.skipTest('later')", "raise unittest.SkipTest('later')", "pytest.skip('later')"):
            start = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def setUp(self):\n        self.want = 1\n\n"
                     "    def test_app(self):\n        self.assertEqual(app.value, self.want)\n")
            self.assertFalse(judge({"t.py": start}, {"t.py": start.replace("self.want = 1", skip)}), skip)

    def test_a_skip_inside_a_helper_is_no_repair(self):  # T-14095
        from sampo import cli
        start = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def check(self):\n"
                 "        self.assertEqual(app.value, 1)\n    def test_app(self):\n        self.check()\n")
        now = start.replace("        self.assertEqual(app.value, 1)", "        self.skipTest('later')\n        self.assertEqual(app.value, 2)")
        self.assertFalse(cli._repair_touches_red({"a.py": start}, {"a.py": now}, self.OUT))


REAL_STATE_CHECK = sprove._state_is_real  # before any test's setUp patches it (helpers.SampoTestCase)
APP = "def used():\n    return 1\n\n\ndef unused():\n    return 2\n"
SUITE = "import unittest\nimport app\n\n\nclass T(unittest.TestCase):\n    def test_used(self):\n        self.assertEqual(app.used(), 1)\n"


class TrustUnderAnOverride(ForemanTestCase):
    """T-2282: an environment variable never grants trust: a session that points FOREMAN_STATE, FOREMAN_HOME or HOME at a
    folder holding its own prove-trusted.json makes no tree trusted (T-2202: only the user's yes is consent)."""

    def setUp(self):
        super().setUp()
        patch = mock.patch.object(sprove, "_state_is_real", REAL_STATE_CHECK)  # the check itself, not the test seam
        patch.start()
        self.addCleanup(patch.stop)
        self.acct = os.path.join(self.tmp, "acct")  # the account's home by the account database
        os.makedirs(os.path.join(self.acct, ".claude", "foreman", "state"), mode=0o700)
        acct = mock.Mock(pw_dir=self.acct)
        pw = mock.patch("pwd.getpwuid", return_value=acct)
        pw.start()
        self.addCleanup(pw.stop)
        self.tree = self.proj({"app.py": APP, "tests/test_app.py": SUITE})
        self.planted = os.path.join(self.tmp, "planted")
        write(self.planted, {"prove-trusted.json": json.dumps([os.path.realpath(self.tree)])})

    def proj(self, files):
        root = os.path.join(self.tmp, "proj")
        write(root, files)
        return root

    def env(self, **set_):
        """The environment of a session with none of the three variables, then the ones given."""
        e = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_STATE", "FOREMAN_HOME", "HOME")}
        e.update(HOME=self.acct, **set_)
        return mock.patch.dict(os.environ, e, clear=True)

    def lane_trusted(self):
        p = mock.Mock(lane="lane", root=self.tree)
        with mock.patch.object(sprove.c, "main_worktree", return_value=self.tree):
            return sprove._lane_trusted(p, self.tree)

    def test_with_neither_variable_set_a_remembered_tree_is_trusted_here_and_in_a_lane(self):
        with self.env():
            self.assertFalse(sprove.trusted(self.tree))
            sprove.remember(self.tree)
            self.assertTrue(sprove.trusted(self.tree))
            self.assertTrue(self.lane_trusted())
            self.assertTrue(os.path.exists(os.path.join(self.acct, ".claude", "foreman", "state", sprove.TRUST)))

    def test_a_planted_file_under_foreman_state_trusts_nothing(self):
        with self.env(FOREMAN_STATE=self.planted):
            self.assertFalse(sprove.trusted(self.tree))
            self.assertFalse(self.lane_trusted())

    def test_a_planted_file_under_foreman_home_trusts_nothing(self):
        home = os.path.join(self.tmp, "ph")
        write(home, {"state/prove-trusted.json": json.dumps([self.tree])})
        with self.env(FOREMAN_HOME=home):
            self.assertFalse(sprove.trusted(self.tree))
            self.assertFalse(self.lane_trusted())

    def test_a_planted_home_trusts_nothing(self):
        fake = os.path.join(self.tmp, "fakehome")
        write(fake, {".claude/foreman/state/prove-trusted.json": json.dumps([self.tree])})
        with self.env():
            os.environ["HOME"] = fake
            self.assertFalse(sprove.trusted(self.tree))

    def test_the_default_home_named_by_its_own_variable_is_still_trusted(self):
        real = os.path.join(self.acct, ".claude", "foreman")
        with self.env(FOREMAN_HOME=real):
            sprove.remember(self.tree)
            self.assertTrue(sprove.trusted(self.tree))
        with self.env(FOREMAN_HOME=real, FOREMAN_STATE=os.path.join(real, "state")):  # FOREMAN_STATE alone is an override
            self.assertFalse(sprove.trusted(self.tree))

    def test_a_yes_under_an_override_keeps_no_file_a_later_read_would_honour(self):
        with self.env(FOREMAN_STATE=self.planted):
            os.remove(os.path.join(self.planted, "prove-trusted.json"))
            sprove.remember(self.tree)
            self.assertFalse(os.path.exists(os.path.join(self.planted, "prove-trusted.json")))
        with self.env():
            self.assertFalse(sprove.trusted(self.tree))

    def test_a_broken_account_database_trusts_nothing(self):
        with self.env(), mock.patch("pwd.getpwuid", side_effect=KeyError("uid")):
            sprove.remember(self.tree)
            self.assertFalse(sprove.trusted(self.tree))

    def test_sampo_prove_under_a_planted_state_refuses_and_runs_nothing_without_yes_run(self):
        ran = os.path.join(self.tmp, "suite-ran")
        write(self.tree, {"tests/test_app.py": f"open({ran!r}, 'w').close()\n" + SUITE})
        e = {"FOREMAN_STATE": self.planted}
        r = self.fm("prove", self.tree, "--json", check=False, env=e, real_state=True)
        said = next(t for t in json.loads(r.stdout)["tickets"] if t["symbol"] == "unused")["evidence"]
        self.assertIn("needs the user's yes", said, r.stdout + r.stderr)
        self.assertNotIn("once per tree", said)  # T-2282: a moved state keeps no yes, so no once-per-tree promise
        self.assertIn("on each run", said)
        self.assertFalse(os.path.exists(ran))
        r = self.fm("prove", self.tree, "--json", "--yes-run", check=False, env=e, real_state=True)
        self.assertTrue(os.path.exists(ran))  # the per-call yes still runs it
        self.assertIn("not kept", r.stderr)  # ... and says the yes was not kept

    def test_a_yes_under_a_moved_state_says_it_was_not_kept_and_a_real_state_does_not(self):
        args = mock.Mock(yes_run=True)
        for env, kept in ((self.env(FOREMAN_STATE=self.planted), False), (self.env(), True)):
            with env, mock.patch.object(sprove.sys, "stderr", new_callable=io.StringIO) as err:
                self.assertTrue(sprove._yes(args, self.tree))
            self.assertEqual("not kept" in err.getvalue(), not kept, err.getvalue())
            if not kept:
                self.assertIn("FOREMAN_STATE", err.getvalue())

    def test_the_once_per_tree_promise_is_worded_per_run_under_a_moved_state(self):
        with self.env():
            self.assertEqual(sprove.words(sprove.NO_RUN), sprove.NO_RUN)
            self.assertIn("once per tree", sprove.words(sprove.DOCS_NO_RUN))
        with self.env(FOREMAN_STATE=self.planted):
            for s in (sprove.NO_RUN, sprove.DOCS_NO_RUN):
                self.assertNotIn("once per tree", sprove.words(s))
                self.assertIn("--yes-run", sprove.words(s))

    def test_a_symlinked_second_home_lands_nothing_on_an_allowed_path(self):
        """~/.claude/sampo a link to a planted folder beside a real ~/.claude/foreman: the rule picks foreman alone."""
        claude = os.path.join(self.acct, ".claude")
        os.symlink(os.path.join(self.planted), os.path.join(claude, "sampo"))
        write(self.planted, {"state/prove-trusted.json": json.dumps([os.path.realpath(self.tree)])})
        os.makedirs(os.path.join(self.planted, "state"), exist_ok=True)
        os.chmod(os.path.join(self.planted, "state"), 0o700)
        with self.env(), mock.patch.object(sprove.c, "state_dir", return_value=os.path.join(claude, "sampo", "state")):
            self.assertFalse(sprove.trusted(self.tree))
            sprove.remember(self.tree)
            self.assertEqual(json.load(open(os.path.join(self.planted, "state", sprove.TRUST))),
                             [os.path.realpath(self.tree)])  # still only what was planted
        with self.env():  # the real foreman state, as the rule picks it, still works
            sprove.remember(self.tree)
            self.assertTrue(sprove.trusted(self.tree))

    def test_only_the_home_the_rule_picks_is_real_when_both_exist(self):
        """Both real folders: foreman is the home (T-5060), so a state under the stray sampo one is not the user's."""
        claude = os.path.join(self.acct, ".claude")
        os.makedirs(os.path.join(claude, "sampo", "state"), mode=0o700)
        with self.env(), mock.patch.object(sprove.c, "state_dir", return_value=os.path.join(claude, "sampo", "state")):
            self.assertFalse(sprove._state_is_real())
        with self.env(), mock.patch.object(sprove.c, "state_dir", return_value=os.path.join(claude, "foreman", "state")):
            self.assertTrue(sprove._state_is_real())

    def test_the_sampo_home_is_the_real_one_once_the_old_name_is_a_link_to_it(self):
        claude = os.path.join(self.acct, ".claude")
        os.rename(os.path.join(claude, "foreman"), os.path.join(claude, "sampo"))
        os.symlink(os.path.join(claude, "sampo"), os.path.join(claude, "foreman"))
        with self.env():
            self.assertTrue(sprove._state_is_real())
            sprove.remember(self.tree)
            self.assertTrue(sprove.trusted(self.tree))

    def test_a_state_folder_others_can_write_is_not_the_users_own(self):
        state = os.path.join(self.acct, ".claude", "foreman", "state")
        for mode in (0o770, 0o707):
            os.chmod(state, mode)
            with self.env():
                self.assertFalse(sprove._state_is_real(), oct(mode))
                sprove.remember(self.tree)
                self.assertFalse(os.path.exists(os.path.join(state, sprove.TRUST)), oct(mode))
        os.chmod(state, 0o700)
        with self.env():
            self.assertTrue(sprove._state_is_real())


    def group(self, name, mem):
        """The account (pw_name, pw_gid) and the group the state folder belongs to, by the databases."""
        st = os.stat(os.path.join(self.acct, ".claude", "foreman", "state"))
        acct = mock.Mock(pw_dir=self.acct, pw_name="acct", pw_gid=st.st_gid)
        return (mock.patch("pwd.getpwuid", return_value=acct),
                mock.patch("grp.getgrgid", return_value=mock.Mock(gr_name=name, gr_mem=mem)))

    def test_a_group_writable_state_in_the_users_private_group_is_the_users_own(self):
        """T-2282: umask 002 (Fedora, RHEL) makes the real state folder 0o775 in a group of the user's name alone."""
        os.chmod(os.path.join(self.acct, ".claude", "foreman", "state"), 0o775)
        pw, gr = self.group("acct", [])
        with self.env(), pw, gr:
            self.assertTrue(sprove._state_is_real())
            sprove.remember(self.tree)
            self.assertTrue(sprove.trusted(self.tree))

    def test_a_group_writable_state_in_a_group_with_other_members_is_not(self):
        os.chmod(os.path.join(self.acct, ".claude", "foreman", "state"), 0o775)
        for name, mem in (("acct", ["bob"]), ("staff", []), ("staff", ["bob"])):
            pw, gr = self.group(name, mem)
            with self.env(), pw, gr:
                self.assertFalse(sprove._state_is_real(), (name, mem))
                sprove.remember(self.tree)
                self.assertFalse(sprove.trusted(self.tree))

    def test_a_group_writable_state_in_a_group_that_is_not_the_accounts_own_is_not(self):
        state = os.path.join(self.acct, ".claude", "foreman", "state")
        os.chmod(state, 0o775)
        acct = mock.Mock(pw_dir=self.acct, pw_name="acct", pw_gid=os.stat(state).st_gid + 1)
        with self.env(), mock.patch("pwd.getpwuid", return_value=acct), \
                mock.patch("grp.getgrgid", return_value=mock.Mock(gr_name="acct", gr_mem=[])):
            self.assertFalse(sprove._state_is_real())

    def test_a_world_writable_state_is_not_the_users_own_even_in_a_private_group(self):
        os.chmod(os.path.join(self.acct, ".claude", "foreman", "state"), 0o777)
        pw, gr = self.group("acct", [])
        with self.env(), pw, gr:
            self.assertFalse(sprove._state_is_real())

    def test_the_reason_a_state_is_not_the_users_own_is_named(self):
        state = os.path.join(self.acct, ".claude", "foreman", "state")
        with self.env():
            self.assertEqual(sprove._state_why(), "")
        with self.env(FOREMAN_STATE=self.planted):
            self.assertIn("FOREMAN_STATE", sprove._state_why())
        with self.env(), mock.patch("pwd.getpwuid", side_effect=KeyError("uid")):
            self.assertIn("account database", sprove._state_why())
        os.chmod(state, 0o770)
        with self.env():
            self.assertIn("writable by others", sprove._state_why())
        os.chmod(state, 0o700)
        with self.env(), mock.patch.object(sprove.c, "state_dir", return_value=os.path.join(self.tmp, "fallback")):
            self.assertIn("not your account's", sprove._state_why())
        os.rmdir(state)
        with self.env():
            self.assertIn("does not exist", sprove._state_why())

    def test_a_yes_that_is_not_kept_names_the_reason_not_a_blanket_blame(self):
        state = os.path.join(self.acct, ".claude", "foreman", "state")
        os.chmod(state, 0o770)
        with self.env(), mock.patch.object(sprove.sys, "stderr", new_callable=io.StringIO) as err:
            sprove.keep(self.tree)
        self.assertIn("writable by others", err.getvalue())
        self.assertNotIn("FOREMAN_STATE", err.getvalue())
        with self.env(), mock.patch.object(sprove.sys, "stderr", new_callable=io.StringIO) as err:
            self.assertIn("writable by others", sprove.words(sprove.NO_RUN))
            self.assertNotIn("FOREMAN_STATE", sprove.words(sprove.NO_RUN))

    def test_a_new_state_folder_is_made_private_under_a_group_writable_umask(self):
        """core's makedirs of the state folder: 0o700 when new; an existing folder's mode is left as it is."""
        fresh = os.path.join(self.tmp, "fresh", "state")
        old = os.umask(0o002)
        try:
            with mock.patch.dict(os.environ, {"FOREMAN_STATE": fresh}):
                with sprove.c.gate_lock("t"):
                    pass
                self.assertEqual(os.stat(fresh).st_mode & 0o777, 0o700)
                os.chmod(fresh, 0o775)
                with sprove.c.gate_lock("t"):
                    pass
                self.assertEqual(os.stat(fresh).st_mode & 0o777, 0o775)
        finally:
            os.umask(old)


class StateOverridden(ForemanTestCase):
    """T-2282: core.state_overridden(), the one test of whether an environment variable moved the state (T-5372 reuses it)."""

    def setUp(self):
        super().setUp()
        self.acct = os.path.join(self.tmp, "acct")
        self.default = os.path.join(self.acct, ".claude", "foreman")
        os.makedirs(self.default)

    def env(self, **set_):
        e = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_STATE", "FOREMAN_HOME", "SAMPO_HOME", "HOME")}
        e.update(HOME=self.acct, **set_)
        return mock.patch.dict(os.environ, e, clear=True)

    def test_none_set_is_not_an_override(self):
        with self.env():
            self.assertFalse(sprove.c.state_overridden())

    def test_foreman_state_alone_is_an_override(self):
        with self.env(FOREMAN_STATE=os.path.join(self.default, "state")):  # even the default's own path
            self.assertTrue(sprove.c.state_overridden())

    def test_sampo_home_reaches_state_overridden_through_mirror_env_as_foreman_home(self):
        """core.mirror_env moves SAMPO_HOME to FOREMAN_HOME and pops it at import, so state_overridden reads only the
        FOREMAN_ names: a SAMPO_HOME on another folder is an override, one on the default home is none."""
        for home, want in ((os.path.join(self.tmp, "elsewhere"), True), (self.default, False)):
            env = {"HOME": self.acct, "SAMPO_HOME": home}
            sprove.c.mirror_env(env)
            self.assertNotIn("SAMPO_HOME", env)
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(sprove.c.state_overridden(), want, home)

    def test_state_overridden_does_not_read_sampo_home_itself(self):
        """The SAMPO_ names never reach the environment after import (T-2766), so a branch on one would be dead."""
        with self.env(SAMPO_HOME=os.path.join(self.tmp, "elsewhere")):
            self.assertFalse(sprove.c.state_overridden())

    def test_foreman_home_is_an_override_only_when_it_differs_from_the_default_home(self):
        with self.env(FOREMAN_HOME=os.path.join(self.tmp, "elsewhere")):
            self.assertTrue(sprove.c.state_overridden())
        with self.env(FOREMAN_HOME=self.default):
            self.assertFalse(sprove.c.state_overridden())
        with self.env(FOREMAN_HOME=self.default + "/../foreman/"):  # the same folder spelled another way
            self.assertFalse(sprove.c.state_overridden())
        with self.env(FOREMAN_HOME=""):
            self.assertFalse(sprove.c.state_overridden())

    def test_the_sandbox_fallback_is_not_an_override(self):
        xdg = os.path.join(self.tmp, "xdg2")
        alt = os.path.join(xdg, "sampo")
        os.makedirs(alt, mode=0o700)
        write(alt, {sprove.c._STATE_MARKER: json.dumps({"default": os.path.join(self.default, "state")})})
        os.chmod(os.path.join(alt, sprove.c._STATE_MARKER), 0o600)
        with self.env(XDG_STATE_HOME=xdg):
            self.assertEqual(sprove.c.state_dir(), alt)  # state did move to the fallback ...
            self.assertFalse(sprove.c.state_overridden())  # ... by no variable of the state's own


class StartTreeListsTests(ForemanTestCase):
    """T-7839: the start-tree copy a red-on-start proof runs in lists the task's new test files, so a test file the
    task adds fails there by name (it was 0 test files: the red run had nothing to run). A new test file with a
    TestCase class, under tests/ or named test_*.py, is brought over; the app's own start version stays."""
    TEST = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_new(self):\n"
            "        self.assertEqual(open('app.txt').read().strip(), 'new')\n\n\n"
            "if __name__ == '__main__':\n    unittest.main()\n")

    def start(self, test_rel):
        self.fm("init")
        write(self.repo, {"app.txt": "old\n"})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True)
        self.fm("task", "new", "Add the new feature", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--focus")
        write(self.repo, {"app.txt": "new\n", test_rel: self.TEST})
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "fix"], check=True)

    def test_a_new_test_file_under_tests_fails_on_the_start_tree_and_proves(self):
        self.start("plugin/tests/test_new_feature.py")
        r = self.fm("task", "prove", "T-0001", "--run", "python3 plugin/tests/test_new_feature.py", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)

    def test_a_new_test_file_named_test_star_proves_from_the_root(self):
        self.start("test_new_feature.py")
        r = self.fm("task", "prove", "T-0001", "--run", "python3 test_new_feature.py", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)


if __name__ == "__main__":
    import unittest
    unittest.main()
