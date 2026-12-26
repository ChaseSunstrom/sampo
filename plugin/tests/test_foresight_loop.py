"""T-4321. An actual Stop handoff, a local prediction double, a fresh check, one wake, then a score."""
# map-links: plugin/lib/sampo/ahead.py plugin/lib/sampo/hooks.py
import io
import json
import os
from unittest import mock

from test_ahead import Ahead, block, parse, transcript
from sampo import ahead, core as c


class ForesightLoop(Ahead):
    def stop(self, active=False):
        msg = "That concludes this turn."
        self.hook("UserPromptSubmit", {"prompt": "hello", "session_id": "s1"})
        pl = dict(hook_event_name="Stop", cwd=self.repo, session_id="s1", stop_hook_active=active,
                  transcript_path=transcript(os.path.join(self.tmp, "t"), msg), last_assistant_message=msg)
        reply = parse(self.hook("Stop", pl)) or {}
        self.assertNotIn("decision", reply, reply)
        self.assertEqual(ahead.say(self.p)["session"], "s1")
        return json.dumps(pl)

    def test_stop_to_score_once_without_a_second_prediction_or_wake(self):
        self.hits["unpushed"] = "three commits behind"
        self.model(block(), "YES")
        raw = self.stop()
        self.assertFalse(self.prompts)
        got = ahead.tick_say(self.p)
        self.assertEqual([r["verdict"] for r in got["rows"]], ["confirmed"])
        self.assertEqual(self.calls.count("unpushed"), 2)
        with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            self.assertEqual(ahead.wake(raw), 2)
            self.assertEqual(ahead.wake(raw), 0)
            self.assertEqual(err.getvalue().count("sampo doctor"), 1)
        self.assertEqual(self.calls.count("unpushed"), 3)
        self.assertEqual(len(self.prompts), 1)
        self.steer("you never pushed it", hours=-.01)
        self.assertEqual(ahead.score(self.p)["scored"], 1)
        self.assertEqual(ahead.score(self.p)["scored"], 0)
        self.assertEqual(self.rows()[0]["outcome"], "said_anyway")
        self.assertEqual(len(self.prompts), 2)
        self.assertEqual([e["event"] for e in c.ledger_events(self.p, ("ahead_acted", "ahead_score"))],
                         ["ahead_acted", "ahead_score"])

    def test_continuation_stop_does_not_authorize_a_wake(self):
        self.stop(active=True)
        self.assertIsNone(ahead._approval(self.p, ahead.say(self.p)["ticket"]))
