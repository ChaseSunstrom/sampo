"""Check the whole path from real depth rounds through the exported data to the real page in a stub DOM."""
# map-links: plugin/lib/sampo/rune.py site/genesis/genesis.js
import json
import os
import shutil
import subprocess
import unittest
from unittest import mock

from test_genesis_rings import GDIR, STUB
from test_kalevala_inputs import GenerationCase
from sampo import kalevala, kalevala_setups as setups, models, rune


class RunePage(GenerationCase):
    def test_round_one_and_the_tuning_levels_reach_the_page_with_the_actual_day_share(self):
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node is required for the page")
        kalevala.start(self.p, depth=3)
        setups.adopt(self.p, 1, setups.make({"share": .2}, parent=setups.live(self.p, 1)["id"]), "test")
        for _ in range(3):
            kalevala.step(self.p, k=1, runner=lambda *a: 0)
        out = os.path.join(self.tmp, "site")
        with mock.patch.object(models, "role", side_effect=lambda name: name):
            rune.export(self.p, out)
        with open(os.path.join(out, "genesis.json")) as f:
            block = json.load(f)["kalevala"]
        self.assertEqual(block["share"], round(kalevala.share(self.p), 2))
        shutil.copyfile(os.path.join(GDIR, "genesis.js"), os.path.join(out, "genesis.js"))
        script = STUB.partition("const tower =")[0] + "page(data.kalevala).then(out => console.log(JSON.stringify(out.rings)));"
        rings = json.loads(subprocess.run([node, "-e", script, out], timeout=30, capture_output=True, text=True, check=True).stdout)
        self.assertEqual(len(rings), 3)
        for i, text in enumerate(rings, 1):
            self.assertIn(f"level {i}", text)
        self.assertIn("round 3", rings[0])
        self.assertIn("round 3", rings[1])
        self.assertIn("not enough signal", rings[2])
