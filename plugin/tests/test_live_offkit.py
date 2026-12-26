"""T-5177. All default modern pictures follow the kit, with explicit access to detail and controls."""
from pathlib import Path
import re

from helpers import SampoTestCase
from sampo import boardkit, panels
from test_live_net_kit import browser_probe, fixture


# The legacy groups and their replacement surfaces, checked against actual Board entries.
CARRIERS = {
    ".deck": {"gpu", "jobs", "queue", "closed", "bench"},
    ".counters": {"library", "totals", "moons", "closed", "models", "network", "lanes", "jobs"},
    ".charts": {"models", "usage", "totals", "moons"},
    ".ticker": {"events"},
    ".rail-s:not(.replies)": {"sessions", "projects"},
}


class KitViews(SampoTestCase):
    def test_modern_disclosure_rules_and_actual_drawing_sources(self):
        css = (Path(panels.ROOT) / "plugin/web/live/live.css").read_text()
        snap = fixture()
        entries = {e["key"]: e for e in snap["board"]["kit"]}
        for selector, keys in CARRIERS.items():
            rule = r'\[data-theme="modern"\]\[data-kit-net="1"\]:not\(\[data-figures="1"\]\) ' + re.escape(selector)
            self.assertRegex(css, rule + r'(?:,[^{}]*)?\{display:none\}')
            self.assertTrue(keys <= entries.keys())
        for key, expected in {"gpu": "77", "closed": "T-0999", "totals": "$2.50", "queue": "T-0010",
                              "jobs": "train", "moons": "verify", "bench": "90%"}.items():
            svg = boardkit.svg(key, "dark", entries[key]["hash"])
            self.assertIn(expected, svg)
            self.assertNotIn("unused", svg)

    def test_only_kit_pictures_by_default_with_controls_and_forge_intact(self):
        browser_probe(self, r"""
 const page=await open("modern","board");
 for(const width of [1440,390])for(const scheme of ["dark","light"]){
   await page.setViewportSize({width,height:900});
   await page.emulateMedia({colorScheme:scheme});
   await page.waitForFunction(s=>{
     const imgs=[...document.querySelectorAll(".bd-p img[loading=lazy]")];
     return imgs.length===24&&imgs.every(i=>i.src.includes("scheme="+s));
   },scheme);
   for(const i of [0,5,10,15,20,23]){
     await page.evaluate(i=>document.querySelectorAll(".bd-p img")[i].scrollIntoView({block:"center"}),i);
     await page.waitForFunction(i=>document.querySelectorAll(".bd-p img")[i].naturalWidth>0,i);
   }
   await page.waitForFunction(s=>{
     const imgs=[...document.querySelectorAll(".bd-p img.bd-picture")];
     return imgs.length===24&&imgs.every(i=>i.naturalWidth>0&&i.src.includes("scheme="+s));
   },scheme);
   assert.equal(await page.locator("canvas:visible").count(),0);
   assert.equal(await page.locator(".bd-p canvas").count(),0,"shared images need no hidden canvases");
   assert.equal(await page.locator(".bd-p img:visible").count(),24);
   assert(await page.isVisible(".bd-edit"));
   await page.click("#view-net");
   await page.waitForFunction(()=>document.querySelector("#net-picture img")?.naturalWidth>0);
   assert.equal(await page.locator("canvas:visible,.chart:visible,.deck:visible,.ticker:visible,.counters:visible").count(),0);
   assert(!await page.isVisible("#projects-h"));
   assert(await page.isVisible("#act-pause") && await page.isVisible("#replies-h"));
   await page.click("#net-more");
   for(const sel of ["#projects-h","#sessions-h",".deck",".ticker",".charts",".counters"])assert(await page.isVisible(sel),sel);
   await page.click("#net-more");
   await page.click("#view-board");
 }
 await page.click(".bd-details");
 assert.equal(await page.locator(".bd-p canvas:visible").count(),15);
 await page.click(".bd-details");
 assert.equal(await page.locator(".bd-p canvas").count(),0,"closing details releases its drawing surfaces");
 await page.close();
 const forge=await open("forge","forge");
 await forge.waitForFunction(()=>{
   const cv=document.querySelector("#scene"), g=cv.getContext("2d");
   return cv.width>300&&g.getImageData(0,cv.height/2,cv.width,1).data.some((v,i)=>i%4!==3&&v>0);
 });
 assert(await forge.isVisible("#scene"));
 await forge.click("#view-net");
 await forge.waitForFunction(()=>Number(document.querySelector("#net").dataset.frames)>0);
 assert(await forge.isVisible("#net")&&!await forge.isVisible("#net-more"));
""")
