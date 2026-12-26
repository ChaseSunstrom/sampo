"""T-5270. A real feed render decoded by the mod's TypeScript. No Claude session or live project."""
# map-links: mods/sampo-ui/hooks/register.tsx mods/sampo-ui/hooks/board-kit.ts mods/sampo-ui/hooks/rows.tsx
# map-links: mods/sampo-ui/hooks/canvas.ts mods/sampo-ui/hooks/map.ts mods/sampo-ui/README.md
# map-links: mods/sampo-ui/tests/board.test.tsx mods/sampo-ui/tests/pictures.test.tsx
import json
from pathlib import Path
import tempfile
import unittest

import helpers  # noqa: F401  (provide the library path in isolated runner children)
from sampo import modkit, panels
from test_mod_jobs import MOD, run_ts


class ReadmeNamesNoPicture(unittest.TestCase):
    """T-5272. The station map has its own renderer. Board panels use the shared kit."""
    def test_affected_checks_reach_the_python_guards_from_the_typescript_entry_point(self):
        from sampo import map as smap
        root = MOD.parents[1]
        tests = ["plugin/tests/test_mod_kitpane.py", "plugin/tests/test_mod_details.py"]
        links = {t: smap._marked(str(root), t) for t in tests}
        for paths in links.values():
            for path in paths:
                self.assertTrue((root / path).is_file(), path)
        for name in ("register.tsx", "board-kit.ts"):
            self.assertEqual(smap.tests_for({"tests": links}, ["mods/sampo-ui/hooks/" + name]), sorted(tests))

    def test_readme_describes_the_shared_pane_and_its_fallback_without_old_panel_painters(self):
        text = (MOD / "README.md").read_text()
        self.assertIn("hooks/board-kit.ts", text)
        for arg in ("--kit COLS", "--kit-have", "--kit-svg"):
            self.assertIn(arg, text)
        self.assertIn("text fallback", text)
        self.assertNotRegex(text, r"(?i)\b(?:canvas(?:\.ts)?|\w+Picture)\b")
        # A new panel must also use the shared renderer. Only the separate station map needs the cell canvas.
        users = {src.name for src in (MOD / "hooks").glob("*.ts*")
                 if "from './canvas'" in src.read_text() or 'from "./canvas"' in src.read_text()}
        self.assertEqual(users, {"map.ts"})


class BoardPane(unittest.TestCase):
    def test_mod_consumes_real_cells_and_svgs_and_applies_the_shared_layout(self):
        entries, frames, images = modkit._draw({}, 40)
        data = dict(cols=40, digest="abcd", panels=entries, frames=frames, svg=images)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kit.json"
            path.write_text(json.dumps(data))
            run_ts(self, """
import assert from 'node:assert/strict'
import {BoardKit,cellsFor,svgFor,panelGrid,paneWidth,LOOP_MS} from './hooks/board-kit'
const data = await Bun.file(%s).json()
assert.equal(LOOP_MS, %d)
const cache = new BoardKit()
assert.deepEqual(cache.args(),[])
cache.request(40,true)
assert.deepEqual(cache.args(),['--kit','40','--kit-svg'])
const view = {project:'sample',root:'/fixture',kit:data}
cache.receive(view)
assert.equal(view.kit.frames,undefined)
assert.equal(view.kit.svg,undefined)
assert.deepEqual(cache.args().slice(-2),['--kit-have','abcd'])
cache.receive(view)
const held = cache.read(view)
assert.equal(held.panels.length,15)
for (const p of held.panels) {
  const cells = cellsFor(held,p.key,40,true)
  assert.equal(cells.columns,40)
  assert.equal(cells.rows * cells.columns * 16, data.frames[p.key][0].length)
  assert.equal(cells.draw(LOOP_MS/3),data.frames[p.key][1])
  assert.equal(cellsFor(held,p.key,40,false).draw(LOOP_MS/3),data.frames[p.key][0])
  assert.equal(cellsFor(held,p.key,39,true),undefined)
  assert.equal(svgFor(held,p.key,true),data.svg[p.key],p.key)
  assert.doesNotMatch(svgFor(held,p.key,false),/<animate/)
}
assert.equal(paneWidth(120,false),59)
assert.equal(paneWidth(120,true),32)
const grid = panelGrid(held,{order:['cpu','guard','unknown'],hidden:['sampo'],span:{cpu:2}},120)
assert.equal(grid[0][0].width,120)
assert.equal(grid[0][0].panel.key,'cpu')
assert.equal(grid[1][0].panel.key,'guard')
assert.equal(grid.flat().length,14)
assert.ok(grid.flat().every(p => p.panel.key !== 'sampo'))
assert.equal(cache.read({...view, project:'another'}),undefined)
assert.equal(cache.read({...view, mode:{sensitive:true}}),undefined)
cache.receive({...view, kit:{...view.kit,digest:'changed'}})
assert.equal(cache.read(view),undefined)
assert.ok(!cache.args().includes('--kit-have'))
cache.request(60,false)
assert.deepEqual(cache.args(),['--kit','60'])
""" % (json.dumps(str(path)), panels.kit().LOOP_S * 1000))

    def test_the_station_map_still_draws_and_no_board_painter_remains(self):
        for name in ("hooks/canvas.ts", "hooks/register.tsx", "tests/pictures.test.tsx"):
            self.assertNotRegex((MOD / name).read_text(), r"(?:lanes|merge|task|cpu|models|note|library|sampo|state|tests|sessions)Picture")
        run_ts(self, """
import assert from 'node:assert/strict'
import {mapPicture} from './hooks/map'
const station = {key:'cpu',name:'CPU',head:'15% busy',line:'',color:0xabcd12,hot:true}
const picture = mapPicture(80,23,{core:null,stations:[station],working:true})
assert.equal(picture.cells.length,80*23*16)
assert.equal(typeof picture.live,'function')
""")

    def test_kit_picture_dispatches_real_rows_without_a_claude_host(self):
        run_ts(self, """
import assert from 'node:assert/strict'
import {mock} from 'bun:test'
const jsx = (element, props, key) => ({element, props, key})
for (const path of ['react/jsx-runtime', 'react/jsx-dev-runtime'])
  mock.module(path, () => ({jsx, jsxs:jsx, jsxDEV:jsx}))
const {kitPicture} = await import('./hooks/rows')
const frames = ['A','B','C'].map(ch => ch.repeat(20 * 3 * 16))
const panel = {key:'cpu',title:'CPU',what:'Worker activity',stat:'2 busy'}
const source = '<svg viewBox="0 0 10 10"><animate attributeName="x" /></svg>'
const kit = {cols:20,frames:{cpu:frames},panels:[panel],svg:{cpu:source}}
const ui = {Raster:'bitmap',Svg:'vector',Text:'accessible'}
const motion = new Map()
const draw = (surface,frame,host=ui,limit=3) =>
  kitPicture(host,{surface},kit,'cpu','panel-1',24,frame,motion,limit)
const terminal = draw('terminal',0)
assert.equal(terminal.element,'bitmap')
assert.equal(terminal.props.rows,3)
assert.equal(terminal.props.cells,frames[0])
assert.equal(motion.get('panel-1').draw(34),frames[1])
motion.clear()
assert.equal(draw('terminal',null).props.cells,frames[0])
assert.equal(motion.size,0)
assert.equal(draw('terminal',0,ui,1).element,'accessible')
const desktop = draw('desktop',0)
assert.equal(desktop.element,'vector')
assert.equal(desktop.props.source,source)
assert.equal(desktop.props.interactive,true)
assert.equal(draw('desktop',null).props.interactive,false)
assert.doesNotMatch(draw('desktop',null).props.source,/<animate/)
const words = draw('desktop',0,{...ui,Svg:undefined})
assert.equal(words.element,'accessible')
assert.equal(words.props.children,desktop.props.alt)
assert.equal(desktop.props.alt,'CPU · Worker activity · 2 busy')
kit.svg.cpu = '<svg viewBox="0 0 1 1"><script/></svg>'
assert.equal(draw('desktop',0).element,'accessible')
""")

    def test_kit_entrypoints_and_host_scenarios_parse_together(self):
        run_ts(self, """
const transpiler = new Bun.Transpiler({loader:'tsx'})
for (const file of ['hooks/rows.tsx','hooks/register.tsx','tests/board.test.tsx','tests/pictures.test.tsx']) {
  transpiler.transformSync(await Bun.file(file).text())
}
""")

    def test_selector_rejects_unsafe_markup_and_bad_frame_shapes(self):
        run_ts(self, """
import assert from 'node:assert/strict'
import {cellsFor,svgFor} from './hooks/board-kit'
for (const body of ['<script/>','<image href="file"/>','<path onload="x"/>','<foreignObject/>','<style/>'])
  assert.equal(svgFor({svg:{cpu:'<svg viewBox="0 0 1 1">'+body+'</svg>'}},'cpu',true),undefined)
for (const frames of [[],['A'],['='.repeat(320)],['A'.repeat(320),'B']])
  assert.equal(cellsFor({cols:20,frames:{cpu:frames}},'cpu',40,true),undefined)
""")
        ui = (MOD / "hooks" / "register.tsx").read_text()
        self.assertNotIn("from './canvas'", ui)
        self.assertIn("boardKit.args()", ui)
        self.assertIn("boardKit.receive(next)", ui)
        self.assertIn("kitPicture(ui, e, kit, panel.key", ui)
