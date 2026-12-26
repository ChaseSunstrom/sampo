"""T-5001: custom panels backend: a def (kit kind, a JSON file or 127.0.0.1 URL or user-config command source, cadence) loads
from the project's .sampo/panels.json and the user's config panels.json, its data is checked by the panel kit and drawn to
SVG, sample data previews it, a repo-defined command is refused and named, a user-config command runs niced with a timeout."""
import http.server
import json
import os
import sys
import threading
import time
import unittest
from unittest import mock

from helpers import SampoTestCase

from sampo import custompanels as cp
from sampo import panels

kit = panels.kit()
TANKS = kit.KINDS["tanks"]["sample"]


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else json.dumps(text))
    return p


def _alive(pid):
    """True while pid runs (a zombie, dead but not yet reaped, counts as gone)."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


class NoLinksOnTheWayIn(unittest.TestCase):  # T-8740: a link in any component of the path is refused, not followed
    def test_a_link_in_a_middle_component_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "real", "dir"))
            with open(os.path.join(tmp, "real", "dir", "panel.json"), "w") as f:
                f.write("{}")
            os.symlink(os.path.join(tmp, "real"), os.path.join(tmp, "link"))
            with self.assertRaises(OSError):
                cp._open_no_links(os.path.join(tmp, "link", "dir", "panel.json"))
            fd = cp._open_no_links(os.path.join(tmp, "real", "dir", "panel.json"))
            os.close(fd)

    def test_a_readable_file_under_a_folder_with_no_read_permission_still_opens(self):  # T-8740: search permission is what a path needs
        import shutil
        import tempfile
        if os.geteuid() == 0:
            self.skipTest("root reads any folder")
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)  # registered first, so it runs last: the folder is readable again by then
        os.makedirs(os.path.join(tmp, "dir"))
        with open(os.path.join(tmp, "dir", "panel.json"), "w") as f:
            f.write("{}")
        os.chmod(os.path.join(tmp, "dir"), 0o311)  # write and search, no read: the file's own mode is what matters
        self.addCleanup(os.chmod, os.path.join(tmp, "dir"), 0o755)
        os.close(cp._open_no_links(os.path.join(tmp, "dir", "panel.json")))

    def test_a_path_that_names_no_file_is_refused_with_a_message(self):  # T-8740: the root has no last component
        with self.assertRaisesRegex(ValueError, "names no file"):
            cp._open_no_links(os.sep)


class ErrorsAndTimeouts(unittest.TestCase):  # T-14124: a url panel's default limit; T-7326: one error-line helper
    def test_a_url_panel_without_a_timeout_reads_with_url_timeout(self):
        with mock.patch.object(cp.http.client, "HTTPConnection", side_effect=RuntimeError("stop")) as conn:
            with self.assertRaises(RuntimeError):
                cp._url_data({"source": {"url": "http://127.0.0.1:9/x"}})
        self.assertEqual(conn.call_args.kwargs["timeout"], cp.URL_TIMEOUT)

    def test_a_failed_command_error_is_one_redacted_line_within_its_limit(self):  # T-7326
        stderr = "boom\n\tsecond\x1b[31m line ghp_" + "A" * 36 + " end\r"
        line = cp._line(stderr, 120)
        self.assertNotRegex(line, r"[\x00-\x1f\x7f]")
        self.assertNotIn("ghp_" + "A" * 36, line)
        self.assertLessEqual(len(line), 120)
        self.assertFalse(hasattr(cp, "_clean"))


class Base(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.cfg = os.path.join(self.tmp, "xdg-config")
        patch = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": self.cfg})
        patch.start()
        self.addCleanup(patch.stop)
        cp._cache.clear()

    def project(self, *defs):
        write(self.repo, ".sampo/panels.json", {"panels": list(defs)})

    def user(self, *defs):
        write(self.cfg, "sampo/panels.json", {"panels": list(defs)})

    def d(self, name="queue", **kw):
        return dict({"name": name, "kind": "tanks", "title": "Queue", "source": {"file": "tanks.json"}, "cadence": 30}, **kw)


class Serving:
    """A 127.0.0.1 server answering one JSON body; `hits` counts requests, `redirect` answers 302 to another place."""

    def __init__(self, body=None, redirect=None, big=0):
        self.hits, self.body, self.redirect, self.big = 0, json.dumps(body or TANKS).encode(), redirect, big
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                outer.hits += 1
                if outer.redirect:
                    self.send_response(302)
                    self.send_header("Location", outer.redirect)
                    self.end_headers()
                    return
                b = outer.body if not outer.big else b'{"x": "' + b"a" * outer.big + b'"}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}/panel"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class Defs(Base):
    def test_defs_load_from_the_project_and_the_user_config(self):
        self.project(self.d("queue"))
        self.user(self.d("disk", source={"file": "/etc/hostname"}, cadence=120))
        got = cp.load_defs(self.repo)
        self.assertEqual(got["problems"], [])
        self.assertEqual(got["refused"], [])
        by = {p["name"]: p for p in got["panels"]}
        self.assertEqual(sorted(by), ["disk", "queue"])
        self.assertEqual((by["queue"]["scope"], by["disk"]["scope"]), ("project", "user"))
        self.assertEqual(by["disk"]["cadence"], 120)
        self.assertEqual(by["queue"]["kind"], "tanks")

    def test_no_files_is_no_defs_and_no_problem(self):
        self.assertEqual(cp.load_defs(self.repo), {"panels": [], "refused": [], "problems": []})

    def test_a_bad_def_is_a_problem_naming_the_panel_and_the_field(self):
        self.project(self.d("a", kind="tankz"), self.d("b", cadence=1), self.d("c", source={"file": "x", "url": "http://127.0.0.1:1/"}),
                     self.d("Bad Name"), self.d("e", source={}), self.d("f", title=""), self.d("g", w=5), {"name": "h"})
        got = cp.load_defs(self.repo)
        self.assertEqual(got["panels"], [])
        text = "\n".join(got["problems"])
        for want in ("a.kind", "'tanks'", "b.cadence", "c.source", "Bad Name", "e.source", "f.title", "g.w", "h.kind", "h.title"):
            self.assertIn(want, text)

    def test_a_cadence_is_kept_in_range_and_defaults(self):
        self.project(self.d("a", cadence=5), self.d("b", cadence=86400))
        d = self.d("c")
        del d["cadence"]
        self.project(self.d("a", cadence=5), self.d("b", cadence=86400), d)
        got = {p["name"]: p["cadence"] for p in cp.load_defs(self.repo)["panels"]}
        self.assertEqual(got, {"a": 5, "b": 86400, "c": cp.DEFAULT_CADENCE})

    def test_a_broken_file_is_a_problem_not_a_crash(self):
        write(self.repo, ".sampo/panels.json", "{not json")
        write(self.cfg, "sampo/panels.json", json.dumps([1, 2]))
        got = cp.load_defs(self.repo)
        self.assertEqual(got["panels"], [])
        self.assertEqual(len(got["problems"]), 2)

    def test_a_name_in_both_scopes_keeps_the_users_and_says_so(self):
        self.project(self.d("queue", title="From repo"))
        self.user(self.d("queue", title="From user"))
        got = cp.load_defs(self.repo)
        self.assertEqual([(p["scope"], p["title"]) for p in got["panels"]], [("user", "From user")])
        self.assertTrue(any("queue" in p and "project" in p for p in got["problems"]), got["problems"])

    def test_a_repo_defined_command_is_refused_and_named(self):
        self.project(self.d("stats", source={"cmd": ["echo", "{}"]}), self.d("ok"))
        got = cp.load_defs(self.repo)
        self.assertEqual([p["name"] for p in got["panels"]], ["ok"])
        self.assertEqual([(r["name"], r["scope"]) for r in got["refused"]], [("stats", "project")])
        why = got["refused"][0]["why"]
        self.assertIn("stats", why)
        self.assertIn("command", why)
        self.assertIn("panels.json", why)
        d = dict(self.d("stats", source={"cmd": ["echo", "{}"]}), scope="project")
        res = cp.fetch(self.repo, d)  # a def built by hand is refused again at the run
        self.assertFalse(res["ok"])
        self.assertIn("refused", res["error"])

    def test_a_user_config_command_is_a_def(self):
        self.user(self.d("stats", source={"cmd": ["echo", "{}"]}), self.d("s2", source={"cmd": "echo '{}'"}))
        got = cp.load_defs(self.repo)
        self.assertEqual(got["refused"], [])
        self.assertEqual(sorted(p["name"] for p in got["panels"]), ["s2", "stats"])


class Sources(Base):
    def test_a_file_source_reads_json_under_the_project(self):
        write(self.repo, "tanks.json", TANKS)
        res = cp.fetch(self.repo, dict(self.d(), scope="project"))
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["data"], TANKS)

    def test_a_file_source_outside_the_project_is_refused(self):
        outside = write(self.tmp, "secret.json", TANKS)
        for src in ("../../secret.json", outside):
            res = cp.fetch(self.repo, dict(self.d(source={"file": src}), scope="project"))
            self.assertFalse(res["ok"], src)
            self.assertIn("outside", res["error"])
        os.symlink(outside, os.path.join(self.repo, "link.json"))
        res = cp.fetch(self.repo, dict(self.d(source={"file": "link.json"}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIn("outside", res["error"])

    def test_a_user_config_file_source_may_name_any_path(self):
        outside = write(self.tmp, "any.json", TANKS)
        res = cp.fetch(self.repo, dict(self.d(source={"file": outside}), scope="user"))
        self.assertTrue(res["ok"], res)

    def test_a_missing_or_broken_or_huge_file_is_an_error_not_a_crash(self):
        res = cp.fetch(self.repo, dict(self.d(source={"file": "nope.json"}), scope="project"))
        self.assertFalse(res["ok"])
        write(self.repo, "bad.json", "{oops")
        res = cp.fetch(self.repo, dict(self.d(source={"file": "bad.json"}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIn("JSON", res["error"])
        write(self.repo, "big.json", '{"x": "' + "a" * (cp.MAX_BYTES + 10) + '"}')
        res = cp.fetch(self.repo, dict(self.d(source={"file": "big.json"}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIn("bytes", res["error"])

    def test_a_url_source_on_127_0_0_1_is_fetched(self):
        s = Serving()
        self.addCleanup(s.close)
        res = cp.fetch(self.repo, dict(self.d(source={"url": s.url}), scope="project"))
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["data"], TANKS)
        self.assertEqual(s.hits, 1)

    def test_a_url_anywhere_else_is_refused_before_a_request(self):
        for url in ("http://example.com/x", "http://127.0.0.1.evil.com/x", "http://127.0.0.1@evil.com/x", "http://evil.com@127.0.0.1/x",
                    "https://127.0.0.1/x", "http://localhost:80/x", "http://[::1]/x", "http://0.0.0.0/x", "ftp://127.0.0.1/x",
                    "file:///etc/passwd", "http://127.0.0.2/x", "http://2130706433/x", "127.0.0.1:80/x"):
            with mock.patch("http.client.HTTPConnection.request", side_effect=AssertionError("requested")):
                res = cp.fetch(self.repo, dict(self.d(source={"url": url}), scope="user"))
            self.assertFalse(res["ok"], url)
            self.assertIn("127.0.0.1", res["error"], url)
        self.project(self.d(source={"url": "http://example.com/x"}))
        got = cp.load_defs(self.repo)
        self.assertEqual(got["panels"], [])
        self.assertTrue(any("127.0.0.1" in p for p in got["problems"]), got["problems"])

    def test_a_redirect_is_not_followed(self):
        other = Serving()
        self.addCleanup(other.close)
        s = Serving(redirect=other.url)
        self.addCleanup(s.close)
        res = cp.fetch(self.repo, dict(self.d(source={"url": s.url}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertEqual(other.hits, 0)

    def test_a_huge_reply_is_cut(self):
        s = Serving(big=cp.MAX_BYTES + 100)
        self.addCleanup(s.close)
        res = cp.fetch(self.repo, dict(self.d(source={"url": s.url}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIn("bytes", res["error"])

    def test_a_down_server_is_an_error_not_a_crash(self):
        s = Serving()
        url = s.url
        s.close()
        res = cp.fetch(self.repo, dict(self.d(source={"url": url}), scope="project"))
        self.assertFalse(res["ok"])

    def test_a_command_runs_niced_and_its_output_is_the_data(self):
        code = "import os, json; print(json.dumps({'nice': os.nice(0)}))"
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": [sys.executable, "-c", code]}), scope="user"))
        self.assertTrue(res["ok"], res)
        self.assertGreater(res["data"]["nice"], 0)

    def test_a_background_child_of_a_command_dies_with_it(self):
        pidfile = os.path.join(self.tmp, "bg.pid")
        code = ("import subprocess, sys; p = subprocess.Popen(['sleep', '300']); "
                f"open({pidfile!r}, 'w').write(str(p.pid)); print('{{}}')")
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": [sys.executable, "-c", code]}), scope="user"))
        self.assertTrue(res["ok"], res)
        pid = int(open(pidfile).read())
        end = time.monotonic() + 3  # the kill is sent before fetch returns; the child may need a moment to go
        while _alive(pid) and time.monotonic() < end:
            time.sleep(0.05)
        self.assertFalse(_alive(pid), "a command's background child outlived its normal exit")

    def test_a_command_runs_with_its_argv_split_as_given(self):
        self.assertEqual(cp.command_argv(["a", "b"])[-2:], ["a", "b"])
        self.assertEqual(cp.command_argv("a 'b c'")[-2:], ["a", "b c"])

    def test_a_command_past_its_timeout_is_stopped(self):
        t = time.time()
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": ["sleep", "30"]}, timeout=1), scope="user"))
        self.assertLess(time.time() - t, 15)
        self.assertFalse(res["ok"])
        self.assertIn("timed out", res["error"])

    def test_a_failing_or_noisy_command_is_an_error(self):
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": [sys.executable, "-c", "import sys; sys.exit(3)"]}), scope="user"))
        self.assertFalse(res["ok"])
        self.assertIn("3", res["error"])
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": ["definitely-not-a-program-x"]}), scope="user"))
        self.assertFalse(res["ok"])
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": [sys.executable, "-c", f"print('a' * {cp.MAX_BYTES + 50})"]}), scope="user"))
        self.assertFalse(res["ok"])
        self.assertIn("bytes", res["error"])


class Cadence(Base):
    def test_a_reply_is_kept_for_the_cadence_then_fetched_again(self):
        s = Serving()
        self.addCleanup(s.close)
        d = dict(self.d(source={"url": s.url}, cadence=30), scope="project")
        t0 = 1000.0
        self.assertFalse(cp.fetch(self.repo, d, now=t0)["cached"])
        res = cp.fetch(self.repo, d, now=t0 + 29)
        self.assertTrue(res["cached"])
        self.assertEqual(s.hits, 1)
        self.assertFalse(cp.fetch(self.repo, d, now=t0 + 31)["cached"])
        self.assertEqual(s.hits, 2)
        cp.fetch(self.repo, d, now=t0 + 32, force=True)
        self.assertEqual(s.hits, 3)

    def test_a_failure_is_kept_too_so_a_dead_source_is_not_hammered(self):
        d = dict(self.d(source={"file": "nope.json"}, cadence=30), scope="project")
        a = cp.fetch(self.repo, d, now=50.0)
        write(self.repo, "nope.json", TANKS)
        b = cp.fetch(self.repo, d, now=60.0)
        self.assertFalse(a["ok"] or b["ok"])
        self.assertTrue(b["cached"])
        self.assertTrue(cp.fetch(self.repo, d, now=90.0)["ok"])

    def test_an_edited_def_does_not_read_the_old_reply(self):
        write(self.repo, "tanks.json", TANKS)
        write(self.repo, "other.json", dict(tanks=TANKS["tanks"][:2]))
        a = cp.fetch(self.repo, dict(self.d(), scope="project"), now=1.0)
        b = cp.fetch(self.repo, dict(self.d(source={"file": "other.json"}), scope="project"), now=2.0)
        self.assertNotEqual(a["data"], b["data"])

    def test_the_cache_is_bounded(self):
        write(self.repo, "tanks.json", TANKS)
        for i in range(cp.CACHE_MAX + 20):
            cp.fetch(self.repo, dict(self.d(f"p{i}"), scope="project"), now=float(i))
        self.assertLessEqual(len(cp._cache), cp.CACHE_MAX)


class Drawing(Base):
    def test_fetched_data_is_checked_by_the_kit_and_drawn_dark_and_light(self):
        write(self.repo, "tanks.json", TANKS)
        res = cp.draw(self.repo, dict(self.d(stat="3 tanks", foot="shop"), scope="project"))
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["errors"], [])
        self.assertFalse(res["sample"])
        for scheme in ("dark", "light"):
            self.assertEqual(kit.check_svg(res["svg"][scheme]), [])
            self.assertIn("Queue", res["svg"][scheme])
            self.assertIn("queue", res["svg"][scheme], "the data's own label is drawn")
        self.assertNotEqual(res["svg"]["dark"], res["svg"]["light"])

    def test_data_the_kit_refuses_is_named_and_nothing_is_drawn(self):
        write(self.repo, "tanks.json", {"tanks": [{"label": "a", "value": "lots"}, {"label": "b", "value": 3}]})
        res = cp.draw(self.repo, dict(self.d(), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIsNone(res["svg"])
        self.assertTrue(any("data.tanks[0].value" in e for e in res["errors"]), res["errors"])

    def test_a_source_that_failed_draws_nothing_and_says_why(self):
        res = cp.draw(self.repo, dict(self.d(source={"file": "nope.json"}), scope="project"))
        self.assertFalse(res["ok"])
        self.assertIsNone(res["svg"])
        self.assertTrue(res["errors"])

    def test_markup_in_data_is_escaped(self):
        write(self.repo, "tanks.json", {"tanks": [{"label": "<script>", "value": 3}, {"label": "b&c", "value": 4}]})
        res = cp.draw(self.repo, dict(self.d(title="<b>x</b>"), scope="project"))
        self.assertTrue(res["ok"], res)
        self.assertNotIn("<script", res["svg"]["dark"])
        self.assertNotIn("<b>", res["svg"]["dark"])

    def test_a_style_changes_the_drawing(self):
        write(self.repo, "tanks.json", TANKS)
        a = cp.draw(self.repo, dict(self.d(), scope="project"), style="board")
        b = cp.draw(self.repo, dict(self.d(), scope="project"), style="paper")
        self.assertNotEqual(a["svg"]["dark"], b["svg"]["dark"])
        bad = cp.draw(self.repo, dict(self.d(), scope="project"), style="neon")
        self.assertFalse(bad["ok"])

    def test_sample_data_previews_every_kind_without_touching_the_source(self):
        s = Serving()
        s.close()  # nothing answers: a preview must not ask
        for name in kit.KINDS:
            d = dict(self.d(kind=name, source={"url": s.url}), scope="project")
            res = cp.preview(self.repo, d)
            self.assertTrue(res["ok"], (name, res))
            self.assertTrue(res["sample"])
            self.assertEqual(kit.check_svg(res["svg"]["dark"]), [], name)
            self.assertIn("sample", res["svg"]["dark"], "a preview says it is sample data")

    def test_a_preview_of_a_refused_def_still_draws_but_a_fetch_does_not(self):
        d = dict(self.d(source={"cmd": ["echo", "{}"]}), scope="project")
        self.assertTrue(cp.preview(self.repo, d)["ok"])
        res = cp.draw(self.repo, d)
        self.assertFalse(res["ok"])
        self.assertIn("refused", " ".join(res["errors"]))


class Editing(Base):
    def test_T8741_an_unavailable_lock_leaves_project_and_user_panels_intact(self):
        for user in (False, True):
            path = cp.add(self.repo, self.d("original"), user=user)
            with open(path, "rb") as f:
                before = f.read()
            with mock.patch.object(cp.c, "lock_hold", return_value=None):
                for action in ("add", "replace", "remove"):
                    with self.subTest(user=user, action=action), self.assertRaisesRegex(ValueError, "lock"):
                        if action == "remove":
                            cp.remove(self.repo, "original", user=user)
                        elif action == "replace":
                            cp.add(self.repo, self.d("original", title="Other"), user=user, replace=True)
                        else:
                            cp.add(self.repo, self.d("new"), user=user)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), before)
            cp.remove(self.repo, "original", user=user)  # retry with the lock available

    def test_add_writes_the_project_file_and_remove_takes_it_out(self):
        cp.add(self.repo, self.d("queue"))
        cp.add(self.repo, self.d("disk"))
        self.assertEqual([p["name"] for p in cp.load_defs(self.repo)["panels"]], ["queue", "disk"])
        with self.assertRaises(ValueError):
            cp.add(self.repo, self.d("queue"))
        cp.add(self.repo, self.d("queue", title="New"), replace=True)
        self.assertEqual(cp.load_defs(self.repo)["panels"][0]["title"], "New")
        cp.remove(self.repo, "queue")
        self.assertEqual([p["name"] for p in cp.load_defs(self.repo)["panels"]], ["disk"])
        with self.assertRaises(ValueError):
            cp.remove(self.repo, "queue")
        with open(os.path.join(self.repo, ".sampo", "panels.json")) as f:
            self.assertEqual(json.load(f)["panels"][0]["name"], "disk")

    def test_add_refuses_a_command_in_the_project_and_a_bad_def(self):
        with self.assertRaises(ValueError) as e:
            cp.add(self.repo, self.d("stats", source={"cmd": ["echo", "{}"]}))
        self.assertIn("stats", str(e.exception))
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".sampo", "panels.json")))
        with self.assertRaises(ValueError):
            cp.add(self.repo, self.d("x", kind="nope"))
        cp.add(self.repo, self.d("stats", source={"cmd": ["echo", "{}"]}), user=True)
        self.assertEqual(cp.load_defs(self.repo)["panels"][0]["scope"], "user")
        self.assertTrue(os.path.exists(os.path.join(self.cfg, "sampo", "panels.json")))

    def test_add_refuses_a_project_def_while_the_private_list_is_unreadable(self):  # T-9287: the repo's file is checked strictly
        from sampo import core as c
        path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write('["wombat')  # a list that exists and can't be read: not "no terms"
        try:
            with self.assertRaises(ValueError):
                cp.add(self.repo, self.d("queue"))
            self.assertFalse(os.path.exists(os.path.join(self.repo, ".sampo", "panels.json")), "no write when unreadable")
            cp.add(self.repo, self.d("queue"), user=True)  # the user's own def is not checked against the list here
            self.assertEqual(cp.load_defs(self.repo)["panels"][0]["name"], "queue")
        finally:
            os.remove(path)

    def test_add_keeps_the_defs_it_did_not_touch(self):
        self.project(self.d("a"), self.d("bad", kind="nope"))
        cp.add(self.repo, self.d("c"))
        with open(os.path.join(self.repo, ".sampo", "panels.json")) as f:
            names = [p["name"] for p in json.load(f)["panels"]]
        self.assertEqual(names, ["a", "bad", "c"], "a def that doesn't load is the person's to fix, not ours to drop")

    def test_a_user_command_is_stored_as_typed_and_other_edits_keep_it(self):  # T-8434 review: no rewrite of a value
        cmd = ["ping", "-c1", "10.0.0.5"]
        cp.add(self.repo, self.d("net", source={"cmd": cmd}), user=True)
        cp.add(self.repo, self.d("queue"), user=True)
        cp.remove(self.repo, "queue", user=True)
        with open(os.path.join(self.cfg, "sampo", "panels.json")) as f:
            self.assertEqual(json.load(f)["panels"][0]["source"], {"cmd": cmd})

    def test_a_project_panel_naming_this_machine_is_refused_not_rewritten(self):  # T-8434 review
        home = os.path.join(os.path.expanduser("~"), "proj", "data.json")
        with self.assertRaises(ValueError) as e:
            cp.add(self.repo, self.d("stat", source={"file": home}))
        self.assertIn("--user", str(e.exception))
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".sampo", "panels.json")))


class Chains(Base):
    """Quality rule (T-9983): a refusal is raised after its except block, so the error it answers (a path, a reply, a
    process's errno) is not on the refusal's __context__."""
    def refused(self, fn, *args):
        with self.assertRaises(ValueError) as e:
            fn(*args)
        self.assertIsNone(e.exception.__context__, "raised after the except block: no chain to the original error")
        return str(e.exception)

    def test_a_reply_that_is_not_json_is_refused_with_no_chain(self):
        self.assertIn("the reply is not JSON", self.refused(cp._json, b"{bad", "the reply"))

    def test_an_unreadable_file_source_is_refused_with_no_chain(self):
        d = dict(self.d(source={"file": "nope.json"}), scope="project")
        self.assertIn("nope.json", self.refused(cp._file_data, self.repo, d))

    def test_a_url_nobody_answers_is_refused_with_no_chain(self):
        d = dict(self.d(source={"url": "http://127.0.0.1:1/x"}), scope="user")
        self.assertIn("didn't answer", self.refused(cp._url_data, d))

    def test_a_command_that_cannot_start_is_refused_with_no_chain(self):
        d = dict(self.d(source={"cmd": ["echo", "{}"]}), scope="user")
        with mock.patch.object(cp.subprocess, "Popen", side_effect=OSError(2, "No such file or directory")):
            self.assertIn("can't run", self.refused(cp._cmd_data, d))

    def test_a_panel_removal_naming_no_panel_is_refused_with_no_chain(self):
        from sampo import cli
        args = cli.build_parser().parse_args(["board", "panel", "rm", "nope", "--root", self.repo])
        with self.assertRaises(cli.UsageError) as e:
            cp.cmd_board(args)
        self.assertIsNone(e.exception.__context__, "raised after the except block")
        self.assertIn("no panel 'nope'", str(e.exception))


class Cli(Base):
    def run_fm(self, *args, **kw):
        return self.fm("board", "panel", *args, env={"XDG_CONFIG_HOME": self.cfg}, **kw)

    def test_add_list_preview_rm(self):
        write(self.repo, "tanks.json", TANKS)
        self.run_fm("add", "queue", "--kind", "tanks", "--title", "Queue", "--file", "tanks.json", "--cadence", "20")
        out = self.run_fm("list").stdout
        self.assertIn("queue", out)
        self.assertIn("tanks", out)
        got = json.loads(self.run_fm("list", "--json").stdout)
        self.assertEqual(got["panels"][0]["cadence"], 20)
        self.run_fm("preview", "queue", "--out", "prev")
        for s in ("dark", "light"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, "prev", f"queue-{s}.svg")), s)
        text = self.run_fm("preview", "queue", "--sample", "--out", "prev2").stdout
        self.assertIn("sample", text)
        self.run_fm("rm", "queue")
        self.assertEqual(json.loads(self.run_fm("list", "--json").stdout)["panels"], [])

    def test_an_unreadable_private_list_refuses_preview_out_with_usage_and_writes_nothing(self):
        from sampo import core as c
        write(self.repo, "tanks.json", TANKS)
        self.run_fm("add", "queue", "--kind", "tanks", "--title", "Queue", "--file", "tanks.json")
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), {"terms": ["wombat"]})  # a JSON object: not a list
        os.makedirs(os.path.join(self.repo, "prev"))
        p = self.run_fm("preview", "queue", "--out", "prev", check=False)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("sampo board panel preview: " + c.PRIVATE_UNREADABLE, p.stderr)
        self.assertNotIn("failed:", p.stderr, "not the generic ValueError line")
        self.assertEqual(os.listdir(os.path.join(self.repo, "prev")), [], "no SVG written before the refusal")

    def test_a_readable_private_list_still_writes_dark_and_light_svgs(self):
        from sampo import core as c
        write(self.repo, "tanks.json", TANKS)
        self.run_fm("add", "queue", "--kind", "tanks", "--title", "Queue", "--file", "tanks.json")
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), ["wombat"])
        self.run_fm("preview", "queue", "--out", "prev")
        for s in ("dark", "light"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, "prev", f"queue-{s}.svg")), s)

    def test_private_words_in_network_controls_still_draw_both_screened_files(self):
        import xml.etree.ElementTree as ET
        from sampo import core as c
        self.project(self.d(kind="network", title="Cloud img"))
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), ["cloud", "img"])
        self.run_fm("preview", "queue", "--sample", "--out", "prev")
        for scheme in ("dark", "light"):
            with open(os.path.join(self.repo, "prev", f"queue-{scheme}.svg"), encoding="utf-8") as f:
                svg = f.read()
            self.assertEqual(kit.check_svg(svg), [])
            root = ET.fromstring(svg)
            self.assertEqual(root.get("role"), "img")
            text = " ".join(root.itertext()).lower()
            self.assertIn("<private>", text)
            self.assertNotIn("cloud", text)
            self.assertNotIn("img", text)

    def test_invalid_preview_data_cannot_quote_a_private_value_in_json(self):
        from sampo import core as c
        self.project(self.d())
        term = 'wombat"hidden'
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), [term])
        write(self.repo, "tanks.json", {"tanks": [{"label": "a", "value": term}, {"label": "b", "value": 3}]})
        got = self.run_fm("preview", "queue", "--out", "prev", "--json", check=False)
        self.assertEqual(got.returncode, 1)
        self.assertTrue(json.loads(got.stdout)["errors"])
        self.assertNotIn("wombat", got.stdout + got.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "prev")))

    def test_svg_redaction_preserves_both_quotes_and_an_unescaped_greater_than_inside_an_attribute(self):
        import xml.etree.ElementTree as ET
        source = """<svg xmlns="http://www.w3.org/2000/svg"><text fill='#222' aria-label = 'x > ac&quot;me'
          data-info = "say at&amp;t and o&apos;neil">at&#38;t</text></svg>"""
        self.assertEqual(cp._redact_svg(source, []), source)
        clean = cp._redact_svg(source, ['ac"me', "at&t", "o'neil", "fill", "svg"])
        root = ET.fromstring(clean)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        el = root[0]
        self.assertEqual(el.get("aria-label"), "x > <private>")
        self.assertEqual(el.get("data-info"), "say <private> and <private>")
        self.assertEqual(el.get("fill"), "#222")
        self.assertEqual(el.text, "<private>")

    def test_written_preview_redacts_before_labels_are_cut_to_fit(self):
        from sampo import core as c
        self.project(self.d(w=420))
        write(self.repo, "tanks.json", {"tanks": [{"label": label, "value": 20} for label in
                                                 ("wombatcorpx", "foo", "bar", "baz", "queue", "app")]})
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), ["wombatcorpx"])
        self.run_fm("preview", "queue", "--out", "prev")
        for scheme in ("dark", "light"):
            with open(os.path.join(self.repo, "prev", f"queue-{scheme}.svg"), encoding="utf-8") as f:
                svg = f.read()
            self.assertNotIn("wombat", svg.lower())
            self.assertEqual(kit.check_svg(svg), [])
            self.assertIn("&lt;private&gt;", svg)

    def test_a_private_word_in_the_panel_never_reaches_a_written_svg(self):
        # Each SVG is redacted at its own write (the private sink inventory reads it at the call site)
        from sampo import core as c
        write(self.repo, "tanks.json", TANKS)
        self.run_fm("add", "queue", "--kind", "tanks", "--title", "Queue wombat", "--file", "tanks.json")
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), ["wombat"])
        self.run_fm("preview", "queue", "--out", "prev")
        for s in ("dark", "light"):
            with open(os.path.join(self.repo, "prev", f"queue-{s}.svg"), encoding="utf-8") as f:
                self.assertNotIn("wombat", f.read().lower(), s)

    def test_a_redacted_preview_stays_well_formed_and_catches_escaped_and_markup_terms(self):
        # Review of c569293113: the SVG is escaped before redaction, so a term holding & never matched (at&t is written
        # at&amp;t); the <private> mark went in as a raw tag, so every redacted file was malformed XML; and a term that is
        # also a markup word (fill) rewrote attribute names. Only text and attribute values are redacted now.
        import xml.etree.ElementTree as ET
        from sampo import core as c
        terms = ["wombat", "at&t", "fill"]
        write(self.repo, "tanks.json", TANKS)
        self.run_fm("add", "queue", "--kind", "tanks", "--title", "Queue wombat at&t fill", "--file", "tanks.json")
        write(self.home, os.path.join("state", c.PRIVATE_TERMS), terms)
        got = json.loads(self.run_fm("preview", "queue", "--out", "prev", "--json").stdout)
        self.assertNotIn("svg", got, "--json after --out names the files, never the unredacted drawing")
        for t in terms:
            self.assertNotIn(t, json.dumps(got).lower())
        for s in ("dark", "light"):
            with open(os.path.join(self.repo, "prev", f"queue-{s}.svg"), encoding="utf-8") as f:
                root = ET.fromstring(f.read())  # well-formed: a raw <private> tag would not parse
            text = " ".join(root.itertext()).lower()
            values = " ".join(v.lower() for el in root.iter() for v in el.attrib.values())
            for t in terms:
                self.assertNotIn(t, text, (s, t))
                self.assertNotIn(t, values, (s, t))
            self.assertIn("<private>", text, s)
            self.assertTrue(any(el.get("fill") for el in root.iter()), "attribute names are left alone")

    def test_the_preview_refusal_carries_no_exception_chain_and_reads_the_list_once(self):  # quality rule: no raw data on a chain
        from sampo import cli, core as c
        write(self.repo, "tanks.json", TANKS)
        self.project(self.d("queue"))
        os.makedirs(os.path.join(self.repo, "prev"))
        args = cli.build_parser().parse_args(["board", "panel", "preview", "queue", "--out", "prev", "--root", self.repo])
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable(c.PRIVATE_UNREADABLE)) as pt:
            with mock.patch.object(cp, "fetch") as fetch, self.assertRaises(cli.UsageError) as e:
                cp.cmd_board(args)
            fetch.assert_not_called()
        self.assertIsNone(e.exception.__context__, "raised after the except block: no chain to the list's error")
        self.assertIsNone(e.exception.__cause__)
        self.assertEqual(str(e.exception), "sampo board panel preview: " + c.PRIVATE_UNREADABLE)
        self.assertEqual(pt.call_count, 1, "the list is read once, before any SVG is written")
        self.assertEqual(os.listdir(os.path.join(self.repo, "prev")), [])

    def test_a_c1_control_in_a_title_is_escaped_on_the_terminal(self):
        self.run_fm("add", "ctl", "--kind", "tanks", "--title", "A\u009b31mB", "--file", "tanks.json")
        out = self.run_fm("preview", "ctl", "--sample").stdout
        self.assertNotIn("\u009b", out)  # a raw C1 control is a live escape on some terminals
        self.assertIn("A\\u009b31MB", out)  # the kit upper-cases the title

    def test_a_command_is_refused_in_the_project_and_taken_with_user(self):
        p = self.run_fm("add", "stats", "--kind", "tanks", "--title", "S", "--cmd", "echo {}", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("stats", p.stdout + p.stderr)
        self.assertIn("command", p.stdout + p.stderr)
        self.run_fm("add", "stats", "--kind", "tanks", "--title", "S", "--cmd", "echo {}", "--user")
        got = json.loads(self.run_fm("list", "--json").stdout)
        self.assertEqual([(x["name"], x["scope"]) for x in got["panels"]], [("stats", "user")])

    def test_a_repo_file_that_holds_a_command_is_listed_as_refused(self):
        self.project(self.d("stats", source={"cmd": ["echo", "{}"]}))
        got = json.loads(self.run_fm("list", "--json").stdout)
        self.assertEqual(got["panels"], [])
        self.assertEqual(got["refused"][0]["name"], "stats")
        self.assertIn("stats", self.run_fm("list").stdout)
        p = self.run_fm("preview", "stats", check=False)
        self.assertNotEqual(p.returncode, 0, "a refused def has nothing to preview from its source")
        self.assertEqual(self.run_fm("preview", "stats", "--sample", check=False).returncode, 0)

    def test_one_source_only(self):
        p = self.run_fm("add", "x", "--kind", "tanks", "--title", "X", "--file", "a.json", "--url", "http://127.0.0.1:1/", check=False)
        self.assertNotEqual(p.returncode, 0)
        p = self.run_fm("add", "x", "--kind", "tanks", "--title", "X", check=False)
        self.assertNotEqual(p.returncode, 0)


class ReviewFixes(Base):
    def test_an_unhashable_kind_is_a_problem_and_the_other_defs_still_load(self):
        write(self.repo, "tanks.json", TANKS)
        self.project(self.d("a", kind=[]), self.d("b", kind={}), self.d("ok"))
        got = cp.load_defs(self.repo)
        self.assertEqual([p["name"] for p in got["panels"]], ["ok"])
        self.assertTrue(any("kind" in x for x in got["problems"]), got["problems"])

    def test_a_refused_def_with_a_bad_kind_is_not_drawn_by_sample_preview(self):
        self.project(self.d("x", kind=[], source={"cmd": ["echo", "{}"]}))
        p = self.fm("board", "panel", "preview", "x", "--sample", env={"XDG_CONFIG_HOME": self.cfg}, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("Traceback", p.stdout + p.stderr)

    def test_control_characters_never_reach_the_terminal(self):
        esc = "\x1b[31mRED"
        self.project(self.d("a", source={"file": "x" + esc}), dict(self.d("b"), **{"f" + esc: 1}))
        got = cp.load_defs(self.repo)
        self.assertEqual(got["panels"], [])
        out = self.fm("board", "panel", "list", env={"XDG_CONFIG_HOME": self.cfg}).stdout
        self.assertNotIn("\x1b", out)
        self.assertIn("RED", out)

    def test_a_cmd_def_cleaned_for_sample_with_a_bad_name_is_refused(self):
        self.project(dict(self.d("Bad Name!", source={"cmd": ["echo", "{}"]})))
        p = self.fm("board", "panel", "preview", "Bad Name!", "--sample", env={"XDG_CONFIG_HOME": self.cfg}, check=False)
        self.assertNotEqual(p.returncode, 0)

    def trickle(self, head=False):
        """A server that answers 200 and then sends one byte every 0.2 s for 8 s (in the headers with head=True)."""
        stop = threading.Event()

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                try:
                    if head:
                        self.wfile.write(b"HTTP/1.0 200 OK\r\nX-A: ")
                    else:
                        self.send_response(200)
                        self.end_headers()
                    for _ in range(40):
                        if stop.wait(0.2):
                            return
                        self.wfile.write(b" ")
                        self.wfile.flush()
                except OSError:
                    pass

            def log_message(self, *a):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        def done():
            stop.set()
            srv.shutdown()
            srv.server_close()
        self.addCleanup(done)
        return f"http://127.0.0.1:{srv.server_address[1]}/panel"

    def test_a_url_trickling_bytes_is_cut_at_the_timeout_in_the_body_and_in_the_headers(self):
        for head in (False, True):
            url = self.trickle(head)
            t = time.monotonic()
            res = cp.fetch(self.repo, dict(self.d(source={"url": url}, timeout=1), scope="user"), force=True)
            took = time.monotonic() - t
            self.assertFalse(res["ok"], (head, res))
            self.assertLess(took, 3.5, (head, took))

    def test_a_fifo_for_a_defs_file_is_a_problem_not_a_hang(self):
        p = os.path.join(self.cfg, "sampo", "panels.json")
        os.makedirs(os.path.dirname(p))
        os.mkfifo(p)

        def free():  # a reader a failing run left blocked in open
            try:
                os.close(os.open(p, os.O_RDWR))
            except OSError:
                pass
        self.addCleanup(free)
        out = []
        t = threading.Thread(target=lambda: out.append(cp.load_defs(self.repo)), daemon=True)
        t.start()
        t.join(3)
        self.assertFalse(t.is_alive(), "load_defs blocked on a FIFO")
        self.assertTrue(any("regular file" in x for x in out[0]["problems"]), out)

    def test_a_command_flooding_stderr_is_stopped_and_a_failed_temp_file_is_an_error(self):
        code = "import sys\nwhile True: sys.stderr.write('e' * 65536)"
        t = time.monotonic()
        res = cp.fetch(self.repo, dict(self.d(source={"cmd": [sys.executable, "-c", code]}, timeout=8), scope="user"))
        self.assertFalse(res["ok"])
        self.assertIn("bytes", res["error"])
        self.assertLess(time.monotonic() - t, 6)
        with mock.patch("tempfile.TemporaryFile", side_effect=OSError(28, "No space left on device")):
            res = cp.fetch(self.repo, dict(self.d("other", source={"cmd": ["date"]}), scope="user"))
        self.assertFalse(res["ok"])
        self.assertIn("No space", res["error"])

    def test_two_callers_on_a_slow_source_read_it_once(self):
        d = dict(self.d(source={"cmd": ["x"]}), scope="user")
        calls, gate = [], threading.Event()

        def slow(root, dd):
            calls.append(1)
            gate.wait(2)
            return {"ok": True, "data": {}, "error": ""}

        out = []
        with mock.patch.object(cp, "_read", slow):
            ts = [threading.Thread(target=lambda: out.append(cp.fetch(self.repo, d))) for _ in range(2)]
            for t in ts:
                t.start()
            time.sleep(0.3)
            gate.set()
            for t in ts:
                t.join(5)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(out), 2)


if __name__ == "__main__":
    unittest.main()
