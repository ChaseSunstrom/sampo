"""T-5274. The three detail instruments reuse the feed frames."""
# map-links: mods/sampo-ui/hooks/register.tsx mods/sampo-ui/hooks/board-kit.ts mods/sampo-ui/hooks/kit.ts
import unittest

from test_mod_jobs import MOD, run_ts


class DetailKit(unittest.TestCase):
    def test_sized_frames_and_static_fallback(self):
        run_ts(self, """
import assert from 'node:assert/strict'
import {detailHeight, cellsFor, paneWidth} from './hooks/board-kit'
const width = paneWidth(84,true)
const frames = {}
for (const key of ['lanes','train','cpu']) frames[key] = ['a','b','c'].map(v => v.repeat(4*width*16))
const kit = {cols:width,frames}
for (const key of ['lanes','train','cpu']) {
  assert.equal(detailHeight(kit,key,84),4)
  assert.equal(detailHeight(undefined,key,84),1)
  assert.equal(cellsFor(kit,key,84,true).draw(4001),frames[key][1])
  assert.equal(cellsFor(kit,key,84,false).draw(4001),frames[key][0])
}
""")

    def test_body_paths_keep_the_panel_chrome_and_drop_the_duplicate_painters(self):
        source = (MOD / "hooks" / "register.tsx").read_text()
        for key, feed in (("lanes", "lanes"), ("merge", "train"), ("cpu", "cpu")):
            self.assertIn(f"detailHeight(kit, '{feed}', W)", source)
            self.assertIn(f"rows: detailBody('{feed}', ", source)
            self.assertIn(f"R.{key} ?? 0", source)
        self.assertIn("kitPicture(ui, e, kit, name, key, W, kitFrame, blit, rows)", source)
        self.assertIn("caption: s.caption, stat: s.stat", source)
        self.assertNotRegex(source + (MOD / "hooks" / "kit.ts").read_text(), "dotCanvas|laneClusters|flowCells")
