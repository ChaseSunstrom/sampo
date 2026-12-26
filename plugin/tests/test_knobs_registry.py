"""T-10562 (k1 of T-10493): the setting registry. A Knob is a key, a type, a default and the one line saying what it
changes; the registry registers a key once, refuses a clashing second definition, validates and cleans a value by type
(bool, int range, choice, list, secret_ref), names the key and the choices on a bad one, lists keys by area and loads the
cat_*.py catalogue modules plus the sibling modules in EXTRA_MODULES."""
import importlib
import os
import sys
import types
import unittest

from helpers import ForemanTestCase

from sampo.knobs import registry as r

PKG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "sampo", "knobs")


def knob(key="spend.cap", type="int", default=5, doc="the daily spend cap", **kw):
    return r.Knob(key=key, type=type, default=default, doc=doc, **kw)


class Register(ForemanTestCase):
    def test_register_then_get(self):
        reg = r.Registry()
        k = reg.register(knob())
        self.assertIs(reg.get("spend.cap"), k)
        self.assertEqual(reg.all(), [k])

    def test_same_definition_twice_is_a_noop(self):
        reg = r.Registry()
        reg.register(knob())
        reg.register(knob())  # a catalogue loaded twice must not clash with itself
        self.assertEqual(len(reg.all()), 1)

    def test_clashing_second_definition_refused(self):
        reg = r.Registry()
        first = reg.register(knob())
        with self.assertRaises(r.Clash) as cm:
            reg.register(knob(default=9))
        self.assertIn("spend.cap", str(cm.exception))
        self.assertIs(reg.get("spend.cap"), first, "the first definition stays")
        with self.assertRaises(r.Clash):
            reg.register(knob(type="bool", default=True))

    def test_unknown_key_names_the_key(self):
        with self.assertRaises(KeyError) as cm:
            r.Registry().get("nope.here")
        self.assertIn("nope.here", str(cm.exception))

    def test_bad_definitions_refused(self):
        reg = r.Registry()
        for bad in (
            dict(key="Spend Cap"), dict(key=""), dict(key="nodot"), dict(key="a..b"),
            dict(type="double"), dict(doc=""), dict(doc="  "),
            dict(type="float", default=1.0, lo=2.0, hi=1.0),  # a float range that is empty
            dict(default="x"),  # an int knob whose default is no int
            dict(default=99, lo=0, hi=10),
            dict(default=5, lo=0.5, hi=10),  # T-11591: an int knob's bound must be whole, or %d shows 0.5 as 0
            dict(default=5, lo=0, hi=10.5),
            dict(type="choice", default="a", choices=()),
            dict(type="choice", default="z", choices=("a", "b")),
            dict(type="int", choices=("a",)),  # a choices list on a type that has none
        ):
            with self.assertRaises(r.BadDefinition, msg=str(bad)):
                reg.register(knob(**bad))
        self.assertEqual(reg.all(), [])

    def test_default_is_cleaned_at_register(self):
        reg = r.Registry()
        k = reg.register(knob(key="gate.skip", type="list", default="a, b,a"))
        self.assertEqual(k.default, ["a", "b"])

    def test_area_defaults_to_the_key_prefix(self):
        self.assertEqual(knob(key="spend.cap").area, "spend")
        self.assertEqual(knob(key="spend.cap", area="money").area, "money")


class Validate(ForemanTestCase):
    def setUp(self):
        self.reg = r.Registry()

    def v(self, key, value):
        return self.reg.validate(key, value)

    def test_bool(self):
        self.reg.register(knob(key="a.on", type="bool", default=False))
        self.assertIs(self.v("a.on", True), True)
        for raw, want in (("true", True), ("Yes", True), (" on ", True), ("1", True), ("false", False),
                          ("no", False), ("OFF", False), ("0", False), (False, False)):
            self.assertIs(self.v("a.on", raw), want, raw)
        for bad in ("maybe", "", 2, None, [], 1.5):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("a.on", bad)
            self.assertIn("a.on", str(cm.exception))

    def test_str_is_one_bounded_line_and_never_a_secret(self):  # T-12442
        self.reg.register(knob(key="route.default", type="str", default="claude-opus-5-5"))
        self.assertEqual(self.v("route.default", "claude-sonnet-4-6"), "claude-sonnet-4-6")
        self.assertEqual(self.v("route.default", "x" * 200), "x" * 200)
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"  # built in two parts: no real-looking key in the file
        for bad in (5, None, "two\nlines", "tab\there", "x" * 201, token):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("route.default", bad)
            self.assertIn("route.default", str(cm.exception))
            if isinstance(bad, str):
                self.assertNotIn(bad, str(cm.exception), "the refusal never echoes the value back")
        with self.assertRaises(r.BadDefinition):  # a str default is checked at register, like any other
            self.reg.register(knob(key="route.other", type="str", default="two\nlines"))

    def test_int_range(self):
        self.reg.register(knob(key="a.n", type="int", default=3, lo=1, hi=10))
        self.assertEqual(self.v("a.n", 7), 7)
        self.assertEqual(self.v("a.n", " 8 "), 8)
        self.assertEqual(self.v("a.n", "1"), 1)
        self.assertEqual(self.v("a.n", 10), 10)
        for bad in (0, 11, "abc", "1.5", 2.5, True, None, "", [3]):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("a.n", bad)
            self.assertIn("a.n", str(cm.exception))
        with self.assertRaises(r.BadValue) as cm:
            self.v("a.n", 11)
        self.assertIn("1", str(cm.exception))
        self.assertIn("10", str(cm.exception), "the range is named")

    def test_int_open_ended(self):
        self.reg.register(knob(key="a.free", type="int", default=0))
        self.assertEqual(self.v("a.free", -5), -5)
        self.assertEqual(self.v("a.free", "400"), 400)

    def test_float_range_and_finite(self):
        # T-10564: a USD cap is a float (15.0), a whole number is cleaned to one, and nan or inf is never a value
        k = self.reg.register(knob(key="a.usd", type="float", default=15, lo=0))
        self.assertEqual(k.default, 15.0)
        self.assertEqual(self.v("a.usd", "7.50"), 7.5)
        self.assertEqual(self.v("a.usd", 3), 3.0)
        self.assertEqual(self.v("a.usd", 0), 0.0)
        for bad in (-1, "nan", "inf", "abc", "", True, None, [1.0]):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("a.usd", bad)
            self.assertIn("a.usd", str(cm.exception))
        with self.assertRaises(r.BadValue) as cm:
            self.v("a.usd", -1)
        self.assertIn(">= 0", str(cm.exception))

    def test_choice_names_the_choices(self):
        self.reg.register(knob(key="a.mode", type="choice", default="auto", choices=("auto", "ask", "off")))
        self.assertEqual(self.v("a.mode", "ask"), "ask")
        self.assertEqual(self.v("a.mode", " off "), "off")
        for bad in ("manual", "", None, 3, ["ask"]):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("a.mode", bad)
            msg = str(cm.exception)
            self.assertIn("a.mode", msg)
            for ch in ("auto", "ask", "off"):
                self.assertIn(ch, msg)

    def test_list_from_list_or_comma_string(self):
        self.reg.register(knob(key="a.names", type="list", default=[]))
        self.assertEqual(self.v("a.names", ["x", " y ", "x", ""]), ["x", "y"])
        self.assertEqual(self.v("a.names", "x, y ,,z"), ["x", "y", "z"])
        self.assertEqual(self.v("a.names", ""), [])
        self.assertEqual(self.v("a.names", ("p", "q")), ["p", "q"])
        for bad in (5, None, True, {"a": 1}, [1, 2], ["a", None]):
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                self.v("a.names", bad)
            self.assertIn("a.names", str(cm.exception))

    def test_list_items_limited_by_choices(self):
        self.reg.register(knob(key="a.stages", type="list", default=["plan"], choices=("plan", "build", "ship")))
        self.assertEqual(self.v("a.stages", "build,ship"), ["build", "ship"])
        with self.assertRaises(r.BadValue) as cm:
            self.v("a.stages", ["build", "deploy"])
        msg = str(cm.exception)
        self.assertIn("a.stages", msg)
        self.assertNotIn("deploy", msg, "the refused item is not echoed; the choices are named")
        for ch in ("plan", "build", "ship"):
            self.assertIn(ch, msg)

    def test_list_is_bounded(self):
        self.reg.register(knob(key="a.names", type="list", default=[]))
        with self.assertRaises(r.BadValue):
            self.v("a.names", [str(i) for i in range(r.LIST_MAX + 1)])
        self.assertEqual(len(self.v("a.names", [str(i) for i in range(r.LIST_MAX)])), r.LIST_MAX)

    def test_list_raw_size_is_bounded_before_dedupe(self):
        self.reg.register(knob(key="a.names", type="list", default=[]))
        with self.assertRaises(r.BadValue):  # 100k duplicates would otherwise cost a quadratic scan
            self.v("a.names", ["same"] * (r.LIST_MAX * 50 + 1))
        self.assertEqual(self.v("a.names", ["same"] * (r.LIST_MAX * 50)), ["same"])

    def test_validate_returns_a_copy_not_the_callers_list(self):
        self.reg.register(knob(key="a.names", type="list", default=[]))
        src = ["a"]
        out = self.v("a.names", src)
        out.append("b")
        self.assertEqual(src, ["a"])

    def test_secret_ref_accepts_a_name(self):
        self.reg.register(knob(key="slack.token", type="secret_ref", default=""))
        for name in ("SLACK_BOT_TOKEN", "slack-bot", "slack.bot_token", "grokbot_key", " GITHUB_TOKEN ",
                     "hf_token", "npm_token", "SLACK_BOT_TOKEN_FOR_THE_PRODUCTION_WORKSPACE"):
            self.assertEqual(self.v("slack.token", name), name.strip())

    def test_secret_ref_refuses_a_literal_that_looks_like_a_token(self):
        self.reg.register(knob(key="slack.token", type="secret_ref", default=""))
        literals = (
            "sk-" + "ant-api03-AbCdEfGhIjKlMnOpQrStUvWxYz0123456789",  # built in two parts: no real-looking key in the file
            "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8",
            "github_pat_11ABCDEFG0abcdefghijkl_mnopqrstuvwxyz",
            "xox" + "b-1234567890-abcdefghijkl",
            "AKIA" + "IOSFODNN7EXAMPLE",
            "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.abc",
            "d41d8cd98f00b204e9800998ecf8427e",
            "Zm9vYmFyYmF6cXV4MTIzNDU2Nzg5MGFiY2RlZg==",
            "has space",
            "a" * 65,
            "",
            None,
            5,
        )
        for lit in literals:
            with self.assertRaises(r.BadValue, msg=repr(lit)) as cm:
                self.v("slack.token", lit)
            self.assertIn("slack.token", str(cm.exception))
            if isinstance(lit, str) and len(lit) > 8:
                self.assertNotIn(lit, str(cm.exception), "the refusal never echoes the secret back")

    def test_secret_ref_empty_default_allowed_only_as_default(self):
        k = self.reg.register(knob(key="slack.token", type="secret_ref", default=""))
        self.assertEqual(k.default, "")

    def test_mixed_token_with_symbols_refused_as_a_list_item_and_never_echoed(self):  # T-10869: - _ + / runs too
        token = "aK3-pQ9_xR7+mZ2/wL5nB8vT4cY6hD1e"  # pragma: allowlist secret
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_long_hyphenated_secret_name_is_still_accepted(self):  # T-10869: a name is never a symbol token
        name = "foreman-T-10869-registry-credential-shape"
        self.reg.register(knob(key="x.secret", type="secret_ref", default="", doc="a secret name"))
        self.assertEqual(self.v("x.secret", name), name)

    def test_long_env_style_name_with_symbols_still_accepted(self):  # T-10869: a name is low entropy, not a token
        name = "MY_SERVICE_API_KEY_FOR_STAGING_ENV_2026"
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        self.assertEqual(self.v("x.items", [name]), [name])

    def test_long_hyphenated_name_accepted_as_a_list_item(self):  # T-10869 r1: a name with - _ is no token, even as a list item
        name = "foreman-T-10869-registry-credential-shape"
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        self.assertEqual(self.v("x.items", [name]), [name])

    def test_uuid_shaped_token_refused_as_a_list_item(self):  # T-10869 r1: hex groups joined by - are a token
        token = "550e8400-e29b-41d4-a716-446655440000"  # pragma: allowlist secret
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_repeated_low_entropy_symbol_token_refused_as_a_list_item(self):  # T-10869 r1: + / = never sit in a name
        token = "Ab1+" * 8  # 32 characters, 2.0 bits a character: no entropy floor for + / =
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_letters_only_plus_token_refused_as_a_list_item(self):  # T-10869 r1 adversary: + needs no digit to be a token
        token = "abcdefghijklmnopqrstuvwxyzABCDE+"  # 32 characters, letters and one +: no digit, still a token
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_letters_only_slash_path_accepted_as_a_list_item(self):  # T-10869 r1: a path of words and / is no token
        path = "sampo/knobs/registry/lists/of/names/plain"
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        self.assertEqual(self.v("x.items", [path]), [path])

    def test_slash_path_with_digits_refused_as_a_list_item(self):  # T-10869 r2 decision: a / with a digit is refused (secrets)
        path = "plugin/lib/sampo/knobs/cat_2026/extra/modules_v2_names"  # a digit path is the accepted false positive
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [path])
        self.assertNotIn(path, str(cm.exception))

    def test_random_slash_token_refused_as_a_list_item(self):  # T-10869 r2: a random base64 run with / is a token
        token = "aZ3/kQ8mTt0vBxR7yLp2NcHs9WdFgJuE"  # pragma: allowlist secret
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_aws_shaped_secret_with_slashes_refused_as_a_list_item(self):  # T-10869 r2 (security review): AWS key shape
        token = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"  # pragma: allowlist secret
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", [token])
        self.assertNotIn(token, str(cm.exception))

    def test_long_hyphenated_name_with_an_eight_char_segment_accepted_as_a_list_item(self):  # T-10869 r2 intent: a name, not a token
        name = "prod-eu-west-1-cluster-a7b2c9d4-backend"
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        self.assertEqual(self.v("x.items", [name]), [name])

    def test_plus_token_split_at_a_comma_refused_in_a_string_list(self):  # T-10869 r2 adversary: a secret never splits at a comma
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", "Ab1+Ab1+Ab1+Ab1+,Ab1+Ab1+Ab1+Ab1+")  # pragma: allowlist secret
        self.assertNotIn("Ab1+Ab1+", str(cm.exception))

    def test_hex_secret_split_at_a_comma_refused_in_a_string_list(self):  # T-10869 r2 adversary: the floor applies to the joined run
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        with self.assertRaises(r.BadValue) as cm:
            self.v("x.items", "a1b2c3d4e5f6a7b8,c9d0e1f2a3b4c5d6")  # pragma: allowlist secret
        self.assertNotIn("a1b2c3d4", str(cm.exception))

    def test_short_names_joined_by_commas_still_accepted_in_a_string_list(self):  # T-10869 r2: a short comma list is no secret
        self.reg.register(knob(key="x.items", type="list", default=[], doc="a list of names"))
        self.assertEqual(self.v("x.items", "node1,node2,node3"), ["node1", "node2", "node3"])

    def test_unknown_key_in_validate(self):
        with self.assertRaises(KeyError):
            self.v("not.there", 1)


class Areas(ForemanTestCase):
    def test_areas_group_keys_sorted(self):
        reg = r.Registry()
        for key in ("spend.cap", "gate.close", "spend.alert", "pause.at"):
            reg.register(knob(key=key))
        self.assertEqual(reg.areas(), {"gate": ["gate.close"], "pause": ["pause.at"],
                                       "spend": ["spend.alert", "spend.cap"]})
        self.assertEqual(list(reg.areas()), ["gate", "pause", "spend"])
        self.assertEqual([k.key for k in reg.all()], ["gate.close", "pause.at", "spend.alert", "spend.cap"])

    def test_explicit_area_wins(self):
        reg = r.Registry()
        reg.register(knob(key="spend.cap", area="money"))
        self.assertEqual(reg.areas(), {"money": ["spend.cap"]})

    def test_empty(self):
        self.assertEqual(r.Registry().areas(), {})


class Catalog(ForemanTestCase):
    def setUp(self):
        self._added = []
        self._saved = list(r.EXTRA_MODULES)

    def tearDown(self):
        for name in self._added:
            sys.modules.pop("sampo.knobs." + name, None)
        r.EXTRA_MODULES[:] = self._saved

    def fake(self, name, knobs):
        mod = types.ModuleType("sampo.knobs." + name)
        mod.KNOBS = knobs
        sys.modules["sampo.knobs." + name] = mod
        self._added.append(name)

    def test_extra_modules_loaded(self):
        self._saved = list(r.EXTRA_MODULES)
        self.fake("extra_one", [knob(key="extra.one")])
        r.EXTRA_MODULES[:] = ["extra_one"]
        reg = r.Registry()
        loaded = r.load_catalog(reg)
        self.assertIn("extra_one", loaded)
        self.assertEqual(reg.get("extra.one").key, "extra.one")

    def test_extra_module_missing_names_it(self):
        self._saved = list(r.EXTRA_MODULES)
        r.EXTRA_MODULES[:] = ["no_such_sibling"]
        with self.assertRaises(r.CatalogError) as cm:
            r.load_catalog(r.Registry())
        self.assertIn("no_such_sibling", str(cm.exception))

    def test_extra_module_name_cannot_leave_the_package(self):
        self._saved = list(r.EXTRA_MODULES)
        for bad in ("os", "..registry", "sampo.core", "a/b", "", "Cat"):
            r.EXTRA_MODULES[:] = [bad]
            with self.assertRaises(r.CatalogError, msg=bad):
                r.load_catalog(r.Registry())

    def test_module_without_knobs_refused(self):
        self._saved = list(r.EXTRA_MODULES)
        mod = types.ModuleType("sampo.knobs.extra_empty")
        sys.modules["sampo.knobs.extra_empty"] = mod
        self._added.append("extra_empty")
        r.EXTRA_MODULES[:] = ["extra_empty"]
        with self.assertRaises(r.CatalogError) as cm:
            r.load_catalog(r.Registry())
        self.assertIn("extra_empty", str(cm.exception))

    def test_clash_between_modules_surfaces(self):
        self._saved = list(r.EXTRA_MODULES)
        self.fake("extra_a", [knob(key="x.k", default=1)])
        self.fake("extra_b", [knob(key="x.k", default=2)])
        r.EXTRA_MODULES[:] = ["extra_a", "extra_b"]
        with self.assertRaises(r.Clash):
            r.load_catalog(r.Registry())

    def test_load_twice_is_idempotent(self):
        self._saved = list(r.EXTRA_MODULES)
        self.fake("extra_one", [knob(key="extra.one")])
        r.EXTRA_MODULES[:] = ["extra_one"]
        reg = r.Registry()  # the real catalogue (cat_spend) is in the package too: count what the second load adds
        r.load_catalog(reg)
        first = len(reg.all())
        r.load_catalog(reg)
        self.assertEqual(len(reg.all()), first)
        self.assertEqual(reg.get("extra.one").key, "extra.one")

    def test_cat_modules_in_the_package_are_found(self):
        names = r.catalog_names()
        on_disk = sorted(f[:-3] for f in os.listdir(PKG_DIR) if f.startswith("cat_") and f.endswith(".py"))
        self.assertEqual([n for n in names if n.startswith("cat_")], on_disk)

    def test_cat_module_loaded_from_disk(self):
        # Keep the real loader and module import. Another test process may use the installed
        # package at the same time, so put both the directory scan and import in this fixture.
        import tempfile
        from unittest import mock
        package = importlib.import_module(r.__package__)
        with tempfile.TemporaryDirectory() as folder:
            with open(os.path.join(folder, "cat_zz_probe.py"), "w", encoding="utf-8") as fh:
                fh.write("from sampo.knobs.registry import Knob\nKNOBS = [Knob(key='zzprobe.on', type='bool', "
                         "default=True, doc='probe')]\n")
            with mock.patch.object(r, "__file__", os.path.join(folder, "registry.py")), \
                    mock.patch.object(package, "__path__", [folder]), \
                    mock.patch.object(package, "cat_zz_probe", create=True), mock.patch.dict(sys.modules):
                sys.modules.pop("sampo.knobs.cat_zz_probe", None)
                reg = r.Registry()
                loaded = r.load_catalog(reg)
                self.assertIn("cat_zz_probe", loaded)
                self.assertIs(reg.get("zzprobe.on").default, True)


class Package(ForemanTestCase):
    def test_init_imports_nothing(self):
        with open(os.path.join(PKG_DIR, "__init__.py"), encoding="utf-8") as fh:
            body = fh.read()
        code = [l for l in body.splitlines() if l.strip() and not l.strip().startswith("#")]
        self.assertFalse([l for l in code if l.lstrip().startswith(("import ", "from "))], "no imports in __init__")

    def test_module_level_functions_use_the_default_registry(self):
        before = len(r.all())
        k = r.register(knob(key="zzmodule.level"))
        try:
            self.assertIs(r.get("zzmodule.level"), k)
            self.assertEqual(len(r.all()), before + 1)
            self.assertIn("zzmodule", r.areas())
            self.assertEqual(r.validate("zzmodule.level", "4"), 4)
        finally:
            r.DEFAULT._knobs.pop("zzmodule.level", None)


class NoEcho(ForemanTestCase):
    """T-10867: a refusal names the type and the rule, never the value it refused (a pasted value is logged)."""
    TOKEN = "TOKEN VALUE:42"  # not credential-shaped, so the type rules judge it; it must never come back in a message

    def test_no_refusal_echoes_the_bad_value(self):
        cases = (
            (knob(key="a.on", type="bool", default=False), self.TOKEN, self.TOKEN),
            (knob(key="a.n", type="int", default=3, lo=1, hi=10), self.TOKEN, self.TOKEN),
            (knob(key="a.n", type="int", default=3, lo=1, hi=10), 987654, "987654"),
            (knob(key="a.usd", type="float", default=1.0, lo=0), self.TOKEN, self.TOKEN),
            (knob(key="a.usd", type="float", default=1.0, lo=0), -12345.5, "12345"),
            (knob(key="a.mode", type="choice", default="auto", choices=("auto", "ask")), self.TOKEN, self.TOKEN),
            (knob(key="a.names", type="list", default=[]), {self.TOKEN: 1}, self.TOKEN),
            (knob(key="a.names", type="list", default=[], choices=("x", "y")), [self.TOKEN], self.TOKEN),
            (knob(key="a.names", type="list", default=[]), [1, self.TOKEN], self.TOKEN),
            (knob(key="a.text", type="str", default="ok"), "first\n" + self.TOKEN, self.TOKEN),  # T-12442
        )
        for k, bad, needle in cases:
            reg = r.Registry()
            reg.register(k)
            with self.assertRaises(r.BadValue, msg=repr(bad)) as cm:
                reg.validate(k.key, bad)
            self.assertNotIn(needle, str(cm.exception), repr(bad))
            self.assertIn(k.key, str(cm.exception))


if __name__ == "__main__":
    unittest.main()
