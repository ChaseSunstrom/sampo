"""T-5135. Keep model calls labelled even when the imported name changes."""
# map-links: plugin/lib/sampo/moonscale.py plugin/lib/sampo/callcards.py
import ast
import os
from pathlib import Path
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import callcards, cardauthor, models, moonscale as ms


def missing(source):
    if "complete" not in source:
        return []
    tree = ast.parse(source)
    modules, direct = {"sampo.models"}, set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name == "sampo.models":
                    modules.add(a.asname or a.name)
        if isinstance(n, ast.ImportFrom):
            for a in n.names:
                if n.module in ("sampo", None) and a.name == "models":
                    modules.add(a.asname or a.name)
                if n.module in ("sampo.models", "models") and a.name == "complete":
                    direct.add(a.asname or a.name)
    names = direct | {name + ".complete" for name in modules}
    return sorted(n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call)
                  and ast.unparse(n.func) in names and not any(k.arg == "purpose" and not (
                      isinstance(k.value, ast.Constant) and not k.value.value) for k in n.keywords))


class Names(unittest.TestCase):
    def test_planted_unnamed_calls(self):
        self.assertEqual(missing("""from sampo import models as my
import sampo.models as alt
from sampo.models import complete as send
my.complete(p, [])
alt.complete(p, [], purpose=None)
send(p, [], **kw)
my.complete(p, [], purpose="text")
"""), [4, 5, 6])

    def test_all_sites(self):
        root = Path(models.__file__).parent
        self.assertEqual({str(p.relative_to(root)): lines for p in root.rglob("*.py")
                          if (lines := missing(p.read_text(encoding="utf-8")))}, {})


class Route(unittest.TestCase):
    def setUp(self):
        self.general = {"name": "general"}
        self.special = {"name": "code", "purposes": ["code"]}
        self.pool = [self.general, self.special]
        self.enterContext(mock.patch.dict(os.environ))
        os.environ.pop("MOONS_LOCAL", None)
        self.enterContext(mock.patch.object(ms, "_generative", return_value=self.pool))
        self.enterContext(mock.patch.object(ms, "_usable", side_effect=lambda p, s: p))
        self.enterContext(mock.patch.object(ms.c, "read_meta", return_value={}))
        self.send = self.enterContext(mock.patch.object(models, "complete", return_value={"text": "ok"}))

    def test_local_picker_and_send_share_the_job(self):
        self.assertEqual(list(ms._locals(True, "code")), [self.special])
        self.assertEqual(ms._local(False, "code"), self.special)
        self.assertEqual(ms.local_for(False, "code"), self.special)
        self.assertEqual(ms._ask(None, "sys", "user", purpose="code"), ("ok", "code"))
        self.assertEqual(self.send.call_args.kwargs["purpose"], "code")
        self.assertEqual(ms._ask(None, "sys", "user"), ("ok", "general"))
        self.assertEqual(self.send.call_args.kwargs["purpose"], "text")

    def test_no_paid_fallback_on_an_excluded_pool_or_override(self):
        with mock.patch.object(ms.budget, "estimate") as paid, mock.patch.object(models, "resolve", return_value=self.special):
            self.pool[:] = [self.special]
            with self.assertRaises(ms.LocalOnly):
                ms._ask(None, "sys", "user")
            self.pool.append(self.general)
            os.environ["MOONS_LOCAL"] = "code"
            self.assertIsNone(ms._local(False))
            with self.assertRaises(ms.LocalOnly):
                ms._ask(None, "sys", "user")
            paid.assert_not_called()
            self.send.assert_not_called()

    def test_card_model_step_and_probe(self):
        with mock.patch.object(models, "registry", return_value=[dict(local=True, profile=p) for p in self.pool]), \
                mock.patch.object(models, "resolve", return_value=self.general):
            self.assertEqual(callcards._ask({}, "ask")["model"], "general")
            self.assertEqual(callcards._answering(["general"]), ("general", []))
            self.assertEqual([c.kwargs["purpose"] for c in self.send.call_args_list], ["structured", "text"])

    def test_a_local_card_writer_excluded_from_code_cannot_turn_into_a_paid_attempt(self):
        self.pool[:] = [dict(name="other", purposes=["text"])]
        with mock.patch.object(callcards, "cards", return_value=({}, {})), mock.patch.object(ms.budget, "estimate") as paid:
            result = cardauthor.author(None, {"text": "count words"})
            self.assertEqual(result["verdict"], "error")
            self.assertEqual(result["writers"], ["local"])
            self.assertIn("code", result["reason"])
            self.send.assert_not_called()
            paid.assert_not_called()


class Pool(unittest.TestCase):
    def test_direct_pool_applies_location_before_specialist_preference(self):
        own = dict(name="own", model="own", own=True, kind="openai", base_url="https://example.org", purposes=["code"])
        general = dict(name="general", kind="openai", model="general", base_url="http://127.0.0.1:8000")
        with mock.patch.object(models, "configured", return_value=(None, {"own": own, "general": general})), \
                mock.patch.object(models, "systemone_profiles", return_value=[]), \
                mock.patch.object(models, "embedding_profiles", return_value=[]), \
                mock.patch.object(models, "flag_off", return_value=False), mock.patch.object(models, "_local", return_value=[]):
            self.assertEqual(list(ms._generative(False, "code")), [own])
            self.assertEqual(list(ms._generative(True, "code")), [general])
            self.assertEqual(list(ms._generative(False, "text")), [general])
