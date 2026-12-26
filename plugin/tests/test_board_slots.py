"""T-5174. Every row packs, including rows before an oversized next panel."""
import json
import os
import shutil
import subprocess
import unittest

from helpers import SampoTestCase
from sampo import live, panels, shot, smoke
from test_boardkit import readings
from test_panel_feed import snapshot

WEB = os.path.join(panels.ROOT, "plugin", "web", "live")
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "node required")
class Slots(SampoTestCase):
    def node(self, code, *args):
        r = subprocess.run([NODE, "-e", code, WEB, *args], capture_output=True, text=True, timeout=80)
        self.assertEqual(0, r.returncode, r.stderr)
        return r.stdout

    def test_packer_for_each_panel_count_and_every_short_pattern(self):
        self.node(r"""
const {packSlots} = require(process.argv[1]+"/board.js"), assert=require("assert");
for (let n=1; n<=3; n++) for (let count=1; count<=24; count++) for (let mask=0; mask<1024; mask++) {
  const items = Array.from({length:count}, (_,i) => {
    const k=(mask >> (2*(i%5))) & 3;
    return {span:k || 1,hidden:!k,wide:i===10};
  });
  const widths=packSlots(items,n);
  assert.equal(widths.length,count);
  let at=0;
  items.forEach((item,i) => {
    const w=widths[i];
    if(item.hidden) return assert.equal(w,0);
    assert(w>=Math.min(n,item.span) && at+w<=n);
    at=(at+w)%n;
  });
  assert.equal(at,0);
}
""")

    def test_one_model_call_a_minute_is_not_said_in_the_plural(self):  # T-3816
        self.node(r"""
const {FOOT} = require(process.argv[1]+"/board.js"), assert=require("assert");
const label = (cpm) => FOOT.models({cpm, gpu:null, loaded:0}).label;
assert.deepEqual([0, 1, 12].map(label), ["0 calls / min", "1 call / min", "12 calls / min"]);
""")

    def test_responsive_board_sections_in_both_schemes(self):
        pw, chrome = smoke.playwright(panels.ROOT), shot.chrome()
        if not pw or not chrome:
            self.skipTest("local Playwright and Chromium required")
        out = self.node(r"""
const {chromium}=require(process.argv[2]);
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.argv[3]});
  try {
    const page = await browser.newPage({offline:true});
    await page.setContent('<main class="board" id="mounted"></main><main class="board" id="matrix"></main>');
    await page.addStyleTag({path:process.argv[1]+"/board.css"});
    await page.addScriptTag({path:process.argv[1]+"/board.js"});
    await page.evaluate(() => {
      const board = SampoBoard.mount(document.querySelector("#mounted"));
      board.still(true);
      board.update(SampoBoard.boardModel({},[],[]));
    });
    for (const theme of ["dark","light"]) for (const width of [360,390,700,900,1199,1200,1600,2560]) {
      await page.emulateMedia({colorScheme:theme});
      await page.setViewportSize({width,height:850});
      await page.evaluate(() => {
        const base=[...document.querySelectorAll("#mounted .bd-p")], grid=document.querySelector("#matrix");
        const cols=innerWidth>=1200 ? 3 : innerWidth>=700 ? 2 : 1;
        for (const count of [9,17,22,24]) {
          const nodes=Array.from({length:count}, (_,i)=>{
            const card=base[i%base.length].cloneNode(true);
            card.dataset.span=String([2,2,1,3,1][i%5]);
            card.hidden=i%7===3;
            return card;
          });
          grid.replaceChildren(...nodes);
          SampoBoard.fitSlots(nodes,cols);
          const area=grid.getBoundingClientRect(), rows=new Map();
          for (const card of nodes.filter(n=>!n.hidden)) {
            const b=card.getBoundingClientRect(), box=card.querySelector(".bd-c").getBoundingClientRect();
            const pic=card.querySelector("canvas").getBoundingClientRect();
            if (!box.width || !box.height || pic.width*pic.height < .8*box.width*box.height) throw Error("picture");
            for (const text of card.querySelectorAll(".bd-t,.bd-l"))
              if (text.scrollWidth>text.clientWidth+1 && !text.title) throw Error("missing full title");
            const prev=rows.get(b.top) ?? area.left;
            if (Math.abs(b.left-prev-1)>.6) throw Error("hole or overlap");
            rows.set(b.top,b.right);
          }
          if ([...rows.values()].some(end=>Math.abs(end-area.right+1)>.6)) throw Error("row ends early");
          if (document.documentElement.scrollWidth>innerWidth) throw Error("sideways scroll");
        }
      });
    }
    console.log("64 layouts");
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
""", pw, chrome)
        self.assertIn("64 layouts", out)

    def test_each_real_picture_fills_four_fifths_of_its_card_at_every_width(self):  # T-5174: the pictures the page serves
        pw, chrome = smoke.playwright(panels.ROOT), shot.chrome()
        if not pw or not chrome:
            self.skipTest("local Playwright and Chromium required")
        snap = dict(snapshot(3), **readings())
        snap["board"]["layout"] = {"panels": {"train": {"span": 2}, "loop": {"span": 3}, "models": {"hidden": True}}}
        path = os.path.join(self.repo, "snap.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snap, f)
        with live.recorded(path) as url:
            out = self.node(r"""
const {chromium}=require(process.argv[2]);
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.argv[3]});
  try {
    const page = await browser.newPage({viewport:{width:1600,height:850}}), low=[], small=[];
    await page.goto(process.argv[4]+"#view=board");
    let seen=0;
    for (const theme of ["dark","light"]) for (const [width,height] of
        [[360,850],[390,850],[700,850],[900,850],[1024,850],[1199,850],[1200,850],[1440,900],[1600,850],[2560,850],[1920,1200]]) {
      await page.emulateMedia({colorScheme:theme});
      await page.setViewportSize({width,height});
      await page.waitForFunction(t => {
        const cards=[...document.querySelectorAll(".bd-p:not([hidden])")];
        return cards.length>=17 && cards.every(c => {
          const i=c.querySelector("img.bd-picture"), r=c.querySelector(".bd-c").getBoundingClientRect();
          if (i) i.loading="eager";  // the page loads a card's picture as it scrolls in
          if (!i || !i.complete || !i.naturalWidth || !i.src.includes("scheme="+t)) return false;
          return i.src.endsWith("body="+SampoBoard.bodyOf(r.width-16, r.height));
        });
      }, theme, {timeout:20000}).catch(async e => { throw Error(e.message+" "+JSON.stringify(await page.evaluate(() =>
        [...document.querySelectorAll(".bd-p")].map(c => { const i=c.querySelector("img.bd-picture"), r=c.querySelector(".bd-c").getBoundingClientRect();
          return [c.dataset.k, c.hidden, r.width, r.height, i && i.src.split("&").slice(2).join("&").replace(/h=\w+/,""), i && i.naturalWidth].join(" "); })))); });
      const px = await page.evaluate(() => Promise.all([...document.querySelectorAll(".bd-p:not([hidden]) img.bd-picture")].map(async i => {
        const svg=await (await fetch(i.src)).text(), [w,h]=svg.match(/viewBox="0 0 (\S+) (\S+)"/).slice(1).map(Number), r=i.getBoundingClientRect();
        const least=Math.min(...[...svg.matchAll(/font-size="([\d.]+)"/g)].map(m => +m[1]));
        return {k:i.alt, px:least*Math.min(r.width/w, r.height/h)};
      })));
      for (const c of px) if (c.px < (width<=480 ? 12 : 11)-.05) small.push([width,c.k,c.px.toFixed(1)].join(" "));
      for (const c of await page.evaluate(() => [...document.querySelectorAll(".bd-p:not([hidden])")].map(c => {
        const i=c.querySelector("img.bd-picture"), b=c.querySelector(".bd-c").getBoundingClientRect(), r=i.getBoundingClientRect();
        const s=Math.min(r.width/i.naturalWidth, r.height/i.naturalHeight);
        return {k:c.dataset.k, fill:s*s*i.naturalWidth*i.naturalHeight/(b.width*b.height)};
      }))) { seen++; if (c.fill<.8) low.push([theme,width,height,c.k,+c.fill.toFixed(2)].join(" ")); }
    }
    if (small.length) throw Error("words smaller than 11 px, or 12 on a phone: "+small.join(", "));
    if (low.length) throw Error(low.length+" of "+seen+" leave a fifth of their card empty: "+low.join(", "));
    console.log(seen+" pictures");
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
""", pw, chrome, url)
        self.assertRegex(out, r"[1-9]\d\d pictures")

    def test_a_card_keeps_its_picture_until_the_new_one_has_loaded(self):  # T-5174 review: a resize blanked every card
        pw, chrome = smoke.playwright(panels.ROOT), shot.chrome()
        if not pw or not chrome:
            self.skipTest("local Playwright and Chromium required")
        path = os.path.join(self.repo, "snap.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snapshot(3), f)
        with live.recorded(path) as url:
            out = self.node(r"""
const {chromium}=require(process.argv[2]), assert=require("assert");
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.argv[3]});
  try {
    const page = await browser.newPage({viewport:{width:1600,height:850}});
    let hold=null, held=0, fail=false;
    await page.route("**/api/panel?*", async r => { if (hold) { held++; await hold; } return fail ? r.fulfill({status:404,body:"gone"}) : r.continue(); });
    await page.goto(process.argv[4]+"#view=board");
    const top = () => page.evaluate(() => [...document.querySelectorAll(".bd-p:not([hidden])")]
      .filter(c => c.getBoundingClientRect().bottom < innerHeight).map(c => { const i=c.querySelector("img.bd-picture");
        return {ok:!!(i && i.complete && i.naturalWidth), body:i && new URL(i.src).searchParams.get("body")}; }));
    const all = async want => { for (let n=0; n<100; n++) { const t=await top(); if (t.length && t.every(want)) return t; await page.waitForTimeout(100); }
      throw Error(JSON.stringify(await top())); };
    const before=await all(c => c.ok);
    let go; hold=new Promise(r => { go=r; });
    await page.setViewportSize({width:1210,height:850});
    for (let n=0; n<50 && !held; n++) await page.waitForTimeout(100);
    assert(held>0, "the new shape is asked for");
    const during=await top();
    assert(during.every(c => c.ok), "blank while it loads: "+JSON.stringify(during));
    go(); hold=null;
    await all(c => c.ok && c.body!==before[0].body);
    fail=true;  // a picture the server no longer gives this viewer leaves the page, it is not kept from before
    await page.setViewportSize({width:1900,height:850});
    await page.waitForFunction(() => document.querySelector(".bd-p .bd-kit").textContent.includes("Waiting"), null, {timeout:8000});
    console.log("kept");
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
""", pw, chrome, url)
        self.assertIn("kept", out)
