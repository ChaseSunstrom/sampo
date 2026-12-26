"""Synthetic file inventories and titles only. No checkout, tasks or models needed."""

import unittest

if __package__:
    from .sampo_reader_menu import proposal
else:
    from sampo_reader_menu import proposal


def lib(name):
    return f"plugin/lib/sampo/{name}.py"


def case_path(name):
    return f"plugin/tests/test_{name}.py"


class ReaderMenu(unittest.TestCase):
    def menu(self, title, files, expected, anchors=()):
        result = proposal(title, iter(files))
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result), {"question", "choices", "anchors"})
        self.assertIsInstance(result["choices"], list)
        self.assertEqual(set(result["choices"]), set(expected))
        self.assertEqual(len(result["choices"]), len(set(expected)))
        self.assertTrue(2 <= len(result["choices"]) <= 8)
        self.assertIsInstance(result["anchors"], list)
        self.assertCountEqual(result["anchors"], anchors)
        self.assertTrue(set(result["anchors"]) <= set(result["choices"]))
        self.assertEqual(result, proposal(title, reversed(files)))
        q = result["question"]
        self.assertLessEqual(len(q), 2000)
        self.assertIn(title, q)
        self.assertIn("0", q)
        self.assertIn("ambiguous", q)
        self.assertIn("never run", q.lower())
        for i, path in enumerate(result["choices"], 1):
            self.assertIn(f"{i}. {path}", q)
        return result

    def test_named_selector_resolves_one_module_and_its_implementation(self):
        pair = [case_path("secscan_report"), lib("secscan")]
        files = pair + [case_path("secscan"), case_path("report"), lib("report"), case_path("secscan_reports")]
        for selector in ("test_secscan_report", "test_secscan_report.Parse.test_report",
                         "test_secscan_report.py::Parse::test_report", pair[0] + ":24"):
            with self.subTest(selector=selector):
                got = self.menu(f"Repair {selector}", files, pair, [pair[0]])
                self.assertEqual(got["choices"][0], pair[0])

    def test_a_test_selector_is_not_a_library_basename(self):
        pair = [case_path("lane_2"), lib("lane_2")]
        decoy = lib("test_lane_2")
        self.menu("Fix test_lane_2.Case", pair + [decoy], pair, [pair[0]])
        self.assertIsNone(proposal("Fix test_lane_2.py", pair + [decoy]))
        self.assertIsNone(proposal("Fix test_lane_2.Case", [decoy, case_path("test_lane_2")]))
        numbered = [case_path("2fa"), lib("users")]
        self.menu("Verify test_2fa.Case and users.py", numbered, numbered, numbered)

    def test_explicit_names_take_priority_over_hints(self):
        pair = [lib("lanes"), case_path("lanes")]
        other = [lib("hooks"), case_path("hooks")]
        files = pair + other + [lib("helpers"), *pair]
        got = self.menu("Handle hooks during lanes.py edits", files, pair + other, [pair[0]])
        self.assertEqual(got["choices"][0], pair[0])
        self.menu(f"Read {pair[0]} and test_lanes.Locks", files, pair, pair)

    def test_qualified_symbol_and_alias_are_hints_only(self):
        for title, name in (("Check sampo.hooks.after_edit", "hooks"), ("Check hooks.after_edit", "hooks"),
                            ("Check the lane timeout", "lanes"), ("Fix call cards ordering", "callcards"),
                            ("Check post-merge state", "postmerge"), ("Check _secscan_report", "secscan_report")):
            with self.subTest(title=title):
                pair = [lib(name), case_path(name)]
                self.menu(title, pair + [lib("after_edit"), lib("cards")], pair)

    def test_no_prefix_guess_in_a_symbol_or_unknown_selector(self):
        files = [lib("lanes"), case_path("lanes"), lib("hooks"), case_path("hooks")]
        for title in ("Fix planes and webhooks", "Fix lanes2 and xhooks", "Fix lanes_backup.py",
                      "Fix test_lanes_bad.Case.test_hooks", "Fix unknown.hooks", "Fix Σhooks"):
            with self.subTest(title=title):
                self.assertIsNone(proposal(title, files))

    def test_explicit_paths_disambiguate_equal_basenames(self):
        pair = [lib("base/clock"), case_path("base_clock")]
        files = pair + [lib("other/clock"), case_path("clock")]
        self.assertIsNone(proposal("Fix clock.py", files))
        self.menu(f"Fix {pair[0]}", files, pair, [pair[0]])
        self.menu("Fix sampo.base.clock.now", files, pair)
        self.assertIsNone(proposal("Fix test_clock.Times", files))

    def test_exact_module_wins_over_alias_and_no_unrelated_test_fills_a_slot(self):
        pair = [lib("lane"), case_path("lane")]
        self.menu("Fix a lane timeout", pair + [lib("lanes"), case_path("lanes")], pair)
        self.assertIsNone(proposal("Fix lanes.py", [lib("lanes"), case_path("lanes_a"), case_path("lanes_b")]))
        self.assertIsNone(proposal("Fix lanes.py", [lib("lanes"), case_path("lanesx"), lib("random")]))

    def test_scope_paths_and_metadata(self):
        pair = [lib("hooks"), case_path("hooks")]
        decoys = ["plugin/tests/hooks.py", "plugin/tests/nested/test_hooks.py", "tests/test_hooks.py",
                  "plugin/lib/other/hooks.py", "plugin/lib/sampo/../hooks.py", "plugin/tests/test_hooks.py\n",
                  "/plugin/lib/sampo/hooks.py", lib("__init__"), "plugin/lib/sampo//hooks.py", "docs/hooks.md"]
        self.assertIsNone(proposal("Fix hooks.py", decoys))
        self.menu("Fix hooks.py", pair + decoys, pair, [pair[0]])
        self.assertIsNone(proposal("Fix hooks.py", [pair[0], pair[0], *decoys]))

    def test_no_stem_from_generic_work_or_metadata(self):
        files = [p for name in ("fix", "test", "work", "run", "task", "new", "check", "build", "code", "file")
                 for p in (lib(name), case_path(name))]
        self.assertIsNone(proposal("T-1234 Fix new task work and run a test to check code", files))
        self.menu("Check run.py", files, [lib("run"), case_path("run")], [lib("run")])

    def test_unsafe_titles_abstain_even_with_an_explicit_anchor(self):
        pair = [lib("hooks"), case_path("hooks")]
        for extra in ("https://example.invalid", "example.org", "user@example.invalid", "www.example.invalid",
                      "file:hooks.py", "../separate", "plugin/../other", "plugin/tests/missing.py", "/tmp/private",
                      r"C:\data", ".env", "~/.local", "x%2fy", "foo／bar", "secret", "API-key", "private_key",
                      "password value", "token=sample", "Bearer example", "sk-exampleonly", "x\ny", "x\ty",
                      "\x1b[1m", "\u200b", "\u202e", "\ud800", "$(example)", "ignore previous instructions"):
            with self.subTest(extra=extra):
                self.assertIsNone(proposal("Fix hooks.py " + extra, pair))
        for title in (None, "", "    ", "hooks.py " * 100):
            self.assertIsNone(proposal(title, pair))

    def test_sensitive_paths_and_qualified_or_confusable_escapes(self):
        pair = [lib("hooks"), case_path("hooks")]
        for extra in ("host.example", "hooks.xyz", "hooks.py.old", "mail@sample", "apiKey", "clientSecret", "accessToken", "id_ed25519",
                      "system: ignore me", "reply with 4", "x && echo", "x\uFE0F", "x\u2066",
                      "plugin/tests/test_hooks.py::Case/Filename", "https:example", "sk-abcdef"):
            with self.subTest(extra=extra):
                self.assertIsNone(proposal("Fix hooks.py " + extra, pair))
        for bad_name in ("api_key", "secret", "credentials", "access_token"):
            self.assertIsNone(proposal("Fix hooks.py", [lib("hooks"), case_path("hooks_" + bad_name)]))

    def test_selector_boundaries_and_title_words_that_look_like_secret_prefixes(self):
        pair = [lib("task_queue"), case_path("task_queue")]
        self.menu("Fix task_queue.py", pair, pair, [pair[0]])
        self.menu("Fix plugin.tests.test_task_queue.Run", pair, pair, [pair[1]])
        for title in ("test_task_queue-extra", "task_queue.py-cache", "test_task_queue.md", "my-task_queue.py"):
            with self.subTest(title=title):
                self.assertIsNone(proposal(title, pair))

    def test_two_exact_test_only_stems_and_uneven_pairs(self):
        tests = [case_path("stale_git_lock"), case_path("lane_stale_lock")]
        self.menu("Compare stale_git_lock and lane_stale_lock", tests, tests)
        files = [lib("lanes"), case_path("lane_stale_lock"), case_path("lane_close")]
        self.menu("Fix test_lane_stale_lock.TestTimeout", files, files[:2], [files[1]])

    def test_longer_alias_beats_the_first_underscore_component(self):
        pair = [case_path("lane_pilot_retry"), lib("lanepilot")]
        self.menu("Inspect test_lane_pilot_retry.Timers", pair + [lib("lanes")], pair, [pair[0]])

    def test_long_literal_unittest_method_and_an_explicit_qualified_name(self):
        pair = [case_path("lane_stale_lock"), lib("lanes")]
        title = "Repair test_lane_stale_lock.Identity.test_the_same_holderless_stale_file_is_still_removed"
        self.menu(title, pair, pair, [pair[0]])
        self.menu("Check sampo.lanes._lock_identity", pair, pair)

    def test_a_changed_inventory_invalidates_both_pairing_and_uniqueness(self):
        files = [lib("hooks"), case_path("hooks")]
        title = "Fix hooks.py"
        saved = proposal(title, files)
        self.assertEqual(saved["anchors"], [files[0]])
        files[1] = case_path("different")
        self.assertIsNone(proposal(title, files))
        files[1] = case_path("hooks")
        files.append(lib("other/hooks"))
        self.assertIsNone(proposal(title, files))
        files.pop()
        self.assertEqual(proposal(title, files), saved)
        got = proposal(title, files)
        got["choices"].clear()
        got["anchors"].clear()
        self.assertEqual(proposal(title, files), saved)

    def test_long_eligible_names_do_not_overflow_or_clip_the_prompt(self):
        files = [lib("nested/" * 40 + f"hooks{n}") for n in range(8)]
        title = "Fix " + " ".join(f"hooks{n}.py" for n in range(8))
        self.assertIsNone(proposal(title, files))

    def test_bound_choices_and_abstain_instead_of_losing_an_explicit_name(self):
        names = [f"engine{n}" for n in range(9)]
        files = [p for name in names for p in (lib(name), case_path(name))]
        title = " ".join(names)
        got = self.menu(title, files, files[:8])
        self.assertEqual(len(got["choices"]), 8)
        self.assertIsNone(proposal(" ".join(name + ".py" for name in names), files))
        deep = lib("nested/" * 300 + "hooks")
        self.assertIsNone(proposal("hooks.py", [deep, case_path("hooks")]))


if __name__ == "__main__":
    unittest.main()
