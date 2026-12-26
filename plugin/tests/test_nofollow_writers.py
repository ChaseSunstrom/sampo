"""T-9872: Sampo's writers that open a predictable temp name with O_CREAT|O_TRUNC follow no link planted there: a
same-uid process that put a link at control/pin.<pid>.tmp redirected the pin's JSON into the link's target (~/.bashrc,
say). Each such os.open carries O_NOFOLLOW (as selfgate's writer does), so the open fails on a link and the target is
untouched. T-5809: lane rm's ANDON note copy stops at its cap even when the file grows after its size was checked."""
# map-links: plugin/lib/sampo/control.py plugin/lib/sampo/lanes.py
import ast
import functools
import io
import os
import re
import tempfile
import textwrap
import time
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)

from sampo import control
from sampo import core as c
from sampo import lanes

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")


class OpenRegular(unittest.TestCase):
    def test_a_link_a_pipe_and_a_folder_are_refused_at_once_and_a_file_opens(self):  # T-11146: the readers' shared open
        with tempfile.TemporaryDirectory() as d:
            real, link, pipe = (os.path.join(d, n) for n in ("real", "link", "pipe"))
            with open(real, "w") as f:
                f.write("text")
            os.symlink(real, link)
            os.mkfifo(pipe)
            for path in (link, pipe, d, "/dev/zero"):
                with self.subTest(path=path), self.assertRaises(OSError) as e:
                    c.open_regular(path)
                self.assertTrue(e.exception.strerror)
            with c.open_regular(real) as f:
                self.assertEqual(f.read(), b"text")


class PinTmpLink(unittest.TestCase):
    def test_a_link_at_the_pins_tmp_name_is_unlinked_and_its_target_untouched(self):
        """T-8415: a stale temp file is removed first, and unlink never follows the link; O_EXCL makes the new one."""
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "bashrc")
            with open(target, "w") as f:
                f.write("original\n")
            os.makedirs(os.path.join(d, "control"))
            os.symlink(target, os.path.join(d, "control", f"pin.{os.getpid()}.tmp"))
            control._write_pin(d, {"pinned": True})
            with open(target) as f:
                self.assertEqual(f.read(), "original\n")
            pin = os.path.join(d, "control", "pin")
            self.assertFalse(os.path.islink(pin))
            with open(pin) as f:
                self.assertIn('"pinned": true', f.read())

    def test_the_pin_still_writes_with_no_link_there(self):
        with tempfile.TemporaryDirectory() as d:
            control._write_pin(d, {"pinned": True})
            with open(os.path.join(d, "control", "pin")) as f:
                self.assertIn('"pinned": true', f.read())


def _flag_names(node):
    """The flag names an os.open's flags argument reads: os.O_X, a bare O_X, and getattr(os, "O_X", 0)."""
    return {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)} | \
        {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | \
        {n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def _guessable(node):
    """Whether a path expression names a file by this process's pid or a fixed temp ending: a name to plant a link at."""
    return any((isinstance(n, ast.Attribute) and n.attr == "getpid")
               or (isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.endswith((".tmp", ".rollback")))
               for n in ast.walk(node))


_WRITE_OPEN = re.compile(r"""(?<![\w.])open\(.*["'][wa]b?\+?b?["']""")


def _function_at(lines, at):
    """(first line index, text) of the innermost def around line `at`, dedented; None at module level."""
    indent = lambda ln: len(ln) - len(ln.lstrip())
    top, deep = at, indent(lines[at])
    while top >= 0 and not (re.match(r"\s*(?:async )?def ", lines[top]) and indent(lines[top]) < deep):
        top -= 1
    if top < 0:
        return None
    end = at + 1
    while end < len(lines) and (not lines[end].strip() or indent(lines[end]) > indent(lines[top])):
        end += 1
    return top, textwrap.dedent("\n".join(lines[top:end]))


def _plain_temp_writers(text):
    """The lines where a built-in open() truncates or appends to a guessable name with no opener= of its own. The name is
    read from the call itself or from the assignments of the function it stands in. Only a function with a line that opens
    a file for writing is parsed: the package's big modules take seconds each."""
    out, lines, seen = set(), text.splitlines(), set()
    for at in (n for n, ln in enumerate(lines) if _WRITE_OPEN.search(ln.split("  #")[0])):
        found = _function_at(lines, at)
        if found is None or found[0] in seen:
            continue
        seen.add(found[0])
        try:
            fn, base = ast.parse(found[1]), found[0]
        except SyntaxError:  # a multi-line text at the margin ends the function early: the whole file, then
            fn, base = ast.parse(text), 0
        named = {t.id for n in ast.walk(fn) if isinstance(n, ast.Assign) and _guessable(n.value)
                 and not _flag_names(n.value) & {"mkstemp", "mkdtemp"} for t in n.targets if isinstance(t, ast.Name)}
        for n in ast.walk(fn):
            if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "open" and n.args):
                continue
            mode = n.args[1] if len(n.args) > 1 else next((k.value for k in n.keywords if k.arg == "mode"), None)
            path = n.args[0]
            writes = isinstance(mode, ast.Constant) and set(str(mode.value)) & set("wa")
            handle = isinstance(path, ast.Call) and getattr(path.func, "attr", "") == "open"  # an os.open: the test above reads it
            if (writes and not handle and not any(k.arg == "opener" for k in n.keywords)
                    and (_guessable(path) or (isinstance(path, ast.Name) and path.id in named))):
                out.add(base + n.lineno)
    return sorted(out)


@functools.cache
def _trees():
    """(module, its parsed source) of the whole library, parsed once for both sweeps."""
    out = []
    for name in sorted(n for n in os.listdir(LIB) if n.endswith(".py")):
        with open(os.path.join(LIB, name), encoding="utf-8") as f:
            out.append((name, ast.parse(f.read(), name)))
    return out


class NoFollowInventory(unittest.TestCase):
    def test_no_built_in_open_writes_a_guessable_temp_name_through_a_link(self):  # T-14291
        self.assertEqual(_plain_temp_writers(
            "def f(path):\n    tmp = f'{path}.{os.getpid()}'\n    open(tmp, 'w')\n    open(path + '.tmp', mode='ab')\n"
            "    open(os.path.join(path, str(os.getpid())), 'w')\n    open(tmp)\n    open(path, 'w')\n"
            "    open(tmp, 'w', opener=nofollow)\n    open(tmp, 'x')\n"), [3, 4, 5], "the scan sees each form")
        bad, top = [], os.path.join(LIB, "..")
        for folder, _, names in os.walk(top):
            for name in sorted(n for n in names if n.endswith(".py")):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as f:
                    bad += [f"{os.path.relpath(path, top)}:{n}" for n in _plain_temp_writers(f.read())]
        self.assertEqual(bad, [], "a link planted at the name takes the write: open(..., opener=c.nofollow)")

    def test_a_link_planted_at_a_temp_name_fails_the_write_and_keeps_its_target(self):  # T-14291
        with tempfile.TemporaryDirectory() as d:
            target, tmp = os.path.join(d, "bashrc"), os.path.join(d, "x.tmp")
            with open(target, "w") as f:
                f.write("original\n")
            os.symlink(target, tmp)
            with self.assertRaises(OSError):
                open(tmp, "w", opener=c.nofollow)
            with open(target) as f:
                self.assertEqual(f.read(), "original\n")
            os.unlink(tmp)
            with open(tmp, "w", opener=c.nofollow) as f:
                f.write("new")
            self.assertEqual(os.stat(tmp).st_mode & 0o111, 0, "a plain file, as open() makes it")

    def test_no_os_open_combines_create_and_truncate_without_nofollow(self):
        """O_EXCL fails on any existing name, a link too, so an O_CREAT|O_EXCL open is safe without O_NOFOLLOW.
        T-14291: O_TRUNC alone (no O_CREAT) truncates a link's target just the same, so it is checked too."""
        bad = []
        for name, tree in _trees():
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "open"
                        and isinstance(node.func.value, ast.Name) and node.func.value.id == "os" and len(node.args) > 1):
                    continue
                flags = _flag_names(node.args[1])
                if "O_TRUNC" in flags and not flags & {"O_NOFOLLOW", "O_EXCL"}:
                    bad.append(f"{name}:{node.lineno}")
        self.assertEqual(bad, [], "each follows a link planted at its name: add os.O_NOFOLLOW")

    def test_no_lock_file_is_opened_through_a_link(self):
        """T-14814: a lock name is predictable too. Every write open of a path whose expression says lock goes through
        core.open_lock_file or core.lock_opener, or an os.open with O_NOFOLLOW (or O_EXCL), an append too: a link to a
        path that does not exist would create the file there."""
        def opens(tree):
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call) or not node.args or "lock" not in ast.unparse(node.args[0]).lower():
                    continue
                if isinstance(node.func, ast.Name) and node.func.id == "open":
                    mode = next((k.value for k in node.keywords if k.arg == "mode"), node.args[1] if len(node.args) > 1 else None)
                    if isinstance(mode, ast.Constant) and set(str(mode.value)) & set("wa+x") and "x" not in mode.value \
                            and not any(k.arg == "opener" for k in node.keywords) and "open_lock_file" not in ast.unparse(node.args[0]):
                        yield node.lineno
                elif ast.unparse(node.func) == "os.open" and len(node.args) > 1:
                    flags = _flag_names(node.args[1])
                    if flags & {"O_CREAT", "O_RDWR", "O_WRONLY"} and not flags & {"O_NOFOLLOW", "O_EXCL", "_SAFE"}:  # _SAFE: proccpu's O_NOFOLLOW | O_NONBLOCK
                        yield node.lineno

        self.assertEqual(list(opens(ast.parse("open(lock, 'w')\nos.open(p + '.lock', os.O_CREAT | os.O_RDWR)\nopen(lock)"))), [1, 2])
        bad = []
        for name, tree in _trees():
            bad += [f"{name}:{line}" for line in opens(tree)]
        self.assertEqual(bad, [], "open it with core.open_lock_file or opener=core.lock_opener")


class SessionStartsAgree(unittest.TestCase):  # T-14291: concurrent starts of one project all return the same secret
    def test_concurrent_session_calls_return_one_secret(self):
        import threading
        from sampo import live
        n, lock, made = [0], threading.Lock(), []

        def slow_token(nbytes):  # every caller reads the file before any writes: the race the flock closes
            time.sleep(0.05)
            with lock:
                n[0] += 1
                return f"{n[0]:04d}".ljust(48, "x")

        with tempfile.TemporaryDirectory() as d, mock.patch.object(live.secrets, "token_urlsafe", slow_token):
            p = mock.Mock(dir=d)
            threads = [threading.Thread(target=lambda: made.append(live._session(p))) for _ in range(6)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(len(made), 6)
            self.assertEqual(len(set(made)), 1, "each start returned its own secret")
            with open(os.path.join(d, "live.session"), encoding="utf-8") as f:
                self.assertEqual(f.read(), made[0])


class AndonNoteCap(unittest.TestCase):
    def test_andon_nofollow_copy_stops_at_the_cap_when_the_note_grew_after_its_check(self):
        with tempfile.TemporaryDirectory() as d:
            lane, state = os.path.join(d, "lane"), os.path.join(d, "state")
            os.makedirs(lane)
            os.makedirs(state)
            src = os.path.join(lane, "ANDON.md")
            with open(src, "w") as f:
                f.write("note\n")
            p, b = mock.Mock(dir=state), mock.Mock(id="T-1")
            grown = io.BytesIO(b"x" * 64)  # what a read finds after the file grew past the cap since its fstat
            with mock.patch.object(lanes, "_ANDON_MAX", 16), mock.patch.object(lanes, "_open_note", return_value=grown):
                with self.assertRaises(c.PolicyError):
                    lanes._keep_andon(p, b, lane)
            self.assertTrue(os.path.exists(src), "the note stays in the lane")
            self.assertEqual(os.listdir(os.path.join(state, "audits")), [], "no partial copy is left")

    def test_andon_nofollow_a_small_note_is_still_copied(self):
        with tempfile.TemporaryDirectory() as d:
            lane, state = os.path.join(d, "lane"), os.path.join(d, "state")
            os.makedirs(lane)
            os.makedirs(state)
            with open(os.path.join(lane, "ANDON.md"), "w") as f:
                f.write("note\n")
            dst = lanes._keep_andon(mock.Mock(dir=state), mock.Mock(id="T-1"), lane)
            with open(dst) as f:
                self.assertEqual(f.read(), "note\n")


class SpendAndExcludeLinks(unittest.TestCase):  # T-13998: the spend ledger and the git exclude never write through a link
    def test_a_link_at_spend_jsonl_is_refused_and_its_target_untouched(self):
        from sampo import budget
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"FOREMAN_STATE": d}):
            target = os.path.join(d, "elsewhere")
            with open(target, "w", encoding="utf-8") as f:
                f.write("keep\n")
            os.symlink(target, os.path.join(d, "spend.jsonl"))
            with self.assertRaises(OSError):
                budget.record("probe", 0.01, project="p")
            with open(target, encoding="utf-8") as f:
                self.assertEqual(f.read(), "keep\n")

    def test_a_link_at_info_exclude_is_never_read_or_appended_to(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            target = os.path.join(d, "elsewhere")
            with open(target, "w", encoding="utf-8") as f:
                f.write("keep\n")
            exclude = os.path.join(d, ".git", "info", "exclude")  # git init wrote one: the link replaces it
            os.remove(exclude)
            os.symlink(target, exclude)
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                c._keep_scratch_out_of_git(d)  # does not raise: one warning, nothing written through the link
            self.assertIn("not adding the scratch lines", err.getvalue())
            with open(target, encoding="utf-8") as f:
                self.assertEqual(f.read(), "keep\n")

    def test_a_link_at_live_session_is_never_read_as_the_cookie_secret(self):
        import types

        from sampo import live
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "elsewhere")
            with open(target, "w", encoding="utf-8") as f:
                f.write("x" * 50 + "\n")  # long enough to be a secret, if it were read through the link
            os.chmod(target, 0o644)
            os.symlink(target, os.path.join(d, "live.session"))
            with self.assertRaises(OSError):  # not returned, and no secret written through the link either
                live._session(types.SimpleNamespace(dir=d))
            self.assertEqual(os.stat(target).st_mode & 0o777, 0o644)
            with open(target, encoding="utf-8") as f:
                self.assertEqual(f.read(), "x" * 50 + "\n")

    def test_a_link_at_the_sample_salt_is_never_read(self):  # T-13009
        import types

        from sampo import lanepilot
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"FOREMAN_STATE": d}):
            p = types.SimpleNamespace(dir=d)
            salt = lanepilot._salt(p)
            self.assertEqual(lanepilot._salt(p), salt, "kept once made")
            path = os.path.join(d, lanepilot.SALT_FILE)
            os.remove(path)
            target = os.path.join(d, "elsewhere")
            with open(target, "w", encoding="utf-8") as f:
                f.write("chosen by someone else\n")
            os.symlink(target, path)
            with self.assertRaises(OSError):
                lanepilot._salt(p)

    @unittest.skipUnless(c._HAS_DIR_FD, "folder fds needed")
    def test_a_scratch_folder_swapped_after_the_write_hands_back_no_path(self):  # T-9853
        real = c.write_atomic
        with tempfile.TemporaryDirectory() as d:
            path = c.write_scratch(d, ("plans",), "a.json", "mine")
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), "mine")
            other = os.path.join(d, "other")
            os.makedirs(other)
            with open(os.path.join(other, "a.json"), "w", encoding="utf-8") as f:
                f.write("theirs")

            def swap(name, text, **kw):
                real(name, text, **kw)
                os.rename(os.path.join(d, ".fm-scratch", "plans"), os.path.join(d, "moved"))
                os.symlink(other, os.path.join(d, ".fm-scratch", "plans"))
            with mock.patch.object(c, "write_atomic", swap), self.assertRaises(c.ScratchLinked):
                c.write_scratch(d, ("plans",), "a.json", "mine")


if __name__ == "__main__":
    unittest.main()
