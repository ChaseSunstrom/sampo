/* Organization overrides. Schema, values and history travel together so a reviewed edit names one revision. */
(() => {
  "use strict";

  function node(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function button(label, cls, run) {
    const el = node("button", "btn " + cls, label);
    el.type = "button";
    el.addEventListener("click", run);
    return el;
  }

  function editor(k) {
    const choices = k.type === "bool" ? [true, false] : k.choices;
    const list = k.type === "list";
    const value = k.is_set ? k.value : k.default;
    const input = node(choices?.length ? "select" : list ? "textarea" : "input");
    input.setAttribute("aria-label", k.key);
    if (choices?.length) {
      for (const v of choices) input.add(new Option(String(v), JSON.stringify(v)));
      input.value = JSON.stringify(value);
    } else if (list) {
      input.value = value.join("\n");
      input.placeholder = "One item per line";
    } else if (k.type === "str") {
      input.type = "text";
      input.maxLength = 200;
      input.value = value;
      input.placeholder = "Empty: Sampo's own choice";
    } else {
      input.required = true;
      input.type = "number";
      input.step = k.type === "int" ? "1" : "any";
      if (k.lo != null) input.min = k.lo;
      if (k.hi != null) input.max = k.hi;
      input.value = value;
    }
    return {input, read: () => choices?.length ? JSON.parse(input.value)
      : list ? (input.value ? input.value.split("\n") : []) : k.type === "str" ? input.value.trim() : input.valueAsNumber};
  }

  const show = change => change.unset ? "No override" : JSON.stringify(change.value);

  async function render(el, ctx) {
    const api = "/api/v1/orgs/" + encodeURIComponent(ctx.org.id) + "/config";
    const {entries, writable, owner} = await ctx.api(api + "/schema");
    if (ctx.signal.aborted) return;
    const bar = node("div", "settings-bar");
    const search = node("input", "settings-search");
    search.type = "search";
    search.placeholder = "Search settings and descriptions";
    search.setAttribute("aria-label", "Search settings");
    const count = node("span");
    const status = node("p", "settings-status");
    status.setAttribute("role", "status");
    if (!writable) status.textContent = "Read only · Editing requires organization write access.";
    bar.append(search, count, button("Refresh", "", ctx.refresh));
    el.append(bar, status);
    const groups = new Map();
    const cards = new Map();

    function review(k, change) {
      const modal = node("dialog", "settings-review");
      modal.setAttribute("aria-label", "Review " + k.key);
      const error = node("p");
      error.setAttribute("role", "alert");
      function close() { modal.close(); modal.remove(); }
      const cancel = button("Cancel", "cancel", close);
      const confirm = button("Save override", "confirm btn-primary", async () => {
        confirm.disabled = cancel.disabled = true;
        try {
          await ctx.api(api, {method: "PUT", body: {key: k.key, expected: k.revision, ...change}});
          close();
          status.textContent = k.key + " saved. Refresh to see the latest values.";
          const data = await ctx.api(api + "/schema");
          if (ctx.signal.aborted) return;
          const fresh = data.entries.find(x => x.key === k.key);
          const card = cards.get(k.key);
          card.replaceWith(makeCard(fresh));
          filter();
          status.textContent = k.key + " saved.";
          cards.get(k.key).querySelector(".review")?.focus();
        } catch (err) {
          if (ctx.signal.aborted) return;
          if (modal.open) {
            error.textContent = err.status === 409 ? "Setting changed or locked. Close and refresh." :
              "Save could not be confirmed. Close and refresh before retrying.";
            cancel.disabled = false;
          }
        }
      });
      if (change.unset) confirm.textContent = "Remove override";
      modal.addEventListener("cancel", e => { if (cancel.disabled) e.preventDefault(); });
      modal.addEventListener("close", () => modal.remove());
      modal.append(node("h2", "", k.key), node("p", "", ctx.org.name + " · Organization override"),
        node("div", "setting-old", "Before · " + show(k.is_set ? k : {unset: true})),
        node("div", "setting-new", "After · " + show(change)), error, confirm, cancel);
      el.append(modal);
      modal.showModal();
      cancel.focus();
    }

    function makeCard(k) {
      const card = node("article", "setting");
      cards.set(k.key, card);
      card.dataset.setting = k.key;
      const info = node("div", "setting-info");
      info.append(node("h3", "", k.key), node("p", "", k.doc));
      card.append(info);
      if (k.restricted) {
        info.append(node("p", "", "Restricted setting"));
        return card;
      }
      const range = [k.lo == null ? "" : "Min " + k.lo, k.hi == null ? "" : "Max " + k.hi].filter(Boolean);
      info.append(node("p", "setting-meta", [...range, "Default " + JSON.stringify(k.default),
        k.is_set ? "Override " + show(k) : "No override"].join(" · ")));
      if (k.pin) info.append(node("strong", "", "Pinned by " + k.pin.by + " · " + k.pin.why));
      if (k.history.length) {
        const log = node("details");
        log.append(node("summary", "", "History (" + k.history.length + ")"));
        for (const h of k.history) log.append(node("p", "", h.at + " · " + h.actor + " · " +
          h.action + ("value" in h ? " " + show(h) : "")));
        info.append(log);
      }
      const mayEdit = writable && (owner || !k.owner);  // the hub refuses anyone else (config.py `_is_owner`)
      if (writable && !mayEdit) info.append(node("p", "setting-meta", "Only an owner of the organization changes this one."));
      if (mayEdit && !k.pin) {
        const controls = node("div", "setting-controls");
        const {input, read} = editor(k);
        controls.append(input, button("Review", "review", () => {
          if (input.reportValidity()) review(k, {value: read()});
        }));
        if (k.is_set) controls.append(button("Reset", "reset", () => review(k, {unset: true})));
        if (k.undo) controls.append(button("Undo", "undo", () => review(k, k.undo)));
        card.append(controls);
      }
      return card;
    }

    for (const k of entries) {
      if (!groups.has(k.area)) {
        const panel = node("section", "panel settings-group");
        const head = node("div", "panel-head");
        head.append(node("h2", "", k.area));
        panel.append(head);
        groups.set(k.area, panel);
        el.append(panel);
      }
      groups.get(k.area).append(makeCard(k));
    }
    function filter() {
      let n = 0;
      const q = search.value.trim().toLowerCase();
      for (const k of entries) {
        const card = cards.get(k.key);
        card.hidden = !(k.area + " " + card.textContent).toLowerCase().includes(q);
        if (!card.hidden) n++;
      }
      for (const panel of groups.values()) panel.hidden = !panel.querySelector(".setting:not([hidden])");
      count.textContent = n + " of " + entries.length;
    }
    search.addEventListener("input", filter);
    filter();
  }

  window.Factory.view("settings", {title: "Settings", order: 80,
    sub: "Organization overrides · Projects may have their own values", render});
})();
