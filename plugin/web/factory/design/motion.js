/* The Factory UI's motion: the Sight glass direction (DESIGN.md, T-11207). No dependencies; a plain script inside the
   strict CSP (no eval, no inline style attributes, no HTML from data). Everything moves transform and opacity only,
   on the compositor; under prefers-reduced-motion nothing travels: values land at once and fades stay short.
   window.fx: reduced, spring, exit, counter, stream, light, share, toast, draw, meter. */
(() => {
  "use strict";
  const motionQuery = matchMedia("(prefers-reduced-motion: reduce)");
  const reduced = () => motionQuery.matches;
  const root = document.documentElement;
  const token = (name) => getComputedStyle(root).getPropertyValue(name).trim();
  const ms = (name, fallback) => { const v = parseFloat(token(name)); return Number.isFinite(v) ? v : fallback; };

  // The damped spring of --fx-ease-spring (stiffness 260, damping 26, mass 1): position at t seconds, 0 to 1.
  const K = 260, C = 26, W0 = Math.sqrt(K), ZETA = C / (2 * Math.sqrt(K)), WD = W0 * Math.sqrt(1 - ZETA * ZETA);
  const springAt = (t) => 1 - Math.exp(-ZETA * W0 * t) * (Math.cos(WD * t) + (ZETA * W0 / WD) * Math.sin(WD * t));
  let springEasing = null;
  const easing = () => {
    if (springEasing === null) {
      const v = token("--fx-ease-spring");
      try { document.createElement("i").animate([{opacity: 0}, {opacity: 1}], {duration: 1, easing: v}).cancel(); springEasing = v; }
      catch (e) { springEasing = "cubic-bezier(.2,.8,.2,1)"; }  // a browser without linear(): the house ease-out
    }
    return springEasing;
  };

  const frame = (s) => {
    const f = {opacity: s.opacity === undefined ? 1 : s.opacity};
    const parts = [];
    if (s.y) parts.push(`translate3d(0,${s.y}px,0)`);
    if (s.scale !== undefined && s.scale !== 1) parts.push(`scale(${s.scale})`);
    f.transform = parts.length ? parts.join(" ") : "none";
    return f;
  };

  /** Move el from one state to another ({y, scale, opacity}) on the spring. Reduced motion: opacity only, short. */
  function spring(el, from, to) {
    if (reduced()) {
      const a = from.opacity === undefined ? 1 : from.opacity, b = to.opacity === undefined ? 1 : to.opacity;
      return el.animate([{opacity: a}, {opacity: b}], {duration: a === b ? 0 : Math.min(150, ms("--fx-duration-small", 150)), fill: "both"});
    }
    return el.animate([frame(from), frame(to)], {duration: ms("--fx-duration-spring", 500), easing: easing(), fill: "both"});
  }

  /** Take el away: exits accelerate out on --fx-ease-in, short, and never spring. Reduced motion: a fade only. */
  function exit(el, to) {
    const fade = [{opacity: 1}, {opacity: 0}];
    return el.animate(reduced() ? fade : [frame({opacity: 1}), frame(to)],
                      {duration: ms("--fx-duration-exit", 150), easing: token("--fx-ease-in") || "ease-in", fill: "both"});
  }

  const format = (n) => Math.round(n).toLocaleString("en-US");

  /** Roll a lit numeral to `to` like a gauge settling; data-fx-to holds where it lands. Reduced motion: at once. */
  function counter(el, to) {
    const target = Math.round(Number(to) || 0);
    const raw = el.getAttribute("data-fx-at");
    const start = raw === null ? Number(el.textContent.replace(/[^\d.-]/g, "")) || 0 : Number(raw);
    el.setAttribute("data-fx-to", String(target));
    el.setAttribute("data-fx-at", String(target));
    const said = el.parentElement && el.parentElement.querySelector(".fx-sr[data-fx-says]");
    if (said) said.textContent = format(target);  // screen readers hear the value once, not every step
    if (el.__fxRaf) cancelAnimationFrame(el.__fxRaf);
    if (el.__fxSettle) { el.__fxSettle(); el.__fxSettle = null; }  // a superseded roll still settles: no awaiter hangs
    if (reduced() || start === target) { el.textContent = format(target); return Promise.resolve(); }
    // the spring's 1.4% overshoot moves the roll, never the number: a count shows no value past where it lands
    const dur = ms("--fx-duration-count", 500), t0 = performance.now(), lo = Math.min(start, target), hi = Math.max(start, target);
    return new Promise((done) => {
      el.__fxSettle = done;
      const step = (now) => {
        const p = Math.min(1, (now - t0) / dur);
        el.textContent = format(p >= 1 ? target : Math.min(hi, Math.max(lo, start + (target - start) * springAt(p * dur / 1000))));
        if (p < 1) el.__fxRaf = requestAnimationFrame(step); else { el.__fxRaf = 0; el.__fxSettle = null; done(); }
      };
      el.__fxRaf = requestAnimationFrame(step);
    });
  }

  /** Stream a row into the top of a list or tbody: it slides in under the glass with a gold wash; at most one per
   *  frame, and the list keeps at most `keep` rows. A hidden tab draws no frames, so the rows waiting are capped at
   *  `keep` too: the oldest waiting row is dropped (its promise resolves) and the newest arrive on return. Reduced
   *  motion: it appears, the wash fades. */
  const streams = new WeakMap();
  function stream(list, row, keep = 12) {
    let q = streams.get(list);
    if (!q) { q = {rows: [], raf: 0}; streams.set(list, q); }
    return new Promise((done) => {
      row.__fxDone = done;
      q.rows.push(row);
      while (q.rows.length > keep) q.rows.shift().__fxDone();
      if (q.raf) return;
      const tick = () => {
        const r = q.rows.shift();
        if (r) {
          list.insertBefore(r, list.firstChild);
          r.classList.add("fx-new");
          setTimeout(() => r.classList.remove("fx-new"), Math.max(2 * ms("--fx-duration-stage", 500), 150) + 50);
          while (list.children.length > keep) list.removeChild(list.lastElementChild);
          if (!reduced()) r.animate([{transform: "translate3d(0,-10px,0)", opacity: 0}, {transform: "none", opacity: 1}],
                                    {duration: ms("--fx-duration-stream", 220), easing: easing()});
          r.__fxDone();
        }
        q.raf = q.rows.length ? requestAnimationFrame(tick) : 0;
      };
      q.raf = requestAnimationFrame(tick);
    });
  }

  /** The forge light (signature move 1): every .fx-panel in scope lights where focus is, and eases after a fine
   *  pointer. It jumps with focus; under reduced motion it never eases. */
  function light(scope = document) {
    let lit = null, focusPane = null, aim = null, at = null, raf = 0;
    const place = (pane, x, y) => { pane.style.setProperty("--fx-lx", `${Math.round(x)}px`); pane.style.setProperty("--fx-ly", `${Math.round(y)}px`); };
    const on = (pane) => { if (lit && lit !== pane) lit.removeAttribute("data-fx-lit"); lit = pane; if (pane) pane.setAttribute("data-fx-lit", ""); };
    const ease = () => {
      raf = 0;
      if (!lit || !aim) return;
      at = at || {x: aim.x, y: aim.y};
      at.x += (aim.x - at.x) * 0.28; at.y += (aim.y - at.y) * 0.28;
      place(lit, at.x, at.y);
      if (Math.abs(aim.x - at.x) + Math.abs(aim.y - at.y) > 0.5) raf = requestAnimationFrame(ease);
    };
    scope.addEventListener("focusin", (e) => {
      const pane = e.target.closest && e.target.closest(".fx-panel");
      focusPane = pane;
      if (!pane) return;
      const p = pane.getBoundingClientRect(), t = e.target.getBoundingClientRect();
      aim = {x: t.left - p.left + t.width / 2, y: t.top - p.top + t.height / 2};
      at = {x: aim.x, y: aim.y};  // focus jumps: no ease
      on(pane); place(pane, aim.x, aim.y);
    });
    scope.addEventListener("focusout", (e) => {
      const pane = e.target.closest && e.target.closest(".fx-panel");
      if (pane && !(e.relatedTarget && pane.contains(e.relatedTarget))) { focusPane = null; if (lit === pane && !pane.matches(":hover")) on(null); }
    });
    scope.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      const pane = e.target.closest && e.target.closest(".fx-panel");
      if (!pane) { if (lit && lit !== focusPane) { lit.removeAttribute("data-fx-lit"); lit = focusPane; if (lit) lit.setAttribute("data-fx-lit", ""); } return; }
      const p = pane.getBoundingClientRect();
      if (pane !== lit) { at = null; on(pane); }
      aim = {x: e.clientX - p.left, y: e.clientY - p.top};
      if (reduced()) { place(pane, aim.x, aim.y); return; }
      if (!raf) raf = requestAnimationFrame(ease);
    }, {passive: true});
  }

  /** A shared-element transition: `change` swaps `from` for `to` and the eye follows the thing across. The View
   *  Transitions API where there is one, else the same move by hand from the first rect to the last. */
  let shared = null;  // the newest shared-element move's two ends: an older move, skipped, names nothing after it
  async function share(from, to, change) {
    if (reduced() || !from || !to) { change(); return; }
    if (document.startViewTransition) {
      // one name, one element: a move still in flight gives up its ends (the browser skips it when this one starts)
      if (shared) for (const n of shared) n.style.viewTransitionName = "";
      const mine = shared = [from, to];
      from.style.viewTransitionName = "fx-share";
      const vt = document.startViewTransition(() => {
        from.style.viewTransitionName = "";
        change();
        if (shared === mine) to.style.viewTransitionName = "fx-share";
      });
      // skipped by a later move, ready rejects (AbortError) and finished still settles; the change is made either way,
      // so both are handled here rather than reported as uncaught
      vt.ready.catch(() => {});
      try { await vt.finished; }
      catch (e) { if (!e || e.name !== "AbortError") throw e; }  // a skip is quiet; a throw from change() is the caller's
      finally { if (shared === mine) { to.style.viewTransitionName = ""; shared = null; } }
      return;
    }
    const a = from.getBoundingClientRect();
    change();
    const b = to.getBoundingClientRect();
    if (!b.width || !b.height) return;
    const sx = a.width / b.width, sy = a.height / b.height;
    to.style.transformOrigin = "0 0";
    await to.animate([{transform: `translate3d(${a.left - b.left}px,${a.top - b.top}px,0) scale(${sx},${sy})`, opacity: 0.4},
                      {transform: "none", opacity: 1}], {duration: ms("--fx-duration-move", 300), easing: easing()}).finished;
  }

  /** A toast in the page's [data-fx-region=toasts] (role=status, aria-live=polite): it springs in, pauses while
   *  hovered or while focus is inside it, and leaves after 5 s of being shown. kind: ok, warn, error or live (a chip
   *  with the word). */
  const TOAST_LIFE = 5000;
  function toast(text, kind = "live") {
    let region = document.querySelector("[data-fx-region=toasts]");
    if (!region) {
      region = document.createElement("div");
      region.className = "fx-toasts"; region.setAttribute("data-fx-region", "toasts");
      region.setAttribute("role", "status"); region.setAttribute("aria-live", "polite");
      document.body.appendChild(region);
    }
    const el = document.createElement("div");
    el.className = "fx-toast"; el.setAttribute("data-fx-component", "toast");
    const chip = document.createElement("span");
    chip.className = "fx-chip"; chip.setAttribute("data-state", kind); chip.textContent = {ok: "done", warn: "check", error: "failed", live: "live"}[kind] || kind;
    const p = document.createElement("p"); p.textContent = text;
    const close = document.createElement("button");
    close.className = "fx-button"; close.setAttribute("data-kind", "quiet"); close.type = "button"; close.textContent = "Close";
    el.append(chip, close, p);
    region.appendChild(el);
    while (region.children.length > 4) region.firstElementChild.remove();  // T-11327: the oldest beyond four goes at once
    spring(el, {y: 14, scale: 0.98, opacity: 0}, {opacity: 1});
    // the time left runs only while nothing holds it: a pointer over it or focus inside it each hold, and it runs
    // again when the last hold lets go (each interval counted once: since resets every time the clock starts)
    let left = TOAST_LIFE, since = 0, timer = 0, gone = false;
    const holds = new Set();
    const leave = () => {
      if (gone) return; gone = true; clearTimeout(timer);
      exit(el, {y: 8, opacity: 0}).finished.then(() => el.remove(), () => el.remove());
    };
    const run = () => { if (gone || timer || holds.size) return; since = performance.now(); timer = setTimeout(leave, left); };
    const hold = (why) => {
      holds.add(why);
      if (timer) { clearTimeout(timer); timer = 0; left = Math.max(800, left - (performance.now() - since)); }
    };
    const release = (why) => { holds.delete(why); run(); };
    el.addEventListener("pointerenter", () => hold("pointer"));
    el.addEventListener("pointerleave", () => release("pointer"));
    el.addEventListener("focusin", () => hold("focus"));
    el.addEventListener("focusout", (e) => { if (!(e.relatedTarget && el.contains(e.relatedTarget))) release("focus"); });
    close.addEventListener("click", leave);
    run();
    return el;
  }

  /** Draw a chart's line in once: a clip rect in the svg grows from the left (a transform, so the compositor does it),
   *  on --fx-ease-inout: a sweep across the plot, not an arrival, so it neither springs nor overshoots. */
  function draw(svg) {
    const rect = svg.querySelector("[data-fx-reveal]");
    if (!rect || reduced()) return;
    rect.style.transformBox = "fill-box"; rect.style.transformOrigin = "0 50%";
    rect.animate([{transform: "scaleX(0)"}, {transform: "scaleX(1)"}],
                 {duration: ms("--fx-duration-stage", 500) * 1.6, easing: token("--fx-ease-inout") || "ease-in-out", fill: "both"});
  }

  /** Frame intervals for `ms` milliseconds: {frames, med, p95, long} in ms; long = frames over 33 ms (two missed). */
  function meter(duration = 1000) {
    return new Promise((done) => {
      const gaps = [];
      let last = 0;
      const t0 = performance.now();
      const tick = (now) => {
        if (last) gaps.push(now - last);
        last = now;
        if (now - t0 < duration) requestAnimationFrame(tick);
        else {
          const s = gaps.slice().sort((a, b) => a - b);
          const at = (q) => (s.length ? Math.round(s[Math.min(s.length - 1, Math.floor(q * s.length))] * 10) / 10 : 0);
          done({frames: s.length, med: at(0.5), p95: at(0.95), long: s.filter((g) => g > 33).length});
        }
      };
      requestAnimationFrame(tick);
    });
  }

  window.fx = Object.freeze({reduced, spring, exit, counter, stream, light, share, toast, draw, meter});
})();
