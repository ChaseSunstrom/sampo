"""T-0977: a request that names a library or topic a stack card covers gets those cards named at prompt time (read
on demand), once per session per card, from a cached name index; doctor counts card use."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from test_hooks import HookCase

from sampo import core as c
from sampo import doctor as d
from sampo import lib


class CardNameIndex(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = str(Path(tmp.name, "cards"))
        self.area = Path(self.root, "stack")
        self.area.mkdir(parents=True)
        self.cache = Path(tmp.name, "names.json")
        for patch in (mock.patch.object(lib, "CARDS", self.root), mock.patch.object(lib, "_CARDS", {}),
                      mock.patch.object(lib, "_names_path", return_value=str(self.cache))):
            patch.start()
            self.addCleanup(patch.stop)

    def write(self, stem, header):
        path = self.area / (stem + ".md")
        path.write_text("---\n" + header + "\n---\nname: ignored-body\n", encoding="utf-8")
        return path

    def test_cold_matching_skips_body_parsing_and_warm_matching_skips_card_reads(self):
        self.write("other", "name: react-hook-form")
        with mock.patch.object(lib, "parse", side_effect=AssertionError("full parse")):
            self.assertEqual(lib.cards_named("React Hook Form"), ["react-hook-form"])
        read = open
        def cache_only(path, *args, **kw):
            self.assertEqual(Path(path), self.cache)
            return read(path, *args, **kw)
        with mock.patch.object(lib, "open", side_effect=cache_only, create=True):
            self.assertEqual(lib.cards_named("react-hook-form"), ["react-hook-form"])

    def test_nested_same_size_edit_restored_mtime_and_same_count_replacement_refresh_both_caches(self):
        path = self.write("alias", "name: redis")
        self.assertEqual(lib.cards(self.root)[0]["name"], "redis")
        self.assertEqual(lib.cards_named("kafka or redis"), ["redis"])
        old = path.stat()
        self.write("alias", "name: kafka")
        os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
        self.assertEqual(lib.cards(self.root)[0]["name"], "kafka")
        self.assertEqual(lib.cards_named("kafka or redis"), ["kafka"])
        path.unlink()
        self.write("renamed", "name: postgres")
        self.assertEqual(lib.cards_named("postgres redis kafka"), ["postgres"])

    def test_nonstandard_headers_use_parser_rules_not_filename_guesses(self):
        self.write("misleading", "name: redis\n  name : postgres")
        self.write("different", "title: X\nname: kafka")
        self.write("giant", "name: before\ntitle: " + "a" * 2500 + "\nname: after")
        self.write("plain", "name: make")
        self.write("missing", "title: no name")
        self.write("bad", "name: [oops]")
        (self.area / "fake.md").write_text("name: fake\n", encoding="utf-8")
        self.cache.write_text(json.dumps({"stamp": 7, "names": {"stale": "stale"}}))
        self.assertEqual(lib.cards_named("stale redis make before fake postgres kafka after", 10),
                         ["postgres", "kafka", "after"])

    def test_a_partial_read_is_not_cached_as_a_complete_catalog(self):
        self.write("redis", "name: redis")
        with mock.patch.object(lib, "_card_name", side_effect=OSError("busy")):
            self.assertEqual(lib.cards_named("redis"), [])
        self.assertFalse(self.cache.exists())
        self.assertEqual(lib.cards_named("redis"), ["redis"])

    def test_rule_changes_and_damaged_entries_are_not_cache_hits(self):
        self.write("redis", "name: redis")
        self.assertEqual(lib.cards_named("redis"), ["redis"])
        got = json.loads(self.cache.read_text())
        got["names"]["redis"] = []
        self.cache.write_text(json.dumps(got))
        self.assertEqual(lib.cards_named("redis"), ["redis"])
        with mock.patch.object(lib, "_COMMON", lib._COMMON | {"redis"}):
            self.assertEqual(lib.cards_named("redis"), [])

    def test_an_unwritable_cache_does_not_stop_prompt_matching(self):
        self.write("redis", "name: redis")
        with mock.patch.object(lib.c, "write_atomic", side_effect=OSError("read only")):
            self.assertEqual(lib.cards_named("redis"), ["redis"])


class CardsAtPrompt(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def ask(self, text, sid="s1"):
        return self.ctx_of(self.hook("UserPromptSubmit", {"prompt": text, "session_id": sid}))

    def test_named_libraries_get_their_cards_once_per_session(self):
        note = self.ask("fix the react hook that re-runs the postgres query on every render")
        self.assertIn("sampo lib show", note)
        self.assertIn("react", note)
        self.assertIn("postgres", note)
        self.assertNotIn("stack cards", self.ask("the react page still re-renders").lower())  # once per session
        self.assertIn("react", self.ask("the react page still re-renders", sid="s2"))  # a new session hears it again

    def test_no_card_for_plain_words_common_words_or_notifications(self):
        for text in ("make it work again please", "go ahead", "fix the login timeout",
                     "<task-notification><result>react postgres</result></task-notification>"):
            self.assertNotIn("stack cards", self.ask(text).lower(), text)

    def test_prompt_phrases_and_order_agree_with_the_full_library_parser(self):
        expected = {}
        for card in lib.cards():
            name = card["name"]
            if len(name) > 2 and name not in lib._COMMON:
                expected[name] = name
                expected[name.replace("-", " ")] = name
        self.assertEqual(list(lib._name_index().items()), list(expected.items()))

    def test_matching_reads_a_cached_index(self):
        self.assertEqual(lib.cards_named("tune the kafka consumer and the redis cache"), ["kafka", "redis"])
        self.assertTrue(os.path.isfile(lib._names_path()))
        real = lib.cards
        lib.cards = lambda *a, **k: (_ for _ in ()).throw(AssertionError("parsed the cards again"))
        try:
            self.assertEqual(lib.cards_named("the redis cache"), ["redis"])
        finally:
            lib.cards = real
        self.assertEqual(lib.cards_named("set up react-hook-form validation"), ["react-hook-form"])  # longest first

    def test_doctor_counts_cards_read_and_named(self):
        self.ask("fix the react render loop")
        self.fm("lib", "show", "react", "--section", "avoid")
        detail = d.check_enforce(self.project()).detail
        self.assertIn("cards named 1", detail)
        self.assertIn("cards read 1", detail)

    def test_matching_compiles_only_the_names_the_request_contains(self):
        """T-2024: an alternation of every card name took ~9 ms to compile on each prompt; only names the text holds
        are compiled now, with the same answers (a name inside a longer word still isn't one)."""
        import re
        from unittest import mock
        real, seen = re.compile, []
        with mock.patch.object(lib.re, "compile", side_effect=lambda *a: seen.append(a[0]) or real(*a)):
            self.assertEqual(lib.cards_named("the redis cache"), ["redis"])
            self.assertEqual(lib.cards_named("predisposed to kafkaesque prose"), [])
        pats = [s for s in seen if "redis" in s]
        self.assertTrue(pats)
        self.assertFalse(any("postgres" in s for s in pats), pats)

    def skill_failed(self, name, error="Unknown skill", **extra):
        return self.ctx_of(self.hook("PostToolUseFailure", {
            "tool_name": "Skill", "tool_input": {"skill": name}, "error": error, "session_id": "s1", **extra}))

    def test_a_skill_that_will_not_load_is_still_routed_to_its_file(self):  # T-3868
        """The Skill tool failing (a broken plugin cache, a stale name) must not lose the work: the failure names the
        SKILL.md to Read and follow, and the routing verb that picks a playbook; a name that is no skill names nothing."""
        for name in ("sampo:problem-solving", "problem-solving"):
            note = self.skill_failed(name)
            path = os.path.join(c.PLUGIN_ROOT, "skills", "problem-solving", "SKILL.md")
            self.assertIn(path, note, name)
            self.assertIn("Read", note)
            self.assertIn("sampo playbooks route", note)
        for bad in ("sampo:nope", "../../etc/passwd", "sampo:../hooks", "", "a b", None):
            self.assertEqual(self.skill_failed(bad), "", bad)
        self.assertEqual(self.skill_failed("sampo:coverage", agent_id="a1"), "", "a subagent's failure is its own")
