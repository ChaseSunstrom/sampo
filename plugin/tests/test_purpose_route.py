"""T-5131/T-3750. Profile compatibility and held-out routing with no provider or discovery."""
# map-links: plugin/lib/sampo/models.py
import json
import os
import tempfile
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, models as m, modelcard


def profile(name, **extra):
    return dict(name=name, kind="openai", model=name, base_url="http://127.0.0.1:1111/v1", **extra)


class Route(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.a = profile("a", purposes=["structured"])
        self.b = profile("b", purposes=["structured"])
        self.g = profile("general")

    def test_explicit_matches_beat_a_better_generalist_and_never_fall_back_to_a_specialist(self):
        bad = profile("avoid", avoid=["structured"])
        wrong = profile("other", purposes=["text"])
        self.assertEqual(m.route([wrong, bad], "structured"), [])
        self.assertEqual(m.route("structured", [bad, wrong, self.g]), [self.g])
        self.assertEqual(m.route("structured", [self.g, self.a], scores={"general": 1}), [self.a])
        self.assertEqual(m.route("structured", (p for p in [self.b, self.a]), {"a": 0.6, "b": 0.6}), [self.b, self.a])
        self.assertEqual(m.route("tools", [dict(self.g, tools=False)]), [])
        with self.assertRaises(m.ModelError):
            m.route("strcutured", [self.g])

    def test_newest_valid_exam_share_wins_and_a_torn_row_cannot_change_it(self):
        folder = Path(self.repo, "research")
        folder.mkdir()
        rows = [dict(profile=n, at=f"2026-10-0{day}T00:00:00Z", n=10, **{"pass": score})
                for n, day, score in (("a", 3, 30), ("b", 2, 40), ("a", 1, 100), ("b", 4, -1), ("a", 5, True))]
        rows.append({"profile": "a", "at": "2026-10-06T00:00:00Z", "pass": 100, "n": 0})
        (folder / "gap.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows) + '{"')
        with mock.patch.object(m, "here", return_value=self.p), mock.patch.dict("sys.modules", {"sampo.louhi": None}):
            self.assertEqual(m.route("structured", [self.a, self.b]), [self.b, self.a])

    def test_resolve_preserves_named_choices_and_never_substitutes_cloud_for_local(self):
        cloud = dict(self.b, base_url="https://example.org/v1", price={"in": 1})
        with mock.patch.object(m, "_config", return_value=(None, {"a": self.a, "b": cloud})), \
                mock.patch.object(m, "flag_off", return_value=False), mock.patch.object(m, "_cloud") as paid, \
                mock.patch.object(m, "_local", return_value=iter([])):
            self.assertEqual(m.resolve("a", purpose="structured"), self.a)
            self.assertEqual(m.resolve(purpose="structured"), self.a)
            with self.assertRaisesRegex(m.ModelError, "tools"):
                m.resolve("a", purpose="tools")
            with self.assertRaisesRegex(m.ModelError, "tools"):
                m.resolve(purpose="tools")
            paid.assert_not_called()

    def test_a_profile_with_an_unknown_job_warns_without_becoming_a_generalist(self):
        with self.assertWarnsRegex(UserWarning, "purpose"):
            unknown = m._profile("future", {"purposes": ["future-task"]}, "stub")
        self.assertEqual(m.route("agent", [unknown]), [])
        for bad in ([], "text", [2], [""]):
            with self.assertRaises(m.ModelError):
                m._profile("bad", {"avoid": bad}, "stub")

    def test_an_explicit_specialist_cannot_run_the_wrong_job_even_from_cache(self):
        with mock.patch("sampo.respcache.get") as cached, mock.patch.object(m, "_complete") as send:
            for job in ("agent", None):
                with self.assertRaises(m.ModelError):
                    m.complete(self.a, [], purpose=job, deterministic=True)
            cached.assert_not_called()
            send.assert_not_called()

    def test_call_record_keeps_the_job_across_structured_wire_options(self):
        path = Path(self.tmp, "calls")
        reply = {"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}]}
        with mock.patch.dict(os.environ, {m.CALLS_ENV: str(path)}), mock.patch.object(m, "refuse_here"), \
                mock.patch.object(m, "_own_post", return_value=reply), mock.patch.object(m, "support", return_value={}):
            m.complete(self.a, [{"role": "user", "content": "private"}], purpose="structured", schema={"type": "object"})
        self.assertEqual(json.loads(path.read_text())["kind"], "structured")
        self.assertNotIn("private", path.read_text())

    def test_decider_never_invokes_a_paid_backend_because_a_local_profile_was_excluded(self):
        def backend(profile, local=True):
            return dict(name=profile["name"], profile=profile, local=local)
        remote = backend(dict(profile("cloud"), base_url="https://example.org"), False)
        excluded = backend(profile("image", purposes=["vision"]))
        answer = {"text": '{"choice": "FIX", "probability": 0.4}'}
        with mock.patch.object(m, "complete", return_value=answer) as send:
            self.assertIsNone(m.decide("test", "question", ["FIX"], backends=[remote, excluded]))
            send.assert_not_called()
            result = m.decide("test", "question", ["FIX"], backends=[remote, backend(self.g), backend(self.a)])
            self.assertFalse(result["cleared"])
            self.assertEqual(result["backend"], "a")
            self.assertEqual(send.call_count, 1)
            self.assertEqual(send.call_args.kwargs["purpose"], "structured")
            self.assertIn("no escalation", result["tried"][-1])

    def test_a_chat_specialist_needs_a_distinct_embedder_and_an_exclusion_still_wins(self):
        with mock.patch.object(m, "_own_post", return_value={"data": [{"index": 0, "embedding": [1.0]}]}) as send, \
                mock.patch.object(m, "note_call"):
            other = dict(self.a, embed_model="embed")
            for unsuitable in (self.a, dict(self.a, embed_model="a"), dict(other, avoid=["embeddings"])):
                with self.assertRaisesRegex(m.ModelError, "embeddings"):
                    m.embed(unsuitable, ["test"])
            send.assert_not_called()
            self.assertEqual(m.embed(other, ["test"]), [[1.0]])
            self.assertEqual(send.call_args.args[2]["model"], "embed")


class UntaggedLocal(ForemanTestCase):  # T-3750: each untagged local profile is tagged from its own card; doctor warns
    def setUp(self):
        super().setUp()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "models.json")
        profiles = {"loc": profile("loc"), "tagged": dict(profile("tagged"), purposes=["structured"]),
                    "cloud": dict(profile("cloud"), base_url="https://api.example.com/v1")}
        Path(self.path).write_text(json.dumps({"profiles": profiles}))
        read = lambda: (self.path, json.loads(Path(self.path).read_text()))  # noqa: E731  the file as it stands
        for patch in (mock.patch.object(modelcard, "_path", return_value=self.path),
                      mock.patch.object(m, "_settings", side_effect=read)):
            patch.start()
            self.addCleanup(patch.stop)

    def saved(self):
        return json.loads(Path(self.path).read_text())["profiles"]

    def test_tags_each_untagged_local_profile_from_its_own_card(self):
        Path(self.folder.name, "loc.md").write_text("# loc card\n")
        facts = {"purposes": ["structured"], "body": {}, "avoid": []}
        with mock.patch.object(modelcard, "tags", return_value=(facts, None)) as tagged:
            lines, left = modelcard.tag_cards(self.folder.name)
        self.assertEqual((left, tagged.call_count), ([], 1))
        self.assertEqual(self.saved()["loc"]["purposes"], ["structured"])
        self.assertNotIn("purposes", self.saved()["cloud"])  # not local: never tagged here

    def test_a_missing_card_leaves_the_profile_untagged(self):
        lines, left = modelcard.tag_cards(self.folder.name)
        self.assertEqual(left, ["loc"])
        self.assertIn("no model card", lines[0])
        self.assertNotIn("purposes", self.saved()["loc"])

    def test_models_tag_cards_is_typed_on_the_command_line_as_doctor_names_it(self):  # T-3750: argparse knows --cards
        r = self.fm("models", "tag", "--cards", self.folder.name, check=False)
        self.assertNotIn("unrecognized arguments", r.stderr, r.stderr)

    def test_doctor_warns_while_a_local_profile_has_no_purposes(self):
        from sampo import doctor
        r = doctor.check_model_purposes()
        self.assertEqual((r.status, "loc" in r.detail), ("WARN", True))
        Path(self.path).write_text(json.dumps({"profiles": {"loc": dict(profile("loc"), purposes=["structured"])}}))
        self.assertEqual(doctor.check_model_purposes().status, "PASS")
