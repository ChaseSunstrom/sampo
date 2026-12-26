/* A structured ask, one named contributor and a human decision. The hub never runs a provider here. */
(() => {
  "use strict";

  function node(tag, text, id) {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (id) el.id = id;
    return el;
  }

  function button(label, id, run) {
    const btn = node("button", label, id);
    btn.type = "button";
    btn.className = "btn";
    btn.addEventListener("click", run);
    return btn;
  }

  function select(label, id, options) {
    const input = node("select", "", id);
    input.setAttribute("aria-label", label);
    for (const [value, name] of options) input.add(new Option(name, value));
    return input;
  }

  function panel(title) {
    const box = node("section");
    box.className = "panel agent-panel";
    box.append(node("h2", title));
    return box;
  }

  const title = id => id.charAt(0).toUpperCase() + id.slice(1);
  const show = change => change.unset ? "No override" : JSON.stringify(change.value);

  async function render(el, ctx) {
    const base = "/api/v1/orgs/" + encodeURIComponent(ctx.org.id);
    const path = base + "/requests";
    const {links, mine} = await ctx.api(path);
    if (ctx.signal.aborted) return;
    const quick = panel("Workspace shortcuts");
    const list = node("div", "", "agent-links");
    list.className = "settings-bar";
    for (const id of links) {
      const link = node("a", title(id));
      link.className = "btn";
      link.href = ctx.href(id);
      list.append(link);
    }
    quick.append(links.length ? list : node("p", "No shortcuts selected for this organization."));
    el.append(quick);
    if (!ctx.scopes.includes("config:write") || !["admin", "owner"].includes(ctx.org.role)) return;
    const box = panel(mine ? "Your request" : "Ask a contributor");
    const status = node("p");
    status.setAttribute("role", "status");
    const controls = node("div");
    controls.className = "setting-controls";
    const refresh = button("Refresh", "agent-refresh", ctx.refresh);
    el.append(box);

    async function send(body) {
      for (const input of box.querySelectorAll("button,select")) input.disabled = true;
      try {
        const session = await ctx.api("/api/v1/me", {bearer: false});
        if (ctx.signal.aborted) return;
        if (session.member.id !== ctx.me.id) throw new Error();
        await ctx.api(path, {method: "POST", body, bearer: false});
        if (!ctx.signal.aborted) ctx.refresh();
      } catch (err) {
        status.textContent = err.status === 409 ? "Request or setting changed. Refresh before continuing."
          : "Could not confirm this action. Refresh and check your session and permissions.";
        refresh.disabled = false;
      }
    }

    const {members} = await ctx.api(base + "/members");
    if (ctx.signal.aborted) return;
    if (!mine) {
      const candidates = members.filter(m => m.id !== ctx.me.id && m.role !== "viewer");
      if (candidates.length) {
        const {entries} = await ctx.api(base + "/config/schema");
        if (ctx.signal.aborted) return;
        const targets = entries.filter(k => !k.pin && ["int", "float", "choice", "bool"].includes(k.type))
          .map(k => [k.key, "Suggest a value for " + k.key]);
        targets.push(["workspace.links", "Organize workspace shortcuts"]);
        const agent = select("Contributor", "ask-member", candidates.map(m => [m.id, m.name]));
        const target = select("Request", "ask-target", targets);
        box.append(node("p", "Choose a member with a scoped agent token. The request stays here until their agent responds."));
        controls.append(agent, target, button("Send request", "ask-agent", () =>
          send({action: "ask", agent: agent.value, key: target.value})));
      } else {
        box.append(node("p", "A separate contributor is required to propose changes."));
      }
    } else {
      const {id, key, phase, review} = mine;
      const name = members.find(m => m.id === mine.agent)?.name || mine.agent;
      box.append(node("p", "You asked " + name + " for a suggestion on " + key + "."));
      if (phase === "waiting") box.append(node("p", "Waiting for a reply. Refresh to check.", "agent-waiting"));
      if (mine.after) {
        const diff = node("div", "", "agent-diff");
        const old = node("p", "Before · " + show(mine.before));
        const next = node("p", "Proposal · " + show(mine.after));
        old.className = "setting-old";
        next.className = "setting-new";
        diff.append(old, next);
        box.append(diff);
      }
      if (phase === "proposed") controls.append(button("Approve and apply", "agent-approve",
        () => send({action: "approve", id, review})));
      if (phase === "applied") {
        box.append(node("p", "Applied. Closing this request ends the option to undo it here."));
        controls.append(button("Undo", "agent-undo", () => send({action: "undo", id, review})));
      }
      if (phase === "undone") box.append(node("p", "Change undone.", "agent-undone"));
      controls.append(button("Close request", "agent-dismiss", () => send({action: "dismiss", id})));
    }
    controls.append(refresh);
    box.append(controls, status);
  }

  window.Factory.view("console", {title: "Agent requests", order: 85,
    sub: "Review proposed organization settings and workspace shortcuts", render});
})();
