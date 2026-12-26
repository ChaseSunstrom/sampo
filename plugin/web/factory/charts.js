// Sampo Factory · chart kit (T-10518): stacked bars, meters and legends as SVG and plain elements, no library.
// Every colour is a token (a tone class over the live page's --k-* colours), so dark and light both read right; every
// chart is role="img" with a <title> and its figures as a text label; nothing here writes HTML strings, so it runs under
// the hub's strict CSP. Its few rules ride a constructed stylesheet (CSSOM, which style-src does not govern).
(function () {
"use strict";
const NS = "http:" + "//www.w3.org/2000/svg";  // a namespace name, not a link
const TONES = ["blue", "violet", "green", "amber", "orange", "red", "pale", "other"];
const fin = v => typeof v === "number" && isFinite(v);

const CSS = `
.ch-svg{display:block;width:100%;height:auto;max-width:100%;overflow:visible}
.ch-svg text{font:500 12px/1 var(--font-text,system-ui,sans-serif);fill:var(--ash,#B4BDCE)}
.ch-svg .ch-lab{fill:var(--ink,#E8ECF4)}
.ch-svg .ch-val{fill:var(--ink,#E8ECF4);font-variant-numeric:tabular-nums}
.ch-svg .ch-grid{stroke:var(--hair,rgba(255,255,255,.08));stroke-width:1}
.ch-svg .ch-track{fill:var(--track,rgba(255,255,255,.08))}
.ch-svg .ch-bar{transform-box:fill-box;transform-origin:left center;animation:ch-grow var(--dur-plate,900ms) var(--ease-enter,cubic-bezier(.05,.7,.1,1)) both}
.ch-svg .ch-bar:hover{filter:brightness(1.15)}
@keyframes ch-grow{from{transform:scaleX(0)}}
.ch-meter{position:relative;display:block;height:6px;min-width:48px;border-radius:3px;background:var(--track,rgba(255,255,255,.1));overflow:hidden}
.ch-meter>.ch-fill{position:absolute;inset:0 auto 0 0;border-radius:inherit;background:var(--k-blue,#6E9BFF);
  transition:width var(--dur-move,300ms) var(--ease-move,ease)}
.ch-leg{display:flex;flex-wrap:wrap;gap:6px 16px;margin:10px 0 0;padding:0;list-style:none;font-size:12px;color:var(--ash,#B4BDCE)}
.ch-leg li{display:inline-flex;align-items:center;gap:6px;min-width:0}
.ch-leg b{font-weight:600;color:var(--ink,#E8ECF4);font-variant-numeric:tabular-nums}
.ch-sw{width:10px;height:10px;border-radius:3px;flex:none;background:var(--k-other,#B4BDCE)}
.ch-ring{position:relative;display:inline-block;width:54px;height:54px;flex:none;color:var(--k-blue,#6E9BFF)}
.ch-ring svg{display:block;width:100%;height:100%;overflow:visible}
.ch-ring-track{fill:none;stroke:var(--track,rgba(255,255,255,.1));stroke-width:5}
.ch-ring-arc{fill:none;stroke:currentColor;stroke-width:5;stroke-linecap:round}
${TONES.map(t => `.ch-svg .tone-${t}{fill:var(--k-${t})}.ch-sw.tone-${t},.ch-fill.tone-${t}{background:var(--k-${t})}`).join("\n")}
@media (prefers-reduced-motion:reduce){.ch-svg .ch-bar{animation:none}.ch-meter>.ch-fill{transition:none}}
`;
const adopted = new Set();
function sheet(css) {  // adopt a stylesheet once (views.js brings its own rules through this too)
  if (adopted.has(css) || typeof CSSStyleSheet !== "function" || !("adoptedStyleSheets" in document)) return;
  const s = new CSSStyleSheet();
  s.replaceSync(css);
  document.adoptedStyleSheets = [...document.adoptedStyleSheets, s];
  adopted.add(css);
}
const adopt = () => sheet(CSS);

function svg(tag, cls, attrs, kids) {
  const e = document.createElementNS(NS, tag);
  if (cls) e.setAttribute("class", cls);
  for (const k in attrs || {}) e.setAttribute(k, String(attrs[k]));
  if (kids) e.append(...kids);
  return e;
}
function text(cls, x, y, s, anchor) {
  const t = svg("text", cls, {x: x.toFixed(1), y: y.toFixed(1)});
  if (anchor) t.setAttribute("text-anchor", anchor);
  t.textContent = s;
  return t;
}
function tip(s) { const t = svg("title"); t.textContent = s; return t; }
function el(tag, cls, s) { const e = document.createElement(tag); if (cls) e.className = cls; if (s != null) e.textContent = s; return e; }
const tone = t => TONES.includes(t) ? t : "other";

function ticks(max, n) {  // 0 .. a round number at or above max
  if (!fin(max) || max <= 0) return [0, 1];
  const raw = max / (n || 4), p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p;
  const st = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p, out = [];
  for (let i = 0; i < 12; i++) { const v = +(i * st).toPrecision(10); out.push(v); if (v >= max) break; }
  return out;
}
function clip(s, px) {  // a label cut to fit px at 12px text (about 6.8 px a character), its full text in the title
  const n = Math.max(3, Math.floor(px / 6.8));
  return s.length > n ? s.slice(0, n - 1) + "…" : s;
}

// Horizontal stacked bars: spec {label, rows: [{label, parts: [{key, value}]}], keys: [{key, name, tone}], fmt(v)}.
// One .ch-bar per part above zero, the row's total at its end, a light grid under it. `width` is the host's width.
function stackedSvg(spec, width) {
  const fmt = spec.fmt || (v => String(v)), tick = spec.tick || fmt, keys = new Map((spec.keys || []).map(k => [k.key, k]));
  const rows = (spec.rows || []).map(r => ({label: String(r.label), parts: (r.parts || []).filter(p => fin(p.value) && p.value > 0),
                                            total: (r.parts || []).reduce((a, p) => a + (fin(p.value) ? p.value : 0), 0)}));
  const W = Math.max(240, Math.floor(width)), narrow = W < 480;
  const labW = narrow ? 0 : Math.min(160, Math.max(72, Math.round(W * 0.22))), valW = 70, rowH = narrow ? 40 : 30;
  const top = 22, barH = 12, plotW = Math.max(60, W - labW - valW - 8), H = top + rows.length * rowH + 6;
  const max = Math.max(...rows.map(r => r.total), 0), tk = ticks(max, narrow ? 3 : 5), hi = tk[tk.length - 1] || 1;
  const x = v => labW + (v / hi) * plotW;
  const label = (spec.label || "Chart") + ": " + (rows.length ? rows.map(r => r.label + " " + fmt(r.total)).join(", ") : "no data");
  const s = svg("svg", "ch-svg", {viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": label});
  s.append(tip(label));
  for (const v of tk) {
    s.append(svg("line", "ch-grid", {x1: x(v).toFixed(1), x2: x(v).toFixed(1), y1: top - 4, y2: H - 4}));
    s.append(text("ch-tick", Math.min(x(v), W - valW), 12, tick(v), v === 0 ? "start" : "middle"));
  }
  rows.forEach((r, i) => {
    const y0 = top + i * rowH, yb = narrow ? y0 + 20 : y0 + (rowH - barH) / 2;
    if (narrow) s.append(text("ch-lab", 0, y0 + 13, clip(r.label, W - valW)));
    else s.append(text("ch-lab", labW - 10, yb + barH - 2, clip(r.label, labW - 14), "end"));
    s.append(svg("rect", "ch-track", {x: labW, y: yb, width: plotW.toFixed(1), height: barH, rx: 3}));
    let at = 0;
    for (const p of r.parts) {
      const k = keys.get(p.key) || {name: p.key, tone: "other"}, w = Math.max(1.5, (p.value / hi) * plotW);
      s.append(svg("rect", "ch-bar tone-" + tone(k.tone), {x: x(at).toFixed(1), y: yb, width: w.toFixed(1), height: barH, rx: 2,
                                                       "data-key": p.key}, [tip(`${r.label} · ${k.name}: ${fmt(p.value)}`)]));
      at += p.value;
    }
    s.append(text("ch-val", Math.min(x(r.total) + 8, W - valW + 8), yb + barH - 2, fmt(r.total)));
  });
  return s;
}

// Mount a chart that redraws when its host's width changes; the returned stop() lets the view drop it.
function mount(host, draw) {
  adopt();
  let last = -1;
  const paint = () => {
    const w = Math.round(host.clientWidth || host.getBoundingClientRect().width || 320);
    if (w === last || w <= 0) return;
    last = w;
    host.replaceChildren(draw(w));
  };
  paint();
  if (typeof ResizeObserver !== "function") return () => {};
  let frame = 0;
  const ro = new ResizeObserver(() => { cancelAnimationFrame(frame); frame = requestAnimationFrame(paint); });
  ro.observe(host);
  return () => { cancelAnimationFrame(frame); ro.disconnect(); };
}

function stacked(host, spec) { return mount(host, w => stackedSvg(spec, w)); }

// A meter: role=progressbar with its value, max and a name; the fill's width set through CSSOM (CSP-safe).
function meter(value, max, name, t) {
  adopt();
  const m = el("span", "ch-meter"), f = el("span", "ch-fill tone-" + tone(t || "blue"));
  const v = fin(value) ? Math.max(0, Math.min(value, max)) : 0;
  m.setAttribute("role", "progressbar");
  m.setAttribute("aria-valuemin", "0");
  m.setAttribute("aria-valuemax", String(max));
  m.setAttribute("aria-valuenow", String(fin(value) ? value : 0));
  m.setAttribute("aria-label", name);
  f.style.width = (max > 0 ? (v / max) * 100 : 0).toFixed(1) + "%";
  m.append(f);
  return m;
}

// A legend: a swatch, a name and (optional) a figure per key.
function legend(keys, figures) {
  adopt();
  const ul = el("ul", "ch-leg");
  for (const k of keys) {
    const li = el("li"), sw = el("span", "ch-sw tone-" + tone(k.tone));
    sw.setAttribute("aria-hidden", "true");
    li.append(sw, el("span", "", k.name));
    if (figures && figures[k.key] != null) li.append(el("b", "", figures[k.key]));
    ul.append(li);
  }
  return ul;
}

// A ring: a share of a whole as an arc in the colour of its context (currentColor), the figure beside it in text.
// role=img with its name and value; the arc is an attribute (stroke-dasharray), so nothing needs a style attribute.
function ring(value, max, name) {
  adopt();
  const R = 22, C2 = 2 * Math.PI * R;
  const frac = max > 0 && fin(value) ? Math.max(0, Math.min(1, value / max)) : 0;
  const box = el("span", "ch-ring");
  box.setAttribute("role", "img");
  box.setAttribute("aria-label", `${name}: ${Math.round(frac * 100)}%`);
  const s = svg("svg", "", {viewBox: "0 0 54 54", "aria-hidden": "true"}, [
    svg("circle", "ch-ring-track", {cx: 27, cy: 27, r: R}),
    svg("circle", "ch-ring-arc", {cx: 27, cy: 27, r: R, "stroke-dasharray": `${(frac * C2).toFixed(2)} ${C2.toFixed(2)}`,
                                  transform: "rotate(-90 27 27)"})]);
  box.append(s);
  return box;
}

window.SampoCharts = Object.freeze({TONES, fin, ticks, stacked, stackedSvg, mount, meter, legend, ring, sheet});
})();
