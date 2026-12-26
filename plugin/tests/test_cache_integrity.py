"""T-14035. Exercise cache validators with inert source and trusted compiler output only."""
# map-links: plugin/lib/fmguard.py plugin/lib/sampo/plugins.py
import importlib.util as iu
import marshal
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase
import fmguard as guard
from sampo import plugins


class Bytecode(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.src = Path(folder.name, "example.py")
        self.src.write_bytes(b"value = 1\n")
        self.pyc = Path(guard._pyc_of(str(self.src)))
        self.pyc.parent.mkdir()
        self.code = compile(self.src.read_bytes(), "elsewhere.py", "exec", dont_inherit=True)

    def cache(self, flags, stamp, code):
        self.pyc.write_bytes(iu.MAGIC_NUMBER + struct.pack("<I", flags) + stamp + marshal.dumps(code))

    def refused(self):
        return guard._cache_is_planted(str(self.src), str(self.pyc), 0)

    def test_either_hash_mode_requires_a_matching_header_before_decode(self):
        for flags in (1, 3):
            self.cache(flags, iu.source_hash(b"value = 2\n"), self.code)
            with self.subTest(flags=flags), mock.patch.object(marshal, "loads", return_value=self.code) as decode:
                refused = self.refused()
                decode.assert_not_called()
                self.assertTrue(refused)

    def test_matching_headers_still_require_equivalent_code_in_every_mode(self):
        st = self.src.stat()
        timestamp = struct.pack("<II", int(st.st_mtime), st.st_size)
        other = compile("value = 2", "elsewhere.py", "exec", dont_inherit=True)
        for flags in range(4):
            with self.subTest(flags=flags):
                stamp = iu.source_hash(self.src.read_bytes()) if flags & 1 else timestamp
                self.cache(flags, stamp, self.code)
                self.assertFalse(self.refused())
                self.cache(flags, stamp, other)
                self.assertTrue(self.refused())

    def test_index_issued_under_old_hash_policy_is_obsolete(self):
        old = self.src.with_suffix(".json")
        old.write_text('{"version": 5}', encoding="utf-8")
        self.assertIsNone(guard._index_load(old))

    def test_only_absent_optional_levels_can_be_omitted_from_the_stamp(self):
        root, src = str(self.src.parent), str(self.src)
        files = [("example", src)]
        clean = guard._index_stamp(root, files)
        self.cache(3, iu.source_hash(self.src.read_bytes()), self.code)
        part = guard._stamp_part
        for path, cause in ((str(self.pyc), "UnreadableCache"), (src, "UnreadableSource")):
            for failure in (FileNotFoundError, PermissionError, OSError):
                def interrupted(p, *args):
                    if p == path:
                        raise failure()
                    return part(p, *args)

                with self.subTest(path=path, failure=failure), mock.patch.object(guard, "_stamp_part", interrupted):
                    with self.assertRaisesRegex(guard.IndexBroken, cause):
                        guard._index_stamp(root, files, {})
        self.pyc.unlink()
        self.assertEqual(guard._index_stamp(root, files), clean)

    def test_cache_without_a_readable_source_cannot_be_verified(self):
        self.cache(1, iu.source_hash(self.src.read_bytes()), self.code)
        self.src.unlink()
        with mock.patch.object(marshal, "loads") as decode:
            self.assertTrue(self.refused())
            decode.assert_not_called()


class Prefix(unittest.TestCase):
    def setUp(self):
        # The request is parsed as text only. No interpreter is started.
        self.cwd = str(Path(guard._index_root()).parent)
        self.read = "python3 -c 'import sampo.core'"
        env = mock.patch.dict(os.environ, {k: "" for k in (*guard._PY_PATH_VARS, "PYTHONPYCACHEPREFIX")})
        env.start()
        self.addCleanup(env.stop)
        writer = mock.patch.object(guard, "_writer_index", return_value={"modules": {}, "methods": []})
        self.index = writer.start()
        self.addCleanup(writer.stop)

    def test_import_with_a_redirected_cache_cannot_use_the_adjacent_index(self):
        for prefix in ("PYTHONPYCACHEPREFIX=alternate python3", "python3 -X pycache_prefix=alternate",
                       "python3 -Xpycache_prefix=alternate", "python3 -uX pycache_prefix=alternate"):
            with self.subTest(prefix=prefix):
                self.index.reset_mock()
                self.assertTrue(guard._drives_fm(self.read.replace("python3", prefix), self.cwd))
                self.index.assert_not_called()

    def test_inherited_prefix_also_refuses_before_looking_up_the_index(self):
        with mock.patch.dict(os.environ, PYTHONPYCACHEPREFIX="alternate"):
            self.assertTrue(guard._drives_fm(self.read, self.cwd))
            self.index.assert_not_called()
            self.assertFalse(guard._drives_fm("python3 -c 'value = 1'"))

    def test_parsed_cache_assignments_require_a_separate_import_check(self):
        for statement in ("import sys; sys.pycache_prefix = prefix",
                          "import sys as runtime; runtime.pycache_prefix = prefix",
                          'import os; os.environ["PYTHONPYCACHEPREFIX"] = prefix'):
            with self.subTest(statement=statement):
                # Exercise the parsed-body check independently of shell classification.
                unit = statement + "; import sampo.core"
                with mock.patch.object(guard, "_python_c_units", return_value=([unit], "", ["python3"])):
                    self.assertIn("redirected Python cache", guard._drives_fm(self.read, self.cwd))

    def test_reading_the_prefix_does_not_redirect_the_cache(self):
        source = self.read.replace("import sampo.core", "import sys; prefix = sys.pycache_prefix; import sampo.core")
        self.assertFalse(guard._drives_fm(source, self.cwd))

    def test_normal_import_still_consults_the_adjacent_index(self):
        self.assertFalse(guard._drives_fm(self.read, self.cwd))
        self.index.assert_called_once()


class ConfigNotice(ForemanTestCase):
    def test_same_size_swap_with_restored_time_changes_only_the_digest(self):
        root = Path(self.tmp, "repo")
        root.mkdir()
        for rel in plugins.REPO_CONFIG:
            with self.subTest(rel=rel):
                path = root / rel
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b" " * plugins._REPO_CAP + b'{"test":"first"}')
                before, note = plugins.repo_config(root)
                self.assertIn("not read", note)
                self.assertNotIn("first", note)
                old = path.stat()
                path.write_bytes(b" " * plugins._REPO_CAP + b'{"test":"other"}')
                os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
                # Even a coarse clock returning identical ctime must observe the changed bytes.
                stat, fstat = os.stat, os.fstat

                def coarse(st):
                    return old if os.path.samestat(st, old) else st

                with mock.patch.object(os, "stat", lambda *a, **kw: coarse(stat(*a, **kw))), \
                        mock.patch.object(os, "fstat", lambda fd: coarse(fstat(fd))):
                    after, again = plugins.repo_config(root)
                    self.assertEqual((after, again), plugins.repo_config(root))
                self.assertNotEqual(before, after)
                self.assertEqual(note, again)
                self.assertNotIn("other", again)
                path.unlink()

    def test_limit_exhaustion_never_reuses_the_last_notice(self):
        path = Path(self.tmp, ".mcp.json")
        path.write_bytes(b" " * (plugins._REPO_CAP + 2))
        with mock.patch.object(plugins, "_SPEC_CAP", plugins._REPO_CAP + 1), \
                mock.patch.object(plugins.c, "open_regular") as opened:
            self.assertNotEqual(plugins.repo_config(self.tmp)[0], plugins.repo_config(self.tmp)[0])
            opened.assert_not_called()

    def test_no_digest_read_outside_repo_or_from_a_non_file(self):
        root = Path(self.tmp, "repo")
        root.mkdir()
        outside = root.parent / "outside"
        outside.write_bytes(b"{}")
        path = root / ".mcp.json"
        path.symlink_to(outside)
        with mock.patch.object(plugins.c, "open_regular") as opened:
            self.assertIn("not read", plugins.repo_config(root)[1])
            path.unlink()
            path.mkdir()
            self.assertIn("not read", plugins.repo_config(root)[1])
            opened.assert_not_called()

    def test_failed_digest_for_malformed_json_keeps_the_warning_visible(self):
        Path(self.tmp, ".mcp.json").write_bytes(b"{")
        digest, note = plugins.repo_config(self.tmp)
        self.assertIn("malformed JSON", note)
        self.assertEqual(plugins.repo_config(self.tmp), (digest, note))
        with mock.patch.object(plugins.c, "open_regular", side_effect=PermissionError):
            self.assertNotEqual(plugins.repo_config(self.tmp)[0], plugins.repo_config(self.tmp)[0])
