/* The looks (T-12696): every finished prototype look is a theme for the whole app. The pick is html[data-look]; looks.css
   re-tokens the root for it and the Overview hero (hero.js) draws its mechanism. Glass is the default and the fallback.
   The pick is kept per browser in localStorage; a refused store (private mode, a blocked profile) still switches for the
   session and surfaces nothing. This runs before factory.js so the first paint is already in the picked look. */
(function () {
  "use strict";
  var KEY = "sampo-factory-look";
  var LOOKS = [
    { id: "glass", name: "Glass", note: "The Sight default: frosted panels on a deep field" },
    { id: "signal-board", name: "Signal board", note: "A control-room board: flat cards, mono readouts" },
    { id: "manifest-plate", name: "Manifest plate", note: "A shipping manifest: ruled plates, serif titles" },
    { id: "night-floor", name: "Night floor", note: "A dark factory floor lit by lamps" },
    { id: "current", name: "Current", note: "Teal water: rounded glass, flowing lanes" },
    { id: "orrery", name: "Orrery", note: "Planets on rings: each lane an orbit" },
    { id: "flow", name: "Flow", note: "Soft gradients and one flowing river" },
    { id: "pneumatic", name: "Pneumatic", note: "Glass tubes with capsules in transit" },
    { id: "braid", name: "Braid", note: "Lanes braided into one trunk" },
    { id: "metro", name: "Metro", note: "A transit map: stages are stations, lanes are trains" }
  ];
  var DEFAULT = "glass";

  function known(id) {
    for (var i = 0; i < LOOKS.length; i++) if (LOOKS[i].id === id) return true;
    return false;
  }
  function stored() {
    try { return window.localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function keep(id) {
    try { window.localStorage.setItem(KEY, id); } catch (e) { /* refused: the pick lasts this session only */ }
  }

  var current = known(stored()) ? stored() : DEFAULT;

  function sync() {
    var pick = document.getElementById("look-pick");
    if (pick && pick.value !== current) pick.value = current;
  }
  function apply(id, remember) {
    current = known(id) ? id : DEFAULT;
    document.documentElement.setAttribute("data-look", current);
    if (remember) keep(current);
    sync();
    try {
      document.dispatchEvent(new CustomEvent("sampo-look", { detail: { look: current } }));
    } catch (e) { /* an old engine without CustomEvent keeps the restyle */ }
  }

  document.documentElement.setAttribute("data-look", current);

  window.SampoLooks = {
    list: LOOKS.slice(),
    get: function () { return current; },
    set: function (id) { apply(id, true); }
  };

  function wire() {
    var pick = document.getElementById("look-pick");
    if (!pick) return;
    sync();
    pick.addEventListener("change", function () { apply(pick.value, true); });
  }
  // A pick in another tab of this browser: this tab's select and hero follow it (not stored again: it is already there).
  window.addEventListener("storage", function (e) {
    if (e.key !== KEY && e.key !== null) return;  // a null key is the store cleared: back to the default
    var next = e.key === null ? DEFAULT : e.newValue;
    if (!known(next)) next = DEFAULT;
    if (next !== current) apply(next, false);
  });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wire);
  else wire();
})();
