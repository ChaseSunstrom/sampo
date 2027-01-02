"""T-6464. The capture path owns one shared budget, including time spent on service errors."""
# map-links: plugin/lib/sampo/models.py, plugin/lib/sampo/place.py
import io
import unittest
from unittest import mock
import urllib.error

from helpers import LIB  # noqa: F401
from sampo import models, place


class PlaceCaptureGuards(unittest.TestCase):
    def setUp(self):
        self.backend = {"local": True, "name": "test", "profile": {"kind": "chat"}}
        candidates = mock.patch.object(place, "candidates", return_value={"merge": ("T-1", "test", "match")})
        candidates.start()
        self.addCleanup(candidates.stop)

    def test_expired_budget_keeps_the_rule_without_sending_a_request(self):
        with mock.patch.object(models, "complete") as send:
            for timeout in (0, -1):
                result = place.place_capture(None, "test", backends=[self.backend], timeout=timeout)
                self.assertEqual((result["backend"], result["where"], result["model"]), ("rule", "merge", None))
        send.assert_not_called()

    def test_a_raising_backend_keeps_the_original_target_and_rule(self):
        # Exercise both the rule-only call and a selected backend that actually runs.
        for backends in ([], [self.backend]):
            with self.subTest(backends=backends), \
                    mock.patch.object(models, "decide", side_effect=models.ModelError("down")) as decide:
                result = place.place_capture(None, "test", backends=backends, timeout=5)
                decide.assert_called_once()
                self.assertEqual(decide.call_args.kwargs["backends"], backends)
                self.assertEqual((result["where"], result["target"]), ("merge", "T-1"))
                self.assertEqual((result["model"], result["backend"]), (None, "rule"))

    def test_capture_never_backs_off_or_retries_with_a_fresh_timeout(self):
        url = "https://example.invalid/test"
        for status in (429, 503):
            with self.subTest(status=status):
                opener = mock.Mock()
                opener.open.side_effect = lambda *a, **kw: self.fail_request(url, status)

                def send(profile, ask, *, timeout, **kw):
                    return models._send(url, {}, {}, timeout, "", opener=opener)

                with mock.patch.object(models, "complete", send), mock.patch.object(models, "_sleep") as sleep:
                    result = place.place_capture(None, "test", backends=[self.backend])
                    self.assertEqual(result["backend"], "rule")
                    self.assertEqual(opener.open.call_count, 1)
                    sleep.assert_not_called()
                    # A subsequent ordinary decision still has its own retry policy.
                    self.assertIsNone(models.decide("other", "test", ["new", "merge"], backends=[self.backend], timeout=8))
                    self.assertGreater(opener.open.call_count, 1)
                    self.assertTrue(sleep.called)

    @staticmethod
    def fail_request(url, status):
        # inside an ordinary decision's 8 s: a wait past the caller's room is no try at all (T-15066)
        raise urllib.error.HTTPError(url, status, "busy", {"Retry-After": "2"}, io.BytesIO())


class CaptureTurn(unittest.TestCase):
    """A capture can fall back to its rule. It must not spend a second timeout on a busy GPU."""

    def setUp(self):
        self.clock = 0.0
        self.calls = []
        self.backend = {"local": True, "name": "local", "profile": {"kind": "chat"}}
        self.enterContext(mock.patch.object(models.time, "monotonic", side_effect=lambda: self.clock))
        self.enterContext(mock.patch.object(models, "_turn_url", return_value=True))
        self.enterContext(mock.patch.object(models, "_send", side_effect=self.send))
        self.enterContext(mock.patch.object(models, "complete", side_effect=self.complete))
        self.enterContext(mock.patch.object(models, "_turns", mock.Mock(waited=0.0)))

    def send(self, url, body, headers, timeout, key):
        self.calls.append(timeout)
        return {"text": '{"choice":"new","probability":0.99}'}

    def complete(self, profile, messages, timeout, **kw):
        return models._post("http://127.0.0.1:11434/api/chat", {"model": "one"}, {}, timeout, "")

    def decide(self, kind="capture-place"):
        return models.decide(kind, "test", ["new", "merge"], backends=[self.backend], timeout=8)

    def test_an_expired_turn_is_released_without_sending_or_learning_a_residency(self):
        def take(*args):
            self.clock += 8
            return "ours", True

        with mock.patch.object(models, "_gpu_take", side_effect=take), \
                mock.patch.object(models, "_gpu_give") as give:
            self.assertIsNone(self.decide())
            give.assert_called_once()
            self.assertEqual(give.call_args.args[0], "ours")
            self.assertFalse(give.call_args.args[3])
            self.assertEqual(self.calls, [])

    def test_only_remaining_time_reaches_the_model_and_other_calls_keep_their_policy(self):
        def take(*args):
            self.clock += 3
            return "ours", False

        with mock.patch.object(models, "_gpu_take", side_effect=take), mock.patch.object(models, "_gpu_give"):
            self.assertEqual(self.decide()["choice"], "new")
            self.assertEqual(self.decide("other")["choice"], "new")
        self.assertEqual(self.calls, [5, 8])

    def test_a_busy_gpu_or_missing_ledger_declines_advice_without_queuing(self):
        state = {k: {} for k in models.LEDGER}
        state["calls"]["other"] = {"model": "other"}
        probes = []

        def ledger(fn, *, probe=False):
            probes.append(probe)
            return fn(state)[0]

        def sleep(seconds):
            self.clock += seconds

        with mock.patch.object(models, "_ledger", side_effect=ledger), \
                mock.patch.object(models.time, "sleep", side_effect=sleep), \
                mock.patch.object(models, "_ps_seen", return_value={}):
            self.assertIsNone(self.decide())
        self.assertEqual(probes, [True])
        self.assertEqual(self.clock, 0)
        self.assertEqual(state["wait"], {})
        self.assertEqual(list(state["calls"]), ["other"])
        with mock.patch.object(models, "_ledger", return_value=None):
            self.assertIsNone(self.decide())
        self.assertEqual(self.calls, [])

    def test_an_idle_device_serves_capture_and_releases_its_turn(self):
        state = {k: {} for k in models.LEDGER}
        with mock.patch.object(models, "_ledger", side_effect=lambda fn, **kw: fn(state)[0]), \
                mock.patch.object(models, "_ps_seen", return_value={}):
            self.assertEqual(self.decide()["choice"], "new")
        self.assertEqual(self.calls, [8])
        self.assertEqual((state["calls"], state["wait"]), ({}, {}))
        self.assertIn("one", state["last"])

    def test_a_backend_that_exhausts_the_budget_prevents_dispatch_to_the_next(self):
        def take(*args):
            self.clock += 8
            return "ours", True

        other = dict(self.backend, name="other")
        with mock.patch.object(models, "_gpu_take", side_effect=take) as claim, \
                mock.patch.object(models, "_gpu_give") as give:
            self.assertIsNone(models.decide("capture-place", "test", ["new", "merge"],
                                            backends=[self.backend, other], timeout=8))
        claim.assert_called_once()
        self.assertEqual(self.calls, [])
        self.assertFalse(give.call_args.kwargs["started"])
