"""The Board's actual diagram bodies have a script-free phase-zero representation."""
import xml.etree.ElementTree as ET

from helpers import SampoTestCase
from sampo import boardkit, panelmotion
from test_panel_feed import snapshot
from test_boardkit import readings


class BodyMotion(SampoTestCase):
    def test_all_kinds_fit_the_player(self):
        snap = snapshot(4)
        snap.update(readings())
        snap["flows"] = [{"from": "session T-0001", "to": "local"}]
        snap["events"] = [dict(kind="capture"), dict(kind="task_done")]
        ctx = {"machine": {"projects": [dict(name="demo", slug="demo")]}}
        for e in boardkit.panels(snap, ctx):
            for scheme in ("dark", "light"):
                svg = boardkit.svg(e["key"], scheme, e["hash"])
                self.assertNotIn("data-empty", svg, e["key"])
                for phase in (0, .25, .5, .75):
                    still = ET.fromstring(panelmotion.frame(svg, phase))
                    for item in still.iter():
                        self.assertNotIn(item.tag.split("}")[-1], ("script", "style", "animate", "animateMotion", "animateTransform"))
