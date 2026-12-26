"""T-10730: sampo annals. The catalogue names every source and what it cannot read; the index takes each record once, holds
counts and no text, and shares a run's bytes between the files; the miners rank each area and say what moved."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import types
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts lib on sys.path)
from sampo import annals
from sampo import core as c

NOW = time.time()


def ago(days=0.0, seconds=0):
    return c.iso(NOW - days * 86400 + seconds)


def write(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode, encoding="utf-8") as f:
        f.write(text)


def lines(rows):
    return "".join(json.dumps(r) + "\n" for r in rows)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="annals-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state = os.path.join(self.tmp, "state")
        self.ledger = os.path.join(self.state, "projects", "app-1", "ledger.jsonl")
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": os.devnull}
        self.enterContext(mock.patch.dict(os.environ, self.env, clear=True))

    def event(self, kind, task=None, days=1.0, seconds=0, **data):
        return {"prev": "x", "ts": ago(days, seconds), "task": task, "event": kind, "data": data}

    def rows(self, sql, *args):
        con = annals._open(os.path.join(self.state, annals.INDEX))
        try:
            return con.execute(sql, args).fetchall()
        finally:
            con.close()

    def total(self):
        return self.rows("SELECT coalesce(sum(n), 0) FROM days")[0][0]

    def repo(self, *subjects):
        root = os.path.join(self.tmp, "repo")
        if not os.path.isdir(root):
            subprocess.run(["git", "init", "-q", root], check=True)
        for s in subjects:
            subprocess.run(["git", "-C", root, "commit", "-q", "--allow-empty", "-m", s], check=True)
        return root


class Catalogue(Base):
    def test_every_source_has_a_row_with_its_size_and_retention(self):
        write(self.ledger, "0123456789")
        write(os.path.join(self.state, "mystery", "m.bin"), "??")
        claude, cache = os.path.join(self.tmp, "claude"), os.path.join(self.tmp, "cache")
        write(os.path.join(claude, "projects", "-x", "s.jsonl"), "{}")
        write(os.path.join(claude, "settings.json"), json.dumps({"cleanupPeriodDays": 3650}))
        write(os.path.join(cache, "a"), "abc")
        rows = {r["id"]: r for r in annals.catalogue(self.state, self.repo("one", "two"), claude, cache)}
        self.assertEqual((rows["state/projects"]["files"], rows["state/projects"]["bytes"]), (1, 10))
        self.assertEqual(rows["state/mystery"]["what"], "not described yet")
        self.assertIn("3650 days", rows["transcripts"]["kept"])
        self.assertEqual((rows["ops-cache"]["bytes"], rows["git"]["commits"]), (3, 2))
        self.assertEqual([x for r in rows.values() for x in r["denied"]], [])
        self.assertIn("2 commits", annals.render_catalogue(list(rows.values())))

    def test_a_count_cut_short_is_a_lower_bound_and_no_source_is_left_out(self):
        write(self.ledger, "0123456789")
        write(os.path.join(self.state, "lanes", "l"), "22")
        got = annals.catalogue(self.state, None, os.path.join(self.tmp, "c1"), os.path.join(self.tmp, "c2"), budget=-1)
        self.assertEqual({(r["id"], r["whole"]) for r in got}, {("state/lanes", False), ("state/projects", False)})
        self.assertIn("At least", annals.render_catalogue(got))

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads every folder")
    def test_what_cannot_be_read_is_named_and_the_rest_is_counted(self):
        denied = os.path.join(self.state, "sessions")
        write(os.path.join(denied, "x"), "1")
        write(os.path.join(self.state, "lanes", "l"), "22")
        os.chmod(denied, 0)
        self.addCleanup(os.chmod, denied, 0o700)
        got = annals.catalogue(self.state, self.tmp, os.path.join(self.tmp, "c1"), os.path.join(self.tmp, "c2"))
        rows = {r["id"]: r for r in got}
        self.assertIn(denied, rows["state/sessions"]["denied"][0])
        self.assertEqual(rows["state/lanes"]["bytes"], 2)
        self.assertIsNone(rows["git"]["commits"], "not a repository")
        self.assertIn("2 cannot be read:", annals.render_catalogue(got))


class Ingest(Base):
    def test_each_record_is_counted_once_and_a_half_line_waits(self):
        write(self.ledger, lines(self.event("gate", "T-1", seconds=i, outcome="ok", usd=0.5, tokens=10, secs=2) for i in range(3)))
        got = annals.ingest(self.state)
        self.assertEqual((got["records"], got["left"]), (3, 0))
        self.assertEqual(annals.ingest(self.state)["records"], 0)
        write(self.ledger, 'not json\n[1]\n{"no": "stamp"}\n' + lines([self.event("land", "T-1", days=0.5)]) + '{"ts": "20', "a")
        self.assertEqual(annals.ingest(self.state)["records"], 1)
        self.assertEqual(self.rows("SELECT n, cost, tokens, ms FROM days WHERE kind='gate'"), [(3, 1.5, 30, 6000.0)])
        self.assertEqual(self.rows("SELECT kind, n, first, last FROM tasks WHERE task='T-1' ORDER BY kind"),
                         [("gate", 3, ago(1)[:19], ago(1, 2)[:19]), ("land", 1, ago(0.5)[:19], ago(0.5)[:19])])

    def test_a_rolled_file_counts_only_what_came_after(self):
        old = [self.event("gate", seconds=i, pad="x" * 200) for i in range(4)]
        write(self.ledger, lines(old))
        annals.ingest(self.state)
        write(self.ledger, lines(old[-1:] + [self.event("gate", seconds=60)]))  # tidy moved the older ones into an archive
        self.assertEqual(annals.ingest(self.state)["records"], 1)
        self.assertEqual(self.total(), 5)

    def test_a_month_tidy_rolls_off_the_ledger_is_not_counted_twice(self):
        month = os.path.join(os.path.dirname(self.ledger), "archive", "ledger-2026-10.jsonl")
        first, rest = [self.event("gate", days=40, seconds=i) for i in range(30)], [self.event("gate", days=20, seconds=i) for i in range(5)]
        write(month, lines(first))
        write(self.ledger, lines(rest))
        got = annals.ingest(self.state, budget=1500)
        self.assertEqual((self.rows("SELECT src FROM files"), got["left"]), ([(os.path.relpath(month, self.state),)], 2),
                         "the live ledger waits for its months")
        while annals.ingest(self.state, budget=1500)["left"]:
            pass
        self.assertEqual(self.total(), 35)
        write(month, lines(rest[:4]), "a")
        write(self.ledger, lines(rest[4:] + [self.event("gate")]))
        self.assertEqual(annals.ingest(self.state)["records"], 1)
        self.assertEqual(self.total(), 36)

    def test_a_rotated_event_log_is_the_old_part_of_the_same_source(self):  # S-B2 review: every event was counted again
        live = os.path.join(self.state, "events.jsonl")
        rolled = os.path.join(self.state, "logs", "events-20261222-030000.jsonl")

        def rows(kind, n, start):
            return lines({"ts": ago(1, start + i), "kind": kind, "tool": "Bash", "ms": 5} for i in range(n))
        write(live, rows("tool", 20, 0))
        annals.ingest(self.state)
        write(live, rows("tool", 7, 30), "a")  # logged after that pass, before the rotation
        os.makedirs(os.path.dirname(rolled))
        os.replace(live, rolled)
        write(live, rows("tool", 40, 60))  # already longer than what was read of the old one
        got = [annals.ingest(self.state, budget=600)]  # in small steps, the old part and the new one side by side
        while got[-1]["left"]:
            got.append(annals.ingest(self.state, budget=600))
        self.assertGreater(len(got), 3)
        self.assertEqual(sum(x["records"] for x in got), 47)
        self.assertEqual(self.rows("SELECT src, sum(n), sum(ms) FROM days GROUP BY src"), [("events.jsonl", 67, 335.0)])
        self.assertEqual(annals.ingest(self.state)["records"], 0)
        os.remove(rolled)  # tidy packs it later
        write(live, rows("tool", 1, 200), "a")
        self.assertEqual(annals.ingest(self.state)["records"], 1)

    def test_a_log_rotated_before_the_first_pass_is_read_whole(self):
        write(os.path.join(self.state, "logs", "events-20261201-030000.jsonl"), lines({"ts": ago(20, i), "kind": "tool"} for i in range(9)))
        write(os.path.join(self.state, "events.jsonl"), lines({"ts": ago(1, i), "kind": "tool"} for i in range(4)))
        annals.ingest(self.state)
        self.assertEqual(self.rows("SELECT src, sum(n) FROM days GROUP BY src"), [("events.jsonl", 13)])

    def test_no_row_of_a_sensitive_project_is_read_from_a_shared_log(self):  # S-B2 review
        write(os.path.join(self.state, "projects", "hush-2", "meta.json"), '{"sensitive": true}')
        write(os.path.join(self.state, "events.jsonl"), lines([
            {"ts": ago(1), "kind": "hushkind", "project": "hush-2", "session_id": "s1"},
            {"ts": ago(1, 1), "kind": "hushlater", "session_id": "s1"},
            {"ts": ago(1, 2), "kind": "open", "project": "app-1", "session_id": "s2"}, {"ts": ago(1, 3), "kind": "bare"}]))
        write(os.path.join(self.state, "spend.jsonl"), lines([{"ts": ago(1), "feature": "hushfeature", "project": "hush-2", "usd": 3}]))
        annals.ingest(self.state)
        self.assertEqual(self.rows("SELECT kind FROM days ORDER BY kind"), [("bare",), ("open",)])

    def test_a_sensitive_projects_session_is_known_in_every_pass_and_before_the_row_that_names_it(self):  # S-B2 review 2
        log, hush = os.path.join(self.state, "events.jsonl"), "hush-2"
        write(os.path.join(self.state, "projects", hush, "meta.json"), '{"sensitive": true}')
        write(os.path.join(self.state, "sessions", "marked.seen"), f"123 {hush}")
        write(os.path.join(self.state, "sessions", "open.seen"), "124 app-1")
        write(log, lines([{"ts": ago(1), "kind": "early", "session_id": "named"},
                          {"ts": ago(1, 1), "kind": "names", "project": hush, "session_id": "named"},
                          {"ts": ago(1, 2), "kind": "never", "session_id": "marked"},
                          {"ts": ago(1, 3), "kind": "fine", "session_id": "open"}]))
        annals.ingest(self.state)
        os.remove(os.path.join(self.state, "sessions", "marked.seen"))  # markers are pruned; the index still knows
        write(log, lines([{"ts": ago(0.5), "kind": "later", "session_id": "named"},
                          {"ts": ago(0.5, 1), "kind": "later", "session_id": "marked"},
                          {"ts": ago(0.5, 2), "kind": "fine", "session_id": "open"}]), "a")
        write(os.path.join(self.state, "pauses.jsonl"), lines([{"ts": ago(0.5), "event": "pause_on", "session": "named"}]))
        annals.ingest(self.state)
        self.assertEqual(self.rows("SELECT kind, sum(n) FROM days GROUP BY kind"), [("fine", 2)])
        with open(os.path.join(self.state, annals.INDEX), "rb") as f:
            self.assertNotIn(b"marked", f.read(), "a digest is kept, not the session id")

    def test_the_index_holds_no_text_a_person_or_a_command_wrote(self):
        write(os.path.join(self.state, "events.jsonl"), lines([
            {"ts": ago(1), "kind": "guard_block", "category": "system", "tool": "Bash", "target": "rm -rf secretplace", "session_id": "s"},
            {"ts": ago(1), "kind": "tool", "tool": "Bash", "ok": False}, {"ts": ago(1), "kind": "gate", "result": "each secretplace pinned"}]))
        write(os.path.join(self.state, "projects", "app-1", "steers.jsonl"), lines([
            {"at": ago(1), "session": "s", "text": "my secretplace words", "avoidable": True, "root": "R8", "model": "m"}]))
        write(os.path.join(self.state, "projects", "hush-2", "meta.json"), '{"sensitive": true}')
        write(os.path.join(self.state, "projects", "hush-2", "ledger.jsonl"), lines([self.event("hushkind")]))
        write(os.path.join(self.state, "projects", "torn-3", "meta.json"), "{")
        write(os.path.join(self.state, "projects", "torn-3", "ledger.jsonl"), lines([self.event("hushkind")]))
        annals.ingest(self.state)
        self.assertEqual(self.rows("SELECT kind, name, outcome FROM days ORDER BY kind"),
                         [("gate", "", "(text)"), ("guard_block", "system", ""), ("steer", "R8", "avoidable"), ("tool", "Bash", "fail")])
        with open(os.path.join(self.state, annals.INDEX), "rb") as f:
            self.assertNotIn(b"secretplace", f.read())

    def test_a_big_file_does_not_starve_the_others(self):  # the first try gave the whole cap to the first name every run
        write(os.path.join(self.state, "a.jsonl"), lines({"ts": ago(1, i), "kind": "big", "pad": "x" * 200} for i in range(200)))
        write(os.path.join(self.state, "z.jsonl"), lines([{"ts": ago(1), "kind": "small"}]))
        got = annals.ingest(self.state, budget=4000)
        self.assertEqual(got["left"], 1)
        self.assertEqual(self.rows("SELECT n FROM days WHERE kind='small'"), [(1,)])
        for _ in range(40):
            if not annals.ingest(self.state, budget=4000)["left"]:
                break
        self.assertEqual(self.total(), 201)

    def test_commits_are_taken_once_with_their_task_and_survive_a_rewritten_history(self):
        repo = self.repo("T-7 fix the door", "Merge it")
        os.makedirs(self.state)
        self.assertEqual(annals.ingest(self.state, repo)["commits"], 2)
        self.repo("T-8 paint it")
        self.assertEqual(annals.ingest(self.state, repo)["commits"], 1)
        self.assertEqual(annals.ingest(self.state, repo)["commits"], 0)
        subprocess.run(["git", "-C", repo, "commit", "-q", "--amend", "--allow-empty", "-m", "T-9 paint it red"], check=True)
        self.assertEqual(annals.ingest(self.state, repo)["commits"], 1)
        self.assertEqual({t for t, in self.rows("SELECT task FROM commits")}, {"T-7", None, "T-8", "T-9"})

    def test_a_damaged_index_or_one_of_another_version_is_built_again(self):
        write(self.ledger, lines([self.event("gate")]))
        path = os.path.join(self.state, annals.INDEX)
        write(path, "this is no database, but long enough to be looked at" * 40)
        self.assertEqual(annals.ingest(self.state)["records"], 1)
        with mock.patch.object(annals, "VERSION", "next"):
            self.assertEqual(annals.ingest(self.state)["records"], 1)
        self.assertEqual(annals.ingest(self.state)["records"], 1, "back again: read anew, never mixed")


class Mine(Base):
    def setUp(self):
        super().setUp()
        rows = [self.event("review_cost", "T-1", seconds=i, model="opus", usd=5) for i in range(4)]
        rows += [self.event("ran_red", seconds=i, result="red", secs=30) for i in range(3)]
        rows += [self.event("affected_test", seconds=i, test="test_door", result="red" if i % 2 else "ok") for i in range(4)]
        rows += [self.event("pilot_changes", "T-5", seconds=i) for i in range(4)] + [self.event("pilot_changes", "T-6")]
        rows += [self.event("ask_model", seconds=i, model="tiny", outcome="failed" if i < 15 else "ok") for i in range(20)]
        rows += [self.event("gate", days=annals.WINDOW_D + 3, model="opus", usd=900)]  # long ago
        write(self.ledger, lines(sorted(rows, key=lambda r: r["ts"])))
        write(os.path.join(self.state, "events.jsonl"), lines([
            {"ts": ago(1), "kind": "guard_block", "category": "state"}, {"ts": ago(1), "kind": "unknown_word", "verb": "atlas"},
            {"ts": ago(1), "kind": "hook_cpu", "event": "PostToolUse", "cpu": 7200000}]))
        write(os.path.join(self.state, "projects", "app-1", "steers.jsonl"), lines(
            {"at": ago(1, i), "avoidable": i < 2, "root": "R8", "text": "x"} for i in range(5)))
        annals.ingest(self.state)

    def first(self, got):
        out = {}
        for f in got["found"]:
            out.setdefault(f["area"], f)
        return out

    def test_every_area_names_its_worst_with_the_numbers_beside_it(self):
        got = annals.mine(self.state, now=NOW)
        by = self.first(got)
        self.assertEqual(set(by), set(annals.AREAS))
        self.assertEqual((by["cost"]["title"], by["cost"]["share"]), ("review_cost on opus", 1.0))
        self.assertIn("$20.00 in 4 records", by["cost"]["evidence"])
        self.assertEqual((by["review"]["title"], by["review"]["amount"]), ("app-1 T-5", 4.0))
        self.assertEqual(by["flaky"]["title"], "affected_test test_door")
        self.assertIn("15 of 20 answers were no use (75%)", by["models"]["evidence"])
        self.assertIn("2 of 5 messages", by["steers"]["evidence"])
        self.assertEqual((by["security"]["title"], by["use"]["title"]), ("state", "unknown_word atlas"))
        self.assertIn("2.0 CPU hours", by["cpu"]["evidence"])
        self.assertEqual([f["area"] for f in got["found"][:len(annals.AREAS)]].count("cost"), 1, "each area's first before any second")

    def test_one_task_id_in_two_projects_is_two_findings(self):  # S-B2 review: the second insert failed
        write(os.path.join(self.state, "projects", "web-2", "ledger.jsonl"), lines(self.event("pilot_changes", "T-5", seconds=i) for i in range(3)))
        annals.ingest(self.state)
        got = [f["title"] for f in annals.mine(self.state, now=NOW)["found"] if f["area"] == "review"]
        self.assertEqual(got, ["app-1 T-5", "web-2 T-5"])

    def test_a_ranking_of_a_half_read_index_says_so(self):  # S-B2 review
        self.assertEqual(annals.mine(self.state, now=NOW)["unread"], {"files": 0, "bytes": 0})
        big = lines(self.event("late", days=0.1, seconds=i % 60, pad="x" * 900) for i in range(40))
        write(self.ledger, big, "a")
        with mock.patch.object(annals, "UNREAD_MIN", 1 << 14):
            got = annals.mine(self.state, now=NOW)
        self.assertEqual(got["unread"], {"files": 1, "bytes": len(big)})
        self.assertIn("1 file(s) hold", annals.render_mined(got))
        self.assertIn("not read yet", annals.render_mined(got))
        self.assertNotIn("not read yet", annals.render_mined(annals.mine(self.state, now=NOW)), "a few new lines are no half")

    def test_the_verb_waits_for_the_timers_pass_and_prints_each_part(self):
        from sampo import cli
        p, held = types.SimpleNamespace(root=self.repo("one"), dir=self.state, slug="app-1"), []
        real = annals.ingest

        def ingest(*a):
            held.append(c.lock_held(os.path.join(self.state, annals.INDEX + ".lock")))
            return real(*a)
        said = []
        with mock.patch.object(c, "state_dir", return_value=self.state), mock.patch.object(c, "main_worktree", return_value=p.root), \
                mock.patch.object(cli, "resolve", return_value=p), mock.patch.object(cli, "out", lambda a, d, t: said.append((d, t))), \
                mock.patch.object(annals, "ingest", ingest), \
                mock.patch.dict(os.environ, {"HOME": self.tmp, "CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "claude")}):
            annals.cmd_annals(types.SimpleNamespace(ingest=True, mine=True))
            annals.cmd_annals(types.SimpleNamespace())
        self.assertEqual(held, [True], "two passes at once would count a line twice")
        self.assertEqual([sorted(d) for d, _ in said], [["ingest", "mined"], ["sources"]])
        self.assertIn("1 commits", said[0][1])
        self.assertIn("review_cost on opus", said[0][1])

    def test_the_next_run_says_what_moved(self):
        self.assertEqual({f["moved"] for f in annals.mine(self.state, now=NOW)["found"]}, {"new"})
        self.assertEqual({f["moved"] for f in annals.mine(self.state, now=NOW)["found"]}, {"same"})
        write(self.ledger, lines([self.event("review_cost", days=0.2, model="opus", usd=50)]), "a")
        annals.ingest(self.state)
        con = annals._open(os.path.join(self.state, annals.INDEX))
        con.execute("DELETE FROM days WHERE kind='guard_block'")
        con.commit()
        con.close()
        got = annals.mine(self.state, now=NOW)
        by = self.first(got)
        self.assertEqual((by["cost"]["moved"], by["cost"]["was"], by["review"]["moved"]), ("up", 20.0, "same"))
        self.assertEqual(got["gone"], [{"area": "security", "title": "state"}])
        text = annals.render_mined(got)
        self.assertIn("Gone since the last run: security state", text)
        self.assertIn("· up", text)

    def test_the_scheduled_pass_mines_after_a_change_and_not_twice(self):
        p = types.SimpleNamespace(root=self.repo("one"), dir=self.state, slug="app-1")
        with mock.patch.object(c, "state_dir", return_value=self.state), mock.patch.object(c, "main_worktree", return_value=p.root):
            self.assertIn("mined", annals.refresh(p, NOW))
            self.assertNotIn("mined", annals.refresh(p, NOW + 7200), "nothing changed")
            self.repo("two")
            self.assertNotIn("mined", annals.refresh(p, NOW + 60), "a burst of merges is one change")
            self.assertIn("mined", annals.refresh(p, NOW + 7200))
            self.assertIn("mined", annals.refresh(p, NOW + 7200 + annals.MINE_EVERY_S))
            write(self.ledger, lines(self.event("late", days=0, seconds=i, pad="x" * 99) for i in range(50)), "a")
            self.assertNotIn("mined", annals.refresh(p, NOW + 9e5, budget=500), "half the facts are not ranked")
            with c.lock_hold(os.path.join(self.state, annals.INDEX + ".lock")):
                self.assertIsNone(annals.refresh(p, NOW + 9e5))


if __name__ == "__main__":
    unittest.main()
