from unittest import TestCase, mock

import sampo_retrieval_eval as trial


class RetrievalTrial(TestCase):
    def test_documents_use_only_names_from_the_historical_parent(self):
        docs = trial.documents(["lib/module_name.py"], [b'"""unrelated"""\nclass SomeName:\n    def compute_delta(self):\n        return "omit me"\n'])
        self.assertEqual(docs, [("lib/module_name.py", "module name\nsome name compute delta")])

    def test_missing_reference_stays_in_the_score(self):
        history = [{"site": "scope", "query": "select", "docs": [("a", "select")], "used": ["b"]}]
        r = trial.evaluate(history, 1)
        self.assertEqual((r["cases"], r["available"], r["arms"]["bm25"]["hit"]), (1, 0, 0.0))

    def test_no_evaluation_discovery_or_external_inference(self):
        history = [{"site": "scope", "query": "cost per role", "docs": [("a", "cost\nrole")], "used": ["a"]}]
        with mock.patch.object(trial.retrieval, "default_embedder", side_effect=AssertionError("unexpected discovery")):
            r = trial.evaluate(history, 1)
        self.assertEqual(r["winner"], "current")
        self.assertEqual(r["arms"]["current"]["hit"], 1)
        self.assertEqual(r["arms"]["hybrid:trigrams"]["hit"], 1)

    def test_default_order_is_in_the_comparison_and_the_task_cannot_disappear(self):
        files = [("plugin/tests/test_repair.py", "repair"), ("plugin/lib/sampo/other.py", "other")]
        sample = dict(site="scope", query="repair", docs=files, used=[files[1][0]])
        r = trial.comparison([sample], 1)
        self.assertEqual(r["mixed"]["arms"]["current"]["hit"], 0.0)
        self.assertEqual(r["implementation"]["arms"]["current"]["hit"], 1.0)
        self.assertEqual(r["implementation"]["winner"], "current")
        self.assertEqual(sample["docs"], files)
        self.assertEqual(r["implementation"]["cases"], 1)

    def test_vector_is_order_independent_and_nonzero(self):
        a, b, c = trial.vectors(["spend ledger", "ledger spend", "workers"])
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertTrue(any(a))
