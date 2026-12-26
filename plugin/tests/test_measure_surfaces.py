"""T-6732 / T-4236: surfaces_off_kit counts the programme's surfaces that are off the panel kit or lack a passing critique.
No record is a miss: the window with none reads all five. `sampo critique PAGE --surface NAME` writes the records."""
import time

from helpers import SampoTestCase
from sampo import core as c, measure


class SurfacesOffKit(SampoTestCase):
    def record(self, p, surface, kit=True, ok=True):
        if kit:
            c.log_event(p, "surface_kit", data={"surface": surface})
        c.log_event(p, "surface_critique", data={"surface": surface, "ok": ok})

    def count(self, p):
        now = time.time()
        return measure.surfaces_off_kit(p, now - 3600, now + 3600)

    def test_all_surfaces_on_the_kit_and_passing_give_0(self):
        p = c.init_project(self.repo)
        for s in measure.SURFACES:
            self.record(p, s)
        self.assertEqual(self.count(p), 0)

    def test_with_no_record_every_surface_counts(self):  # why it is no measure yet: nothing logs the records
        self.assertEqual(self.count(c.init_project(self.repo)), len(measure.SURFACES))

    def test_one_off_kit_surface_gives_1(self):
        p = c.init_project(self.repo)
        for s in measure.SURFACES[1:]:
            self.record(p, s)
        self.record(p, measure.SURFACES[0], kit=False)
        self.assertEqual(self.count(p), 1)

    def test_a_missing_critique_counts_and_a_failed_one_does_too(self):
        p = c.init_project(self.repo)
        for s in measure.SURFACES[:-2]:
            self.record(p, s)
        self.record(p, measure.SURFACES[-2], ok=False)
        self.assertEqual(self.count(p), 2)  # the failed one, and the last with no critique at all
