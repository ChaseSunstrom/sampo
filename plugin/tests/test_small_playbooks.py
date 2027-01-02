"""T-2932 (T-2917 criterion 4, the bench half of 5): the first small-model playbook batch. A variant is drafted for each
playbook in the batch (every one with shipped eval briefs first, then ten more), kept only on its own lift, and the
original's and variant's lifts are filed as research/small-playbooks-<stamp>.md. A stubbed local endpoint stands in for the
small models; the live lifts need the local model up, which this machine does not run."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase
from test_small_cards import BRIEF_LINES, PROF, VARIANT, WEAK

FIX = "references/fix/migration.md"


class FourPlaybooks(ForemanTestCase):  # T-13974: the census found these four with no reader
    def test_each_is_named_by_a_skill_a_session_is_sent_to(self):
        skills = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")
        for book, reader in (("build/shell-build", "playbooks"), ("context/decks-and-reports", "write-docs"),
                             ("context/instruction-files", "write-docs"), ("context/living-docs", "write-docs")):
            with self.subTest(book=book):
                self.assertTrue(os.path.isfile(os.path.join(skills, "playbooks", "references", book + ".md")))
                with open(os.path.join(skills, reader, "SKILL.md"), encoding="utf-8") as f:
                    self.assertIn(book.rsplit("/", 1)[1] + ".md", f.read())


class SmallBatch(ForemanTestCase):
    variant = VARIANT

    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        from sampo import smallcards
        self.sc = smallcards
        self.p = c.find_project(self.repo)
        for patch in (mock.patch.dict(os.environ, {"SAMPO_CARDS": os.path.join(self.tmp, "cards")}),
                      mock.patch("sampo.moonscale._generative", lambda s: iter([PROF])),
                      mock.patch("sampo.models.resolve", lambda n: PROF if n == "gpu-q" else {"name": n}),
                      mock.patch("sampo.models.complete", self.complete),
                      mock.patch.object(self.sc.ms, "_ask", self.ask),
                      mock.patch("sampo.ideas.run_child", side_effect=AssertionError("claude -p"))):
            patch.start()
            self.addCleanup(patch.stop)

    def complete(self, prof, messages, **k):  # echoes: the answers carry the playbook text, as in test_small_cards
        return {"text": " ".join(m["content"] for m in messages), "usage": {}}

    def ask(self, p, system, prompt, **k):
        return (BRIEF_LINES if "briefs" in prompt.lower().split("\n")[0] else json.dumps(self.variant)), "gpu-q"

    def test_the_batch_is_every_shipped_eval_set_first_then_ten_more(self):
        names = self.sc.batch_names("gpu-q")
        self.assertEqual(names[0], "references/verify/tdd-workflow.md")  # the one playbook the library ships briefs for
        self.assertEqual(len(names), 1 + self.sc.BATCH_EXTRA)
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual(len(self.sc.batch_names("gpu-q", extra=3)), 4)

    def test_a_second_batch_names_call_returns_the_next_names_not_the_first_ten(self):  # T-13974: it repeated its ten
        first = self.sc.batch_names("gpu-q")
        second = self.sc.batch_names("gpu-q", tried=first)
        self.assertTrue(second)
        self.assertFalse(set(first) & set(second), (first, second))

    def test_a_batch_records_its_names_so_the_next_batch_skips_them(self):  # T-13974
        self.sc.batch(self.p, "gpu-q", names=[FIX])
        tried = self.sc._tried(self.p, "gpu-q")
        self.assertEqual(tried, [FIX])
        self.assertNotIn(FIX, self.sc.batch_names("gpu-q", tried=tried))

    def test_a_sensitive_project_named_by_p_refuses_a_remote_profile_from_a_plain_cwd(self):  # T-13974: p was ignored
        from sampo import core as c
        from sampo import playbooks
        sens, plain = object(), self.p
        remote = {"name": "cloud-q", "own": False}
        with mock.patch("sampo.moonscale._generative", lambda s: iter([] if s else [remote])), \
                mock.patch("sampo.models.route", lambda xs, kind: list(xs)), \
                mock.patch.object(c, "read_meta", lambda p: {"sensitive": p is sens}):
            self.assertEqual(playbooks.local_profile("cloud-q", project=plain), remote)
            self.assertIsNone(playbooks.local_profile("cloud-q", project=sens))
            with self.assertRaises(ValueError):
                self.sc.batch(sens, "cloud-q")

    def test_a_variant_kept_on_its_lift_is_filed_beside_its_original_and_a_missing_playbook_does_not_stop_the_batch(self):
        r = self.sc.batch(self.p, "gpu-q", names=[FIX, "references/zz/missing.md"])
        self.assertEqual((r["tried"], r["kept"]), (2, 1))
        self.assertTrue(r["rows"][0]["kept"], r["rows"][0])
        self.assertGreaterEqual(r["rows"][0]["lift"], r["rows"][0]["orig_lift"])
        self.assertFalse(r["rows"][1]["kept"])
        self.assertTrue(r["rows"][1]["why"])  # named as the reason, never a crash
        with open(r["file"], encoding="utf-8") as f:
            note = f.read()
        self.assertIn(os.path.join("research", "small-playbooks-"), r["file"])
        self.assertIn(f"| {FIX} |", note)
        self.assertIn("1 of 2 variants kept", note)
        self.assertIn("Set a lock_timeout", self.sc.variant_for("fix/migration", "gpu-q"))

    def test_a_card_whose_own_code_raises_is_its_row_error_and_the_batch_goes_on(self):  # T-15004
        real = self.sc.variant

        def broken(p, name, profile):
            if name == FIX:
                raise RuntimeError("the card's code broke")
            return real(p, name, profile)
        with mock.patch.object(self.sc, "variant", side_effect=broken):
            r = self.sc.batch(self.p, "gpu-q", names=[FIX, "references/zz/missing.md"])
        self.assertEqual(r["tried"], 2, "the batch went on past the card that raised")
        self.assertFalse(r["rows"][0]["kept"])
        self.assertIn("RuntimeError: the card's code broke", r["rows"][0]["why"])
        self.assertTrue(r["rows"][1]["why"], "the next playbook still gets its row")

    def test_a_variant_that_lifts_less_is_not_kept_and_the_note_says_so(self):
        self.variant = WEAK
        r = self.sc.batch(self.p, "gpu-q", names=[FIX])
        self.assertEqual((r["tried"], r["kept"]), (1, 0))
        self.assertIsNone(self.sc.variant_for("fix/migration", "gpu-q"))
        with open(r["file"], encoding="utf-8") as f:
            self.assertIn("| no |", f.read())

    def test_a_batch_refuses_a_profile_that_is_not_own_or_loopback(self):
        with self.assertRaises(ValueError):
            self.sc.batch(self.p, "some-cloud-model", names=[FIX])

    def test_a_batch_outside_a_project_is_refused_and_a_cut_short_batch_still_files_its_note(self):
        with self.assertRaises(ValueError):
            self.sc.batch(None, "gpu-q", names=[FIX])  # no project: refused before any model is asked
        real, calls = self.sc.variant, []

        def interrupted(p, name, profile):  # the second playbook is interrupted after the first was kept
            calls.append(name)
            if len(calls) == 2:
                raise KeyboardInterrupt
            return real(p, name, profile)
        with mock.patch.object(self.sc, "variant", interrupted), self.assertRaises(KeyboardInterrupt):
            self.sc.batch(self.p, "gpu-q", names=[FIX, FIX])
        notes = [f for f in os.listdir(os.path.join(self.p.dir, "research")) if f.startswith("small-playbooks-")]
        self.assertEqual(len(notes), 1, "the cut-short run still files its note")
        with open(os.path.join(self.p.dir, "research", notes[0]), encoding="utf-8") as f:
            self.assertIn(f"| {FIX} | ", f.read())

    def test_two_runs_in_one_second_never_share_a_note(self):
        import time
        real = time.strftime

        def same_second(fmt, *a):  # only the note's stamp is pinned; the rest of the clock stays real
            return "20261207-120000" if fmt == "%Y%m%d-%H%M%S" else real(fmt, *a)
        with mock.patch("time.strftime", same_second):
            a = self.sc.batch(self.p, "gpu-q", names=[FIX])["file"]
            b = self.sc.batch(self.p, "gpu-q", names=[FIX])["file"]
        self.assertNotEqual(a, b)
        self.assertTrue(os.path.isfile(a) and os.path.isfile(b))
