"""T-12761: the person's pause and the Factory's each have an owner, and lifting one never lifts the other."""
# map-links: plugin/lib/sampo/core.py
import os
from unittest import mock

import helpers  # noqa: F401
from helpers import ForemanTestCase

from sampo import core as c


class FactoryPause(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.dict(os.environ))
        self.enterContext(mock.patch.object(c, "consent_overridden", return_value=False))  # as on a machine: a stamp counts
        self.enterContext(mock.patch.object(c, "_log_pause"))
        os.makedirs(c.state_dir(), exist_ok=True)

    def pause(self, session, stamped=False, **kw):
        for name in c.SESSION_ENV:
            os.environ.pop(name, None)
        if session:
            os.environ["CLAUDE_CODE_SESSION_ID"] = session
            if stamped:
                c.stamp_pause(session)
        return c.set_panic(True, **kw)

    def go_on(self):
        """As the Factory's order lifts: judge the record, then lift that record and no other. Whether it lifted."""
        for name in c.SESSION_ENV:
            os.environ.pop(name, None)
        seen = c.pause_info()
        return seen["session"] == c.FACTORY_SESSION and not seen["hard"] and c.set_panic(False, expected=seen) is not None

    def test_the_persons_pause_stands_after_the_factorys_go_on_whichever_came_first(self):
        person = (dict(session="s-1", stamped=True, for_user=True),  # a session carries out their word
                  dict(session="s-1"), dict(session=None))  # typed with `!`, or at a terminal
        for mine in person:
            for order in ("factory first", "person first"):
                with self.subTest(mine=mine, order=order):
                    calls = [lambda: self.pause(c.FACTORY_SESSION), lambda m=mine: self.pause(**m)]
                    for call in calls if order == "factory first" else calls[::-1]:
                        call()
                    info = c.pause_info()
                    self.assertEqual((info["by"], info["session"]), ("user", mine["session"]))
                    self.assertFalse(self.go_on())
                    self.assertTrue(c.panicked())
                    c.set_panic(False)  # the person at a terminal
                    self.assertFalse(c.panicked())

    def test_the_factorys_own_pause_is_lifted_and_a_sessions_own_never_loosens_it(self):
        self.pause(c.FACTORY_SESSION)
        self.assertTrue(self.go_on())
        self.assertFalse(c.panicked())
        self.pause(c.FACTORY_SESSION)
        self.pause("s-1", stamped=True)  # an agent's own pause, not the person's
        info = c.pause_info()
        self.assertEqual((info["by"], info["session"], info.get("until")), ("user", c.FACTORY_SESSION, None))
        os.environ["CLAUDE_CODE_SESSION_ID"] = "s-1"
        with self.assertRaises(c.PolicyError):
            c.set_panic(False)
        self.assertTrue(c.panicked())

    def test_an_emergency_stop_stays_hard_and_the_persons_in_both_orders(self):
        for first in (True, False):
            with self.subTest(factory_first=first):
                stop = lambda: self.pause("s-1", stamped=True, hard=True, for_user=True)  # noqa: E731
                order = lambda: self.pause(c.FACTORY_SESSION)  # noqa: E731
                for call in (order, stop) if first else (stop, order):
                    call()
                self.assertEqual(c.pause_info()["session"], "s-1")
                self.assertTrue(c.panicked(hard=True))
                self.assertFalse(self.go_on())
                c.set_panic(False)

    def test_a_timed_word_of_the_person_puts_no_end_on_the_factorys_pause(self):
        self.pause(c.FACTORY_SESSION)
        self.pause("s-1", stamped=True, for_user=True, until="+5m")
        self.assertIsNone(c.pause_info().get("until"))

    def test_the_factorys_order_over_the_persons_timed_pause_keeps_the_owner_and_drops_the_end(self):
        self.pause("s-1", stamped=True, for_user=True, until="+5m")
        self.assertTrue(c.pause_info()["until"])
        self.pause(c.FACTORY_SESSION)
        info = c.pause_info()
        self.assertEqual((info["by"], info["session"], info.get("until")), ("user", "s-1", None))
        self.assertFalse(self.go_on(), "it is the person's to lift")

    def test_a_pause_set_between_the_look_and_the_lift_stands(self):
        self.pause(c.FACTORY_SESSION)
        real = c.lock

        def slow(*a, **kw):  # the person's pause lands after pause_info was read and before the lift has the lock
            with mock.patch.object(c, "lock", real):
                self.pause("s-1", stamped=True, for_user=True)
            os.environ.pop("CLAUDE_CODE_SESSION_ID")
            return real(*a, **kw)
        with mock.patch.object(c, "lock", side_effect=slow):
            self.assertFalse(self.go_on())
        self.assertTrue(c.panicked())
        self.assertEqual(c.pause_info()["session"], "s-1")

    def test_a_pause_lifted_or_made_hard_meanwhile_is_left_as_it_is(self):
        self.pause(c.FACTORY_SESSION)
        seen = c.pause_info()
        self.pause("s-1", stamped=True, hard=True)  # an agent's stop keeps the Factory's record and turns it hard
        os.environ.pop("CLAUDE_CODE_SESSION_ID")
        self.assertIsNone(c.set_panic(False, expected=seen))
        self.assertTrue(c.panicked(hard=True))
        c.set_panic(False)
        c._log_pause.reset_mock()
        self.assertIsNone(c.set_panic(False, expected=seen))
        c._log_pause.assert_not_called()
        with self.assertRaises(ValueError):
            c.set_panic(True, expected=seen)
