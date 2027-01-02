"""Sampo Factory security (T-10509): the exposure gate, the response headers, the per-token rate limit, the review
record's code id, and the audit chain's tamper check through the factory store."""
# map-links: plugin/lib/sampo/factory/agentapi.py plugin/lib/sampo/factory/agent.py plugin/lib/sampo/factory/api.py plugin/lib/sampo/factory/authn.py plugin/lib/sampo/factory/authz.py plugin/lib/sampo/factory/collab.py plugin/lib/sampo/factory/commits.py
# map-links: plugin/lib/sampo/factory/config.py plugin/lib/sampo/factory/deploy.py plugin/lib/sampo/factory/deploy_jobs.py plugin/lib/sampo/factory/events.py plugin/lib/sampo/factory/handouts.py plugin/lib/sampo/factory/__init__.py plugin/lib/sampo/factory/livemap.py plugin/lib/sampo/factory/machines.py
# map-links: plugin/lib/sampo/factory/orders.py plugin/lib/sampo/factory/orgs.py plugin/lib/sampo/factory/providers.py plugin/lib/sampo/factory/report.py plugin/lib/sampo/factory/routing.py plugin/lib/sampo/factory/security.py plugin/lib/sampo/factory/serve.py plugin/lib/sampo/factory/store.py
# map-links: plugin/lib/sampo/factory/targets.py plugin/lib/sampo/factory/usage.py plugin/lib/sampo/factory/web.py docs/factory-security.md
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import security as sec
from sampo.factory import store as st


def write_tree(root, body="x = 1\n"):
    """A scratch repo root with the factory package and the rest of the serve path (bin/sampo, the web files), so its
    tree id is computable (T-12196)."""
    pkg = os.path.join(root, "plugin", "lib", "sampo", "factory")
    os.makedirs(pkg, exist_ok=True)
    with open(os.path.join(pkg, "module.py"), "w") as f:
        f.write(body)
    os.makedirs(os.path.join(root, "plugin", "bin"), exist_ok=True)
    with open(os.path.join(root, "plugin", "bin", "sampo"), "w") as f:
        f.write("#!/usr/bin/env python3\n")
    kit = os.path.join(root, "plugin", "cards", "_lib")
    os.makedirs(kit, exist_ok=True)
    with open(os.path.join(kit, "panelkit.py"), "w") as f:
        f.write("KINDS = ()\n")
    web = os.path.join(root, "plugin", "web", "factory")
    os.makedirs(web, exist_ok=True)
    with open(os.path.join(web, "index.html"), "w") as f:
        f.write("<!doctype html>\n")


def copy_serve_path(repo, dest):
    """Copies the serve path of repo (sec.SERVE_DIRS and sec.SERVE_FILES) under dest, without bytecode."""
    for rel in sec.SERVE_DIRS:
        src = os.path.join(repo, rel.replace("/", os.sep))
        shutil.copytree(src, os.path.join(dest, rel.replace("/", os.sep)), ignore=shutil.ignore_patterns("__pycache__"))
    beside = ["plugin/lib/" + n for n in os.listdir(os.path.join(repo, "plugin", "lib")) if sec.covered_path("plugin/lib/" + n)]
    for rel in (*sec.SERVE_FILES, *beside):
        out = os.path.join(dest, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copy2(os.path.join(repo, rel.replace("/", os.sep)), out)


def _repo():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _module_file(lib, mod):
    base = os.path.join(lib, *mod.split("."))
    for path in (base + ".py", os.path.join(base, "__init__.py")):
        if os.path.isfile(path):
            return path
    return None


def _sampo_imports(path):
    """The sampo modules a file names in its import statements, function-level ones included."""
    import ast
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names if a.name.split(".")[0] == "sampo")
        elif isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "sampo":
            names.add(node.module)
            names.update(node.module + "." + a.name for a in node.names)
    return names


def write_record(root, code_id):
    docs = os.path.join(root, "docs")
    os.makedirs(docs, exist_ok=True)
    with open(os.path.join(docs, "factory-security.md"), "w") as f:
        f.write("# Factory security review\n\nCode id: %s\n" % code_id)


class ExposureGate(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="factory-sec-")
        self.addCleanup(shutil.rmtree, self.root, True)
        write_tree(self.root)
        # T-12034: run.py sets PYTHONPYCACHEPREFIX for every test process; each test starts from no prefix, and the
        # prefix refusal's own test sets one
        patcher = mock.patch.object(sec.sys, "pycache_prefix", None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_loopback_bind_needs_nothing(self):
        self.assertEqual(sec.gate("127.0.0.1:8080", {}, self.root), [])
        self.assertEqual(sec.gate("localhost:8080", {}, self.root), [])
        self.assertEqual(sec.gate("[::1]:8080", {}, self.root), [])

    def test_non_loopback_without_tls_or_proxy_is_refused(self):
        reasons = sec.gate("0.0.0.0:8080", {}, self.root)
        self.assertTrue(reasons)
        self.assertTrue(any("tls" in r.lower() and "proxy" in r.lower() for r in reasons), reasons)

    def test_non_loopback_without_review_record_is_refused(self):
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("review record" in r for r in reasons), reasons)

    def test_stale_review_record_is_refused(self):
        write_record(self.root, "0" * 64)
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("code id" in r for r in reasons), reasons)

    def test_record_recorded_for_the_current_tree_passes(self):
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": True}, self.root), [])

    def test_trusted_proxy_is_an_alternative_to_tls(self):
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"trusted_proxy": ["10.0.0.1"]}, self.root), [])

    def test_all_interfaces_forms_are_not_loopback(self):
        for bind in ("0.0.0.0:8080", "::", "[::]:8080", ":8080", "", "192.0.2.5:8080"):
            self.assertFalse(sec.binds_loopback(bind), bind)
            self.assertTrue(sec.gate(bind, {}, self.root), bind)

    def test_empty_or_unknown_settings_do_not_count(self):
        write_record(self.root, sec.tree_id(self.root))
        for tls in ("false", "disabled", "null", "n", "", " "):
            self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": tls}, self.root), tls)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"trusted_proxy": []}, self.root))
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": False, "trusted_proxy": None}, self.root))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": "true"}, self.root), [])

    def test_blank_or_disabled_structures_do_not_count(self):
        write_record(self.root, sec.tree_id(self.root))
        for cfg in ({"trusted_proxy": [""]}, {"trusted_proxy": [None]}, {"trusted_proxy": [" "]},
                    {"tls": {"enabled": False}}, {"tls": {}}, {"tls": {"enabled": False, "cert": "c", "key": "k"}},
                    {"tls": {"cert": "", "key": None}}, {"tls": {"cert": 0, "key": 0}}):  # T-11298: 0 is no path
            self.assertTrue(sec.gate("0.0.0.0:8080", cfg, self.root), cfg)
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": {"cert": "c.pem", "key": "k.pem"}}, self.root), [])
        self.assertEqual(sec.gate("0.0.0.0:8080", {"trusted_proxy": ["", "10.0.0.1"]}, self.root), [])

    def test_unreadable_factory_source_is_refused_not_hashed_as_empty(self):
        def broken_walk(top, topdown=True, onerror=None, followlinks=False):
            onerror(PermissionError(13, "denied", top))
            return iter(())

        with mock.patch("os.walk", broken_walk):
            with self.assertRaises(PermissionError):
                sec.tree_id(self.root)
            self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_symlink_in_factory_source_is_refused(self):
        if not hasattr(os, "symlink"):
            self.skipTest("no symlinks on this platform")
        write_record(self.root, sec.tree_id(self.root))
        outside = tempfile.mkdtemp(prefix="factory-sec-link-")
        self.addCleanup(shutil.rmtree, outside, True)
        os.symlink(outside, os.path.join(self.root, "plugin", "lib", "sampo", "factory", "extra"))
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_symlink_named_pycache_is_refused(self):
        if not hasattr(os, "symlink"):
            self.skipTest("no symlinks on this platform")
        write_record(self.root, sec.tree_id(self.root))
        outside = tempfile.mkdtemp(prefix="factory-sec-link-")
        self.addCleanup(shutil.rmtree, outside, True)
        os.symlink(outside, os.path.join(self.root, "plugin", "lib", "sampo", "factory", "__pycache__"))
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_factory_folder_that_is_a_symlink_is_refused(self):
        if not hasattr(os, "symlink"):
            self.skipTest("no symlinks on this platform")
        other = tempfile.mkdtemp(prefix="factory-sec-pkg-")
        self.addCleanup(shutil.rmtree, other, True)
        write_tree(other)
        pkg = os.path.join(self.root, "plugin", "lib", "sampo", "factory")
        shutil.rmtree(pkg)
        os.symlink(os.path.join(other, "plugin", "lib", "sampo", "factory"), pkg)
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_named_pipe_in_factory_source_is_refused_not_read(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("no named pipes on this platform")
        os.mkfifo(os.path.join(self.root, "plugin", "lib", "sampo", "factory", "pipe"))
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_record_without_code_id_line_is_named_as_such(self):
        os.makedirs(os.path.join(self.root, "docs"), exist_ok=True)
        open(os.path.join(self.root, "docs", "factory-security.md"), "w").close()  # a truncated write
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("no 'Code id:' line" in r for r in reasons), reasons)
        self.assertFalse(any("does not match" in r for r in reasons), reasons)

    def test_an_uppercase_code_id_is_read_as_its_lowercase_value(self):  # T-11325
        code = sec.tree_id(self.root)
        write_record(self.root, code.upper())
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": True}, self.root), [])
        write_record(self.root, "F" * 64)
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("does not match" in r for r in reasons), reasons)
        self.assertFalse(any("no 'Code id:' line" in r for r in reasons), reasons)

    def test_plain_address_string_is_a_trusted_proxy(self):
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"trusted_proxy": "10.0.0.1"}, self.root), [])
        self.assertEqual(sec.gate("0.0.0.0:8080", {"trusted_proxy": "10.0.0.0/8"}, self.root), [])

    def test_word_strings_are_not_a_trusted_proxy(self):
        write_record(self.root, sec.tree_id(self.root))
        for proxy in ("1", "yes", "true", "on", "disabled", "", "unknown"):
            self.assertTrue(sec.gate("0.0.0.0:8080", {"trusted_proxy": proxy}, self.root), proxy)

    def test_list_of_off_words_is_off(self):
        write_record(self.root, sec.tree_id(self.root))
        for cfg in ({"tls": ["disabled"]}, {"tls": ["false", "unknown"]}, {"tls": ["null"]},
                    {"trusted_proxy": ["disabled", "unknown"]}, {"trusted_proxy": ["false"]}):
            self.assertTrue(sec.gate("0.0.0.0:8080", cfg, self.root), cfg)
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": ["unknown", "yes"]}, self.root), [])

    def test_unreadable_record_is_a_reason_not_an_exception(self):
        os.makedirs(os.path.join(self.root, "docs"), exist_ok=True)
        with open(os.path.join(self.root, "docs", "factory-security.md"), "wb") as f:
            f.write(b"\xff\xfe not utf-8 \xff")
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("cannot be read" in r for r in reasons), reasons)

    def test_missing_factory_source_is_refused_not_hashed_as_empty(self):
        shutil.rmtree(os.path.join(self.root, "plugin"))
        write_record(self.root, "0" * 64)
        with self.assertRaises(FileNotFoundError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_tree_id_changes_when_factory_source_changes(self):
        before = sec.tree_id(self.root)
        write_tree(self.root, body="x = 2\n")
        self.assertNotEqual(before, sec.tree_id(self.root))
        self.assertRegex(before, r"^[0-9a-f]{64}$")

    def test_tree_id_covers_subpackages_and_non_python_files(self):
        before = sec.tree_id(self.root)
        pkg = os.path.join(self.root, "plugin", "lib", "sampo", "factory")
        os.makedirs(os.path.join(pkg, "web"))
        with open(os.path.join(pkg, "web", "h.py"), "w") as f:
            f.write("y = 1\n")
        after_sub = sec.tree_id(self.root)
        self.assertNotEqual(before, after_sub)
        with open(os.path.join(pkg, "schema.sql"), "w") as f:
            f.write("CREATE TABLE t (x);\n")
        self.assertNotEqual(after_sub, sec.tree_id(self.root))

    def test_bytecode_in_factory_source_is_refused(self):
        # CPython runs a cached .pyc whose header matches its source without reading the source, so a planted
        # __pycache__ file would run unreviewed code while the tree id stayed the same: refused, never skipped.
        cache = os.path.join(self.root, "plugin", "lib", "sampo", "factory", "__pycache__")
        os.makedirs(cache)
        with open(os.path.join(cache, "module.cpython-314.pyc"), "wb") as f:
            f.write(b"\0junk")
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        write_record(self.root, "0" * 64)
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("bytecode" in r for r in reasons), reasons)

    def test_loose_pyc_outside_pycache_is_refused(self):
        with open(os.path.join(self.root, "plugin", "lib", "sampo", "factory", "stale.pyc"), "wb") as f:
            f.write(b"\0junk")
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)

    def test_mixed_case_bytecode_names_are_refused(self):
        # On case-insensitive filesystems (APFS, NTFS) __PyCache__ and .PYC are the same bytecode: refused too.
        cache = os.path.join(self.root, "plugin", "lib", "sampo", "factory", "__PyCache__")
        os.makedirs(cache)
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        os.rmdir(cache)
        with open(os.path.join(self.root, "plugin", "lib", "sampo", "factory", "stale.PYC"), "wb") as f:
            f.write(b"\0junk")
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)

    def test_redirected_bytecode_cache_is_refused(self):
        # PYTHONPYCACHEPREFIX / -X pycache_prefix: CPython runs bytecode from outside the hashed tree.
        write_record(self.root, sec.tree_id(self.root))
        with mock.patch.object(sec.sys, "pycache_prefix", os.path.join(self.root, "elsewhere")):
            reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
            self.assertEqual(sec.gate("127.0.0.1:8080", {}, self.root), [])
        self.assertTrue(any("pycache_prefix" in r for r in reasons), reasons)

    def test_self_referencing_setting_is_a_reason_not_a_crash(self):
        write_record(self.root, sec.tree_id(self.root))
        loop = []
        loop.append(loop)  # a YAML anchor can build this
        for config in ({"tls": loop}, {"trusted_proxy": loop}):
            reasons = sec.gate("0.0.0.0:8080", config, self.root)
            self.assertTrue(any("nested" in r for r in reasons), reasons)

    def test_unknown_tls_value_types_are_off(self):
        write_record(self.root, sec.tree_id(self.root))
        for bad in (b"false", object(), 2, 0.5):
            self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": bad}, self.root), repr(bad))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": 1}, self.root), [])

    def test_only_bool_int_and_str_can_turn_tls_on(self):
        """T-11301: bytes b'false' (or b'true') and numbers that merely equal 1 (1.0, Decimal(1), Fraction(1)) are off:
        `value == 1` accepted every number that compares equal."""
        import decimal
        import fractions
        for bad in (b"false", b"true", b"1", 1.0, decimal.Decimal(1), fractions.Fraction(1), bytearray(b"on")):
            self.assertFalse(sec._on(bad), repr(bad))
            self.assertFalse(sec._on([bad]), repr(bad))
            self.assertFalse(sec._on({"enabled": bad, "cert": "c", "key": "k"}), repr(bad))
        for good in (True, 1, "on", " Yes "):
            self.assertTrue(sec._on(good), repr(good))
        for off in (False, 0, 2, -1, "off", "", None):
            self.assertFalse(sec._on(off), repr(off))

    def test_empty_factory_package_is_refused_not_hashed(self):
        pkg = os.path.join(self.root, "plugin", "lib", "sampo", "factory")
        for name in os.listdir(pkg):
            os.remove(os.path.join(pkg, name))
        with self.assertRaises(ValueError):
            sec.tree_id(self.root)
        self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_half_configured_tls_pair_does_not_count(self):
        write_record(self.root, sec.tree_id(self.root))
        for tls in ({"cert": "c.pem", "key": ""}, {"cert": "", "key": "k.pem"}, {"cert": "c.pem"}, {"key": "k.pem"}):
            self.assertTrue(sec.gate("0.0.0.0:8080", {"tls": tls}, self.root), tls)
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": {"cert": "c.pem", "key": "k.pem"}}, self.root), [])

    def test_non_mapping_config_is_a_reason_not_an_exception(self):
        write_record(self.root, sec.tree_id(self.root))
        for cfg in (["tls"], "tls", 1):
            reasons = sec.gate("0.0.0.0:8080", cfg, self.root)
            self.assertTrue(any("not a mapping" in r for r in reasons), (cfg, reasons))

    def test_match_all_trusted_proxy_does_not_count(self):
        write_record(self.root, sec.tree_id(self.root))
        # ::ffff:0.0.0.0/96 is every IPv4 client on a dual-stack socket; the short prefixes cover most of either family
        for proxy in ("0.0.0.0/0", "::/0", "0.0.0.0", "::", "::ffff:0.0.0.0/96", "::ffff:0:0/96", "::ffff:0:0/95",
                      "::ffff:128.0.0.0/97", "0.0.0.0/8", "1.0.0.0/4", "2000::/3"):
            self.assertTrue(sec.gate("0.0.0.0:8080", {"trusted_proxy": proxy}, self.root), proxy)
        for proxy in ("10.0.0.0/8", "::ffff:10.0.0.1", "::ffff:10.0.0.0/104", "2001:db8::/32"):
            self.assertEqual(sec.gate("0.0.0.0:8080", {"trusted_proxy": proxy}, self.root), [], proxy)

    def test_non_string_bind_is_a_reason_not_an_exception(self):
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.gate(("0.0.0.0", 8080), {"tls": True}, self.root), [])  # tls set, record matches: passes
        self.assertTrue(sec.gate(("0.0.0.0", 8080), {}, self.root))  # refused, and the reason is written, not raised
        self.assertEqual(sec.gate(("127.0.0.1", 8080), {}, self.root), [])  # a (host, port) tuple on loopback passes

    def test_record_with_a_byte_order_mark_passes(self):
        docs = os.path.join(self.root, "docs")
        os.makedirs(docs, exist_ok=True)
        with open(os.path.join(docs, "factory-security.md"), "w", encoding="utf-8-sig") as f:
            f.write("# Factory security review\n\nCode id: %s\n" % sec.tree_id(self.root))
        self.assertEqual(sec.gate("0.0.0.0:8080", {"tls": True}, self.root), [])

    def test_old_record_refused_after_code_changes(self):
        write_record(self.root, sec.tree_id(self.root))
        write_tree(self.root, body="x = 3\n")
        reasons = sec.gate("0.0.0.0:8080", {"tls": True}, self.root)
        self.assertTrue(any("code id" in r for r in reasons), reasons)


class ServePath(unittest.TestCase):
    """T-12196: the tree id covers the serve path, and a non-loopback bind is served only past every check."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="factory-sec-serve-")
        self.addCleanup(shutil.rmtree, self.root, True)
        write_tree(self.root)
        own = tempfile.mkdtemp(prefix="factory-hub-cache-")  # 0700, as bin/sampo makes the parent and the folder
        self.addCleanup(shutil.rmtree, own, True)
        self.cache = os.path.join(own, "1-ab")
        os.mkdir(self.cache, 0o700)
        for name, value in (("pycache_prefix", self.cache), ("dont_write_bytecode", True)):
            patcher = mock.patch.object(sec.sys, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_only_a_private_empty_cache_folder_of_this_user_lets_an_exposed_hub_start(self):  # review of T-11325
        write_record(self.root, sec.tree_id(self.root))
        cached = os.path.join(self.root, "plugin", "lib", "sampo", "__PyCache__")
        os.makedirs(cached)
        with open(os.path.join(cached, "core.cpython-314.pyc"), "w") as f:
            f.write("forged")
        finders = list(sys.meta_path)
        self.addCleanup(lambda: sys.meta_path.__setitem__(slice(None), finders))
        proxy = {"trusted_proxy": ["10.0.0.1"], "allowed_hosts": ["factory.example"]}
        self.assertEqual(sec.serve_reasons("0.0.0.0:8080", proxy, self.root), [], "a cache this process never reads is no fault")
        sec.pin_imports(self.root)

        def refused(why):
            with self.assertRaisesRegex(ValueError, why):
                sec.pin_imports(self.root)
            self.assertTrue(sec.serve_reasons("0.0.0.0:8080", proxy, self.root))
        with mock.patch.object(sec.sys, "pycache_prefix", None):
            refused("not started with its own bytecode cache")
        with mock.patch.object(sec.os, "getuid", return_value=os.getuid() + 1):
            refused("not a private folder of this user")
        for path in (self.cache, os.path.dirname(self.cache)):
            os.chmod(path, 0o755)
            refused("not a private folder of this user")
            os.chmod(path, 0o700)
        link = self.cache + "-link"
        os.symlink(self.cache, link)
        with mock.patch.object(sec.sys, "pycache_prefix", link):
            refused("not a private folder of this user")
        with open(os.path.join(self.cache, "x.pyc"), "w") as f:
            f.write("forged")
        refused("is not empty")

    def test_tree_id_changes_with_each_serve_path_file(self):
        paths = ("plugin/bin/sampo", "plugin/lib/sampo/cli.py", "plugin/lib/sampo/core.py", "plugin/web/factory/index.html",
                 "plugin/lib/fmguard.py", "plugin/cards/_lib/panelkit.py")
        for rel in paths:
            full = os.path.join(self.root, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write("one\n")
        base = sec.tree_id(self.root)
        for rel in paths:
            full = os.path.join(self.root, rel.replace("/", os.sep))
            with open(full, "w") as f:
                f.write("two\n")
            self.assertNotEqual(sec.tree_id(self.root), base, rel)
            with open(full, "w") as f:
                f.write("one\n")
        self.assertEqual(sec.tree_id(self.root), base)

    def test_the_hosts_a_hub_answers_to_must_be_names_and_a_bind_off_loopback_has_some(self):  # the third reading
        from sampo.factory import api
        here, proxy = "127.0.0.1:8080", {"trusted_proxy": ["10.0.0.1"]}
        write_record(self.root, sec.tree_id(self.root))
        for bad in ("https://hub.example", "hub.example/x", "", " ", "a b", 7, None):
            for cfg, names in (({"allowed_hosts": ["ok.example", bad]}, ()), ({}, [bad])):
                got = sec.serve_reasons(here, cfg, self.root, allow_hosts=names)
                self.assertTrue(any("is no host name" in r for r in got), (cfg, names, got))
        for cfg in ({"allowed_hosts": {"a": 1}}, {"allowed_hosts": 5}):
            self.assertTrue(any("must be a list" in r for r in sec.serve_reasons(here, cfg, self.root)), cfg)
        self.assertTrue(any("needs allowed_hosts" in r for r in sec.serve_reasons("0.0.0.0:8080", proxy, self.root)))
        self.assertEqual(sec.serve_reasons("0.0.0.0:8080", proxy, self.root, allow_hosts=["hub.example:443"]), [])
        with self.assertRaisesRegex(ValueError, "no host name"):
            api.host_names(["ok.example", "https://hub.example"])

    def test_serve_reasons_need_a_trusted_proxy_and_a_matching_record(self):
        bind = "0.0.0.0:8080"
        for cfg in ({}, {"tls": True}, {"trusted_proxy": ["0.0.0.0/0"]}):
            reasons = sec.serve_reasons(bind, cfg, self.root)
            self.assertTrue(any("trusted_proxy" in r for r in reasons), (cfg, reasons))
        self.assertEqual(sec.serve_reasons("127.0.0.1:8080", {}, self.root), [])
        proxy = {"trusted_proxy": ["10.0.0.1"], "allowed_hosts": ["factory.example"]}
        self.assertTrue(any("review record" in r for r in sec.serve_reasons(bind, proxy, self.root)))
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.serve_reasons(bind, proxy, self.root), [])
        self.assertEqual(sec.serve_reasons(bind, {**proxy, "tls": True}, self.root), [])
        with open(os.path.join(self.root, "plugin", "bin", "sampo"), "w") as f:
            f.write("#!/usr/bin/env python3\n# edited after the review\n")
        self.assertTrue(any("code id" in r for r in sec.serve_reasons(bind, proxy, self.root)))

    def test_a_hub_others_can_reach_is_known_by_its_bind_its_proxy_or_its_names(self):  # the second Factory reading
        here = "127.0.0.1:8080"
        for bind, cfg, names in (("0.0.0.0:8080", {}, ()), (here, {"trusted_proxy": "10.0.0.1"}, ()), (here, {"trusted_proxy": "a typo"}, ()),
                                 (here, {"allowed_hosts": "factory.example"}, ()), (here, {"allowed_hosts": ["localhost", "10.0.0.5"]}, ()),
                                 (here, {}, ["factory.example:443"]), (here, ["no mapping"], ())):
            self.assertTrue(sec.exposed(bind, cfg, names), (bind, cfg, names))
        for bind, cfg, names in ((here, {}, ()), (here, None, None), ("[::1]:0", {"allowed_hosts": ["localhost", "127.0.0.1:8080", "[::1]"]}, ()),
                                 (here, {"trusted_proxy": "", "allowed_hosts": []}, ["localhost"]), (here, {"trusted_proxy": None, "tls": True}, ())):
            self.assertFalse(sec.exposed(bind, cfg, names), (bind, cfg, names))
            self.assertEqual(sec.serve_reasons(bind, cfg, self.root, allow_hosts=names), [])
        self.assertTrue(any("review record" in r for r in sec.serve_reasons(here, {}, self.root, allow_hosts=["factory.example"])))
        write_record(self.root, sec.tree_id(self.root))
        self.assertEqual(sec.serve_reasons(here, {}, self.root, allow_hosts=["factory.example"]), [])

    def test_a_module_changed_after_the_start_check_is_not_imported(self):  # T-11325
        import importlib
        folder = os.path.join(self.root, "plugin", "lib", "sampo")
        for name in ("t11325_same", "t11325_changed", "t11325_new"):
            self.addCleanup(sys.modules.pop, name, None)
        for name in ("t11325_same", "t11325_changed"):
            with open(os.path.join(folder, name + ".py"), "w") as f:
                f.write("SAID = 'reviewed'\n")
        with self.assertRaisesRegex(ValueError, "changed while the hub was starting"):
            sec.pin_imports(self.root)  # no record of this tree: nothing is pinned
        write_record(self.root, sec.tree_id(self.root))
        paths, finders = list(sys.path), list(sys.meta_path)
        self.addCleanup(lambda: (sys.path.__setitem__(slice(None), paths), sys.meta_path.__setitem__(slice(None), finders)))
        sys.path.insert(0, folder)
        sec.pin_imports(self.root)
        for name in ("t11325_changed", "t11325_new"):
            with open(os.path.join(folder, name + ".py"), "w") as f:
                f.write("SAID = 'unreviewed'\n")
        importlib.invalidate_caches()
        self.assertEqual(importlib.import_module("t11325_same").SAID, "reviewed")
        for name in ("t11325_changed", "t11325_new"):
            with self.assertRaisesRegex(ImportError, "not a file the security review recorded"):
                importlib.import_module(name)
        importlib.import_module("colorsys")  # a module outside the serve folders loads as ever

    def test_a_module_loaded_from_the_checkout_before_the_pin_stops_the_hub_unless_it_is_recorded(self):  # review of T-11325
        from types import ModuleType
        lib = os.path.join(self.root, "plugin", "lib")
        finders = list(sys.meta_path)
        self.addCleanup(lambda: sys.meta_path.__setitem__(slice(None), finders))
        with open(os.path.join(lib, "fmguard.py"), "w") as f:
            f.write("SAID = 1\n")
        write_record(self.root, sec.tree_id(self.root))
        for name, refused in (("fmguard", False), ("json", True)):  # Sampo's own beside the package, and a standard name
            with open(os.path.join(lib, name + ".py"), "w") as f:
                f.write("SAID = 1\n")
            early = ModuleType("t11325_early")
            early.__file__ = os.path.join(lib, name + ".py")
            with self.subTest(name=name), mock.patch.dict(sys.modules, t11325_early=early):
                if not refused:
                    sec.pin_imports(self.root)
                    continue
                with self.assertRaisesRegex(ValueError, r"json\.py was loaded before the review could be checked"):
                    sec.pin_imports(self.root)
        with open(os.path.join(lib, "fmguard.py"), "a") as f:
            f.write("SAID = 2\n")
        with self.assertRaisesRegex(ValueError, "changed while the hub was starting"):
            sec.pin_imports(self.root)

    def test_a_module_that_put_the_standard_one_back_stops_the_hub(self):  # review of T-11325
        lib, finders = os.path.join(self.root, "plugin", "lib"), list(sys.meta_path)
        self.addCleanup(lambda: sys.meta_path.__setitem__(slice(None), finders))
        write_record(self.root, sec.tree_id(self.root))
        sec.pin_imports(self.root)
        for path in (os.path.join(lib, "json.py"), os.path.join(lib, "json.pyc"), os.path.join(lib, "json.abi3.so"),
                     os.path.join(self.root, "plugin", "bin", "json.py"), os.path.join(lib, "email", "__init__.py")):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:  # sys.modules shows none of it: json is the standard one there
                f.write("SAID = 2\n")
            with self.subTest(path=os.path.relpath(path, lib)), \
                    self.assertRaisesRegex(ValueError, "could have run before the review was checked"):
                sec.pin_imports(self.root)
            os.remove(path)
        sec.pin_imports(self.root)

    def test_a_file_dropped_into_the_checkout_never_answers_for_a_standard_module(self):  # T-11325 review
        import importlib
        write_record(self.root, sec.tree_id(self.root))
        paths, finders = list(sys.path), list(sys.meta_path)
        self.addCleanup(lambda: (sys.path.__setitem__(slice(None), paths), sys.meta_path.__setitem__(slice(None), finders)))
        lib, binf, outside = (os.path.join(self.root, "plugin", "lib"), os.path.join(self.root, "plugin", "bin"),
                              tempfile.mkdtemp(prefix="factory-outside-"))
        self.addCleanup(shutil.rmtree, outside, True)
        sys.path[:0] = [lib, binf]  # as bin/sampo leaves it: both before the standard library
        sec.pin_imports(self.root)
        evil = "raise SystemExit('unreviewed code ran')\n"
        for folder, name in ((lib, "sndhdr_x11325"), (lib, "colorsys"), (binf, "this")):
            with open(os.path.join(folder, name + ".py"), "w") as f:
                f.write(evil)
        os.makedirs(os.path.join(lib, "chunk_x11325"))
        with open(os.path.join(lib, "chunk_x11325", "__init__.py"), "w") as f:
            f.write(evil)
        with open(os.path.join(outside, "far.py"), "w") as f:
            f.write(evil)
        os.symlink(os.path.join(outside, "far.py"), os.path.join(lib, "sampo", "t11325_link.py"))
        os.symlink(os.path.join(outside, "far.py"), os.path.join(lib, "antigravity.py"))
        sys.path.insert(0, os.path.join(lib, "sampo"))
        importlib.invalidate_caches()
        for name in ("sndhdr_x11325", "colorsys", "this", "chunk_x11325", "t11325_link", "antigravity"):
            had = sys.modules.pop(name, None)
            try:
                with self.assertRaisesRegex(ImportError, "not a file the security review recorded", msg=name):
                    importlib.import_module(name)
            finally:
                sys.modules.pop(name, None)
                if had is not None:
                    sys.modules[name] = had
        self.assertTrue(importlib.import_module("fractions").Fraction, "a standard module nothing shadows loads as ever")

    def test_an_exposed_hub_pins_its_imports_before_it_opens_its_store(self):  # T-11325
        from sampo.factory import serve
        data = tempfile.mkdtemp(prefix="factory-pin-")
        self.addCleanup(shutil.rmtree, data, True)
        with mock.patch.object(serve.security, "serve_reasons", return_value=[]), \
                mock.patch.object(serve.security, "pin_imports", side_effect=ValueError("the served files changed")) as pin, \
                mock.patch.object(serve, "open_store", side_effect=AssertionError("the hub went on")):
            with self.assertRaisesRegex(serve.FactoryError, "the served files changed"):
                serve.run_serve("0.0.0.0", 8080, data=data)
            with self.assertRaisesRegex(AssertionError, "the hub went on"):
                serve.run_serve("127.0.0.1", 8080, data=data)
        self.assertEqual(pin.call_count, 1, "a loopback hub pins nothing: it needs no review")


class HubStart(unittest.TestCase):
    """Review of T-11325: an exposed hub never reads the bytecode beside its source, so it starts in a checkout that tests ran
    in, and a forged .pyc there never runs. A copy of the checkout, whose modules write down which code of theirs ran."""

    NAMES = ("plugin/lib/fmguard.py", "plugin/lib/sampo/cli.py")

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="factory-hub-start-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.root, self.log = os.path.join(self.home, "checkout"), os.path.join(self.home, "ran")
        for rel in ("plugin/bin", "plugin/lib", "plugin/web/factory", "plugin/.claude-plugin", "plugin/cards/_lib"):
            shutil.copytree(os.path.join(_repo(), rel), os.path.join(self.root, rel), ignore=shutil.ignore_patterns("__pycache__"))
        for rel in self.NAMES:
            with open(os.path.join(self.root, rel), "a") as f:
                f.write(self.says(rel, "source") + ("import fmguard  # loaded early, before the pin\n" if rel == self.NAMES[1] else ""))
        write_record(self.root, sec.tree_id(self.root))
        self.data = os.path.join(self.home, "data")
        os.makedirs(self.data)
        with open(os.path.join(self.data, "config.json"), "w") as f:
            f.write('{"trusted_proxy": ["10.0.0.1"], "allowed_hosts": ["factory.example"]}')
        self.env = dict(os.environ, FOREMAN_HOME=os.path.join(self.home, "home"), FOREMAN_NO_LOCAL_MODELS="1",
                        TMPDIR=self.home, XDG_CACHE_HOME=os.path.join(self.home, "cache"))
        self.env.pop("PYTHONPYCACHEPREFIX", None)

    def says(self, rel, which):
        return "\nwith open(%r, 'a') as _f:\n    _f.write(%r)\n" % (self.log, "%s %s\n" % (rel, which))

    def ran(self):
        try:
            with open(self.log) as f:
                return sorted(set(f.read().splitlines()))
        except FileNotFoundError:
            return []

    def cached(self, rel, body):
        """body compiled as Python's own cached file of rel, with the time and size of the real source in its header."""
        import importlib.util
        import marshal
        path = os.path.join(self.root, rel)
        with mock.patch.object(sys, "pycache_prefix", None):
            out = importlib.util.cache_from_source(path)
        st = os.stat(path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(importlib.util.MAGIC_NUMBER + bytes(4) + (int(st.st_mtime) & 0xFFFFFFFF).to_bytes(4, "little")
                    + (st.st_size & 0xFFFFFFFF).to_bytes(4, "little") + marshal.dumps(compile(body, path, "exec")))

    def hub(self, *flags, host="0.0.0.0", more=()):
        proc = subprocess.Popen([sys.executable, *flags, os.path.join(self.root, "plugin", "bin", "sampo"), "factory", "serve",
                                 "--host", host, "--port", "0", "--data", self.data, *more],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=self.env)

        def end():  # an exposed hub never outlives its test
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.addCleanup(end)
        return proc

    def test_an_exposed_hub_starts_beside_plain_and_forged_bytecode_and_runs_the_source(self):
        folders = os.path.join(self.home, "cache", "sampo-hub")
        for which in ("source", "forged"):
            for rel in self.NAMES:
                with open(os.path.join(self.root, rel)) as f:
                    body = f.read()
                self.cached(rel, body.replace("%s source" % rel, "%s %s" % (rel, which)))
            subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import fmguard, sampo.cli"
                            % os.path.join(self.root, "plugin", "lib")], check=True, env=self.env, capture_output=True, timeout=120)
            self.assertEqual(self.ran(), ["%s %s" % (rel, which) for rel in self.NAMES], "any other Python runs the cached file")
            os.remove(self.log)
            with self.subTest(cached=which):
                proc = self.hub()
                try:
                    line = proc.stdout.readline()
                    held = [(n.partition("-")[0], os.stat(os.path.join(folders, n)).st_mode & 0o777, os.listdir(os.path.join(folders, n)))
                            for n in os.listdir(folders)] if line else []
                finally:
                    proc.terminate()
                    _, err = proc.communicate(timeout=60)
                self.assertIn("listening on http://0.0.0.0:", line, err)
                self.assertEqual(proc.returncode, 0, err)
                self.assertEqual(held, [(str(proc.pid), 0o700, [])], "one private, empty folder, under the hub's own pid")
                self.assertEqual(os.listdir(folders), [], "it goes with the hub")
                self.assertEqual(self.ran(), ["%s source" % rel for rel in self.NAMES], "the source ran, and nothing else")
                os.remove(self.log)

    WATCH = """import os, sys
_fd = os.open(%r, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
def _watch(event, args):
    if event == "exec":
        said = getattr(args[0], "co_filename", "")
    elif event in ("subprocess.Popen", "os.exec", "os.posix_spawn", "os.system"):
        said = args[0]
    elif event == "import" and args[1]:  # an extension module: its file
        said = args[1]
    elif event == "open" and isinstance(args[0], str) and isinstance(args[2], int) and not args[2] & os.O_ACCMODE:
        said = args[0]
    else:
        return
    os.write(_fd, ("%%s\\t%%s\\n" %% (event, said)).encode())
sys.addaudithook(_watch)
"""

    def test_every_file_of_the_checkout_that_an_exposed_hub_runs_is_in_the_record(self):
        """The hub's own Python says what it runs, reads and starts, over its start and every page it answers GET for."""
        import http.client
        import json
        import re
        hook = os.path.join(self.home, "hook")
        os.makedirs(hook)
        with open(os.path.join(hook, "sitecustomize.py"), "w") as f:
            f.write(self.WATCH % self.log)
        sampo = os.path.join(self.root, "plugin", "bin", "sampo")
        made = subprocess.run([sys.executable, sampo, "factory", "token", "new", "--org", "Acme", "--member", "Sam", "--data", self.data],
                              env=self.env, capture_output=True, text=True, timeout=120)
        token = re.search(r"([a-z2-7]{12}\.[A-Za-z0-9_-]{20,})", made.stdout)
        self.assertTrue(token, made.stdout + made.stderr)
        self.env["PYTHONPATH"] = hook
        os.path.exists(self.log) and os.remove(self.log)
        proc = self.hub()
        try:
            port = int(re.search(r":(\d+) \(data", proc.stdout.readline()).group(1))

            def get(path):
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
                conn.request("GET", path, headers={"Authorization": "Bearer " + token.group(1), "Host": "factory.example"})
                got = conn.getresponse()
                body = b"" if "event-stream" in (got.getheader("Content-Type") or "") else got.read()
                conn.close()
                return got.status, body
            org = json.loads(get("/api/v1/me")[1])["orgs"][0]["id"]
            from sampo.factory import api
            from sampo.factory import serve
            paths = [r.pattern for r in api.route_table(serve.MODULES) if r.method == "GET"]
            self.assertGreater(len(paths), 20)
            seen = {path: get(re.sub(r"\{\w+\}", "x", path.replace("{org}", org)))[0] for path in paths}
        finally:
            proc.terminate()
            _, err = proc.communicate(timeout=60)
        self.assertEqual(proc.returncode, 0, err)
        self.assertFalse([p for p, status in seen.items() if status >= 500], seen)
        with open(self.log) as f:
            rows = {tuple(line.split("\t", 1)) for line in f.read().splitlines() if "\t" in line}
        inside = {(what, os.path.relpath(os.path.normpath(path), self.root).replace(os.sep, "/"))
                  for what, path in rows if os.path.normpath(path).startswith(self.root + os.sep)}
        ran = {rel for what, rel in inside if what in ("exec", "import") or rel.endswith((".py", ".so"))}  # tried ones too
        self.assertLessEqual({"plugin/bin/sampo", "plugin/lib/sampo/cli.py", "plugin/cards/_lib/panelkit.py"}, ran, "the watch works")
        self.assertEqual(sorted(rel for rel in ran if not sec.covered_path(rel)), [],
                         "an exposed hub runs these, and the code id does not cover them: add them to security.SERVE_FILES")
        read = {rel for what, rel in inside if not sec.covered_path(rel)} - {sec.RECORD}
        self.assertEqual(read, {"plugin/skills/routing.json"}, "what the hub reads as data is listed in %s" % sec.RECORD)
        started = [row for row in rows if row[0] not in ("exec", "import", "open")]
        self.assertEqual(started, [("os.exec", sys.executable)], "the hub's own second start, and no other command")

    def test_a_loopback_hub_behind_a_proxy_on_this_machine_is_held_to_the_record(self):  # the second Factory reading
        """A proxy beside the hub reaches it from 127.0.0.1, so the hub was public with no record, code id or import pin."""
        config = os.path.join(self.data, "config.json")
        folders = os.path.join(self.env["XDG_CACHE_HOME"], "sampo-hub")
        starts = (('{"trusted_proxy": ["10.0.0.1"], "allowed_hosts": ["factory.example"]}', ()), ("{}", ("--allow-host", "factory.example")),
                  ('{"allowed_h\\u006fsts": "factory.example"}', ()))
        for reviewed in (True, False):
            if not reviewed:
                with open(os.path.join(self.root, "plugin", "lib", "sampo", "cli.py"), "a") as f:
                    f.write("# changed after the review\n")
            for said, more in (*starts, ("{}", ("--allow-host", "localhost"))):
                with open(config, "w") as f:
                    f.write(said)
                behind = said != "{}" or "factory.example" in more
                with self.subTest(reviewed=reviewed, config=said, more=more):
                    proc = self.hub(host="127.0.0.1", more=more)
                    line = proc.stdout.readline()
                    self.assertEqual(len(os.listdir(folders)) if os.path.isdir(folders) else 0, int(behind and bool(line)))
                    proc.terminate()
                    _, err = proc.communicate(timeout=60)
                    if reviewed or not behind:
                        self.assertIn("listening on http://127.0.0.1:", line, err)
                    else:
                        self.assertEqual((line, proc.returncode), ("", 2), err)
                        self.assertIn("code id does not match", err)
                        self.assertIn("without it the hub serves this machine alone", err)

    def test_the_second_start_keeps_what_the_first_one_shut_out(self):
        """The argument list bin/sampo builds, for each of Python's own isolating options and for none, on a Python without -P too."""
        import ast
        from types import SimpleNamespace
        path = os.path.join(_repo(), "plugin", "bin", "sampo")
        with open(path, encoding="utf-8") as f:
            stub = [n for n in ast.parse(f.read()).body if isinstance(n, ast.FunctionDef) and n.name == "_hub_cache"]
        words = ["factory", "serve", "--host", "0.0.0.0", "--port", "0"]
        names = {"-I": "isolated", "-E": "ignore_environment", "-s": "no_user_site", "-S": "no_site", "-P": "safe_path"}
        for on in ([], *([flag] for flag in names), list(names)):
            flags = SimpleNamespace(**{name: flag in on for flag, name in names.items() if flag != "-P" or flag in on})
            fake = SimpleNamespace(flags=flags, executable="/usr/bin/python3", pycache_prefix=None, _xoptions={}, stderr=sys.stderr, exit=sys.exit)
            space = {"os": os, "sys": fake, "__file__": path}
            exec(compile(ast.Module(stub, []), path, "exec"), space)
            with self.subTest(on=on), mock.patch.dict(os.environ, XDG_CACHE_HOME=self.env["XDG_CACHE_HOME"]), \
                    mock.patch.object(os, "execv") as execv:
                space["_hub_cache"]([path, *words])
                (program, argv), _ = execv.call_args
                self.assertEqual(program, "/usr/bin/python3")
                self.assertRegex(argv[len(on) + 3], r"^pycache_prefix=.*/sampo-hub/\d+-[0-9a-f]{32}$")
                self.assertEqual(argv, ["/usr/bin/python3", *on, "-B", "-X", argv[len(on) + 3], "-X", "sampo_hub", path, *words])

    def test_a_mark_set_by_hand_does_not_stand_for_the_folder(self):
        lax, full = os.path.join(self.home, "lax"), os.path.join(self.home, "full")
        for path, mode in ((lax, 0o755), (full, 0o700)):
            os.mkdir(path)
            os.chmod(path, mode)
        with open(os.path.join(full, "x.pyc"), "w") as f:
            f.write("forged")
        for flags in ((), ("-X", "pycache_prefix=" + lax), ("-X", "pycache_prefix=" + full)):
            with self.subTest(flags=flags):
                proc = self.hub("-X", "sampo_hub", *flags)
                _, err = proc.communicate(timeout=60)
                self.assertEqual(proc.returncode, 2, err)
                self.assertIn("is not a new, empty and private one", err)
                self.assertEqual(self.ran(), [], "nothing of the checkout was imported")


class RunByPath(unittest.TestCase):
    """T-11325: an import is judged by the pin, code run by its path or from a text is not. Each place in plugin/lib/sampo that
    does so in its own process is named here with why an exposed hub is safe from it; a new one fails until someone has looked."""

    CALLS = {"spec_from_file_location", "SourceFileLoader", "run_path", "run_module"}
    KNOWN = {
        "panels.py": "the kit, in security.SERVE_FILES",
        "verbs/__init__.py": "files of its own folder, by import; another folder only in a test",
        "callcards.py": "cards: no hub module calls it",
        "cli.py": "the tests' run.py for its timings: sampo check and the live feeds a machine agent reports",
        "cost.py": "the tests' run.py: sampo cost",
        "hooks.py": "the hooks' own repair from git HEAD",
        "new.py": "sampo new's check of a draft", "replay.py": "a candidate guard's replay",
        "shade.py": "a terminal shader", "smithtui.py": "the terminal's extensions", "toolcompress.py": "a hook's compressor"}

    def test_each_place_that_runs_code_by_its_path_has_been_looked_at(self):
        import ast
        lib, found = os.path.join(_repo(), "plugin", "lib", "sampo"), set()
        for folder, _dirs, names in os.walk(lib):
            for name in (n for n in names if n.endswith(".py")):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    text = f.read()
                if not any(word in text for word in (*self.CALLS, "exec(")):
                    continue
                for node in ast.walk(ast.parse(text)):
                    if isinstance(node, ast.Call) and (getattr(node.func, "attr", "") in self.CALLS or getattr(node.func, "id", "") in {"exec", *self.CALLS}):
                        found.add(os.path.relpath(os.path.join(folder, name), lib).replace(os.sep, "/"))
        self.assertEqual(sorted(found - set(self.KNOWN)), [], "code run by its path: if an exposed hub can reach it, its file goes in "
                         "security.SERVE_FILES; name it here with the reason either way")
        self.assertEqual(sorted(set(self.KNOWN) - found), [], "these run nothing by a path any more: take them out")


class ServePathClosure(unittest.TestCase):
    """T-12196: every sampo module the serve can import (the closure of sampo.factory.serve's imports) lies under a
    folder the tree id hashes. A new import from outside those folders fails here, not silently in production."""

    def test_every_module_the_serve_imports_is_hashed(self):
        repo = _repo()
        lib = os.path.join(repo, "plugin", "lib")
        seen, todo = set(), ["sampo.factory.serve"]
        while todo:
            mod = todo.pop()
            path = _module_file(lib, mod)
            if path is None or mod in seen:
                continue
            seen.add(mod)
            todo.extend(_sampo_imports(path))
        self.assertIn("sampo.cli", seen)
        for mod in sorted(seen):
            rel = os.path.relpath(_module_file(lib, mod), repo).replace(os.sep, "/")
            self.assertTrue(sec.covered_path(rel), "%s is imported by the serve but the tree id does not hash it" % rel)


class FactoryLinks(unittest.TestCase):
    """T-11311: a map-links line names a file, never a folder, so an edit to a factory module selects this test only by
    name. This fails when a factory module is missing from the header, so that edit would not re-run the record check."""

    def test_every_factory_module_is_named_on_a_map_links_line(self):
        from sampo import map as smap
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.abspath(__file__), encoding="utf-8") as f:
            linked = set(smap._marked_paths(f.read()))
        source = sec.SOURCE.replace(os.sep, "/")
        want = {f"{source}/{name}" for name in os.listdir(os.path.join(repo, sec.SOURCE)) if name.endswith(".py")}
        self.assertTrue(want, "no factory modules found")
        self.assertEqual(sorted(want - linked), [], "add these to the map-links header")


class ShippedReviewRecord(unittest.TestCase):
    """The repo's own docs/factory-security.md names the hub's own files as they stand: change them and the record must be
    reviewed again (T-10509), or this fails. T-15897: the rest of the sampo package is held at the start of an exposed hub
    (gate), not here, where it turned trunk red on every merge."""

    def setUp(self):
        # A copy without __pycache__: importing this module writes bytecode into the repo, and the live gate refuses
        # bytecode (see ExposureGate). The source and the record are what these tests pin.
        self.root = tempfile.mkdtemp(prefix="factory-sec-shipped-")
        self.addCleanup(shutil.rmtree, self.root, True)
        copy_serve_path(_repo(), self.root)
        os.makedirs(os.path.join(self.root, "docs"))
        shutil.copy(os.path.join(_repo(), sec.RECORD), os.path.join(self.root, sec.RECORD))
        # T-12034: the runtime bytecode refusal (ExposureGate's job) would fire under run.py, which sets
        # PYTHONPYCACHEPREFIX for every test process
        patch = mock.patch.object(sys, "pycache_prefix", None)
        patch.start()
        self.addCleanup(patch.stop)

    def add_line(self, rel):
        with open(os.path.join(self.root, *rel.split("/")), "a", encoding="utf-8") as f:
            f.write("\n# one more line\n")

    def refused(self):
        return "\n".join(sec.gate("0.0.0.0:8080", {"tls": True}, self.root))

    def test_shipped_record_matches_shipped_factory_source(self):
        self.assertEqual(sec.recorded_hub_id(self.root), sec.hub_id(self.root),
                         "the hub's own files changed: have the change reviewed, then renew the Hub code id in "
                         "docs/factory-security.md with a dated entry. Leave its Code id alone unless everything it covers "
                         "that changed since it was set was reviewed too")
        self.assertRegex(sec._recorded_code_id(self.root) or "", "^[0-9a-f]{64}$", "an exposed hub starts on this line")

    def test_a_change_outside_the_hub_is_held_at_an_exposed_start_only(self):
        before = sec.hub_id(self.root)
        self.add_line("plugin/lib/sampo/pr.py")
        self.assertEqual(sec.hub_id(self.root), before)
        self.assertIn("code id", self.refused().lower())

    def test_a_change_to_the_hub_moves_its_id(self):
        for rel in ("plugin/lib/sampo/factory/api.py", "plugin/web/factory/index.html"):
            with self.subTest(rel=rel):
                before = sec.hub_id(self.root)
                self.add_line(rel)
                self.assertNotEqual(sec.hub_id(self.root), before)
        self.assertIn("code id", self.refused().lower())

    def test_the_hub_line_never_answers_for_the_code_id(self):
        path = os.path.join(self.root, sec.RECORD)
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Review\n\nHub code id: %s\n" % sec.tree_id(self.root))
        self.assertIsNone(sec._recorded_code_id(self.root))
        self.assertIn("no 'Code id:' line", self.refused())


OLD_ID, NEW_ID, OTHER_ID = "a" * 64, "b" * 64, "c" * 64


def record(code_id, *entries):
    body = "# Factory security review\n\nCode id: %s\n\n## Residuals\n\n- one\n\n## Re-stamps\n\n" % code_id
    return body + "".join("- %s\n" % e for e in entries)


STAMP = "2026-12-13 (T-12024): re-stamped; the lane re-read api, deploy, collab, agent, machines, routing, usage"


class RecordEditReason(unittest.TestCase):
    """T-11290 and T-12254: the pre-merge rules for an edit to the review record, as a function of the two texts and
    the two tree ids."""

    def reason(self, old, new, new_tree=NEW_ID):
        return sec.record_edit_reason(old, new, new_tree)

    def test_an_edit_that_leaves_the_code_id_alone_passes(self):
        old = record(OLD_ID, "2026-12-09 (T-12034): first")
        self.assertIsNone(self.reason(old, old.replace("- one", "- one, reworded")))
        self.assertIsNone(self.reason(old, old, OLD_ID))

    def test_a_moved_id_with_the_code_changed_and_a_dated_entry_naming_it_passes(self):
        old = record(OLD_ID, "2026-12-09 (T-12034): first")
        new = record(NEW_ID, "2026-12-09 (T-12034): first", STAMP + " (id %s)" % NEW_ID[:12])
        self.assertIsNone(self.reason(old, new))

    def test_an_id_that_is_not_the_trees_is_refused(self):
        old = record(OLD_ID, "2026-12-09 (T-12034): first")
        new = record(OTHER_ID, "2026-12-09 (T-12034): first", STAMP + " (id %s)" % OTHER_ID[:12])
        self.assertIn("names nothing", self.reason(old, new))

    def test_a_record_that_named_its_code_cant_move_while_the_code_stays(self):
        # T-15897: code that merged under an older id is reviewed later, by a change to the record alone; an id that
        # already named the code still can't move, since a new one names nothing
        old = record(NEW_ID, "2026-12-09 (T-12034): first")
        new = record(OTHER_ID, "2026-12-09 (T-12034): first", STAMP + " (id %s)" % OTHER_ID[:12])
        self.assertIn("names nothing", self.reason(old, new))

    def test_a_moved_id_with_no_new_entry_or_one_without_the_id_is_refused(self):
        old = record(OLD_ID, "2026-12-09 (T-12034): first")
        self.assertIn("without a new entry", self.reason(old, record(NEW_ID, "2026-12-09 (T-12034): first")))
        self.assertIn("without a new entry", self.reason(old, record(NEW_ID, "2026-12-09 (T-12034): rewritten", STAMP)))
        self.assertIn("first 12 characters", self.reason(old, record(NEW_ID, "2026-12-09 (T-12034): first", STAMP)))
        self.assertIn("without a new entry", self.reason(old, record(NEW_ID, "2026-12-09 (T-12034): first", "not dated")))

    def test_a_review_belongs_to_the_exact_section_and_has_a_real_date(self):
        old = record(OLD_ID)
        current = record(NEW_ID, STAMP + " (id %s)" % NEW_ID[:12])
        self.assertIsNone(self.reason(old, current + "\n## Next steps\n\n- unrelated\n"))
        for malformed in (current.replace("## Re-stamps", "## Re-stamps proposed"),
                          current.replace("## Re-stamps", "## Re-stamps\n\n## Next steps"),
                          current.replace("## Re-stamps", "## Re-stamps\n  ## Next steps"),
                          current.replace("## Re-stamps", "~~~md\n## Re-stamps") + "~~~\n",
                          current.replace("## Re-stamps", "## Re-stamps\n```") + "```\n"):
            with self.subTest(record=malformed):
                self.assertIn("without a new entry", self.reason(old, malformed) or "")
        invalid = STAMP.replace("2026-12-13", "2026-02-29") + " (id %s)" % NEW_ID[:12]
        self.assertIn("calendar date", self.reason(old, record(NEW_ID, invalid)))
        self.assertIn("calendar date", self.reason(old, record(NEW_ID, invalid, STAMP + " " + NEW_ID[:12])))

    def test_a_removed_code_id_line_is_refused(self):
        old = record(OLD_ID, "2026-12-09 (T-12034): first")
        self.assertIn("removed", self.reason(old, old.replace("Code id: %s\n" % OLD_ID, "")))

    def test_the_hub_line_follows_the_same_rules(self):  # T-15897
        def hub(text, hub_id):
            return text.replace("\n\n## Residuals", "\nHub code id: %s\n\n## Residuals" % hub_id, 1)

        def reason(old, new, new_hub=NEW_ID):
            return sec.record_edit_reason(old, new, OTHER_ID, new_hub)

        first = "2026-12-09 (T-12034): first"
        bare, old = record(OTHER_ID, first), hub(record(OTHER_ID, first), OLD_ID)
        good = hub(record(OTHER_ID, first, STAMP + " (hub %s)" % NEW_ID[:12]), NEW_ID)
        self.assertIsNone(reason(old, old))
        self.assertIsNone(reason(old, good))
        self.assertIsNone(reason(bare, good))  # the line's first time
        for new, hubs, why in ((bare, {}, "`Hub code id:` line was removed"),
                               (hub(bare, NEW_ID), {}, "without a new entry"),
                               (good, {"new_hub": OTHER_ID}, "names nothing"),
                               (good, {"new_hub": None}, "names nothing"),
                               (good.replace(NEW_ID[:12] + ")", "x)"), {}, "first 12 characters")):
            with self.subTest(why=why, hubs=hubs):
                self.assertIn(why, reason(old, new, **hubs) or "")


class RecordEditsAreReviewed(unittest.TestCase):
    """T-12254: the pre-merge check. This tree's record against the one at the merge base with the trunk branch: the
    `Code id:` line moves only as record_edit_reason allows. On the trunk itself the base is the tip, so nothing moved."""

    def git(self, *args, **kw):
        import subprocess
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, **kw), repo

    TRUNKS = ("foreman/build", "main", "origin/main", "master", "origin/master", "origin/HEAD")

    def test_the_record_and_the_code_it_covers_have_a_code_owner(self):
        """T-11290: the approval step outside the author's edit. The shape check above bounds the record's edit; a
        reviewer who is not the author is named in CODEOWNERS for the record and for the code, so a platform that
        requires code-owner review blocks a same-author edit of either. Dropping a line fails here."""
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(repo, ".github", "CODEOWNERS"), encoding="utf-8") as f:
            rules = [ln.split() for ln in f.read().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
        owned = {r[0]: r[1:] for r in rules}
        for path in ("/" + sec.RECORD.replace(os.sep, "/"), "/" + sec.SOURCE.replace(os.sep, "/") + "/"):
            self.assertTrue(owned.get(path) and all(o.startswith("@") for o in owned[path]),
                            "%s has no code owner in .github/CODEOWNERS" % path)

    @staticmethod
    def find_base(repo, trunks):
        """(merge base, None) with the first trunk name that resolves; else (None, "shallow" or "no git" or "no trunk"):
        only the first two are places where nothing can be compared, so only they may skip."""
        import subprocess

        def git(*args):
            return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)

        for ref in trunks:
            r = git("merge-base", "HEAD", ref)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip(), None
        r = git("rev-parse", "--is-shallow-repository")
        if r.returncode != 0:
            return None, "no git"
        return None, "shallow" if r.stdout.strip() == "true" else "no trunk"

    def test_a_checkout_with_history_but_no_trunk_name_is_told_apart_from_one_that_cannot_compare(self):
        """T-13551 review: with none of the trunk names resolving, the check used to skip itself in silence. Only a
        shallow clone or a folder with no git may skip; a full history with no trunk name is a failure."""
        import subprocess
        d = tempfile.mkdtemp(prefix="factory-sec-git-")
        self.addCleanup(shutil.rmtree, d, True)
        self.assertEqual(self.find_base(d, ("main",)), (None, "no git"))
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "-C", d, "init", "-q", "-b", "side"], check=True, env=env)
        subprocess.run(["git", "-C", d, "commit", "-q", "--allow-empty", "-m", "one"], check=True, env=env)
        self.assertEqual(self.find_base(d, ("main", "origin/main")), (None, "no trunk"))
        base, why = self.find_base(d, ("main", "side"))
        self.assertTrue(base and why is None)

    def test_this_trees_record_edit_follows_the_rules(self):
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        base, why = self.find_base(repo, self.TRUNKS)
        if base is None:
            if why != "no trunk":  # no git here, or a depth-limited clone: there is no history to compare with
                self.skipTest("no trunk history to compare the review record with here (%s)" % why)
            self.fail("none of %s resolves, so the record's edit cannot be checked against the merge base: add the "
                      "trunk's name to TRUNKS" % ", ".join(self.TRUNKS))
        r, repo = self.git("show", "%s:%s" % (base, sec.RECORD.replace(os.sep, "/")), text=True)
        old_text = r.stdout if r.returncode == 0 else ""
        with open(os.path.join(repo, sec.RECORD), encoding="utf-8") as f:
            new_text = f.read()
        tmp = tempfile.mkdtemp(prefix="factory-sec-base-")
        self.addCleanup(shutil.rmtree, tmp, True)
        copy_serve_path(repo, tmp)
        new_tree, new_hub = sec.tree_id(tmp), sec.hub_id(tmp)
        self.assertIsNone(sec.record_edit_reason(old_text, new_text, new_tree, new_hub),
                          "docs/factory-security.md was edited against the merge base %s; as this tree stands, Code id: %s, "
                          "Hub code id: %s" % (base[:10], new_tree, new_hub))


class ResponseHeaders(unittest.TestCase):
    def test_header_set_is_applied(self):
        h = sec.headers()
        self.assertEqual(h["X-Content-Type-Options"], "nosniff")
        self.assertEqual(h["X-Frame-Options"], "DENY")
        self.assertEqual(h["Referrer-Policy"], "no-referrer")
        self.assertIn("default-src 'self'", h["Content-Security-Policy"])
        self.assertIn("max-age=", h["Strict-Transport-Security"])
        self.assertIn("camera=()", h["Permissions-Policy"])
        self.assertEqual(h["Cross-Origin-Opener-Policy"], "same-origin")

    def test_headers_returns_a_fresh_copy(self):
        h = sec.headers()
        h["X-Frame-Options"] = "SAMEORIGIN"
        self.assertEqual(sec.headers()["X-Frame-Options"], "DENY")


class RateLimit(unittest.TestCase):
    def test_an_overlong_token_is_refused_and_never_kept(self):  # T-14049
        rl = sec.RateLimiter(limit=5, per_seconds=60)
        self.assertFalse(rl.allow("x" * (rl.MAX_TOKEN_CHARS + 1), now=0))
        self.assertEqual(rl._hits, {})
        self.assertTrue(rl.allow("x" * rl.MAX_TOKEN_CHARS, now=0))

    def test_per_token_limit_holds_and_refills(self):
        rl = sec.RateLimiter(limit=5, per_seconds=60)
        for _ in range(5):
            self.assertTrue(rl.allow("tok-a", now=0.0))
        self.assertFalse(rl.allow("tok-a", now=0.0))
        self.assertFalse(rl.allow("tok-a", now=30.0))
        self.assertTrue(rl.allow("tok-a", now=60.0))

    def test_tokens_are_limited_independently(self):
        rl = sec.RateLimiter(limit=2, per_seconds=60)
        self.assertTrue(rl.allow("tok-a", now=0.0))
        self.assertTrue(rl.allow("tok-a", now=0.0))
        self.assertFalse(rl.allow("tok-a", now=0.0))
        self.assertTrue(rl.allow("tok-b", now=0.0))

    def test_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            sec.RateLimiter(limit=0, per_seconds=60)

    def test_idle_tokens_are_swept_and_active_ones_stay_limited(self):
        rl = sec.RateLimiter(limit=1, per_seconds=10)
        rl.SWEEP_AT = 3
        for i in range(5):
            self.assertTrue(rl.allow("old-%d" % i, now=0.0))
        self.assertTrue(rl.allow("active", now=15.0))  # sweeps the idle five at 15 s
        self.assertNotIn("old-0", rl._hits)
        self.assertFalse(rl.allow("active", now=20.0))  # its hit at 15 s is still inside the window
        self.assertTrue(rl.allow("active", now=25.0))

    def test_a_new_token_past_the_cap_takes_the_place_of_the_one_seen_longest_ago(self):
        # it was refused until the fourth reading: a flood of addresses then shut every new client out, a signing-in owner too
        rl = sec.RateLimiter(limit=1, per_seconds=60)
        rl.MAX_TOKENS = 2
        self.assertTrue(rl.allow("tok-a", now=0.0))
        self.assertTrue(rl.allow("tok-b", now=0.0))
        self.assertFalse(rl.allow("tok-a", now=0.0))  # known token, limit reached: refused by its own window, and seen again
        self.assertTrue(rl.allow("tok-c", now=0.0))
        self.assertEqual(list(rl._hits), ["tok-a", "tok-c"])
        self.assertFalse(rl.allow("tok-a", now=0.0))

    def test_nan_or_infinite_window_is_refused(self):
        for bad in (float("nan"), float("inf"), 0):
            with self.assertRaises(ValueError):
                sec.RateLimiter(limit=1, per_seconds=bad)


class AuditTamper(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-sec-audit-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_security_events_chain_and_a_tampered_row_is_named(self):
        path = os.path.join(self.tmp, "factory.db")
        s = st.Store(path)
        self.addCleanup(s.close)
        for i in range(3):
            s.audit("u1", "security.gate", "node-%d" % i, {"refused": i})
        self.assertEqual(s.verify_chain(), (True, None))
        s.close()
        db = sqlite3.connect(path)
        db.execute("UPDATE audit SET detail = ? WHERE seq = 2", ('{"refused": 99}',))
        db.commit()
        db.close()
        s2 = st.Store(path)
        self.addCleanup(s2.close)
        self.assertEqual(s2.verify_chain(), (False, 2))

    def test_falsy_detail_is_kept(self):
        s = st.Store(os.path.join(self.tmp, "f2.db"))
        self.addCleanup(s.close)
        s.audit("u1", "security.gate", "node-1", False)
        self.assertEqual(s.query("SELECT detail FROM audit")[0][0], "false")


if __name__ == "__main__":
    unittest.main()
