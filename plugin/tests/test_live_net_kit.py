"""T-5173. Drive the real live page with intercepted fixture requests. No listener or live project."""
import json
import os
import shutil
import subprocess
from unittest import mock

from helpers import SampoTestCase
from sampo import boardkit, panels, shot, smoke
from test_panel_feed import snapshot
from test_boardkit import readings


def fixture():
    snap = snapshot(3)
    snap.update(readings())
    snap.update(focus={"id": "T-0100"}, jobs=[{"kind": "train", "line": "unused", "name": "job"}],
                events=[{"kind": "capture"}],
                flows=[{"from": "session T-0100", "to": "writer", "kind": "write", "at": str(i)} for i in range(3)])
    snap["board"]["kit"] = boardkit.panels(snap, {"machine": {"projects": [{"slug": "root"}]}})
    return snap


def browser_probe(case, probe):
    pw, chrome = smoke.playwright(panels.ROOT), shot.chrome()
    if not pw or not chrome or not shutil.which("node"):
        case.skipTest("local Chromium, Playwright and Node required")
    snap = fixture()
    pics = {e["hash"] + s: boardkit.svg(e["key"], s, e["hash"]) for e in snap["board"]["kit"] for s in ("light", "dark")}
    code = r"""
const {chromium}=require(process.argv[1]), assert=require("assert"), fs=require("fs");
const {snap,pics}=JSON.parse(fs.readFileSync(0,"utf8")), web=process.argv[3], errors=[];
let live=s=>s;  // a probe may expose the page script's own names to look at
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[2]});
 async function open(theme,view) {
  const page=await browser.newPage({colorScheme:"dark",viewport:{width:1440,height:960}});
  page.setDefaultTimeout(4000);
  page.on("pageerror",e=>errors.push(e.message));
  await page.route("**/*",route=>{
    const u=new URL(route.request().url()), q=u.searchParams;
    if(u.origin!=="http://fixture.invalid"){errors.push(u.origin);return route.abort()}
    if(u.pathname==="/"){
      const body=fs.readFileSync(web+"/index.html","utf8").replace('data-theme="modern"','data-theme="'+theme+'"');
      const csp="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'";
      return route.fulfill({contentType:"text/html",headers:{"Content-Security-Policy":csp},body});
    }
    if(u.pathname==="/static/live.js")return route.fulfill({contentType:"text/javascript",body:live(fs.readFileSync(web+"/live.js","utf8"))});
    if(/^\/static\/[\w.-]+$/.test(u.pathname))return route.fulfill({path:web+u.pathname.slice(7)});
    if(u.pathname==="/api/state")return route.fulfill({json:snap});
    if(u.pathname==="/api/machine")return route.fulfill({json:{sessions:[],projects:[{slug:"root",name:"Root"}]}});
    if(u.pathname==="/api/panel"){
      const body=pics[q.get("h")+q.get("scheme")];
      if(!body||q.get("project")!=="root")errors.push(u.href);
      return route.fulfill({contentType:"image/svg+xml",body});
    }
    return route.abort();
  });
  await page.goto("http://fixture.invalid/#project=root&view="+view);
  return page;
 }
 try {
""" + probe + r"""
 assert.deepStrictEqual(errors,[]);
 } catch(e){console.error(errors);throw e} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
"""
    path = os.path.join(panels.ROOT, "plugin", "web", "live")
    result = subprocess.run(["node", "-e", code, pw, chrome, path], input=json.dumps(dict(snap=snap, pics=pics)),
                            text=True, capture_output=True, timeout=60)
    case.assertEqual(result.returncode, 0, result.stderr)


class Network(SampoTestCase):
    def test_traffic_only_actual_calls_and_no_command_lines(self):
        snap = fixture()
        def svg():
            e = next(e for e in boardkit.panels(snap) if e["key"] == "network")
            self.assertEqual((e["view"], e["kind"]), ("net", "arch"))
            return boardkit.svg("network", "dark", e["hash"])
        body = svg()
        self.assertEqual(body.count("<animateMotion"), 3)
        for label in ("writer", "session", "train", "T-0100"):
            self.assertIn(label, body)
        self.assertNotIn("unused", body)
        snap["flows"] = [{"from": f"tool{i} T-{i} --key unused", "to": f"private-name-extra-{i}"} for i in range(150)]
        with mock.patch("sampo.boardkit.c.private_terms", return_value=["private-name-extra"]):
            body = svg()
        self.assertNotIn("private-name", body)
        self.assertNotIn("unused", body)
        self.assertEqual(body.count("<animateMotion"), 120)
        snap["flows"] = []
        self.assertIn("data-empty", svg())

    def test_network_responsive_motion_and_forge(self):
        browser_probe(self, r"""
 const page=await open("modern","net");
 for(const width of [1440,390])for(const scheme of ["dark","light"]){
   await page.setViewportSize({width,height:900});
   await page.emulateMedia({colorScheme:scheme});
   await page.waitForFunction(s=>{const i=document.querySelector("#net-picture img");
     return i&&i.naturalWidth&&i.src.includes("scheme="+s)&&i.src.includes("key=network")},scheme);
   assert.equal(await page.locator("#net-kit img").count(),1);
   assert(!await page.isVisible("#net"));
   assert(await page.isVisible("#act-pause"));
   const box=await page.locator("#net-kit img").boundingBox();
   assert(box.width>width*.85 && box.height>160 && box.width+box.x<=width,JSON.stringify(box));
   assert.match(await page.textContent("#net-list"),/writer: 3 calls/);
 }
 await page.emulateMedia({reducedMotion:"reduce"});
 await page.waitForFunction(()=>document.querySelector("#net-picture img").src.includes("still=1"));
 await page.close();
 const forge=await open("forge","net");
 await forge.waitForFunction(()=>Number(document.querySelector("#net").dataset.frames)>0);
 assert(await forge.isVisible("#net"));
 assert.equal(await forge.locator("#net-picture img").count(),0);
""")

    def test_K_AE04FC_jarvis_call_lines_end_on_the_node_named_jarvis_and_its_ticker_rows_line_up(self):  # T-10348
        browser_probe(self, r"""
 live=s=>s.replace("function drawLabels() {","function drawLabels() { window.named=labels.slice();")
   .replace(/\}\)\(\);\s*$/,"window.seen={nodes,sparks,jarvisNode};})();");
 const at=new Date().toISOString();
 snap.models=[{name:"other-remote-70b",family:"qwen",where:"remote"},{name:"jarvis-qwen",family:"jarvis",where:"remote"}];
 snap.flows=[0,1,2,3].map(i=>({from:"session T-0100",to:"jarvis-qwen",kind:"review",at:at+i}));
 snap.events=[0,1,2,3,4,5].map(i=>({kind:i%2?"capture":"local_run",at,text:"Jarvis answered call "+i+" for T-010"+i}));
 for(const width of [1440,390]){
  const page=await open("forge","forge");
  await page.setViewportSize({width,height:900});
  await page.waitForFunction(()=>window.seen && seen.sparks.length>0 && (window.named||[]).some(l=>l.text==="Jarvis"),null,{timeout:8000});
  const got=await page.evaluate(()=>{
    const jarvis=[...seen.nodes.values()].filter(seen.jarvisNode);
    return {n:jarvis.length, label:named.filter(l=>l.text==="Jarvis").map(l=>Math.abs(l.x-jarvis[0].x)),
      ends:seen.sparks.map(k=>k.b===jarvis[0] && Math.hypot(k.B[0]-jarvis[0].x,k.B[1]-jarvis[0].y))};
  });
  assert.equal(got.n,1);
  assert(got.label.length===1 && got.label[0]<2,"the name stands over its node: "+JSON.stringify(got));
  assert(got.ends.length && got.ends.every(d=>d!==false && d<40),"each call line ends on that node: "+JSON.stringify(got));
  const rows=await page.evaluate(()=>{
    const band=document.querySelector("#tk-band").getBoundingClientRect(), mid=r=>r.top+r.height/2;
    const li=[...document.querySelectorAll("#tk-list li")].map(e=>[e.getBoundingClientRect(),...[...e.children].map(x=>x.getBoundingClientRect())]);
    return {n:li.length, off:li.flatMap(r=>r.map(x=>Math.abs(mid(x)-mid(band)))),
      over:li.slice(1).map((r,i)=>li[i][0].right-r[0].left)};
  });
  assert.equal(rows.n,6);
  assert(Math.max(...rows.off)<=2,"a row and its parts sit on the band's middle: "+JSON.stringify(rows.off));
  assert(Math.max(...rows.over)<=1,"no two rows overlap: "+JSON.stringify(rows.over));
  await page.evaluate(()=>{location.hash="#project=root&view=net"});
  await page.waitForFunction(()=>/jarvis-qwen: 4 calls/.test(document.querySelector("#net-list").textContent));  // the network view counts them on its edge
  await page.close();
 }
""")
