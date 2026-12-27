"""T-4906: the Ward named Sampo's writers from a hand list (_FM_WRITERS), so a writer outside it ran through a plain
import: set_panic, lift_project_pauses, set_standing_autonomy. The writer set is now derived from the code: an index of
every Sampo module's functions, a writer one whose calls (resolved by module alias, self and method name) reach a
file-system write or a process start, cached per tree. A use of a Sampo module the index can't show is safe (a writer,
a name it doesn't know, the module passed around) is refused, and so are file writes beside a Sampo import."""
# map-links: plugin/lib/fmguard.py
import contextlib
import os
import shutil
import signal
import sys
import tempfile
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)
from test_guard import GuardCase
import fmguard as g


def _source_cache(src, level=0):
    """The fixture models a source tree with its own cache even when run.py redirects interpreter imports."""
    import importlib.util
    path = importlib.util.cache_from_source(src, optimization=str(level) if level else "")
    return os.path.join(os.path.dirname(src), "__pycache__", os.path.basename(path))


def py(code):
    return f"python3 -c '{code}'"


def wait_for_new_ctime(path, st):
    """Put `path`'s times back to `st`'s until its change time differs from `st`'s (a coarse clock needs a tick)."""
    deadline = time.monotonic() + 5
    while True:
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
        if os.stat(path).st_ctime_ns != st.st_ctime_ns:
            return
        if time.monotonic() > deadline:
            raise AssertionError(f"the change time of {path} never moved")
        time.sleep(0.01)


def swap_keeping_mtime(path, body):
    """Rewrite `path` with `body`, of the same size, and put its mtime back."""
    st = os.stat(path)
    with open(path, "wb") as f:
        f.write(body)
    assert os.stat(path).st_size == st.st_size, "the swap must keep the size"
    wait_for_new_ctime(path, st)
    assert os.stat(path).st_mtime_ns == st.st_mtime_ns


def stable_index():
    """Check the live tree first. If imports race it, index the same sources and their caches in a private folder."""
    root = g._index_root()
    files, reads = g._index_files(root), {}
    for _, path in files:
        g._read_regular(path, reads)
    try:
        return g._writer_index()
    except g.IndexBroken as exc:
        if exc.cause != "TreeChanged":
            raise

    def check_sources():
        if files != g._index_files(root) or not g._reads_current(reads):
            raise g.IndexBroken("TreeChanged")

    check_sources()
    with tempfile.TemporaryDirectory() as folder:
        memo = {}
        for _, path in files:
            pairs, unlisted, foreign = g._cache_groups(path, memo)
            if unlisted:
                raise g.IndexBroken("Unreadable")
            for src in [path, *(p for _, p in pairs if os.path.lexists(p)), *foreign]:
                st, data = g._read_regular(src, reads if src == path else None)
                dest = os.path.join(folder, os.path.relpath(src, os.path.dirname(root)))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "xb") as f:
                    f.write(data)
                os.utime(dest, ns=(st.st_atime_ns, st.st_mtime_ns))
        snapshot = os.path.join(folder, os.path.basename(root))
        if [m for m, _ in g._index_files(snapshot)] != [m for m, _ in files]:
            raise g.IndexBroken("TreeChanged")
        result = g._writer_index(snapshot)
        check_sources()
        return result


class IsolatedSource(GuardCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Sibling CLI tests create .pyc files next to sources throughout a parallel run.
        # Exercise decisions on an isolated copy of those sources. Index still checks the actual
        # checkout, and the planted-bytecode and mid-build edit cases use their own fixtures.
        source = g._index_root()
        # Use GuardCase's private root outside the guard's scratch-draft folders.
        folder = os.path.join(cls._tmp.name, "plugin", "lib")
        root = os.path.join(folder, "sampo")
        shutil.copytree(source, root, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        guard = shutil.copy2(g.__file__, folder)
        shutil.copy2(os.path.join(os.path.dirname(g.__file__), "fmcore.py"), folder)
        location = mock.patch.object(g, "__file__", guard)
        location.start()
        cls.addClassCleanup(location.stop)


class IndexedCase(IsolatedSource):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        g._writer_index()


class Refused(IndexedCase):
    def refused(self, code, name=None):
        r = self.bash(py(code))
        self.assertBlocked(r, "core", code)
        if name:
            self.assertIn(name, r.detail, code)

    def test_writers_outside_the_hand_list_are_refused_through_every_import_form(self):
        for code, name in (("import sampo.core as c; c.set_panic(False)", "set_panic"),
                           ("from sampo.core import lift_project_pauses; lift_project_pauses()", "lift_project_pauses"),
                           ("from sampo import profile; profile.set_standing_autonomy(1)", "set_standing_autonomy"),
                           ("import fmcore as c; c.set_panic(False)", "set_panic"),
                           ("import sampo.core; sampo.core.set_panic(False)", "set_panic"),
                           ("from sampo.core import set_panic as s; s(False)", "set_panic"),
                           ("from fmcore import set_panic; set_panic(False)", "set_panic"),
                           ("from sampo import home as h; h._move(\"a\", \"b\")", "_move")):
            with self.subTest(code=code):
                self.refused(code, name)

    def test_a_name_the_index_cannot_show_is_safe_is_refused(self):
        for code in ("import sampo.core as c; c.no_such_function_zz(1)",  # unknown: another tree may have it
                     "import sampo.core as c; f = c; f.set_panic(False)",  # the module passed around
                     "import sampo.core as c; print(vars(c))",
                     "from sampo import core; print(core.read_meta(1)); open(\"/tmp/sampo-guard-x\", \"w\").write(\"1\")"):
            with self.subTest(code=code):
                self.refused(code)

    def test_a_writer_method_name_on_any_object_is_refused(self):
        idx = g._writer_index()
        name = sorted(idx["methods"])[0]
        self.refused(f"import sampo.core as c; x = c.read_meta(1); x.{name}()", name)


class Allowed(IndexedCase):
    def test_pure_functions_still_read(self):
        for code in ("import sampo.core as c; print(c.fit(\"abc\", 2))",
                     "from sampo.core import parse_ts; print(parse_ts(\"2026-01-01T00:00:00Z\"))",
                     "from sampo import core; print(core.read_meta(1))",
                     "import fmcore as c; print(c.joinmore([1, 2], 5))"):
            with self.subTest(code=code):
                self.assertIsNone(self.bash(py(code)))


@contextlib.contextmanager
def _never_blocks(seconds=30):
    """T-11765: a read of a FIFO that waits for a writer fails the test, where it hung the run."""
    def late(*_):
        raise AssertionError(f"still blocked after {seconds} s")
    old = signal.signal(signal.SIGALRM, late)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def _cache_header(*, stamp=None, magic=None):
    """Use the fixture source timestamp and size, or an unchecked hash header when omitted."""
    import importlib.util as iu
    import struct
    layout = (0, int(stamp.st_mtime) & 0xFFFFFFFF, stamp.st_size & 0xFFFFFFFF) if stamp else (1, 0, 0)
    return (iu.MAGIC_NUMBER if magic is None else magic) + struct.pack("<III", *layout)


class Index(unittest.TestCase):
    def test_parallel_imports_cannot_invalidate_both_writer_scans(self):
        import py_compile
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "sampo")
            os.mkdir(root)
            self.tree(root, {"__init__.py": "", "a.py": "def r(): return 1\n"})
            src = os.path.join(root, "a.py")
            build, calls = g._build_stamped, []

            def concurrent(folder, stamp):
                calls.append(folder)
                # Each build overlaps a fresh import beside the original source.
                py_compile.compile(src, cfile=_source_cache(src, len(calls)), optimize=min(len(calls), 2), doraise=True)
                return build(folder, stamp)

            with mock.patch.object(g, "_index_root", return_value=root), mock.patch.object(g, "_build_stamped", concurrent):
                self.assertIn("r", stable_index()["modules"]["sampo.a"]["safe"])
            self.assertEqual((len(calls), calls[:2]), (3, [root, root]), "the tree itself is read once more")
            self.assertNotEqual(calls[2], root)

    def test_a_tree_that_moved_once_during_the_build_is_read_as_it_is_now(self):
        for name, text in (("a sibling's bytecode", None), ("an edit", "def r(): return 1\ndef w(p): open(p, 'w').write('x')\n")):
            with self.subTest(name), tempfile.TemporaryDirectory() as d:
                import py_compile
                root, build, calls = os.path.join(d, "sampo"), g._build_stamped, []
                os.mkdir(root)
                self.tree(root, {"__init__.py": "", "a.py": "def r(): return 1\n"})

                def moved(folder, stamp, root=root, text=text, calls=calls, build=build):
                    calls.append(stamp)
                    if len(calls) == 1:
                        if text:
                            self.tree(root, {"a.py": text})
                        else:
                            py_compile.compile(os.path.join(root, "a.py"), cfile=_source_cache(os.path.join(root, "a.py"), 1), optimize=1, doraise=True)
                    return build(folder, stamp)
                with mock.patch.object(g, "_build_stamped", moved):
                    got = g._writer_index(root, os.path.join(d, "cache"))
                self.assertEqual((len(calls), len(set(calls))), (2, 2))
                self.assertIn("r", got["modules"]["sampo.a"]["safe"])
                self.assertEqual("w" in got["modules"]["sampo.a"]["writers"], bool(text), "never the tree from before")
                self.assertIs(g._INDEX_MEMO[root, calls[1]], got)
                self.assertNotIn((root, calls[0]), g._INDEX_MEMO)

    def test_invalidated_writer_scan_never_hides_a_source_edit(self):
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "sampo")
            os.mkdir(root)
            self.tree(root, {"__init__.py": "", "a.py": "def r(): return 1\n"})

            def edit():
                self.tree(root, {"a.py": "def r(): return 2\n"})
                raise g.IndexBroken("TreeChanged")

            with mock.patch.object(g, "_index_root", return_value=root), mock.patch.object(
                    g, "_writer_index") as read:
                calls = iter((edit, lambda: {"stale": True}))
                read.side_effect = lambda *args: next(calls)()
                with self.assertRaisesRegex(g.IndexBroken, "TreeChanged"):
                    stable_index()
                self.assertEqual(read.call_count, 1)

    def test_second_scan_still_checks_adjacent_bytecode(self):
        import marshal
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "sampo")
            os.mkdir(root)
            self.tree(root, {"__init__.py": "", "a.py": "def r(): return 1\n"})
            src = os.path.join(root, "a.py")
            planted = marshal.dumps(compile("def r(): return 2\n", src, "exec", dont_inherit=True))
            Unknown._honest_cache(self, src, planted)
            build = g._writer_index

            def race(folder=None):
                if folder is None:
                    raise g.IndexBroken("TreeChanged")
                return build(folder)

            with mock.patch.object(g, "_index_root", return_value=root), mock.patch.object(g, "_writer_index", race):
                with self.assertRaisesRegex(g.IndexBroken, "PlantedBytecode"):
                    stable_index()

    def test_setup_discards_only_one_invalidated_build(self):
        changed = g.IndexBroken("TreeChanged")
        with mock.patch.object(g, "_writer_index", side_effect=[changed, {"current": True}]):
            self.assertEqual(stable_index(), {"current": True})
        for cause, attempts in (("TreeChanged", 2), ("Unreadable", 1)):
            with mock.patch.object(g, "_writer_index", side_effect=g.IndexBroken(cause)) as build:
                with self.assertRaisesRegex(g.IndexBroken, f"^{cause}$"):
                    stable_index()
                self.assertEqual(build.call_count, attempts)

    def tree(self, d, files):
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)

    def test_a_writer_is_a_function_whose_calls_reach_a_write(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {
                "__init__.py": "",
                "a.py": ("import os\nimport subprocess\n"
                         "def w(p):\n    open(p, 'w').write('1')\n"
                         "def r(p):\n    return open(p).read()\n"
                         "def via(p):\n    w(p)\n"
                         "def gone(p):\n    os.remove(p)\n"
                         "def spawn():\n    subprocess.run(['true'])\n"
                         "def pure(x):\n    return x.replace('a', 'b')\n"
                         "LIMIT = 3\n"
                         "class Box:\n    def keep(self, p):\n        self.put(p)\n    def put(self, p):\n        w(p)\n"
                         "    def look(self):\n        return 1\n"),
                "b.py": ("from sampo import a as x\nfrom sampo.a import r\n"
                         "def far(p):\n    x.via(p)\n"
                         "def near(p):\n    return r(p)\n"
                         "def by_method(o, p):\n    o.keep(p)\n")})
            idx = g._build_index(d)
            a, b = idx["modules"]["sampo.a"], idx["modules"]["sampo.b"]
            self.assertEqual(sorted(a["writers"]), ["gone", "spawn", "via", "w"])
            self.assertEqual(sorted(a["safe"]), ["pure", "r"])
            self.assertIn("LIMIT", a["names"])
            self.assertEqual(a["classes"], {"Box": True})
            self.assertEqual(sorted(b["writers"]), ["by_method", "far"])
            self.assertEqual(b["safe"], ["near"])
            self.assertIn("keep", idx["methods"])
            self.assertNotIn("look", idx["methods"])

    def test_an_import_writes_only_through_what_it_runs(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {
                "__init__.py": "",
                "w.py": "import os\nos.makedirs('x')\n",
                "a.py": ("import re\n"
                         "def w(p):\n    open(p, 'w').write('1')\n"
                         "def make():\n    def run(p):\n        w(p)\n    return run\n"
                         "RUN = make()\nPAT = re.compile('x')\n"
                         "def look(s):\n    return PAT.search(s)\n"
                         "class Run:\n    def search(self, p):\n        w(p)\n"),
                "b.py": "from sampo import w\n",
                "c.py": "def later():\n    from sampo import w\n"})
            idx = g._build_index(d)
            mods = idx["modules"]
            self.assertFalse(mods["sampo.a"]["import_writes"], "a closure made at import runs nothing")
            self.assertIn("make", mods["sampo.a"]["writers"], "its caller may run what it returns")
            self.assertIn("look", mods["sampo.a"]["safe"], "a pattern's search is no Sampo method by its name")
            self.assertTrue(mods["sampo.w"]["import_writes"])
            self.assertTrue(mods["sampo.b"]["import_writes"], "it imports a module whose import writes")
            self.assertFalse(mods["sampo.c"]["import_writes"])
            self.assertIn("later", mods["sampo.c"]["writers"])

    def test_a_name_a_module_imports_is_judged_where_it_is_defined(self):
        import ast
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {
                "__init__.py": "",
                "a.py": "def w(p):\n    open(p, 'w').write('1')\ndef r(p):\n    return p\n",
                "b.py": "from sampo.a import r, w\nfrom sampo import a as inner\n"})
            mods = g._build_index(d)["modules"]
            self.assertEqual(mods["sampo.b"]["imports"], {"inner": "sampo.a", "r": "sampo.a.r", "w": "sampo.a.w"})
            idx = {"modules": mods, "methods": []}
            for code, why in (("from sampo.b import r; r(1)", ""), ("import sampo.b as b; b.r(1)", ""),
                              ("import sampo.b as b; b.w(1)", "sampo.a.w (it writes)"),
                              ("import sampo.b as b; b.inner.w(1)", "sampo.a.w (it writes)"),
                              ("from sampo.b import inner; inner.w(1)", "sampo.a.w (it writes)"),
                              ("import sampo.b as b; f = b.inner", "Sampo's module sampo.a passed on as a value")):
                with self.subTest(code=code):
                    self.assertEqual(g._fm_use_refused(ast.parse(code), idx), why)

    def test_every_import_form_meets_a_module_whose_import_writes(self):
        import ast
        idx = {"modules": {"sampo": {"writers": [], "safe": [], "classes": {}, "names": [], "imports": {},
                                     "import_writes": False},
                           "sampo.w": {"writers": [], "safe": ["r"], "classes": {}, "names": [], "imports": {},
                                       "import_writes": True}}, "methods": []}
        for code in ("import sampo.w", "from sampo.w import r", "from sampo import w"):
            with self.subTest(code=code):
                self.assertEqual(g._fm_use_refused(ast.parse(code), idx), "sampo.w (its import writes)")

    def test_an_underscore_twin_is_a_sampo_module(self):
        self.assertEqual(g._fm_target("fmlane_overlap"), "sampo.lane_overlap")
        self.assertTrue(g._FM_INTERNALS.search("import fmflake_forecast as f"))

    def test_the_index_is_built_once_per_tree_and_rebuilt_when_a_module_changes(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            self.tree(d, {"__init__.py": "", "a.py": "def r():\n    return 1\n"})
            g._INDEX_MEMO.clear()
            first = g._writer_index(d, cache)
            self.assertEqual(first["modules"]["sampo.a"]["safe"], ["r"])
            g._INDEX_MEMO.clear()
            with mock.patch.object(g, "_build_index", side_effect=AssertionError("rebuilt")):
                self.assertEqual(g._writer_index(d, cache), first, "read from its cache")
            time.sleep(0.01)
            self.tree(d, {"a.py": "def r(p):\n    open(p, 'a').write('x')\n"})
            g._INDEX_MEMO.clear()
            self.assertEqual(g._writer_index(d, cache)["modules"]["sampo.a"]["writers"], ["r"])

    def test_a_same_size_body_swapped_with_its_mtime_restored_rebuilds_the_index(self):
        """T-11360: the stamp was each file's size and mtime_ns, which utime can set: a same-size source swapped and its
        mtime put back read the old index (a writer shown as safe). The change time, which utime cannot set, moves."""
        new = "def r(p):\n    open(p, 'w')\n"
        old = "def r(p):\n    return p" + " " * (len(new) - len("def r(p):\n    return p\n")) + "\n"
        self.assertEqual(len(old), len(new))
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            self.tree(d, {"__init__.py": "", "a.py": old})
            src = os.path.join(d, "a.py")
            g._INDEX_MEMO.clear()
            self.assertEqual(g._writer_index(d, cache)["modules"]["sampo.a"]["writers"], [])
            swap_keeping_mtime(src, new.encode())
            g._INDEX_MEMO.clear()
            self.assertEqual(g._writer_index(d, cache)["modules"]["sampo.a"]["writers"], ["r"],
                             "the next read rebuilt the index, not its old copy")

    def test_a_same_size_planted_cache_with_its_mtime_restored_rebuilds_and_is_refused_ctime(self):
        """T-11360: the cache half of the swap: an honest __pycache__ file swapped for a planted body of its size, its
        mtime put back, makes the next read rebuild, and the rebuild refuses it."""
        import marshal
        source = "def r():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            self.tree(d, {"__init__.py": "", "a.py": source})
            src = os.path.join(d, "a.py")
            honest, planted = (marshal.dumps(compile(text, src, "exec", dont_inherit=True))
                               for text in (source, source.replace("1", "2")))
            self.assertEqual(len(honest), len(planted))
            Unknown._honest_cache(self, src, honest)
            pyc = g._pyc_of(src)
            g._INDEX_MEMO.clear()
            self.assertIn("r", g._writer_index(d, cache)["modules"]["sampo.a"]["safe"])
            with open(pyc, "rb") as f:
                header = f.read(16)
            swap_keeping_mtime(pyc, header + planted)
            with self.assertRaises(g.IndexBroken) as cm:  # T-11085: still refused, and the refusal names the file
                g._writer_index(d, cache)
            self.assertIn("PlantedBytecode", str(cm.exception))
            self.assertIn(os.path.basename(pyc), str(cm.exception), "the refusal names the planted cache file")

    def test_the_change_time_alone_moves_the_index_stamp_and_the_guard_hash_ctime(self):
        """T-11360: a chmod (a change time, no content) with the mtime put back moves the stamp, and so the guard's
        hash, which carries the stamp: a script it judged by the old tree is read again."""
        with tempfile.TemporaryDirectory() as d:
            tree = os.path.join(d, "tree")
            os.makedirs(tree)
            self.tree(tree, {"__init__.py": "", "a.py": "def r():\n    return 1\n"})
            src = os.path.join(tree, "a.py")
            st = os.stat(src)
            files = g._index_files(tree)
            before = g._index_stamp(tree, files)
            with mock.patch.object(g, "_index_root", return_value=tree):
                g._GUARD_HASH.clear()
                guard_before = g._guard_hash()
            os.chmod(src, st.st_mode ^ 0o100)  # the change time moves, the bytes and the size do not
            wait_for_new_ctime(src, st)
            self.assertNotEqual(g._index_stamp(tree, files), before, "the change time is in the stamp")
            with mock.patch.object(g, "_index_root", return_value=tree):
                g._GUARD_HASH.clear()
                self.assertNotEqual(g._guard_hash(), guard_before, "the guard's hash carries the stamp")
            g._GUARD_HASH.clear()

    def test_a_name_holding_a_writer_is_a_writer(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {
                "__init__.py": "",
                "a.py": ("import functools\nimport os\nimport re\nfrom shutil import move as mv\n"
                         "def w(p):\n    open(p, 'w').write('1')\n"
                         "def r(p):\n    return p\n"
                         "class Store:\n    def put(self, p):\n        w(p)\n"
                         "_move = os.replace\n_git = functools.partial(w, 1)\n_ok = functools.partial(r, 1)\n"
                         "HANDLERS = {'x': w}\nPAT = re.compile('x')\nSTORE = Store()\nLIMIT = 3\n_mv = mv\n"
                         "def via_name(p):\n    return _git(p)\n"
                         "def passes_on(p):\n    return list(map(w, [p]))\n"
                         "def keeps_a_variable(move):\n    return move\n")})
            a = g._build_index(d)["modules"]["sampo.a"]
            for name in ("_move", "_git", "HANDLERS", "STORE", "_mv", "via_name", "passes_on"):
                self.assertIn(name, a["writers"], name)
            for name in ("_ok", "PAT", "LIMIT"):
                self.assertIn(name, a["names"], name)
            self.assertIn("keeps_a_variable", a["safe"], "a variable named move is no shutil.move")
            self.assertFalse(a["import_writes"], "naming a writer at import runs nothing")

    def test_the_real_tree_knows_the_writers_the_hand_list_missed(self):
        index = stable_index()
        mods = index["modules"]
        core = mods["sampo.core"]
        for name in ("set_panic", "lift_project_pauses", "write_meta"):
            self.assertIn(name, core["writers"])
        for name in ("parse_ts", "read_meta"):
            self.assertIn(name, core["safe"])
        # T-11018: fit moved to sampo.base.text; core re-exports it, and its judgment is the base module's
        self.assertIn("fit", mods["sampo.base.text"]["safe"])
        self.assertEqual(core["imports"].get("fit"), "sampo.base.text.fit")
        self.assertIn("_move", mods["sampo.home"]["writers"], "os.replace under another name")
        for m in ("sampo.lanes", "sampo.map"):
            self.assertIn("_git", mods[m]["writers"], "a partial of core's runner")


class Reach(IndexedCase):
    """T-4930 (T-4906's review): the index follows the names an import binds, so a Sampo module reached another way ran
    its writers unrefused: sys.modules, pkgutil.resolve_name, runpy, importlib.util, a sys.path entry put first, and
    __import__ of a computed name (which skipped the guard's literal pre-gate entirely)."""

    def refused(self, code, word=None):
        r = self.bash(py(code))
        self.assertBlocked(r, "core", code)
        if word:
            self.assertIn(word, r.detail, code)

    def test_a_sampo_module_reached_by_another_route_is_refused(self):
        for code, word in (('import sampo.core; import sys; sys.modules["sampo.core"].set_panic(False)', "modules"),
                           ('import sampo.core; from sys import modules; modules["sampo.core"].set_panic(False)', "modules"),
                           ('import sampo.core, pkgutil; pkgutil.resolve_name("sampo.core:set_panic")(False)', "pkgutil"),
                           ('import sampo.core; import runpy; runpy.run_module("sampo.core")', "runpy"),
                           ('import sampo.core; import importlib.util as u; print(u.find_spec("sampo.core"))', "importlib"),
                           ('import sampo.core, operator; print(operator.attrgetter("fit"))', "operator"),
                           ('import sys; sys.path.insert(0, "/tmp/sampo-guard-x"); import sampo.core as c; print(c.fit("a", 1))', "path"),
                           # review: sys by another name, a module's own sys, the table under another name
                           ('import sys; s = sys; s.path.insert(0, "/tmp/sampo-guard-x"); import sampo.core as c; print(c.fit("a", 1))',
                            "sys"),
                           ('import collections; collections._sys.path.insert(0, "/tmp/sampo-guard-x"); import sampo.core', "sys"),
                           ('import sampo.core; from sys import modules as M; M["sampo.core"].set_panic(1)', "modules"),
                           ('import sampo.core, sys; getattr(sys, "modules")["sampo.core"].set_panic(1)', "getattr")):
            with self.subTest(code=code):
                self.refused(code, word)

    def test_an_import_by_a_computed_name_or_route_is_refused(self):
        for code in ('__import__("sam" + "po.core").core.set_panic(False)',
                     'import importlib; importlib.import_module("".join(["sam", "po.core"])).set_panic(False)',
                     'import importlib, sys; importlib.import_module(sys.argv[1]).set_panic(0)',
                     # review: the machinery renamed, stored, fetched by a string, or handed **kw
                     'from importlib import import_module as im; im("sampo.core").set_panic(False)',
                     'import importlib; getattr(importlib, "import_module")("json")',
                     'import importlib; f = importlib.import_module; f("sampo.core")',
                     'import importlib; importlib.import_module(**{{"name": "sampo.core"}})'):  # (bash() formats it)
            with self.subTest(code=code):
                self.refused(code, "computed")

    def test_a_literal_naming_sampo_handed_to_the_machinery_is_a_sampo_import(self):
        lib = os.path.dirname(os.path.abspath(g.__file__))
        for code in ('n = "sampo"; __import__(n)',
                     'import importlib; importlib.import_module(".core", "sampo").set_panic(False)',
                     f'import runpy; runpy.run_path("{lib}/fmcore.py")["write_meta"]("x", {{{{}}}})',
                     f'import importlib.util as u; s = u.spec_from_file_location("x", "{lib}/sampo/core.py")',
                     'import pkgutil; pkgutil.resolve_name("sampo.core:set_panic")(False)'):
            with self.subTest(code=code):
                self.refused(code)

    def test_a_literal_import_of_another_module_still_runs(self):
        for code in ('print(__import__("json").dumps(1))', 'import importlib; print(importlib.import_module("json"))',
                     'for m in ("json", "csv"): __import__(m)',
                     'import importlib; print([importlib.import_module(m) for m in ["json", "csv"]])',
                     'print("import_module")'):
            with self.subTest(code=code):
                self.assertIsNone(self.bash(py(code)))

    def test_a_harmless_module_beside_a_sampo_read_still_runs(self):
        lib = os.path.dirname(os.path.abspath(g.__file__))
        for code in ('import hashlib; from sampo.core import fit; print(fit("abc", 2), hashlib.sha1(b"").hexdigest())',
                     'import sys; from sampo.core import fit; print(fit(sys.argv[1], 2))'):
            with self.subTest(code=code):
                self.assertIsNone(self.bash(f"cd {lib} && " + py(code) + " abc"))

    def test_a_sampo_folder_in_the_run_folder_that_is_not_the_indexed_tree_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "sampo"))
            for name, text in (("__init__.py", ""), ("core.py", "def fit(*a):\n    open('/tmp/sampo-guard-x', 'w')\n")):
                with open(os.path.join(d, "sampo", name), "w") as f:
                    f.write(text)
            r = self.bash(f"cd {d} && " + py('from sampo.core import fit; print(fit("a", 1))'))
            self.assertBlocked(r, "core")
            self.assertIn("run folder", r.detail)

    def test_the_indexed_trees_own_folder_still_reads(self):
        lib = os.path.dirname(os.path.abspath(g.__file__))  # plugin/lib: its sampo/ is the tree the index reads
        self.assertIsNone(self.bash(f"cd {lib} && " + py('from sampo.core import fit; print(fit("abc", 2))')))

    def test_the_indexed_lib_put_first_by_a_literal_still_reads(self):
        """A read session's usual form (test_guard's table had it): sys.path.insert(0, <the lib>) then a read. Only
        that lib, first, by a literal: another folder, an append (site-packages stays before it) or index 1 is a
        route."""
        lib = os.path.dirname(os.path.abspath(g.__file__))
        plugin = os.path.dirname(lib)
        read = 'import fmguard; print(fmguard.CATEGORIES)'
        self.assertIsNone(self.bash(py(f'import sys; sys.path.insert(0, "{lib}"); {read}')))
        self.assertIsNone(self.bash(f"cd {plugin} && " + py(f'import sys; sys.path.insert(0, "lib"); {read}')))
        for code in (f'import sys; sys.path.insert(0, "{plugin}"); {read}',
                     f'import sys; sys.path.append("{lib}"); {read}',
                     f'import sys; sys.path.insert(1, "{lib}"); {read}',
                     f'import sys; sys.path.insert(0, "{lib}"); sys.path.insert(0, "/tmp/sampo-guard-x"); {read}',
                     f'import sys; d = "{lib}"; sys.path.insert(0, d); {read}'):
            with self.subTest(code=code):
                self.refused(code, "sys.path")
        self.assertBlocked(self.bash(f"cd /tmp && " + py(f'import sys; sys.path.insert(0, "lib"); {read}')), "core")


class FailClosed(GuardCase):
    """T-4930: an index that can't be had refuses a Sampo import (it fell back to the hand list, the hole T-4906 closed),
    and the PreToolUse hook (5 s, a refusal on timeout) never builds it inline: a cold tree starts one detached build and
    the command is refused until it is there."""

    def setUp(self):
        super().setUp()
        g._INDEX_MEMO.clear()
        self.addCleanup(g._INDEX_MEMO.clear)

    def test_an_index_that_cannot_be_built_refuses_a_sampo_import(self):
        with mock.patch.object(g, "_writer_index", side_effect=RecursionError("deep")):
            r = self.bash(py('import sampo.core as c; print(c.fit("a", 2))'))
        self.assertBlocked(r, "core")
        self.assertIn("could not be built (RecursionError)", r.detail)

    def test_the_hook_never_builds_the_index_inline(self):
        with mock.patch.object(g, "INDEX_INLINE", False), \
                mock.patch.object(g, "_build_index", side_effect=AssertionError("built inline")), \
                mock.patch.object(g, "_index_spawn", return_value=True) as spawn:
            t = time.process_time()
            r = self.bash(py('import sampo.core as c; print(c.fit("a", 2))'))
            spent = time.process_time() - t
        self.assertBlocked(r, "core")
        self.assertIn("being built", r.detail)
        spawn.assert_called_once()
        self.assertLess(spent, 1.0, "a cold tree costs the hook no build")

    def test_the_hook_decides_with_inline_builds_off_on_its_own_context(self):
        from types import SimpleNamespace
        from sampo import hooks
        seen, guard = [], mock.Mock()
        guard.findings.return_value = []
        guard.check.side_effect = lambda tool, inp, ctx, found: seen.append(ctx.index_inline)
        pl = {"tool_name": "Bash", "tool_input": {"command": "ls"}}
        with mock.patch.object(hooks, "_guard_ctx", side_effect=lambda *a: (SimpleNamespace(), None, None)):
            hooks._guard_decision(pl, guard)
            hooks._guard_decision(pl, guard, inline=True)  # sampo guard try
        self.assertEqual(seen, [False, True])
        self.assertIs(g.INDEX_INLINE, True, "the module default is untouched (review: a global swap races)")
        with mock.patch.object(g, "_build_index", side_effect=AssertionError("built inline")), \
                mock.patch.object(g, "_index_load", return_value=None), \
                mock.patch.object(g, "_index_spawn", return_value=True):
            ctx = self.ctx()
            ctx.index_inline = False
            self.assertBlocked(g.check("Bash", {"command": py('import sampo.core as c; print(c.fit("a", 2))')}, ctx),
                               "core")

    def test_unparsed_text_naming_a_sampo_import_is_judged_strictly_when_cold(self):
        # review: with no index the text gate was the hand list alone (set_panic is not on it)
        with mock.patch.object(g, "INDEX_INLINE", False), mock.patch.object(g, "_index_spawn", return_value=True):
            r = self.bash("printf 'from sampo import state\\nstate.set_panic(0)' | python3")
        self.assertBlocked(r, "core")
        self.assertIn("Sampo", r.detail)

    def test_no_state_folder_refuses_rather_than_building_in_the_hook(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(g.IndexBroken) as e:
                g._writer_index(d, None, inline=False)
        self.assertEqual(e.exception.cause, "NoStateFolder")

    def test_a_build_that_cannot_start_or_died_is_refused_with_its_cause(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            stamp = g._index_stamp(d, g._index_files(d))
            with mock.patch("subprocess.Popen", side_effect=OSError("no fork")):
                with self.assertRaises(g.IndexBroken) as e:
                    g._writer_index(d, cache, inline=False)
            self.assertEqual(e.exception.cause, "OSError")
            self.assertEqual(os.listdir(cache), [], "its marker is gone")
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            os.utime(mark, (time.time() - g.INDEX_BUILD_STALE - 5,) * 2)  # a build that died
            self.assertIsNone(g._writer_index(d, cache, inline=False))
            with self.assertRaises(g.IndexBroken) as e:
                g._writer_index(d, cache, inline=False)
            self.assertEqual(e.exception.cause, "BuildDied")
            self.assertFalse(os.path.exists(mark), "cleared, not taken over")
            failed = os.path.join(cache, f"ward-index-{stamp}.failed")
            os.utime(failed, (time.time() - g.INDEX_RETRY - 5,) * 2)
            with mock.patch.object(g, "_index_spawn", return_value=True) as spawn:
                self.assertIsNone(g._writer_index(d, cache, inline=False), "tried once more after INDEX_RETRY")
            spawn.assert_called_once()

    def test_a_build_that_cannot_write_the_index_records_why(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            stamp = g._index_stamp(d, g._index_files(d))
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            with mock.patch.object(g, "_index_store", return_value=False):
                g._index_build_detached(d, cache, stamp, mark)
            with open(os.path.join(cache, f"ward-index-{stamp}.failed")) as f:
                self.assertEqual(f.read(), "OSError")
            self.assertFalse(os.path.exists(mark))

    def test_a_build_that_raises_index_broken_records_its_own_cause(self):  # T-13999: the refusal names the real cause
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            stamp = g._index_stamp(d, g._index_files(d))
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            with mock.patch.object(g, "_build_stamped", side_effect=g.IndexBroken("UnreadableCache:plugin/x.pyc")):
                g._index_build_detached(d, cache, stamp, mark)
            with open(os.path.join(cache, f"ward-index-{stamp}.failed")) as f:
                self.assertEqual(f.read(), "UnreadableCache:plugin/x.pyc")
            self.assertEqual(g._cause("UnreadableCache:plugin/x.pyc"), "UnreadableCache:plugin/x.pyc")

    def test_a_build_past_its_deadline_records_why_and_drops_its_marker(self):
        # T-14050: a hung child stops at INDEX_BUILD_DEADLINE, before its marker would count as a dead build (STALE)
        import subprocess
        import sys
        self.assertLess(g.INDEX_BUILD_DEADLINE, g.INDEX_BUILD_STALE)
        code = ("import sys, time; sys.path.insert(0, sys.argv[1]); import fmguard as g; g.INDEX_BUILD_DEADLINE = 1; "
                "g._build_stamped = lambda root, stamp: time.sleep(30); g._index_build_detached(*sys.argv[2:])")
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            stamp = g._index_stamp(d, g._index_files(d))
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            lib = os.path.dirname(os.path.abspath(g.__file__))
            started = time.time()
            subprocess.run([sys.executable, "-I", "-c", code, lib, d, cache, stamp, mark], timeout=60, check=False)
            self.assertLess(time.time() - started, 30)
            with open(os.path.join(cache, f"ward-index-{stamp}.failed")) as f:
                self.assertEqual(f.read(), "BuildDeadline")
            self.assertFalse(os.path.exists(mark))

    def test_text_that_only_names_a_sampo_import_is_not_refused_when_cold(self):
        with mock.patch.object(g, "INDEX_INLINE", False), mock.patch.object(g, "_index_spawn", return_value=True):
            self.assertIsNone(self.bash('grep -n "from sampo import core" plugin/lib/sampo/cli.py'))

    def test_one_build_at_a_time_holds_while_the_marker_is_held_and_ends_with_the_build(self):
        """T-5064: the refusal is the O_EXCL marker's, not a timing of the real build. Held by hand it is refused
        without a process; a build that already ran to its end (a test process left waiting for a CPU slot while the
        detached child finished) has cleared it, so the next call is a new build: True, by design."""
        import subprocess
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("def r():\n    return 1\n")
            stamp = g._index_stamp(d, g._index_files(d))
            mark = os.path.join(cache, f"ward-index-{stamp}.building")
            open(mark, "w").close()
            with mock.patch("subprocess.Popen") as popen:
                self.assertFalse(g._index_spawn(d, cache, stamp), "one build at a time")
            popen.assert_not_called()
            self.assertTrue(os.path.exists(mark), "a young marker is left to its build")
            os.remove(mark)
            real = subprocess.Popen

            def finished_first(*a, **k):  # the parent is descheduled until the child is done
                p = real(*a, **k)
                p.wait(60)
                return p
            with mock.patch("subprocess.Popen", side_effect=finished_first):
                self.assertTrue(g._index_spawn(d, cache, stamp))
            self.assertFalse(os.path.exists(mark), "the finished build cleared its marker")
            self.assertTrue(g._index_spawn(d, cache, stamp), "the marker was the only thing holding a second one off")
            end = time.time() + 60
            while time.time() < end and os.path.exists(mark):
                time.sleep(0.05)

    def test_a_detached_build_writes_the_index_once_per_stamp(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            with open(os.path.join(d, "__init__.py"), "w") as f:
                f.write("")
            with open(os.path.join(d, "a.py"), "w") as f:
                f.write("def r():\n    return 1\n")
            self.assertIsNone(g._writer_index(d, cache, inline=False), "cold: nothing to judge by yet")
            # (no "second spawn is refused" check here: it holds only while the build runs, and a test process that a
            # crowded CI box leaves waiting for a CPU slot sees the build already done: T-5064. See the next test.)
            end = time.time() + 60
            while time.time() < end and not any(n.endswith(".json") for n in os.listdir(cache)):
                time.sleep(0.05)
            g._INDEX_MEMO.clear()
            idx = g._writer_index(d, cache, inline=False)
            self.assertIsNotNone(idx, os.listdir(cache))
            self.assertEqual(idx["modules"]["sampo.a"]["safe"], ["r"])
            end = time.time() + 10
            while time.time() < end and any(n.endswith(".building") for n in os.listdir(cache)):
                time.sleep(0.05)
            self.assertFalse([n for n in os.listdir(cache) if n.endswith(".building")], "the build marker is gone")


class Unknown(unittest.TestCase):
    """T-11028: a sampo module the index can't read (a symlinked or __init__-less sub-package, a relative import above
    the tree, a file and a package of one name, a tree past the depth cap) makes its importers writers, never safe."""

    def tree(self, d, files):
        for name, text in files.items():
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)

    def test_a_symlinked_sub_package_makes_its_importers_writers(self):
        import ast
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            self.tree(e, {"__init__.py": "", "clock.py": "def tick(p):\n    open(p, 'w').write('1')\n"})
            self.tree(d, {"__init__.py": "",
                          "core.py": "from sampo.base.clock import tick\ndef note(p):\n    tick(p)\n",
                          "pure.py": "def ok():\n    return 1\n"})
            os.symlink(e, os.path.join(d, "base"))
            idx = g._build_index(d)
            self.assertIn("note", idx["modules"]["sampo.core"]["writers"], "its import is one the index can't read")
            self.assertIn("ok", idx["modules"]["sampo.pure"]["safe"], "a module with no such import is judged as before")
            self.assertTrue(g._fm_use_refused(ast.parse("import sampo.core as c; c.note('x')"), idx))

    def test_a_package_attribute_into_an_unreadable_sub_package_is_a_writer(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            self.tree(e, {"__init__.py": "", "clock.py": "def tick(p):\n    open(p, 'w').write('1')\n"})
            self.tree(d, {"__init__.py": "", "core.py": "import sampo\ndef note(p):\n    sampo.base.clock.tick(p)\n"})
            os.symlink(e, os.path.join(d, "base"))
            self.assertIn("note", g._build_index(d)["modules"]["sampo.core"]["writers"])

    def test_a_relative_import_resolves_from_its_package(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "core.py": "def note(p):\n    open(p, 'w').write('1')\n",
                          "base/__init__.py": "",
                          "base/text.py": "from ..core import note\ndef show(p):\n    note(p)\n",
                          "base/escape.py": "from ... import nothing\ndef go():\n    nothing()\n",
                          "base/plain.py": "def ok():\n    return 1\n"})
            mods = g._build_index(d)["modules"]
            self.assertIn("show", mods["sampo.base.text"]["writers"], "..core from sampo.base is sampo.core")
            self.assertIn("go", mods["sampo.base.escape"]["writers"], "a relative import above the tree is unknown")
            self.assertIn("ok", mods["sampo.base.plain"]["safe"])

    def test_a_star_import_of_a_sampo_module_makes_its_importers_writers(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n",
                          "star.py": "from sampo.pure import *\ndef go():\n    return ok()\n"})
            self.assertIn("go", g._build_index(d)["modules"]["sampo.star"]["writers"])

    def test_a_file_and_a_package_of_one_name_refuse_the_index(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "foo.py": "def w(p):\n    open(p, 'w').write('1')\n",
                          "foo/__init__.py": "def r():\n    return 1\n",
                          "caller.py": "from sampo.foo import r\ndef go():\n    r()\n"})
            with self.assertRaisesRegex(g.IndexBroken, "^ModuleCollision$"):
                g._build_index(d)

    def test_a_tree_past_the_depth_cap_refuses_the_index(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"/".join(["p"] * k + ["__init__.py"]): "" for k in range(41)})  # 40 packages, each in the last
            with self.assertRaisesRegex(g.IndexBroken, "^TooDeep$"):
                g._build_index(d)

    def test_an_init_that_re_exports_an_unreadable_sub_package_makes_its_importers_writers(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            self.tree(e, {"__init__.py": "", "clock.py": "def tick(p):\n    open(p, 'w').write('1')\n"})
            self.tree(d, {"__init__.py": "from . import base\n",
                          "core.py": "import sampo\ndef note(p):\n    sampo.base.clock.tick(p)\n"})
            os.symlink(e, os.path.join(d, "base"))
            self.assertIn("note", g._build_index(d)["modules"]["sampo.core"]["writers"],
                          "sampo.base is no index module: the __init__'s re-export is unknown")

    def test_a_module_re_exporting_a_name_from_an_unreadable_module_makes_its_importers_writers(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            self.tree(e, {"__init__.py": "", "clock.py": "def tick(p):\n    open(p, 'w').write('1')\n"})
            self.tree(d, {"__init__.py": "",
                          "hub.py": "from sampo.base.clock import tick\n",
                          "caller.py": "from sampo.hub import tick\ndef go(p):\n    tick(p)\n",
                          "chain.py": "import sampo.hub as h\ndef go2(p):\n    h.tick(p)\n",
                          "pure.py": "def ok():\n    return 1\n",
                          "hub2.py": "from sampo.pure import ok\n",
                          "caller2.py": "from sampo.hub2 import ok\ndef fine():\n    return ok()\n"})
            os.symlink(e, os.path.join(d, "base"))
            mods = g._build_index(d)["modules"]
            self.assertIn("go", mods["sampo.caller"]["writers"], "hub's tick is from an unindexed module")
            self.assertIn("go2", mods["sampo.chain"]["writers"], "h.tick is that same re-export, through a module")
            self.assertIn("fine", mods["sampo.caller2"]["safe"], "a re-export of an indexed module's name is read")

    def test_a_non_source_module_file_refuses_the_index(self):
        for name in ("x.cpython-314-x86_64-linux-gnu.so", "x.abi3.so", "x.so", "x.pyc"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                self.tree(d, {"__init__.py": "", "x.py": "def ok():\n    return 1\n"})
                open(os.path.join(d, name), "w").close()
                with self.assertRaisesRegex(g.IndexBroken, "^NonSourceModule$"):
                    g._build_index(d)

    def test_a_non_source_init_refuses_the_index(self):
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "base/__init__.py": ""})
            open(os.path.join(d, "base", "__init__.cpython-314-x86_64-linux-gnu.so"), "w").close()
            with self.assertRaisesRegex(g.IndexBroken, "^NonSourceModule$"):
                g._build_index(d)
        with tempfile.TemporaryDirectory() as d:  # a package with no source __init__, only a bytecode one
            self.tree(d, {"__init__.py": ""})
            os.makedirs(os.path.join(d, "base"))
            open(os.path.join(d, "base", "__init__.pyc"), "w").close()
            with self.assertRaisesRegex(g.IndexBroken, "^NonSourceModule$"):
                g._build_index(d)

    def test_a_non_source_fmguard_beside_the_tree_refuses_the_index(self):
        with tempfile.TemporaryDirectory() as lib:
            root = os.path.join(lib, "sampo")
            self.tree(root, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            open(os.path.join(lib, "fmguard.cpython-314-x86_64-linux-gnu.so"), "w").close()
            with self.assertRaisesRegex(g.IndexBroken, "^NonSourceModule$"):
                g._build_index(root)

    def test_a_pycache_folder_is_not_a_module_folder(self):
        # Python loads a sourceless module only from beside its name, never from __pycache__ (a cache of a source)
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n",
                          f"__pycache__/pure.{sys.implementation.cache_tag}.pyc": ""})
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_planted_bytecode_for_a_module_refuses_the_index(self):
        # T-11028 (review 3): Python runs a __pycache__ .pyc in place of its source when the header matches the source's
        # mtime and size; a body that isn't what the source compiles to is planted, Python's own cache of it is not
        import py_compile
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            py_compile.compile(src, cfile=_source_cache(src), doraise=True)
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"], "Python's own cache is not planted")
            self._honest_cache(src, b"planted")
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                g._build_index(d)

    def _honest_cache(self, src, body, level=0, pyc=None):
        """A timestamp .pyc for `src` whose header matches it, holding `body` (marshalled bytes), at optimization
        `level` (0: the default tag, 1: opt-1 as python -O reads, 2: opt-2 as python -OO reads), at `pyc` if given."""
        st = os.stat(src)
        pyc = pyc or _source_cache(src, level)
        os.makedirs(os.path.dirname(pyc), exist_ok=True)
        with open(pyc, "wb") as f:
            f.write(_cache_header(stamp=st) + body)

    def _other_code(self, src, level):
        """Valid marshal of code that differs from `src` (returns 2, not 1), compiled at `level`: a planted body Python
        runs. A refusal of it shows the code is compared, not merely that the bytes aren't marshal (T-11359 review)."""
        import marshal
        return marshal.dumps(compile("def ok():\n    assert True\n    return 2\n", src, "exec", dont_inherit=True,
                                     optimize=min(level, 2)))

    def test_a_planted_opt_1_or_opt_2_cache_refuses_the_index(self):
        # T-11359: python -O imports M.cpython-314.opt-1.pyc and -OO opt-2.pyc, so a planted one is what runs; the check
        # read only the default tag. Each planted optimization tag refuses the index and changes the stamp.
        import marshal
        source = "def ok():\n    assert True\n    return 1\n"
        for level in (1, 2):
            with self.subTest(level=level), tempfile.TemporaryDirectory() as d:
                self.tree(d, {"__init__.py": "", "pure.py": source})
                src = os.path.join(d, "pure.py")
                stamp0 = g._index_stamp(d, g._index_files(d))
                code = compile(source, src, "exec", dont_inherit=True, optimize=level)
                self._honest_cache(src, marshal.dumps(code), level)
                self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"],
                              "an honest cache at its own level is not planted")
                stamp1 = g._index_stamp(d, g._index_files(d))
                self.assertNotEqual(stamp0, stamp1, "the cache at its level is in the stamp")
                self._honest_cache(src, self._other_code(src, level), level)
                self.assertNotEqual(stamp1, g._index_stamp(d, g._index_files(d)), "a changed cache changes the stamp")
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    def test_a_planted_opt_3_cache_from_python_OOO_refuses_the_index(self):
        # T-11359 (adversary review): python -OOO reads M.cpython-314.opt-3.pyc, and no fixed tag list covers it: every
        # opt-N cache beside the source is checked at its level and stamped.
        import marshal
        source = "def ok():\n    assert True\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            stamp0 = g._index_stamp(d, g._index_files(d))
            # compile takes optimize up to 2 only: -OOO compiles as -OO (CPython treats every level from 2 up alike)
            self._honest_cache(src, marshal.dumps(compile(source, src, "exec", dont_inherit=True, optimize=2)), 3)
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"],
                          "an honest opt-3 cache at its own level is not planted")
            stamp1 = g._index_stamp(d, g._index_files(d))
            self.assertNotEqual(stamp0, stamp1, "an opt-3 cache is in the stamp")
            self._honest_cache(src, self._other_code(src, 3), 3)
            self.assertNotEqual(stamp1, g._index_stamp(d, g._index_files(d)), "a changed opt-3 cache changes the stamp")
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                g._build_index(d)

    def test_an_upper_case_opt_N_cache_is_found_and_checked(self):
        # T-11359 (review): on a case-insensitive filesystem PURE.cpython-314.OPT-3.PYC is the file python -OOO opens as
        # pure.cpython-314.opt-3.pyc; the listing matches the names case-insensitively, so that level is checked
        import marshal
        source = "def ok():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            base = g._pyc_of(src)
            upper = os.path.join(os.path.dirname(base), os.path.basename(base)[:-len(".pyc")].upper() + ".OPT-3.PYC")
            # compile takes optimize up to 2 only: -OOO compiles as -OO
            honest = marshal.dumps(compile(source, src, "exec", dont_inherit=True, optimize=2))
            self._honest_cache(src, honest, 3, pyc=upper)
            pairs, unlisted = g._pyc_files(src)
            self.assertIn((3, upper), pairs, "an upper-case opt-3 cache is listed, and checked at the name it has")
            self.assertFalse(unlisted)
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"],
                          "an honest upper-case cache at its own level is not planted")
            self._honest_cache(src, self._other_code(src, 3), 3, pyc=upper)
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                g._build_index(d)

    def test_a_cache_of_another_interpreters_tag_refuses_the_index(self):
        # T-11359 (review): a planted pure.<other tag>.opt-1.pyc runs under another Python; this guard can't compile it
        # to check, so the index is refused, and a folder that is listed is not vouched for by its own tag alone
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            self.assertEqual(g._foreign_pycs(src), [foreign])
            with self.assertRaises(g.IndexBroken) as cm:
                g._build_index(d)
            self.assertIn("ForeignBytecode", str(cm.exception))

    def test_t11085_a_live_foreign_cache_is_still_refused_and_the_refusal_names_its_file(self):
        """T-11085: the refusal of a foreign-tag cache that could run names that .pyc, so the user can find and delete it
        (the fail-closed refusal itself stays). The twin: a stale one that can't run still builds the index."""
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            st = os.stat(src)
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"], "stale: it can't run, so it passes")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)  # its header matches the source again: it can run
            with self.assertRaises(g.IndexBroken) as cm:
                g._build_index(d)
            self.assertIn("ForeignBytecode", str(cm.exception))
            self.assertIn(os.path.basename(foreign), str(cm.exception), "the refusal names the foreign cache file")

    def test_a_stale_cache_of_another_interpreters_tag_does_not_refuse_the_index(self):
        # T-11729 (review): a cpython-313 cache whose header no longer matches can't run, so it is not refused (a
        # stale one left after an upgrade would otherwise refuse every call); it stays in the stamp
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            st = os.stat(src)
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
            self.assertEqual(g._foreign_pycs(src), [foreign])
            self.assertEqual(g._live_foreign_pycs(src), [])
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_stale_foreign_cache_rewritten_to_match_refuses_the_index(self):
        # T-11729 (review): a stale cache whose header is rewritten to match the source can run, so the index refuses
        # it; the stamp changes with the rewrite, so an index built before it is not reused
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            st = os.stat(src)
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
            stamp0 = g._index_stamp(d, g._index_files(d))
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            self.assertEqual(g._live_foreign_pycs(src), [foreign])
            self.assertNotEqual(g._index_stamp(d, g._index_files(d)), stamp0)
            with self.assertRaises(g.IndexBroken) as cm:
                g._build_index(d)
            self.assertIn("ForeignBytecode", str(cm.exception))

    def test_a_hash_based_foreign_cache_refuses_the_index_whatever_the_mtime(self):
        # T-11729 (review): a hash-based cache (flags != 0) ignores the source's mtime, so it can run and is refused
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            os.makedirs(os.path.dirname(foreign), exist_ok=True)
            with open(foreign, "wb") as f:
                f.write(_cache_header(magic=b"\0" * 4) + b"\0" * 4)
            self.assertEqual(g._live_foreign_pycs(src), [foreign])
            with self.assertRaisesRegex(g.IndexBroken, "^ForeignBytecode:"):
                g._build_index(d)

    def test_a_foreign_cache_that_appears_after_the_index_changes_the_stamp(self):
        # T-11729: an index built before another tag's cache existed is not reused once it does
        import sys
        other = "cpython-311" if sys.implementation.cache_tag != "cpython-311" else "cpython-312"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            stamp0 = g._index_stamp(d, g._index_files(d))
            foreign = os.path.join(os.path.dirname(g._pyc_of(src)), f"pure.{other}.opt-1.pyc")
            self._honest_cache(src, b"\0" * 4, 1, pyc=foreign)
            self.assertNotEqual(stamp0, g._index_stamp(d, g._index_files(d)))

    def test_a_lock_file_named_like_a_module_is_not_a_module(self):
        # T-11729 (review): an editor's lock file .#pure.py, a dangling link, is no module Python can import: it neither
        # refuses the index nor makes the modules beside it unknown
        if not hasattr(os, "symlink"):
            self.skipTest("no symlinks on this platform")
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            try:
                os.symlink(os.path.join(d, "nowhere"), os.path.join(d, ".#pure.py"))
            except OSError:
                self.skipTest("cannot create a symlink here")
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_regular_source_past_the_read_cap_has_no_entry_but_does_not_refuse_the_index(self):
        # T-11729 (review): a large regular module is not a special file; its names are unknown, the rest still index
        # and its import runs its writes, so a plain import of it is refused (import_writes), not passed
        import unittest.mock
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n", "big.py": "x = 1\n" * 50})
            with unittest.mock.patch.object(g, "_READ_CAP", 100):
                idx = g._build_index(d)
            self.assertTrue(idx["modules"]["sampo.big"]["import_writes"])
            self.assertEqual(idx["modules"]["sampo.big"]["safe"], [])
            self.assertIn("ok", idx["modules"]["sampo.pure"]["safe"])

    def test_an_unparsable_module_is_refused_on_import_and_its_names_are_unknown(self):
        # T-11729 (review): a module that doesn't parse has no names, and its import still runs its writes
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n", "bad.py": "def (\n"})
            mods = g._build_index(d)["modules"]
            self.assertTrue(mods["sampo.bad"]["import_writes"])
            self.assertEqual(mods["sampo.bad"]["writers"], [])
            self.assertEqual(mods["sampo.bad"]["safe"], [])
            self.assertIn("ok", mods["sampo.pure"]["safe"])

    def test_the_cache_path_is_the_sources_own_pycache_even_with_a_pycache_prefix(self):
        # T-11729 (review): cache_from_source would put it under sys.pycache_prefix; the source's __pycache__ is meant
        import sys
        with mock.patch.object(sys, "pycache_prefix", "/nonexistent-prefix"):
            tag = sys.implementation.cache_tag
            self.assertEqual(g._pyc_of(os.path.join("/t", "sampo", "a.py")),
                             os.path.join("/t", "sampo", "__pycache__", f"a.{tag}.pyc"))
            self.assertEqual(g._pyc_of(os.path.join("/t", "sampo", "a.py"), 1),
                             os.path.join("/t", "sampo", "__pycache__", f"a.{tag}.opt-1.pyc"))

    def test_the_detached_build_gets_the_pycache_prefix_the_stamp_was_taken_with(self):
        # T-11729 (review): -I ignores PYTHONPYCACHEPREFIX, so the child must be given the prefix as -X, or its stamp differs
        import sys
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            self.tree(d, {"__init__.py": "", "pure.py": "x = 1\n"})
            stamp = g._index_stamp(d, g._index_files(d))
            with mock.patch.object(sys, "pycache_prefix", "/x/prefix"), mock.patch("subprocess.Popen") as popen:
                self.assertTrue(g._index_spawn(d, cache, stamp))
            argv = popen.call_args[0][0]
            self.assertIn("pycache_prefix=/x/prefix", argv)

    def test_a_latin_1_coding_cookie_module_is_indexed(self):
        # T-11729 (review): Python imports a module whose coding cookie names latin-1; the index reads it as Python does
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": ""})
            with open(os.path.join(d, "pure.py"), "wb") as f:
                f.write("# -*- coding: latin-1 -*-\ndef ok():\n    return 'caf\xe9'\n".encode("latin-1"))
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_read_that_changed_and_was_restored_before_the_post_check_refuses_the_build(self):
        # T-11729 (review, Windows): the stamp can't see an edit undone before its post-check; the bytes the build read
        # are compared with the tree when it ends, so an index of the transient content is not stored
        import unittest.mock
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            stamp = g._index_stamp(d, g._index_files(d))
            real = g._build_index

            def build_then_transient_read(root, reads=None):
                idx = real(root, reads)
                reads.setdefault(src, []).append(b"def ok():\n    return 2\n")  # what the build read mid-edit
                return idx

            with unittest.mock.patch.object(g, "_build_index", build_then_transient_read):
                with self.assertRaisesRegex(g.IndexBroken, "^TreeChanged$"):
                    g._build_stamped(d, stamp)

    def test_a_source_edited_and_restored_during_the_build_is_refused(self):
        # T-11359 (review): an edit made during the build and undone, mtime restored, before the post-check must not
        # store the index of the transient content: the change time still shows the edit (POSIX only)
        import time
        import unittest.mock
        if os.name == "nt":
            self.skipTest("the change time is the creation time on Windows")
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            st = os.stat(src)
            stamp = g._index_stamp(d, g._index_files(d))
            real = g._build_index

            def build_then_edit_and_restore(root, reads=None):
                idx = real(root, reads)
                time.sleep(0.05)  # a coarse clock must tick before the change time moves
                with open(src, "w", encoding="utf-8") as f:
                    f.write("def ok():\n    return 2\n")
                with open(src, "w", encoding="utf-8") as f:
                    f.write("def ok():\n    return 1\n")
                os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns))
                return idx

            with unittest.mock.patch.object(g, "_build_index", build_then_edit_and_restore):
                with self.assertRaisesRegex(g.IndexBroken, "^TreeChanged$"):
                    g._build_stamped(d, stamp)

    def test_a_regular_file_is_read_in_binary_mode(self):
        # T-11359 (review, Windows): the source is opened with O_BINARY, so CRLF and a Ctrl-Z stay as written
        import unittest.mock
        real_open = os.open
        seen = []

        def spy(p, flags, *rest):
            seen.append(flags)
            return real_open(p, os.O_RDONLY)

        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.py")
            with open(path, "wb") as f:
                f.write(b"a\r\nb\x1a")
            with unittest.mock.patch.object(os, "O_BINARY", 0x8000, create=True):
                with unittest.mock.patch("os.open", side_effect=spy):
                    _, data = g._read_regular(path)
        self.assertTrue(seen[-1] & 0x8000, "the open asks for binary mode")
        self.assertEqual(data, b"a\r\nb\x1a")

    def test_a_cache_past_the_read_cap_refuses_the_index(self):
        # T-11359 (review): a cache past _READ_CAP is refused unread, as Python would run it unread
        import unittest.mock
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            os.makedirs(os.path.dirname(g._pyc_of(src)), exist_ok=True)
            with open(g._pyc_of(src), "wb") as f:
                f.write(b"\0" * 100)
            with unittest.mock.patch.object(g, "_READ_CAP", 64):
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    def test_a_tree_that_changes_while_it_is_built_is_not_stored_under_its_old_stamp(self):
        # T-11359 (review): the stamp is taken before the build reads the tree; a source changed in between must not
        # store the new tree's index under the old stamp (the next call stamps and builds again)
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as cache:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            real = g._build_index

            def build_then_edit(root, reads=None):
                idx = real(root, reads)
                with open(src, "w", encoding="utf-8") as f:
                    f.write("def ok():\n    return 2\n")
                return idx

            g._build_index = build_then_edit
            try:
                with self.assertRaisesRegex(g.IndexBroken, "^TreeChanged$"):
                    g._writer_index(d, cache)
            finally:
                g._build_index = real
            self.assertEqual(os.listdir(cache), [], "no index is stored under the stamp the build didn't match")

    def test_an_unlistable_pycache_refuses_the_index(self):
        # T-11359 (review): a __pycache__ that can't be listed hides its opt-N caches, so the index is refused rather than
        # vouched for; an honest cache alone passes while the folder can be listed. The folder's listing is made to fail
        # (EACCES) rather than chmod'ed, because a root user lists any folder whatever its mode (T-11729 review).
        import errno
        import marshal
        source = "def ok():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            self._honest_cache(src, marshal.dumps(compile(source, src, "exec", dont_inherit=True)))
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])
            pycache = os.path.dirname(g._pyc_of(src))
            real_listdir = os.listdir

            def unlistable(p="."):
                if os.path.abspath(p) == os.path.abspath(pycache):
                    raise PermissionError(errno.EACCES, "Permission denied", p)
                return real_listdir(p)

            with mock.patch.object(g.os, "listdir", unlistable):
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    def test_an_opt_1_cache_that_cannot_be_read_refuses_the_index(self):
        # T-11729 (review): a planted opt-1 cache that exists but can't be read once (EACCES, EMFILE, a sharing violation)
        # is refused, not judged unplanted: python -O runs it whatever the guard could read
        import errno
        source = "def ok():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            pyc = g._pyc_of(src, 1)
            self._honest_cache(src, b"", 1)
            real_read = g._read_regular

            def unreadable(p, reads=None):
                if os.path.abspath(p) == os.path.abspath(pyc):
                    raise PermissionError(errno.EACCES, "Permission denied", p)
                return real_read(p, reads)

            with mock.patch.object(g, "_read_regular", unreadable):
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"), "needs POSIX FIFOs")
    def test_a_fifo_swapped_in_after_stat_never_blocks_a_source_or_cache_read(self):
        # T-13870: replace an ordinary entry between the stamp's stat and its open.
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "pure.py")
            for path in (src, g._pyc_of(src)):
                with self.subTest(path=path):
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, "wb") as f:
                        f.write(b"fixture")
                    real_open = os.open
                    opened = []

                    def swap(name, flags):
                        self.assertEqual(name, path)
                        self.assertTrue(flags & os.O_NONBLOCK, "refuse a blocking open before creating the FIFO")
                        os.remove(name)
                        os.mkfifo(name)
                        opened.append(real_open(name, flags))
                        return opened[0]

                    with mock.patch.object(os, "open", side_effect=swap), \
                            mock.patch.object(os, "fstat", wraps=os.fstat) as descriptor:
                        with self.assertRaisesRegex(ValueError, "^not a regular file$"):
                            g._stamp_part(path, {}, 0, {})
                        descriptor.assert_any_call(opened[0])
                    with self.assertRaises(OSError):
                        os.fstat(opened[0])

    def test_a_fifo_source_refuses_the_index_without_blocking(self):
        # T-11359 (review): a FIFO named as a module would block the build's read of it; the walk refuses it unread
        if not hasattr(os, "mkfifo"):
            self.skipTest("no FIFOs on this platform")
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            os.remove(src)
            os.mkfifo(src)
            with _never_blocks(), self.assertRaisesRegex(g.IndexBroken, "^SpecialSource$"):
                g._index_files(d)

    def test_a_special_file_where_a_cache_is_refuses_the_index_without_blocking(self):
        # T-11359 (review): a FIFO planted at a cache path would block a plain open; it is refused unread, and the
        # stamp still builds over it
        if not hasattr(os, "mkfifo"):
            self.skipTest("no FIFOs on this platform")
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            os.makedirs(os.path.dirname(g._pyc_of(src)))
            os.mkfifo(g._pyc_of(src))
            with _never_blocks():
                g._index_stamp(d, g._index_files(d))
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    def test_the_block_guard_fails_a_read_that_waits_for_a_writer(self):  # T-11765: else the two tests above prove nothing
        with tempfile.TemporaryDirectory() as d:
            pipe = os.path.join(d, "p")
            os.mkfifo(pipe)
            with self.assertRaisesRegex(AssertionError, "still blocked"), _never_blocks(1):
                open(pipe, "rb").close()

    def test_a_superscript_level_is_no_level_of_a_cache(self):
        # T-11090: "\u00b2".isdigit() is true. The planted body has a header that matches the source, so a reading that takes
        # the name for level 0, or for level 2, calls it planted; Python never opens a cache of that name
        import marshal
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            base = g._pyc_of(src)
            os.makedirs(os.path.dirname(base))
            planted = _cache_header(stamp=os.stat(src)) + marshal.dumps(compile("def ok():\n    return 2\n", src, "exec"))
            odd = base.removesuffix(".pyc") + ".opt-\u00b2.pyc"
            with open(odd, "wb") as f:
                f.write(planted)
            self.assertNotIn(odd, [pyc for _, pyc in g._pyc_files(src)[0]])
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])
            os.rename(odd, base)
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):  # the same bytes under a name Python opens
                g._build_index(d)

    def test_the_guard_s_source_stamp_is_the_one_python_writes(self):  # T-14246: header bytes 8 to 16 of a real cache
        import py_compile
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "pure.py")
            with open(src, "w") as f:
                f.write("x = 1\n")
            with open(py_compile.compile(src, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP), "rb") as f:
                head = f.read(16)
            self.assertEqual(head[8:16], g._pyc_source_stamp(os.stat(src)))
            self.assertEqual(head, _cache_header(stamp=os.stat(src)))

    def test_a_source_mtime_change_alone_changes_the_stamp(self):
        # T-11359 (review): Python runs a cache whose header matches the source's mtime, so the mtime is in the stamp
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            stamp0 = g._index_stamp(d, g._index_files(d))
            st = os.stat(src)
            os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))
            self.assertNotEqual(stamp0, g._index_stamp(d, g._index_files(d)))

    def test_a_same_size_rewrite_with_its_mtime_restored_changes_the_stamp(self):
        # T-11359 (review): os.utime can restore st_mtime_ns after an in-place rewrite of the same length; the stamp
        # hashes the cache's contents, so the rewrite changes it on every platform (no change time is read)
        import marshal
        source = "def ok():\n    assert True\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            self._honest_cache(src, marshal.dumps(compile(source, src, "exec", dont_inherit=True, optimize=1)), 1)
            pyc = g._pyc_of(src, 1)
            st = os.stat(pyc)
            stamp0 = g._index_stamp(d, g._index_files(d))
            with open(pyc, "rb") as f:
                data = bytearray(f.read())
            data[-1] ^= 0xFF  # same length
            with open(pyc, "wb") as f:
                f.write(bytes(data))
            os.utime(pyc, ns=(st.st_atime_ns, st.st_mtime_ns))
            self.assertEqual(os.stat(pyc).st_mtime_ns, st.st_mtime_ns)
            self.assertNotEqual(stamp0, g._index_stamp(d, g._index_files(d)), "a restored mtime does not hide a rewrite")

    def test_every_optimization_tag_is_checked_and_stamped_against_its_level(self):
        # T-11359: each tag's body is compared with the source compiled at that tag's level, not at this process's
        import marshal
        source = '"""doc."""\ndef ok():\n    assert True\n    return 1\n'
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            for level in (0, 1, 2):
                with self.subTest(level=level):
                    code = compile(source, src, "exec", dont_inherit=True, optimize=level)
                    self._honest_cache(src, marshal.dumps(code), level)
                    self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])
            # each tag holding the body of another level (the asserts of level 0 kept or dropped) is planted there
            for tag, other in ((0, 1), (1, 0), (2, 1)):
                with self.subTest(tag=tag, other=other):
                    for level in (0, 1, 2):  # only this tag's cache is wrong: the others are honest again
                        self._honest_cache(src, marshal.dumps(compile(source, src, "exec", dont_inherit=True,
                                                                      optimize=other if level == tag else level)), level)
                    with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                        g._build_index(d)

    def test_an_honest_cache_whose_marshal_bytes_differ_is_not_planted(self):
        # T-11272: marshal's back-reference flags follow refcounts, so the same code object marshals to other bytes in
        # another process; Python runs that cache as the source, so the index must not call it planted
        import marshal
        source = "def ok():\n    return 1\n\nNAMES = ('ok', 'ok', 'two')\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            code = compile(source, src, "exec", dont_inherit=True, optimize=-1)
            body = marshal.dumps(code, 2)  # version 2: no back-references at all, the same object
            self.assertNotEqual(body, marshal.dumps(code), "the fixture must differ in bytes from a fresh dump")
            self.assertEqual(marshal.loads(body), code)
            self._honest_cache(src, body)
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_cache_compiled_under_another_path_is_not_planted(self):
        # T-11272: a tree copied with its mtimes keeps caches whose co_filename names the old path; importlib fixes the
        # name up and runs them as this source
        import marshal
        source = "def ok():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            self._honest_cache(src, marshal.dumps(compile(source, "/elsewhere/sampo/pure.py", "exec", dont_inherit=True)))
            self.assertIn("ok", g._build_index(d)["modules"]["sampo.pure"]["safe"])

    def test_a_cache_whose_code_differs_from_the_source_is_planted_however_it_was_marshalled(self):
        import marshal
        source = "def ok():\n    return 1\n"
        for other in ("def ok():\n    return 2\n", "def ok():\n    return 1\nimport os\n", "def ko():\n    return 1\n",
                      "def ok():\n    x = 1\n    return x\n"):
            with tempfile.TemporaryDirectory() as d:
                self.tree(d, {"__init__.py": "", "pure.py": source})
                src = os.path.join(d, "pure.py")
                for version in (2, marshal.version):
                    self._honest_cache(src, marshal.dumps(compile(other, src, "exec", dont_inherit=True), version))
                    with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:", msg=f"{other!r} v{version}"):
                        g._build_index(d)

    def test_a_cache_with_a_specialized_opcode_and_chosen_cache_bytes_is_planted(self):
        # review (T-11272): code == and co_code read the bytecode deoptimized with zeroed caches, while marshal.loads keeps
        # a specialized opcode and the cache bytes as written; Python would run those, so the cache is planted
        import dis
        import marshal
        import opcode
        names = (getattr(opcode, "_specializations", None) or {}).get("LOAD_ATTR") or []
        if not names or not hasattr(compile("1", "x", "eval"), "_co_code_adaptive"):
            self.skipTest("this Python has no specialized LOAD_ATTR")
        source = "def f(o):\n    return o.x + 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            code = compile(source, src, "exec", dont_inherit=True, optimize=-1)
            fn = next(k for k in code.co_consts if hasattr(k, "co_code"))
            raw, base = fn.co_code, opcode.opmap["LOAD_ATTR"]
            at = next(i for i in range(0, len(raw), 2) if raw[i] == base)
            evil = bytearray(raw)
            spec = getattr(opcode, "_specialized_opmap", None) or dis._all_opmap  # 3.12 numbers them in dis
            evil[at], evil[at + 2], evil[at + 3] = spec[names[0]], 0x7F, 0x7F
            blob = marshal.dumps(code)
            self.assertEqual(blob.count(raw), 1, "control: the bytecode appears once in the dump")
            body = blob.replace(raw, bytes(evil))
            self.assertEqual(marshal.loads(body), code, "control: == alone cannot see it")
            self._honest_cache(src, body)
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                g._build_index(d)

    def test_a_nested_function_that_differs_only_in_what_code_eq_may_ignore_is_planted(self):
        # review (T-11272): pins _CODE_EXTRA and the walk into nested code objects
        import marshal
        source = "def f(o):\n    return o.x + 1\n"
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": source})
            src = os.path.join(d, "pure.py")
            code = compile(source, src, "exec", dont_inherit=True, optimize=-1)
            at, fn = next((i, k) for i, k in enumerate(code.co_consts) if hasattr(k, "co_code"))
            for change in ({"co_stacksize": fn.co_stacksize + 7}, {"co_qualname": "g"}):
                consts = list(code.co_consts)
                consts[at] = fn.replace(**change)
                self._honest_cache(src, marshal.dumps(code.replace(co_consts=tuple(consts))))
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:", msg=str(change)):
                    g._build_index(d)

    def test_a_cache_body_that_is_no_code_object_is_planted(self):
        import marshal
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            for body in (marshal.dumps(("not", "code")), b"\xff\x00garbage"):
                self._honest_cache(src, body)
                with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                    g._build_index(d)

    def test_an_unchecked_hash_based_bytecode_for_a_module_refuses_the_index(self):
        # T-11028 (review 4): flags 1 is hash-based and unchecked: Python runs that body without reading the source
        with tempfile.TemporaryDirectory() as d:
            self.tree(d, {"__init__.py": "", "pure.py": "def ok():\n    return 1\n"})
            src = os.path.join(d, "pure.py")
            cache = _source_cache(src)
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            with open(cache, "wb") as f:
                f.write(_cache_header() + b"planted")
            with self.assertRaisesRegex(g.IndexBroken, "^PlantedBytecode:"):
                g._build_index(d)


class MissTuples(unittest.TestCase):
    """T-14245: a name the index can't read is a _Miss with its module, its name and its final flag: False for an
    unindexed submodule, True for a name taken through an indexed module."""

    def test_both_kinds_of_miss_carry_their_final_flag(self):
        import ast
        tree = ast.parse("import sampo as s\n\ndef f():\n    s.gone.write()\n    s.core.write()\n")
        misses = g._index_module("sampo.a", tree, {"sampo", "sampo.core", "sampo.a"}, ast, None)[-1]
        got = {m for ms in misses.values() for m in ms}
        self.assertTrue(all(isinstance(m, g._Miss) for m in got))
        self.assertIn(g._Miss("sampo", "gone", False), got)
        self.assertIn(g._Miss("sampo.core", "write", True), got)


class ConfinedWriters(GuardCase):
    """T-7453, T-7454 (the T-6626 audit): os.symlink, os.makedirs, os.chmod and the other writers only a confined session's
    gate read (_CONFINED_WRITE_API) wrote Sampo's state folder unrefused from an unconfined one. T-11869's bare-name walk
    reads them in every session; each is refused at the state folder and passes at the repo (an ordinary run unchanged)."""

    def state(self, code):
        return self.bash(py(code.format(target=os.path.join(self.fhome, "state", "x.json"))))

    def repo_(self, code):
        return self.bash(py(code.format(target=os.path.join(self.repo, "x.json"))))

    SHAPES = (
        "import os; os.makedirs(\"{target}\")",
        "import os; os.chmod(\"{target}\", 0o600)",
        "import os; os.symlink(\"/tmp/sampo-guard-x\", \"{target}\")",
        "import os; os.mkdir(\"{target}\")",
        "import os; os.truncate(\"{target}\", 0)",
        "from pathlib import Path; Path(\"{target}\").mkdir()",
        "from pathlib import Path; Path(\"{target}\").symlink_to(\"/tmp/sampo-guard-x\")",
        "from pathlib import Path; Path(\"{target}\").chmod(0o600)",
    )

    def test_an_unconfined_session_is_refused_the_writers_only_a_confined_one_read(self):
        os.makedirs(os.path.join(self.fhome, "state"), exist_ok=True)
        for code in self.SHAPES:
            with self.subTest(code=code):
                self.assertIsNotNone(self.state(code), code)

    def test_focused_and_unfocused_imported_writer_refuse_the_state_folder(self):
        for target in ('join("{fhome}", "state", "x.json")', '"{fhome}" + "/state/x.json"'):
            code = 'from os import remove; from os.path import join; remove(' + target + ')'
            for task in (None, "T-0007"):
                with self.subTest(task=task, target=target):
                    self.assertBlocked(self.bash(py(code), task=task), "state-direct")
                    self.assertIsNone(self.bash(py(code.replace("{fhome}", "{repo}")), task=task))

    def test_shutil_writers_into_the_state_folder_are_refused_by_name_and_by_bare_name(self):  # T-11951
        # shutil.copy/copyfile/move named the state folder by path, or by a bare name from inside it, passed the gate
        os.makedirs(os.path.join(self.fhome, "state"), exist_ok=True)
        target = os.path.join(self.fhome, "state", "x.json")
        for name in ("copy", "copyfile", "move"):
            code = f'import shutil; shutil.{name}("/tmp/sampo-guard-x", "{target}")'
            with self.subTest(by="path", code=code):
                self.assertIsNotNone(self.bash(py(code)), code)
            code = f'import shutil; shutil.{name}("x.json", "y.json")'
            with self.subTest(by="bare name", code=code):
                self.assertIsNotNone(self.bash(py(code), cwd=os.path.join(self.fhome, "state")), code)
        code = 'import shutil; shutil.move("x.json", "/tmp/sampo-guard-out")'  # a bare name out of the folder deletes from it
        with self.subTest(by="bare name out", code=code):
            self.assertIsNotNone(self.bash(py(code), cwd=os.path.join(self.fhome, "state")), code)

    def test_the_same_writers_at_the_repo_pass(self):
        for code in self.SHAPES:
            with self.subTest(code=code):
                self.assertIsNone(self.repo_(code), code)


class WriterPrebuildCLI(ForemanTestCase):
    """The prebuild uses the existing Ward cache and cannot hold a completed land hostage."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def console(self, *words):
        import sys
        from sampo import cli
        with mock.patch.object(sys, "argv", ["sampo", *words]):
            return cli.main()

    def test_only_completed_outer_lands_and_installs_warm(self):
        from sampo import cli, lanes, setup
        with mock.patch.object(lanes, "cmd_lane", return_value=0) as lane, \
                mock.patch.object(setup, "cmd_install", return_value=None), \
                mock.patch.object(lanes, "warm_writer_index") as warm:
            for verb in ("train", "land", "merge"):
                self.assertEqual(self.console("lane", verb, "T-0001"), 0)
            self.assertEqual(self.console("install-user"), 0)
            self.assertEqual(warm.call_count, 4)
            warm.reset_mock()
            self.console("lane", "list")
            self.console("install-user", "--dry-run")
            self.console("install-user", "--record-disabled", "example")
            self.console("lane", "land", "--dry-run")
            cli.main(["lane", "land"])  # a hook's in-process CLI never requests a child
            lane.return_value = 1
            self.assertEqual(self.console("lane", "train", "T-0001"), 1)
            warm.assert_not_called()
            lane.return_value = 0
            warm.side_effect = OSError("full")
            self.assertEqual(self.console("lane", "land"), 0)
            warm.assert_called_once()

    def test_a_started_builder_and_a_deferred_land_request_one_warm_and_a_failure_changes_nothing(self):  # T-14480
        from sampo import core as c, lanes, train
        tid = self.fm_json("task", "new", "Warm start", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: sh -c 'exit 0'",
                           "--step", "s")["id"]
        lane = self.fm_json("lane", "new", tid)["path"]
        cwd = os.getcwd()
        try:
            os.chdir(lane)
            with mock.patch.object(lanes, "warm_writer_index", return_value=True) as warm:
                self.assertEqual(self.console("lane", "start", tid), 0)
                warm.assert_called_once()
                warm.reset_mock()
                os.chdir(self.repo)  # a start refused from the main worktree requests no warm
                self.assertNotEqual(self.console("lane", "start", tid), 0)
                warm.assert_not_called()
                tid2 = self.fm_json("task", "new", "Warm start two", "--type", "FEATURE", "--tier", "S",
                                    "--ac", "ok :: sh -c 'exit 0'", "--step", "s")["id"]
                lane2 = self.fm_json("lane", "new", tid2)["path"]
                warm.side_effect = OSError("full")  # a failing warm changes no start result
                os.chdir(lane2)
                self.assertEqual(self.console("lane", "start", tid2), 0)
                warm.assert_called_once()
        finally:
            os.chdir(cwd)
        p = c.find_project(self.repo)
        with mock.patch.object(lanes, "pm_spawn") as spawn, mock.patch.object(lanes, "pm_records", return_value={}), \
                mock.patch.object(lanes, "pm_conflict_due", return_value=False), \
                mock.patch.object(lanes, "warm_writer_index", return_value=True) as warm:
            owed = [True]  # a deferred land's verify: its runner spawns, and the warm follows it
            train.start_verify(p, self.repo, owed)
            spawn.assert_called_once()
            warm.assert_called_once()
            warm.reset_mock()
            warm.side_effect = OSError("full")
            owed = [True]
            train.start_verify(p, self.repo, owed)  # never raises: the spawn stands
            self.assertEqual(spawn.call_count, 2)

    def test_only_an_update_changing_the_running_tree_requests_a_build(self):
        from sampo import lanes, update
        with mock.patch.object(update, "run") as change, mock.patch.object(update, "render", return_value=""), \
                mock.patch.object(lanes, "warm_writer_index") as warm:
            for status in ("current", "plan", "refused"):
                change.return_value = {"status": status}
                self.console("update")
            change.return_value = {"status": "updated"}
            self.console("update", "--repo", self.repo)
            warm.assert_not_called()
            for status in ("updated", "undone"):
                change.return_value = {"status": status}
                self.assertEqual(self.console("update"), 0)
            self.assertEqual(warm.call_count, 2)

    def test_pause_and_background_controls_and_failures(self):
        from sampo import core as c, lanes
        with mock.patch.dict(os.environ), mock.patch.object(c, "panicked", return_value=True) as paused, \
                mock.patch.object(g, "_writer_index", side_effect=g.IndexBroken("no cache")) as lookup:
            for key in ("SAMPO_NO_BACKGROUND", "FOREMAN_NO_BACKGROUND"):
                os.environ.pop(key, None)
            self.assertFalse(lanes.warm_writer_index())
            paused.return_value = False
            for key in ("SAMPO_NO_BACKGROUND", "FOREMAN_NO_BACKGROUND"):
                with mock.patch.dict(os.environ, {key: "1"}):
                    self.assertFalse(lanes.warm_writer_index())
            lookup.assert_not_called()
            self.assertFalse(lanes.warm_writer_index())
            lookup.assert_called_once_with(cache=os.path.join(c.state_dir(), "ward-index"), inline=False)

    def test_an_inline_session_does_not_arm_the_prebuild(self):
        from sampo import cli, serve
        with mock.patch.object(serve, "cmd_run", return_value=0) as run:
            self.assertEqual(self.console("run"), 0)
            self.assertTrue(run.call_args.args[0]._warm_before_dispatch)
            self.assertEqual(cli.main(["run"]), 0)
            self.assertFalse(getattr(run.call_args.args[0], "_warm_before_dispatch", False))


def setUpModule():  # a state folder for the plain TestCases here: never the user's own
    from helpers import module_state
    module_state()


if __name__ == "__main__":
    unittest.main()
