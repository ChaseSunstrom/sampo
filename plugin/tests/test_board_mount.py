"""Use actual Board snapshots, served to the browser entirely from a fixture route."""
import json
import os
import shutil
import subprocess
import unittest

from helpers import SampoTestCase
from sampo import boardkit, panels, shot, smoke


class ExtraMount(SampoTestCase):
    @unittest.skipUnless(shutil.which("node"), "node required")
    def test_new_kit_views_keep_existing_controls_and_use_only_local_images(self):
        pw, chrome = smoke.playwright(panels.ROOT), shot.chrome()
        if not pw or not chrome:
            self.skipTest("local Chromium and Playwright required")
        snap = {"project": {"slug": "local"}, "board": {}, "events": [{"kind": "task_done"}]}
        snap["board"]["kit"] = boardkit.panels(snap, {"machine": {"projects": [{"slug": "local", "name": "fixture"}]}})
        pictures = {e["hash"]: boardkit.svg(e["key"], "dark", e["hash"]) for e in snap["board"]["kit"]
                    if e["view"] == "board"}
        code = r"""
const {chromium}=require(process.argv[1]), assert=require("assert");
const {snap,pictures}=JSON.parse(require("fs").readFileSync(0,"utf8"));
const n=Object.keys(pictures).length;  // one picture for each board panel the kit returns
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[2]});
 try {
  const page=await browser.newPage({colorScheme:"dark",reducedMotion:"no-preference"});
  const urls=[], errors=[];
  page.on("pageerror", e=>errors.push(e.message));
  await page.route("**/*",route=>{
    const url=new URL(route.request().url());
    if (url.origin!=="http://fixture.invalid" || url.pathname!=="/api/panel") return route.abort();
    urls.push(url);
    return route.fulfill({contentType:"image/svg+xml",body:pictures[url.searchParams.get("h")]});
  });
  await page.setContent('<base href="http://fixture.invalid/"><main class="board"></main>');
  await page.addStyleTag({path:process.argv[3]+"/board.css"});
  await page.addScriptTag({path:process.argv[3]+"/board.js"});
  await page.evaluate(s=>{
    window.fixture=s;
    window.draw=SampoBoard.mount(document.querySelector("main"));
    draw.update(SampoBoard.boardModel(s));
  },snap);
  const loaded=()=>page.waitForFunction(n=>document.querySelectorAll(".bd-picture").length===n &&
    [...document.querySelectorAll(".bd-picture")].every(x=>x.naturalWidth>0),n,{timeout:3000});
  await loaded();
  assert.equal(urls.length,n);
  assert(urls.every(u=>u.searchParams.get("project")==="local"));
  // Shared images are already rendered. Only details and fallback panels need drawing surfaces.
  assert.equal(await page.locator(".bd-p canvas").count(),0);
  assert.equal(await page.locator(".bd-hide").count(),15);
  // The kit grows: every board entry that is no built-in panel gets its own, in the kit's order.
  const extra=await page.evaluate(()=>{
    const own=[...document.querySelectorAll(".bd-p:not(.bd-extra)")].map(x=>x.dataset.k);
    return fixture.board.kit.filter(e=>e.view==="board" && !own.includes(e.key)).map(e=>e.title);
  });
  assert.equal(extra.length,n-15);
  assert(extra.includes("Projects") && extra.includes("Events"));
  assert.deepEqual(await page.locator(".bd-extra .bd-t").allTextContents(),extra);
  await page.evaluate(()=>draw.update(SampoBoard.boardModel(fixture)));
  await loaded();
  assert.equal(urls.length,n);
  // One changed hash is one fetch, and a built-in key with no entry falls back to its canvas painter.
  const head=snap.board.kit.find(e=>e.view==="board" && !extra.includes(e.title));
  const other=(head.hash[0]==="0"?"1":"0")+head.hash.slice(1);
  pictures[other]=pictures[head.hash];
  await page.evaluate(([k,h])=>{
    const e=fixture.board.kit.find(e=>e.key===k), was=e.hash;
    e.hash=h;
    draw.update(SampoBoard.boardModel(fixture));
    e.hash=was;
  },[head.key,other]);
  await loaded();
  assert.deepEqual(urls.slice(n).map(u=>u.searchParams.get("h")),[other]);
  await page.evaluate(k=>{
    const b={...fixture.board,kit:fixture.board.kit.filter(e=>e.key!==k)};
    draw.update(SampoBoard.boardModel({...fixture,board:b}));
  },head.key);
  assert.equal(await page.locator(".bd-p canvas").count(),1);
  await page.evaluate(()=>draw.update(SampoBoard.boardModel(fixture)));
  await loaded();
  assert.equal(await page.locator(".bd-p canvas").count(),0);
  await page.evaluate(()=>draw.still(true));
  await loaded();
  assert(urls.slice(-n).every(u=>u.searchParams.get("still")==="1"));
  await page.emulateMedia({colorScheme:"light",reducedMotion:"reduce"});
  await page.waitForFunction(()=>[...document.querySelectorAll(".bd-picture")].every(x=>x.src.includes("scheme=light")));
  await page.evaluate(()=>draw.still(false));
  await loaded();
  assert(urls.slice(-n).every(u=>u.searchParams.get("still")==="1"));
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.waitForFunction(()=>[...document.querySelectorAll(".bd-picture")].every(x=>!x.src.includes("still=")));
  const details=page.locator(".bd-details");
  await details.click();
  assert.equal(await details.getAttribute("aria-pressed"),"true");
  assert.equal(await page.locator(".bd-p canvas").count(),15);
  assert.equal(await page.locator(".bd-p canvas:visible").count(),15);
  assert.equal(await page.locator(".bd-extra .bd-picture").count(),extra.length);
  assert.equal(await page.locator(".bd-hide").count(),15);
  await details.click();
  await loaded();
  assert.equal(await details.getAttribute("aria-pressed"),"false");
  assert.equal(await page.locator(".bd-p canvas").count(),0);
  await page.evaluate(()=>draw.update(SampoBoard.boardModel({...fixture,all:true},[],["local"])));
  assert.equal(await page.locator(".bd-extra").count(),0);
  assert.equal(await page.locator(".bd-picture").count(),0);
  assert.equal(await page.locator(".bd-p canvas:visible").count(),15);
  assert(await details.isHidden());
  await page.evaluate(()=>draw.update(SampoBoard.boardModel(fixture)));
  await loaded();
  assert.equal(await page.locator(".bd-p canvas").count(),0);
  assert(await details.isVisible());
  assert.deepEqual(errors,[]);
 } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
"""
        path = os.path.join(panels.ROOT, "plugin", "web", "live")
        result = subprocess.run(["node", "-e", code, pw, chrome, path], input=json.dumps(dict(snap=snap, pictures=pictures)),
                                text=True, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
