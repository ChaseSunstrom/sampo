"""T-15235: sampo sealed. A scripted model changes a sealed copy of a project; what it leaves is one commit on a new branch, and
nothing of the user's checkout, index or hooks is touched. The loop itself is tested in test_smith_repo.py."""
import glob
import http.server
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest
from unittest import mock

from test_code import CodeCase, call  # first: it puts plugin/lib on the path
from helpers import busy_factor
from sampo import models as sealed_models, sealed


def git(folder, *args, **kw):
    return subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@t", *args], capture_output=True, text=True, check=True, **kw).stdout


@unittest.skipUnless(shutil.which("bwrap"), "needs bwrap")
class Sealed(CodeCase):
    def setUp(self):
        super().setUp()
        with tempfile.TemporaryDirectory() as folder:
            if "[exit 0]" not in sealed.jail(folder, "true"):
                self.skipTest("no sandbox can start here")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "all of it")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()

    def sealed(self, *script, **kw):
        fake = self.serve("openai", *script, name="small")
        got = self.fm("sealed", "make calc.add add", "--model", "small", "--json", timeout=120, **kw)
        return json.loads(got.stdout), fake

    def test_the_change_is_one_commit_on_a_new_branch_and_nothing_else_moves(self):
        marker, hooks = os.path.join(self.tmp, "hook-ran"), os.path.join(self.repo, git(self.repo, "rev-parse", "--git-path", "hooks").strip())
        os.makedirs(hooks, exist_ok=True)
        for hook in ("post-checkout", "post-commit", "pre-commit"):
            Path(hooks, hook).write_text(f"#!/bin/sh\ntouch {marker}\n")
            os.chmod(os.path.join(hooks, hook), 0o755)
        Path(self.repo, "mine.txt").write_text("not committed\n")
        git(self.repo, "add", "mine.txt")
        before = git(self.repo, "status", "--porcelain"), git(self.repo, "symbolic-ref", "HEAD")
        row, fake = self.sealed(
            call("bash", command="ls; ls /home /root; cat mine.txt; git config core.hooksPath /repo/h; git config diff.external /repo/h/x"),
            call("write", path="calc.py", content="def add(a, b):\n    return a + b\n"),
            call("write", path="new/data.bin", content="a\u0000b\n"),
            {"text": "DONE"}, {"text": "NOTHING"})
        self.assertEqual((row["ended"], row["base"], row["calls"]), ("done", self.base, 5))
        self.assertEqual(git(self.repo, "rev-parse", row["branch"] + "^").strip(), self.base)
        self.assertEqual(git(self.repo, "diff", "--name-only", self.base, row["branch"]).split(), ["calc.py", "new/data.bin"])
        self.assertIn("return a + b", git(self.repo, "show", row["branch"] + ":calc.py"))
        self.assertIn("make calc.add add\n\nMade by small", git(self.repo, "log", "-1", "--format=%B", row["branch"]))
        self.assertEqual((git(self.repo, "status", "--porcelain"), git(self.repo, "symbolic-ref", "HEAD")), before)
        self.assertFalse(os.path.exists(marker))
        shown = fake.said(1)
        self.assertIn("calc.py", shown)
        self.assertIn("mine.txt: No such file", shown)  # only what is committed
        self.assertNotIn(self.home, shown)
        rooms = glob.glob(os.path.join(self.home, "**", "sealed", row["id"]), recursive=True)
        self.assertEqual(sorted(os.listdir(rooms[0])), ["events.jsonl", "run.json"])  # the copies are gone

    def test_no_change_leaves_no_branch(self):
        row, _ = self.sealed({"text": "DONE"}, {"text": "NOTHING"}, check=False)
        self.assertNotIn("branch", row)
        self.assertEqual(git(self.repo, "branch", "--list", "sealed/*"), "")

    def test_what_was_done_before_the_model_failed_is_kept(self):
        row, _ = self.sealed(call("write", path="calc.py", content="def add(a, b):\n    return a + b\n"))
        self.assertTrue(row["ended"].startswith("error"), row["ended"])
        self.assertIn("return a + b", git(self.repo, "show", row["branch"] + ":calc.py"))

    def test_a_sensitive_project_never_goes_to_another_machine(self):
        path = os.path.join(self.home, "models.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"profiles": {"far": {"base_url": "https://models.example/v1", "model": "m", "kind": "openai", "own": True}}}, f)
        self.fm("sensitive", "on")
        got = self.fm("sealed", "make calc.add add", "--model", "far", check=False)
        self.assertNotEqual(got.returncode, 0)
        self.assertIn("may not go there", got.stdout + got.stderr)
        self.assertEqual(glob.glob(os.path.join(self.home, "**", "sealed"), recursive=True), [])  # no copy was made

    def test_a_change_no_branch_can_hold_is_kept_as_a_patch_and_recorded(self):
        git(self.repo, "branch", "sealed")  # a branch of that name leaves no room for sealed/ID
        row, _ = self.sealed(call("write", path="calc.py", content="def add(a, b):\n    return a + b\n"), {"text": "DONE"}, {"text": "NOTHING"}, check=False)
        self.assertNotIn("branch", row)
        patch = row["lost"].rpartition("its patch: ")[2]
        self.assertIn("+    return a + b", Path(patch).read_text())
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(patch), "run.json")))

    def test_a_command_that_fills_the_disk_is_stopped(self):
        with tempfile.TemporaryDirectory() as work, mock.patch.object(sealed, "DISK_FREE", 1 << 60):
            began = time.monotonic()
            self.assertIn("of disk are free", sealed.jail(work, "sleep 60"))
        with tempfile.TemporaryDirectory() as work, mock.patch.object(sealed, "MEMORY_FREE", 1 << 50):
            self.assertIn("of memory are free", sealed.jail(work, "sleep 60"))
            self.assertLess(time.monotonic() - began, 30)

    def test_an_answer_that_is_a_link_or_a_pipe_is_not_read(self):
        with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as tmp:
            for make in (lambda p: os.symlink("/etc/hostname", p), os.mkfifo):
                make(os.path.join(tmp, "answer.patch"))
                with self.assertRaises((OSError, RuntimeError)):
                    data = sealed.patch_of(work, tmp, "HEAD", lambda work, command, tmp: "[exit 0]")
                    raise RuntimeError("read nothing") if not data else AssertionError(data)
                os.unlink(os.path.join(tmp, "answer.patch"))


class MayLeave(unittest.TestCase):
    def test_every_project_in_the_copied_repository_counts_and_an_unknown_one_stays(self):
        class Project:
            def __init__(self, root, sensitive=False):
                self.root, self.sensitive = root, sensitive
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        r = os.path.realpath(folder.name)
        for checkout in ("a", "main"):
            os.makedirs(os.path.join(r, checkout, ".git"))
        os.makedirs(os.path.join(r, "kept.git"))  # the git folder of a main checkout that is somewhere else, or a bare one
        top, part, other = Project(r + "/a"), Project(r + "/a/part"), Project(r + "/ab", True)
        here, main = Project(r + "/a/x", True), Project(r + "/main/x", True)
        a = f"worktree {r}/a\0HEAD 1\0\0"
        listed, kept = f"worktree {r}/main\0HEAD 1\0\0{a}", f"worktree {r}/kept.git\0"
        for known, owner, trees, damaged, want in (
                ([top, part], top, f"{kept}HEAD 1\0\0", set(), False), ([top, part], top, f"{kept}HEAD 1\0\0{a}", set(), False),
                ([top, part], top, f"{kept}bare\0\0{a}", set(), True), ([top, part], top, f"worktree {r}/gone\0HEAD 1\0\0{a}", set(), True),
                ([top, part, main], top, f"worktree {r}/main\0bare\0\0{a}", set(), False), ([top, part, other], top, listed, set(), True), ([top, part, here], top, listed, set(), False),
                ([top, part, main], top, listed, set(), False), ([part], None, listed, set(), False),
                ([top, part], top, "", set(), False), ([top, part], top, listed, {"broken"}, False)):
            with mock.patch("sampo.core.find_project", return_value=owner), mock.patch("sampo.core.all_projects", return_value=[(q, {}) for q in known]), \
                    mock.patch("sampo.core._git", return_value=trees), mock.patch("sampo.core.unreadable_slugs", return_value=damaged), \
                    mock.patch("sampo.models.may_leave", side_effect=lambda q: not q.sensitive):
                self.assertEqual(sealed.may_leave(part, r + "/a"), want, trees)


class Circles(unittest.TestCase):
    def talk(self, steps, act):
        shown, heat = [], []

        def ask(messages, seconds, temperature=0, **options):
            shown.append([m["content"] for m in messages])
            heat.append(round(temperature, 1))
            step = steps(len(shown))
            return dict(reply="" if step else "ok", calls=[dict(name=n, arguments=a) for n, a in step], input_tokens=1, output_tokens=1)
        got = sealed.talk([dict(role="system", content="s"), dict(role="user", content="u")], None, ask, lambda row: None, time.monotonic() + 600 * busy_factor(),
                          time.monotonic, 12, "t", 1, act=act)
        return got, shown, heat

    def test_a_model_that_repeats_itself_loses_the_repeats_and_gets_more_variety(self):
        def steps(n):
            return [("find", "{}"), ("none", "{}")] if n < 6 else [("find", '{"x": 1}')] if n == 6 else []
        got, shown, heat = self.talk(steps, lambda tree, call: "nothing " + call["arguments"])
        self.assertEqual(got, dict(reply="ok"))
        self.assertEqual([len(x) for x in shown], [2, 5, 8, 6, 9, 7, 9])  # the first answer stays, each pair of repeats goes
        self.assertEqual(heat, [0.2, 0.2, 0.2, 0.5, 0.5, 0.8, 0.2])
        self.assertIn("made the same call 3 times", shown[3][-1])
        self.assertIn("made the same call 5 times", shown[5][-1])

    def test_a_text_with_tool_call_tags_is_explained_and_can_be_written(self):
        cut = '{"path": "a.py", "content": "T = \\"<tool_call>\\n'  # as the server sent it: the text ends at the tag
        whole = json.dumps(dict(path="a.py", content='T = "<@tool_call>\n<@function=x>\n<@/function><@/tool_call>"; m = "a<@b"'))
        did = []
        got, shown, _ = self.talk(lambda n: [("write", cut), ("x", "{}"), ("x", "{}")] if n == 1 else [("write", whole)] if n == 2 else [],
                                  lambda tree, call: did.append(json.loads(call["arguments"])["content"]) or "Written")
        self.assertEqual(got, dict(reply="ok"))
        self.assertEqual(did, ['T = "<tool_call>\n<function=x>\n</function></tool_call>"; m = "a<@b"'])
        self.assertEqual(len(shown[1]), 4)  # the calls nobody made are not answered
        self.assertIn("the tag <tool_call>", shown[1][-1])

    def test_the_same_call_with_another_answer_is_no_circle(self):
        many = iter(range(99))
        got, shown, heat = self.talk(lambda n: [("bash", "{}")] if n < 9 else [], lambda tree, call: f"{next(many)} tests failed\n[exit 1]")
        self.assertEqual((got, set(heat), len(shown[-1])), (dict(reply="ok"), {0.2}, 18))


@unittest.skipUnless(shutil.which("bwrap") and sealed.browser(), "needs bwrap and a headless browser")
class Look(unittest.TestCase):
    PAGE = ("<!doctype html><title>t</title><style>body{margin:0;background:#fff;font:20px sans-serif}#cut{width:60px;overflow:hidden;white-space:nowrap}"
            "#pale{color:#ddd}#a,#b{position:absolute;top:200px;left:10px}#wide{width:2000px;height:4px}</style><p id=cut>much too long for its box</p>"
            "<p id=pale>hardly there</p><p id=a>over one</p><p id=b>another</p><div id=wide></div><script>missing()</script>")

    def test_the_model_sees_the_page_and_what_is_wrong_with_it(self):
        shown = []

        def ask(messages, seconds, **options):
            shown.append(messages[-1])
            steps = [[dict(name="write", arguments=json.dumps(dict(path="p.html", content=self.PAGE))), dict(name="look", arguments='{"path": "/repo/p.html", "width": "600"}')],
                     [dict(name="look", arguments='{"path": "../p.html"}'), dict(name="look", arguments='{"path": "none.html"}')]]
            return dict(reply="ok" if len(shown) > 2 else "", calls=steps[len(shown) - 1] if len(shown) < 3 else [], input_tokens=1, output_tokens=1)
        with tempfile.TemporaryDirectory() as folder:
            messages = [dict(role="system", content="s"), dict(role="user", content="u")]
            sealed.talk(messages, sealed.Folder(folder), ask, lambda row: None, time.monotonic() + 600 * busy_factor(), time.monotonic, 5, "t", 1, tools=[*sealed.TOOLS, sealed.LOOK])
        self.assertTrue(shown[1]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,iVBOR"))
        note = next(m["content"] for m in messages if m["role"] == "tool" and "Drawn at" in m["content"])
        for want in ("Drawn at 600x800, 1 s", "missing is not defined", "2000 px wide on a 600 px screen", "text is cut off: <p#cut>", "contrast 1.4 to 1: <p#pale>",
                     'text overlaps \"another\": <p#a>'):
            self.assertIn(want, note)
        self.assertEqual(sum("There is no file" in str(m["content"]) for m in messages), 2)

    def test_a_page_reads_nothing_of_this_machine(self):
        asked = []

        class Here(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                asked.append(self.path)
                self.send_response(200)
                self.end_headers()

            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Here)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as outside:
            Path(outside, "secret.js").write_text("1")
            Path(folder, "yes.js").write_text("1")
            url = f"http://127.0.0.1:{server.server_port}/"
            sources = {"own": "yes.js", "secret": Path(outside, "secret.js").as_uri(), "real-path": Path(folder, "yes.js").as_uri(),
                       "hostname": "file:///etc/hostname", "machine-id": "file:///etc/machine-id", "server": url + "x.js"}
            # the page says what it could load; its own file, which it must get, shows that it can tell
            Path(folder, "p.html").write_text(
                "<!doctype html><title>t</title><script>var got=[]</script>" +
                "".join(f"<script src='{src}' onload=\"got.push('{name}')\"></script>" for name, src in sources.items()) +
                f"<script>addEventListener('load',()=>fetch('{url}',{{mode:'no-cors'}}).then(()=>got.push('fetch'),()=>0)"
                ".finally(()=>console.log('Error report: loaded '+got.join(' ')+' end')))</script>")
            png, note = sealed.look(folder, "p.html")
            self.assertTrue(png.startswith(b"\x89PNG"))
            self.assertIn("report: loaded own end", note)
            self.assertEqual((asked, sorted(os.listdir(folder))), ([], ["p.html", "yes.js"]))


@unittest.skipUnless(shutil.which("bwrap"), "needs bwrap")
class Jail(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = folder.name
        if "[exit 0]" not in sealed.jail(self.work, "true"):
            self.skipTest("no sandbox can start here")

    def test_no_process_in_the_jail_shows_the_environment_it_was_started_from(self):  # the sandbox's own first process kept it: keys and all
        with mock.patch.dict(os.environ, {"JAIL_TEST_MARK": "zebra-in-the-parent"}):
            out = sealed.jail(self.work, "ls /proc | grep -c '^1$'; cat /proc/[0-9]*/environ | tr '\\0' '\\n'")
        # assertTrue, not assertIn: a failure must not print the environment it found
        self.assertTrue(out.startswith("1\n"), "there is a first process to ask")
        self.assertTrue("HOME=/tmp/home" in out, "the command's own environment is read")
        self.assertFalse("zebra-in-the-parent" in out, "a process in the jail shows the environment Sampo runs in")

    def test_the_jail_names_neither_this_machine_nor_who_runs_it(self):
        out = sealed.jail(self.work, "cat /etc/passwd /etc/hosts /etc/hostname 2>/dev/null; uname -n").rpartition("\n[exit")[0]
        words = {x.casefold() for x in re.findall(r"[\w.-]+", out)}
        me, host = pwd.getpwuid(os.getuid()), socket.gethostname()
        mine = {host, host.split(".")[0], me.pw_name, me.pw_gecos.split(",")[0]} - {"", "localhost", "sandbox"}
        self.assertFalse([x for x in mine if x.casefold() in words or " " in x and x in out], "the jail shows a name of this machine or of who runs it")
        self.assertIn("sandbox", words)

    def test_what_the_callers_use_is_still_there(self):
        out = sealed.jail(self.work, "git init -q && echo a > a && git add a && git -c user.name=a -c user.email=a@example.com commit -qm x && python3 -c 'import os,pwd,socket,ssl; "
                          "ssl.create_default_context(); print(pwd.getpwuid(os.getuid()).pw_dir, socket.gethostbyname(\"localhost\"))' && id -gn")
        self.assertRegex(out, r"^\S+ 127\.0\.0\.1\n\S+\n\n\[exit 0\]$")


class Streamed(unittest.TestCase):
    def whole(self, *lines, rest=b"", timeout=60):
        import io
        from sampo import models
        return json.loads(models._whole(io.BytesIO(b"".join(x if x.endswith(b"\n") else x + b"\n" for x in lines) + rest), timeout))

    def test_a_streamed_answer_is_put_together_as_one(self):
        def part(finish=None, **delta):
            return b"data: " + json.dumps({"model": "m", "choices": [{"delta": delta, "finish_reason": finish}]}).encode()
        got = self.whole(b": ping", part(role="assistant", reasoning="think "), part(reasoning="more", content="Hel"), part(content="lo"),
                         part(tool_calls=[{"index": 0, "id": "a", "function": {"name": "bash", "arguments": '{"com'}}]),
                         part(tool_calls=[{"index": 0, "function": {"arguments": 'mand": "ls"}'}}]), part("tool_calls"),
                         b'data: {"choices": [], "usage": {"prompt_tokens": 7, "completion_tokens": 3}}', b"data: [DONE]")
        message = got["choices"][0]["message"]
        self.assertEqual((message["content"], message["reasoning"], got["usage"]["completion_tokens"], got["choices"][0]["finish_reason"]),
                         ("Hello", "think more", 3, "tool_calls"))
        self.assertEqual(message["tool_calls"], [{"id": "a", "type": "function", "function": {"name": "bash", "arguments": '{"command": "ls"}'}}])
        with self.assertRaises(ConnectionError):
            self.whole(part(content="cut"))
        with self.assertRaises(TimeoutError):
            self.whole(part(content="late"), timeout=-1)

    def test_a_server_that_does_not_stream_and_an_error_are_read_as_they_are(self):
        self.assertEqual(self.whole(b'{"choices":', b"[]}"), {"choices": []})
        self.assertEqual(self.whole(b'data: {"error": {"message": "full"}}'), {"error": {"message": "full"}})


class Patience(unittest.TestCase):
    def test_a_server_that_is_away_for_minutes_costs_no_run_and_one_that_stays_away_ends_it(self):
        from unittest.mock import patch
        clock, answer = [0.0], dict(text="here", tool_calls=[], usage={"in": 1, "out": 1})
        profile = dict(name="ours", url="https://ours.example/v1", model="m")
        for fails, room, want in ((4, 1500, "here"), (9, 1500, None), (4, 100, None)):
            clock[0], asked = 0.0, []

            def complete(*args, **kw):
                asked.append(clock[0])
                if len(asked) <= fails:
                    raise sealed_models.ModelError("the answer stopped before its end")
                return answer
            with patch.object(sealed_models, "complete", complete), patch.object(sealed.time, "monotonic", lambda: clock[0]), \
                    patch.object(sealed.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s)):
                ask = sealed.asker(profile)
                if want:
                    self.assertEqual(ask([], room)["reply"], want)
                    self.assertGreater(clock[0], 200)
                else:
                    with self.assertRaises((sealed_models.ModelError, TimeoutError)):
                        ask([], room)
                    self.assertLessEqual(clock[0], room)

    def test_a_request_the_server_refuses_is_not_sent_again(self):
        from unittest.mock import patch
        slept = []
        for status, times in ((400, 1), (401, 1), (503, 6)):
            with patch.object(sealed_models, "complete", side_effect=sealed_models.ModelError("no", status=status)) as asked, \
                    patch.object(sealed.time, "sleep", slept.append), self.assertRaises(sealed_models.ModelError):
                sealed.asker(dict(name="ours", url="https://ours.example/v1", model="m"))([], 1500)
            self.assertEqual(asked.call_count, times, status)
        self.assertEqual(slept, [5, 20, 60, 120, 240])


class Pictures(unittest.TestCase):
    def test_only_the_newest_pictures_stay_and_one_counts_as_its_tokens(self):
        from sampo import models
        picture = [dict(type="text", text="p"), dict(type="image_url", image_url=dict(url="data:" + "x" * 400_000))]
        self.assertLess(models.prompt_tokens([dict(role="user", content=picture)]), 3000)
        kept = sealed.trim([dict(role="user", content=list(picture)) for _ in range(5)])
        self.assertEqual([isinstance(m["content"], list) for m in kept], [False, False, True, True, True])


class Records(unittest.TestCase):
    def test_old_records_go_and_a_running_one_stays(self):
        with tempfile.TemporaryDirectory() as folder:
            place, old = Path(folder), time.time() - 3 * 86400
            for n in range(4):
                (place / str(n) / "repo").mkdir(parents=True)
                (place / str(n) / "events.jsonl").write_text("")
                if n < 3:
                    os.utime(place / str(n) / "events.jsonl", (old, old))
            sealed.sweep(place, keep=2)
            self.assertEqual({x.name: (x / "repo").exists() for x in place.iterdir()}, {"2": False, "3": True})

    def test_a_call_that_can_not_be_done_is_told_to_the_model(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "README.md").write_text("x\n")
            tree = sealed.Folder(folder)
            for name, given in (("look", dict(path="README.md", width="inf")), ("write", dict(path="README.md/x", content="a")),
                                ("write", dict(path="n" * 300, content="a")), ("write", dict(path="deep.py", content="-" * 200_000 + "1"))):
                said = sealed.use(tree, dict(name=name, arguments=json.dumps(given)))
                self.assertRegex(said, "Not |could not", given["path"][:20])

    def test_a_folder_that_is_too_big_or_closed_is_no_trouble(self):
        with tempfile.TemporaryDirectory() as place:
            work, copy = Path(place, "work"), Path(place, "copy")
            (work / "shut" / "in").mkdir(parents=True)
            (work / "shut" / "in" / "a").write_text("kept")
            (work / "shut" / "in" / "a").chmod(0)
            (work / "shut").chmod(0)
            sealed.copy_tree(work, copy)
            self.assertEqual((copy / "shut" / "in" / "a").read_text(), "kept")
            (work / "shut").chmod(0)
            sealed.discard(work)
            self.assertFalse(work.exists())
            with open(copy / "sparse", "wb") as f:
                f.truncate(256 << 20)
            for n in range(17):
                os.link(copy / "sparse", copy / f"again{n}")
            with self.assertRaisesRegex(RuntimeError, "over 4 GB"):
                sealed.copy_tree(copy, work)
            self.assertFalse(work.exists())

    def test_a_pipe_is_no_file_to_edit(self):
        with tempfile.TemporaryDirectory() as folder:
            os.mkfifo(os.path.join(folder, "pipe"))
            self.assertIn("not a file", sealed.change(sealed.Folder(folder), "pipe", content="x"))


if __name__ == "__main__":
    unittest.main()
