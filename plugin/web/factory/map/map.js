// T-11208: the live map's poller. The page holds the level it was drawn at; every 2 s it asks the same URL for the
// svg of that level (format=svg) and swaps the sheet in place, so a new event shows without a reload. A failed or
// timed-out poll keeps the last picture, marks the dot stale, and doubles the wait (up to 30 s): a down hub is not
// hit every 2 s from every open tab.
(function () {
  "use strict";
  var body = document.body, sheet = document.getElementById("sheet"), dot = document.getElementById("live");
  var url = body.getAttribute("data-live");
  if (!url || !sheet) return;
  var label = dot.querySelector("b");
  var TIMEOUT = 5000, MIN_GAP = 2000, MAX_GAP = 30000;
  var gap = MIN_GAP;
  var etag = null, UNCHANGED = {}; // T-13893: the last sheet's ETag; a 304 keeps the drawn sheet and the DOM untouched
  function mark(stale) {
    dot.classList.toggle("stale", stale);
    label.textContent = stale ? "stale" : "live";
  }
  // one poll at a time by construction: the next is scheduled only when this one has settled
  function later() { setTimeout(tick, gap); }
  function tick() {
    if (document.hidden) return later(); // a hidden tab draws nothing and checks again at the same pace
    var ctl = typeof AbortController === "function" ? new AbortController() : null;
    var settled = false, timer = null;
    function settle(svg) { // svg is null when the poll failed or timed out
      if (settled) return; // an answer that lands after the timeout is dropped, so an old picture never lands last
      settled = true;
      clearTimeout(timer);
      try {
        if (svg === null) { mark(true); gap = Math.min(gap * 2, MAX_GAP); }
        else { if (svg !== UNCHANGED) sheet.innerHTML = svg; mark(false); gap = MIN_GAP; }
      } catch (e) {
        mark(true); gap = Math.min(gap * 2, MAX_GAP);
      } finally {
        later(); // whatever went wrong above, the poll goes on
      }
    }
    timer = setTimeout(function () { if (ctl) ctl.abort(); settle(null); }, TIMEOUT);
    try {
      var headers = etag ? { "If-None-Match": etag } : {};
      fetch(url, { cache: "no-store", headers: headers, signal: ctl ? ctl.signal : undefined })
        .then(function (r) {
          if (r.status === 304) return UNCHANGED; // the sheet is the one drawn: nothing to render
          if (!r.ok) throw new Error(r.status);
          etag = r.headers.get("ETag") || null;
          return r.text();
        })
        // the svg is drawn by the panel kit, which escapes every label from the events; it is not user HTML
        .then(function (svg) { settle(svg); }, function () { settle(null); });
    } catch (e) {
      settle(null); // a fetch that throws at once is a failed poll, not the end of polling
    }
  }
  later();
})();
