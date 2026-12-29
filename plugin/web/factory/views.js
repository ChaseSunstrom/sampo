// Sampo Factory · views (T-10518, c13 of T-6407): sessions, tasks, lanes, trains, costs, deployments and providers.
//
// The view table: each view registers in window.SampoFactory.views as {id, title, order, events, render(ctx)}, and the
// shell (factory.js, c12) reads that table: it routes to a view, empties ctx.el, calls render(ctx) and calls what render
// returns (a cleanup) before the next view. ctx = {el, org, api(method, path, body) -> Promise of the parsed answer
// (rejecting with an Error carrying .status and .code from the hub's error shape), on(type, fn) -> off}. A shell that
// loads after this file finds the table; one that ran before it hears "sampo-factory:views" on document.
// Each view marks ctx.el data-state loading, ready or error. Every route the views call is in PATHS (a shell may
// predefine SampoFactory.PATHS entries to move one). Nothing here writes HTML strings or style attributes: the page runs
// under the hub's strict CSP, and the rules below ride a constructed stylesheet over the live page's colour tokens.
(function () {
"use strict";
const F = window.SampoFactory = window.SampoFactory || {};
const C = window.SampoCharts;
const enc = encodeURIComponent;
const PATHS = F.PATHS = Object.assign({
  org: org => `/api/v1/orgs/${enc(org)}`,
  machines: org => `/api/v1/orgs/${enc(org)}/machines`,
  usage: org => `/api/v1/orgs/${enc(org)}/usage`,
  environments: org => `/api/v1/orgs/${enc(org)}/environments`,
  deployments: org => `/api/v1/orgs/${enc(org)}/deployments`,
  rollback: (org, id) => `/api/v1/orgs/${enc(org)}/deployments/${enc(id)}/rollback`,
  providers: org => `/api/v1/orgs/${enc(org)}/providers`,
  forget: (org, id) => `/api/v1/orgs/${enc(org)}/machines/${enc(id)}/usage`,
  members: org => `/api/v1/orgs/${enc(org)}/members`,
  tokens: org => `/api/v1/orgs/${enc(org)}/tokens`,
  projects: org => `/api/v1/orgs/${enc(org)}/projects`,
  project: (org, id) => `/api/v1/orgs/${enc(org)}/projects/${enc(id)}`,
  repos: (org, id) => `/api/v1/orgs/${enc(org)}/projects/${enc(id)}/repos`,
  repo: (org, id, repo) => `/api/v1/orgs/${enc(org)}/projects/${enc(id)}/repos/${enc(repo)}`,
  projectRole: (org, id, member) => `/api/v1/orgs/${enc(org)}/projects/${enc(id)}/roles/${enc(member)}`,
  teams: org => `/api/v1/orgs/${enc(org)}/teams`,
  team: (org, id) => `/api/v1/orgs/${enc(org)}/teams/${enc(id)}`,
  teamMembers: (org, id) => `/api/v1/orgs/${enc(org)}/teams/${enc(id)}/members`,
  teamMember: (org, id, member) => `/api/v1/orgs/${enc(org)}/teams/${enc(id)}/members/${enc(member)}`,
  orders: org => `/api/v1/orgs/${enc(org)}/orders`,
  order: (org, id) => `/api/v1/orgs/${enc(org)}/machines/${enc(id)}/orders`,
  claims: org => `/api/v1/orgs/${enc(org)}/claims`,
  probe: (org, id) => `/api/v1/orgs/${enc(org)}/providers/${enc(id)}/probe`,
  tree: (org, n) => `/api/v1/orgs/${enc(org)}/tree${n == null ? "" : "/" + enc(n)}`,
  change: (org, kind, id) => `/api/v1/orgs/${enc(org)}/changes/${enc(kind)}/${enc(id)}`,
  panels: org => `/api/v1/orgs/${enc(org)}/panels`,
}, F.PATHS || {});

const KINDS = [["anthropic", "Anthropic", "orange"], ["openai", "OpenAI", "green"], ["openrouter", "OpenRouter", "violet"],
               ["litellm", "LiteLLM", "blue"], ["ollama", "Ollama", "amber"], ["llamacpp", "llama.cpp", "pale"],
               ["vllm", "vLLM", "red"], ["compatible", "Compatible API", "other"]];
const KIND = Object.assign(Object.create(null), Object.fromEntries(KINDS.map(([k, name, tone]) => [k, {name, tone}])));
const LOCAL = new Set(["litellm", "ollama", "llamacpp", "vllm", "compatible"]);  // these need a base URL
const DEPLOY_TONE = { __proto__: null, live: "green", failed: "red", rolled_back: "other", queued: "pale", gating: "amber", building: "blue",
                     deploying: "violet"};
const TRAIN_TONE = { __proto__: null, running: "blue", green: "green", red: "red", landed: "other"};
const TASK_ORDER = ["active", "queued", "blocked", "done_today"];
const TASK_TONE = { __proto__: null, active: "blue", queued: "violet", blocked: "red", done_today: "green"};

// ---- the stylesheet: tokens from the live page (with fallbacks), a container query for phone widths ----
const CSS = `
.fv-project-link{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:15px;align-items:center;
  padding:13px 4px;color:inherit;text-decoration:none;overflow-wrap:anywhere;border-top:1px solid var(--fx-hair)}
.fv-project-link strong{font-weight:580}
.fv-project-link small,.fv-project-link>span:nth-child(2){display:block;color:var(--fx-text-muted);font-size:13px}
.fv-project-link small{margin-top:3px}
.fv-project-link>span.fv-now,.fv-project-link>span:nth-child(3){color:var(--fx-accent)}
.fv-setup summary{cursor:pointer;padding:12px 0;font-weight:550}
.fv-setup p{margin-bottom:16px}
a.fv-project-link:hover{background:var(--hover)}
@media(max-width:700px){
  .fv-project-link{grid-template-columns:minmax(0,1fr) auto;gap:4px}
  .fv-project-link>span:nth-child(2){grid-row:2;grid-column:1}
  .fv-project-link>span:nth-child(3){grid-column:2;grid-row:1/3}
}

.fv{container-type:inline-size;display:block;min-width:0;color:var(--ink);font:400 15px/1.5 var(--fx-font-text,system-ui,sans-serif);
  font-variant-numeric:tabular-nums lining-nums}
.fv *{box-sizing:border-box}
.fv[data-area="tasks"]{--fx-area:var(--fx-area-tasks)}
.fv[data-area="lanes"]{--fx-area:var(--fx-area-lanes)}
.fv[data-area="trains"]{--fx-area:var(--fx-area-trains)}
.fv[data-area="costs"]{--fx-area:var(--fx-area-costs)}
.fv[data-area="deploy"]{--fx-area:var(--fx-area-deploy)}
.fv[data-area="machines"]{--fx-area:var(--fx-area-machines)}
.fv-head{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:10px 18px;margin:0 0 18px}
.fv-sub{margin:4px 0 0;font-size:15px;color:var(--ash)}
.fv-queue-note{margin-bottom:14px}
.fv-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(184px,1fr));gap:12px;margin:0 0 16px}
.fv-kpi{position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:2px 12px;padding:16px 18px;overflow:hidden;
  border:1px solid var(--glass-edge,rgba(255,255,255,.09));border-radius:16px;
  background:radial-gradient(120% 90% at 100% 0%,color-mix(in srgb,var(--tone,var(--fx-area,var(--fx-accent))) 20%,transparent),transparent 62%),var(--glass);
  -webkit-backdrop-filter:blur(var(--fx-blur-1,14px)) saturate(160%);backdrop-filter:blur(var(--fx-blur-1,14px)) saturate(160%);
  box-shadow:inset 0 1px 0 var(--glass-top),var(--shadow);animation:fv-in var(--dur-enter,240ms) var(--ease-enter,ease) backwards;
  transition:transform var(--dur-small,150ms) var(--ease-enter,ease)}
.fv-kpi:hover{transform:translate3d(0,-2px,0)}
.fv-kpi::after{content:"";position:absolute;left:18px;right:18px;top:0;height:2px;border-radius:0 0 2px 2px;
  background:var(--tone,var(--fx-area,var(--fx-accent)));box-shadow:0 0 14px var(--tone,var(--fx-area,var(--fx-accent)))}
.fv-kpi-l{grid-column:1;font-size:13px;font-weight:600;color:var(--muted)}
.fv-kpi-v{grid-column:1;display:block;font:620 34px/1.05 var(--fx-font-display,system-ui,sans-serif);letter-spacing:-.025em;color:var(--ink);
  font-variant-numeric:tabular-nums lining-nums}
.fv-kpi-s{grid-column:1;font-size:13px;color:var(--ash)}
.fv-kpi-ring{grid-column:2;grid-row:1 / span 3;width:54px;height:54px;color:var(--tone,var(--fx-area,var(--fx-accent)))}
.fv-card{margin:0 0 16px;padding:18px 20px;border:1px solid var(--glass-edge,rgba(255,255,255,.09));border-radius:18px;min-width:0;
  background:radial-gradient(120% 60% at 0% 0%,color-mix(in srgb,var(--fx-area,var(--fx-accent)) 8%,transparent),transparent 60%),var(--glass);
  -webkit-backdrop-filter:blur(var(--fx-blur-1,14px)) saturate(160%);backdrop-filter:blur(var(--fx-blur-1,14px)) saturate(160%);
  box-shadow:inset 0 1px 0 var(--glass-top),var(--shadow);animation:fv-in var(--dur-enter,240ms) var(--ease-enter,ease) backwards}
.fv-card-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px;margin:0 0 12px}
.fv-card-t{margin:0;display:flex;align-items:center;gap:8px;font:620 17px/1.3 var(--fx-font-text,system-ui,sans-serif);color:var(--ink)}
.fv-card-s{font-size:13px;color:var(--muted)}
.fv-card.off{border-style:dashed}
.fv-rows{--cols:1fr;margin:0;padding:0;list-style:none}
.fv-row{display:grid;grid-template-columns:var(--cols);gap:14px;align-items:center;padding:11px 4px;border-top:1px solid var(--hair);
  min-width:0;border-radius:10px;animation:fv-in var(--dur-enter,240ms) var(--ease-enter,ease) backwards;animation-delay:calc(var(--i,0) * 28ms);
  transition:background var(--dur-small,150ms)}
.fv-row:first-child{border-top:0}
.fv-row-h{padding-top:0;font-size:13px;font-weight:600;color:var(--muted);animation:none}
.fv-row:not(.fv-row-h):hover{background:color-mix(in srgb,var(--fx-area,var(--fx-accent)) 8%,transparent)}
.fv-c{min-width:0;overflow-wrap:anywhere}
.fv-cl{display:none;margin-right:6px;font-size:13px;color:var(--muted)}
.fv-main{font-weight:620;color:var(--ink)}
.fv-dim{color:var(--ash)}
.fv-mut{color:var(--muted);font-size:14px}
.fv-mono{font-family:var(--fx-font-mono,ui-monospace,monospace);font-size:14px;letter-spacing:-.01em}
.fv-task-seen{display:block;font-weight:400;font-size:13px}
.fv-task-reading{display:flex;gap:10px;align-items:center;justify-content:space-between;min-width:0}
.fv-task-reading svg{display:block;width:100%;height:6px;min-width:0;flex:1;border-radius:3px;background:var(--track,var(--hair));fill:var(--tone)}
.fv-task-reading .fv-mono{text-align:right}
.fv-task-reading .fv-mut{margin-left:auto}
.fv-meter{display:flex;align-items:center;gap:10px;min-width:0}
.fv-meter .ch-meter{flex:1 1 auto;height:8px;border-radius:4px}
.fv-meter span:last-child{flex:none;font-size:13px;font-weight:600;color:var(--ash)}
.fv-pill{--tone:var(--k-other,#B4BDCE);display:inline-flex;align-items:center;gap:6px;max-width:100%;height:26px;padding:0 11px;border-radius:999px;
  font-size:13px;font-weight:600;white-space:nowrap;color:var(--tone);background:color-mix(in srgb,var(--tone) 14%,transparent);
  border:1px solid color-mix(in srgb,var(--tone) 36%,transparent)}
:root[data-scheme="light"] .fv-pill{color:color-mix(in srgb,var(--tone) 62%,#000)}  /* a mid tone on its own tint is under 4.5:1 on paper */
.fv-pill.busy::before,.fv-dot{content:"";width:7px;height:7px;flex:none;border-radius:50%;background:var(--tone)}
.fv-pill.busy::before{animation:fv-pulse var(--dur-beat,2600ms) ease-in-out infinite}
.fv-dot{--tone:var(--k-other,#B4BDCE);position:relative;display:inline-block;margin-right:8px;vertical-align:1px}
.fv-dot.on::after{content:"";position:absolute;inset:0;border-radius:50%;background:var(--tone);animation:fv-ping var(--dur-beat,2600ms) var(--ease-exit,ease) infinite}
.t-blue{--tone:var(--k-blue,#6E9BFF)}.t-green{--tone:var(--k-green,#45E0A0)}.t-red{--tone:var(--k-red,#FF6A4A)}.t-amber{--tone:var(--k-amber,#FFC24D)}
.t-violet{--tone:var(--k-violet,#BC8BFF)}.t-orange{--tone:var(--k-orange,#FF9440)}.t-pale{--tone:var(--k-pale,#E8ECF4)}.t-other{--tone:var(--k-other,#B4BDCE)}
.fv-chips{display:flex;flex-wrap:wrap;gap:6px}
.fv-chip{display:inline-flex;align-items:center;gap:6px;padding:3px 10px;border-radius:999px;font-size:13px;background:var(--hover);
  border:1px solid var(--hair);color:var(--ash)}
button.fv-chip{min-height:28px;font-family:inherit;cursor:pointer}
button.fv-chip:hover{color:var(--red);border-color:color-mix(in srgb,var(--red) 45%,transparent)}
button.fv-chip:focus-visible{outline:2px solid var(--fx-focus,var(--blue));outline-offset:2px}
.fv-grid2{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:16px}
.fv-grid2>.fv-card{margin:0}
.fv[data-fv=costs] .fv-grid2{margin-bottom:16px}
.fv-usage-filter{max-width:100%;width:210px}
.fv[data-fv=costs] .ch-leg li>span{overflow-wrap:anywhere}
.fv[data-fv=costs] .fv-kpi{grid-template-columns:minmax(0,1fr)}
.fv[data-fv=costs] .fv-kpi-v{overflow-wrap:anywhere}
@container (max-width:360px){.fv[data-fv=costs] .fv-kpi{padding:14px 12px}}
.fv-usage-tokens{display:flex;flex-wrap:wrap;gap:0 10px}
.fv-usage-models .fv-c:nth-child(n+3){text-align:right}
@container (max-width:720px){
  .fv-usage-models [data-usage-model]{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) minmax(0,.85fr);gap:6px}
  .fv-usage-models .fv-c:nth-child(-n+2){grid-column:1/-1}
  .fv-usage-models .fv-c:nth-child(n+3){text-align:left}
  .fv-usage-models .fv-c .fv-cl{display:block;margin:0}
}
@container (max-width:980px){.fv-grid2{grid-template-columns:minmax(0,1fr)}}
.fv-row-h .fv-c{white-space:nowrap}
.fv-mach{display:block;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fv-trains{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin:0 0 16px}
.fv-trains>.fv-card{margin:0}
.fv-gates{display:flex;align-items:center;gap:10px;margin:4px 0 12px}
.fv-gates .ch-meter{flex:1 1 auto;height:8px;border-radius:4px}
.fv-gates span{font-size:13px;font-weight:600;color:var(--ash);white-space:nowrap}
.fv-members{display:grid;gap:10px;margin:0;padding:0;list-style:none}
.fv-members li{display:grid;grid-template-columns:auto minmax(0,1fr);gap:2px 10px;align-items:baseline}
.fv-members .fv-mut{grid-column:2}
.fv-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px 14px;align-items:end}
.fv-f{display:grid;gap:6px;min-width:0;font-size:13px;font-weight:600;color:var(--muted)}
.fv-f input,.fv-f select{width:100%;min-width:0;height:42px;padding:0 12px;border-radius:12px;border:1px solid var(--rule);
  background:var(--fx-solid-1,var(--plate));color:var(--ink);font:400 15px var(--fx-font-text,system-ui,sans-serif);
  transition:border-color var(--dur-small,150ms),box-shadow var(--dur-small,150ms)}
.fv-f input:focus-visible,.fv-f select:focus-visible{outline:none;border-color:var(--fx-focus,var(--blue));
  box-shadow:0 0 0 3px color-mix(in srgb,var(--fx-focus,var(--blue)) 30%,transparent)}
.fv-rows select{max-width:100%;height:34px;padding:0 8px;border-radius:10px;border:1px solid var(--rule);background:var(--fx-solid-1,var(--plate));color:var(--ink);font:inherit}
.fv-f input::placeholder{color:var(--muted);opacity:.8}
.fv-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:42px;padding:0 18px;border-radius:12px;cursor:pointer;
  border:1px solid transparent;background:var(--fx-accent);color:var(--on-accent);font:600 15px var(--fx-font-text,system-ui,sans-serif);
  box-shadow:inset 0 1px 0 var(--glass-top),0 10px 24px -10px color-mix(in srgb,var(--fx-accent) 60%,transparent);
  transition:filter var(--dur-tap,90ms),transform var(--dur-tap,90ms) var(--ease-enter,ease),opacity var(--dur-small,150ms)}
.fv-btn:hover{filter:brightness(1.06);transform:translate3d(0,-1px,0)}
.fv-btn:active{transform:translate3d(0,1px,0)}
.fv-btn:focus-visible{outline:2px solid var(--fx-focus,var(--blue));outline-offset:2px}
.fv-btn[disabled]{opacity:.55;cursor:progress;transform:none}
.fv-btn.ghost{background:var(--glass);color:var(--ink);border-color:var(--glass-edge);box-shadow:inset 0 1px 0 var(--glass-top)}
.fv-btn.small{height:34px;padding:0 14px;font-size:14px}
.fv-confirm{margin:auto;width:min(420px,92vw);color:var(--ink);background:var(--night,var(--glass))}
.fv-confirm::backdrop{background:color-mix(in srgb,var(--ink) 25%,transparent);backdrop-filter:blur(6px)}
.fv-confirm>*+*{margin-top:14px}
.fv-confirm .fv-acts{justify-content:flex-end}
.fv-btn.warn{background:transparent;color:var(--red);border-color:color-mix(in srgb,var(--red) 45%,transparent);box-shadow:none}
.fv-note{margin:12px 0 0;min-height:1px;font-size:14px;color:var(--green)}
.fv-note:empty,.fv-alert:empty{display:none}
.fv-alert{margin:12px 0 0;padding:10px 14px;border-radius:12px;font-size:14px;color:var(--red);
  background:color-mix(in srgb,var(--red) 11%,transparent);border:1px solid color-mix(in srgb,var(--red) 32%,transparent)}
.fv-panels{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:14px;align-items:start}
.fv-panel{display:block;width:100%;height:auto;border-radius:10px}
.fv-empty{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center;gap:4px 14px;padding:18px 4px;color:var(--ash)}
.fv-empty::before{content:"";grid-row:1 / span 2;width:40px;height:40px;border-radius:50%;border:1.5px dashed var(--fx-area,var(--fx-accent));
  opacity:.8;animation:fv-spin 24s linear infinite}
.fv-empty strong{font-size:16px;font-weight:620;color:var(--ink)}
.fv-empty span{grid-column:2;font-size:14px}
.fv-loading{display:grid;gap:12px}
.fv-skel{position:relative;height:52px;border-radius:14px;overflow:hidden;background:var(--track)}
.fv-skel::after{content:"";position:absolute;inset:0;transform:translateX(-100%);
  background:linear-gradient(100deg,transparent 30%,color-mix(in srgb,var(--fx-text) 12%,transparent) 50%,transparent 70%);
  animation:fv-shimmer var(--fx-duration-shimmer,1400ms) var(--ease-move,ease) infinite}
.fv-log{margin-top:8px}
.fv-log summary{cursor:pointer;font-size:13px;color:var(--muted)}
.fv-log pre{margin:6px 0 0;padding:10px 12px;max-height:180px;overflow:auto;border-radius:12px;background:var(--fx-solid-1,var(--night-2));
  font:13px/1.55 var(--fx-font-mono,ui-monospace,monospace);color:var(--ash);white-space:pre-wrap;overflow-wrap:anywhere}
.fv-acts{display:flex;flex-wrap:wrap;gap:6px;justify-content:flex-end}
.fv[data-fv="pipeline"] .ch-rows li{align-items:center}
.fv[data-fv="pipeline"] .ch-rows li+li{padding-top:6px;border-top:1px solid var(--hair)}
.fv[data-fv="pipeline"] .ch-rows .fv-acts{margin-left:auto}
.fv-probe{font-size:13px}
.fv-probe.ok{color:var(--green)}.fv-probe.bad{color:var(--red)}
.fv-share{display:block;height:6px;margin-top:6px;border-radius:3px;background:var(--track);overflow:hidden}
.fv-share>span{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,var(--fx-area,var(--fx-accent)),color-mix(in srgb,var(--fx-area,var(--fx-accent)) 55%,transparent))}
@keyframes fv-in{from{opacity:0;transform:translate3d(0,6px,0)}}
@keyframes fv-pulse{50%{opacity:.35;transform:scale(.7)}}
@keyframes fv-ping{from{transform:scale(1);opacity:.6}to{transform:scale(3);opacity:0}}
@keyframes fv-shimmer{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
@keyframes fv-spin{to{transform:rotate(360deg)}}
@container (max-width:720px){
  .fv-grid2{grid-template-columns:minmax(0,1fr)}
  .fv-row{display:flex;flex-wrap:wrap;gap:4px 14px;padding:12px 4px}
  .fv-row-h{display:none}
  .fv-c.fv-task-cell{flex:1 1 100%;display:grid;align-items:center;grid-template-columns:92px minmax(0,1fr);padding:3px 0}
  .fv-c{flex:0 1 auto}
  .fv-c.wide{flex:1 1 100%}
  .fv-cl{display:inline;white-space:nowrap}
  .fv-c:has(>.fv-acts){flex:1 0 auto}
  .fv-meter{flex:1 1 140px}
  .fv-trains{grid-template-columns:minmax(0,1fr)}
  .fv-f input,.fv-f select,.fv-rows select{font-size:16px;height:44px}
  .fv-btn{height:44px}
  .fv-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
  .fv-kpis>:last-child:nth-child(odd){grid-column:1/-1}
  .fv-c:has(>.fv-meter){display:flex;align-items:center;flex:1 1 170px}
  .fv-kpi-v{font-size:28px}
}
.wt{display:grid;gap:12px;min-width:0}
.wt-bar{display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center;min-width:0}
.wt-ctl{display:flex;flex-wrap:wrap;align-items:center;gap:8px;min-width:0;max-width:100%}
.wt-ctl label{font-size:13px;font-weight:600;color:var(--muted)}
.wt-ctl-scrub{flex:1 1 320px}
.wt-range{flex:1 1 120px;min-width:0;width:100px;max-width:340px;accent-color:var(--fx-accent)}
.wt-ctl-scrub .wt-range{max-width:none}
.wt-where{flex:1 1 auto;min-width:0;overflow-wrap:anywhere;font-size:13px;color:var(--ash);font-variant-numeric:tabular-nums}
.wt-stage{overflow:auto;max-height:min(70vh,760px);border:1px solid var(--hair);border-radius:16px;background:color-mix(in srgb,var(--fx-text) 3%,transparent);scrollbar-gutter:stable}
.wt-stage:focus-visible{outline:2px solid var(--fx-focus,var(--blue));outline-offset:2px}
.wt-svg{display:block}
.wt-e{fill:none;stroke:var(--sc,var(--k-other,#B4BDCE));stroke-width:1.5;stroke-opacity:.5;transition:stroke var(--dur-small,150ms)}
.wt-pulse{fill:var(--sc,var(--k-other,#B4BDCE))}
.wt-n circle{fill:color-mix(in srgb,var(--sc,var(--k-other,#B4BDCE)) 28%,var(--fx-solid-1,transparent));stroke:var(--sc,var(--k-other,#B4BDCE));stroke-width:2;transition:fill var(--dur-small,150ms),stroke var(--dur-small,150ms)}
.wt-n text{fill:var(--ink);font:500 12px/1 var(--fx-font-mono,ui-monospace,monospace);paint-order:stroke;stroke:var(--fx-solid-1,transparent);stroke-width:3px}
.wt-n[data-kind=request] text,.wt-n[data-kind=trunk] text{font-weight:700;font-size:13px}
.wt-n:hover circle{stroke-width:3}
.wt-note{margin:0;overflow-wrap:anywhere}
.ch{display:grid;grid-template-columns:minmax(220px,300px) minmax(0,1fr);gap:16px;align-items:start}
.ch-list{margin:0;padding:0;list-style:none;display:grid;gap:2px;max-height:min(70vh,760px);overflow:auto}
.ch-list a{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px;align-items:center;padding:6px 8px;border-radius:10px;
  color:var(--ink);text-decoration:none;font-size:14px}
.ch-list a:hover{background:var(--hover)}
.ch-list a[aria-current=page]{background:color-mix(in srgb,var(--fx-accent) 16%,transparent)}
.ch-list a:focus-visible,.ch-crumbs a:focus-visible,.ch-go:focus-visible{outline:2px solid var(--fx-focus,var(--blue));outline-offset:2px}
.ch-list .ch-d1{padding-left:20px}.ch-list .ch-d2{padding-left:34px}.ch-list .ch-d3{padding-left:48px}
.ch-k{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ash);min-width:44px}
.ch-name{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-family:var(--fx-font-mono,ui-monospace,monospace)}
.ch-crumbs{display:flex;flex-wrap:wrap;gap:4px 8px;margin:0 0 6px;font-size:13px;color:var(--ash)}
.ch-crumbs a{color:var(--ash)}
.ch-title{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 12px}
.ch-title h3{margin:0;font:600 20px/1.25 var(--fx-font-mono,ui-monospace,monospace);overflow-wrap:anywhere}
.ch-go{color:var(--fx-accent);text-decoration:none}
.ch-go:hover{text-decoration:underline}
.ch-rows{display:grid;gap:6px;margin:0;padding:0;list-style:none}
.ch-rows li{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;min-width:0}
.ch-rows li>*{min-width:0;overflow-wrap:anywhere}
.ch-sec{margin:16px 0 0}
.ch-sec h4{margin:0 0 6px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--ash)}
.ch-mode{display:inline-flex;gap:6px}
.ch-mode button[aria-pressed=true]{background:color-mix(in srgb,var(--fx-accent) 22%,transparent);border-color:var(--fx-accent)}
.ch-file{margin:10px 0 0;border:1px solid var(--hair);border-radius:12px;overflow:hidden}
.ch-file>summary{display:flex;flex-wrap:wrap;gap:4px 12px;padding:8px 12px;cursor:pointer;background:var(--hover);font:500 13px/1.4 var(--fx-font-mono,ui-monospace,monospace);overflow-wrap:anywhere}
.ch-add{color:var(--k-green,#45E0A0)}.ch-del{color:var(--k-red,#FF6A4A)}
.ch-code{overflow:auto;font:400 13px/1.5 var(--fx-font-mono,ui-monospace,monospace)}
.ch-line{display:grid;grid-template-columns:3.4em 3.4em minmax(0,1fr);white-space:pre;min-width:max-content}
.ch-line>span{padding:0 8px}
.ch-line>.ch-n{text-align:right;color:var(--ash);user-select:none;opacity:.8}
.ch-line.add{background:color-mix(in srgb,var(--k-green,#45E0A0) 16%,transparent)}
.ch-line.del{background:color-mix(in srgb,var(--k-red,#FF6A4A) 16%,transparent)}
.ch-line.hunk{background:var(--hover);color:var(--ash)}
.ch-split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.ch-split .ch-half{display:grid;grid-template-columns:3.4em minmax(0,1fr);white-space:pre-wrap;overflow-wrap:anywhere;min-width:0;overflow:hidden}
.ch-split .ch-half:nth-child(odd){border-right:1px solid var(--hair)}
.ch-half.add{background:color-mix(in srgb,var(--k-green,#45E0A0) 16%,transparent)}
.ch-half.del{background:color-mix(in srgb,var(--k-red,#FF6A4A) 16%,transparent)}
.ch-half.hunk{background:var(--hover);color:var(--ash);grid-column:span 2}
.ch-half>span{padding:0 8px}
.ch-half>.ch-n{text-align:right;color:var(--ash);user-select:none;opacity:.8}
.tk-c{color:var(--ash);font-style:italic}.tk-s{color:var(--k-green,#45E0A0)}.tk-n{color:var(--k-amber,#FFC24D)}.tk-k{color:var(--k-violet,#BC8BFF)}
@container (max-width:820px){.ch{grid-template-columns:minmax(0,1fr)}.ch-list{max-height:260px}.ch[data-sel]>[data-detail]{order:-1}}
@media (prefers-reduced-motion:reduce){.fv *,.fv *::before,.fv *::after{animation:none!important;transition:none!important}}
`;
const adopt = () => C.sheet(CSS);

// ---- small helpers ----
function h(tag, props, ...kids) {  // an element: props are attributes (class, text, data-*, aria-*, role, type…), never style or on*
  const e = document.createElement(tag);
  for (const k in props || {}) {
    const v = props[k];
    if (v == null || v === false) continue;
    if (k === "text") e.textContent = String(v);
    else if (k === "class") e.className = v;
    else if (/^(style|on)/i.test(k)) throw new Error("views: no " + k + " attribute under the CSP");
    else e.setAttribute(k, v === true ? "" : String(v));
  }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c instanceof Node ? c : document.createTextNode(String(c)));
  return e;
}
const fin = C.fin;
const money = v => (fin(v) ? v : 0).toLocaleString("en-US", {style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: 2});
const compact = v => fin(v) ? new Intl.NumberFormat("en-US", {notation: "compact", maximumFractionDigits: 1}).format(v) : "—";
const plural = (n, one, many) => `${n} ${n === 1 ? one : (many || one + "s")}`;
const human = s => String(s).replace(/_/g, " ");
function secs(t) {  // epoch seconds or ms, or an ISO time, as epoch seconds; NaN when unreadable
  if (fin(t)) return t > 1e12 ? t / 1000 : t;
  const v = Date.parse(t);
  return isNaN(v) ? NaN : v / 1000;
}
function ago(t) {
  const s = Date.now() / 1000 - secs(t);
  if (!isFinite(s)) return "—";
  if (s < 10) return "just now";
  if (s < 86400) return duration(s) + " ago";
  return Math.round(s / 86400) + " d ago";
}
function span(t) {  // a running time: "20 min", "1 h 30 min"
  const s = Date.now() / 1000 - secs(t);
  return isFinite(s) ? duration(s) : "—";
}
function duration(s) {
  if (s < 59.5) return Math.max(0, Math.round(s)) + " s";
  const minutes = Math.round(s / 60);
  if (minutes < 60) return minutes + " min";
  const hh = Math.floor(minutes / 60), mm = minutes % 60;
  return hh + " h" + (mm ? " " + mm + " min" : "");
}
function model(m) {  // "claude-opus-5-5" -> "Opus 5.5"; anything else as given
  if (!m) return "—";
  const x = /^claude-([a-z]+)-(\d+)-(\d+)/.exec(m);
  return x ? x[1][0].toUpperCase() + x[1].slice(1) + " " + x[2] + "." + x[3] : (/^claude-([a-z]+)-(\d+)$/.test(m) ? m.replace(/^claude-([a-z]+)-(\d+)$/, (_, f, v) => f[0].toUpperCase() + f.slice(1) + " " + v) : String(m));
}
const pill = (label, tone, busy) => h("span", {class: `fv-pill t-${tone || "other"}${busy ? " busy" : ""}`, text: label});
const dot = (tone, on) => h("span", {class: `fv-dot t-${tone}${on ? " on" : ""}`, "aria-hidden": "true"});
// A stat tile: its label, its figure (Inter, tabular), what it means in a line; with share (0..1) a ring of that share.
function kpi(label, value, sub, tone, count, share) {
  const ring = typeof share === "number" && C.fin(share) ? C.ring(share, 1, label) : null;
  if (ring) ring.classList.add("fv-kpi-ring");
  // a whole-number figure rolls up to its value once the view is painted (the shell calls fx.counter on data-fx-roll)
  const roll = /^\d+$/.test(value) ? {"data-fx-roll": value, "data-fx-at": "0"} : {};
  return h("div", {class: "fv-kpi fx-panel t-" + (tone || "blue")},
    h("span", {class: "fv-kpi-l", text: label}),
    h("strong", {class: "fv-kpi-v", text: value, "data-count": count || null, ...roll}),
    sub ? h("span", {class: "fv-kpi-s", text: sub}) : null,
    ring);
}
function card(title, sub, ...kids) {
  return h("section", {class: "fv-card fx-panel"}, h("div", {class: "fv-card-h"}, h("h3", {class: "fv-card-t", text: title}),
    sub ? h("span", {class: "fv-card-s", text: sub}) : null), ...kids);
}
function empty(title, line) {
  return h("div", {class: "fv-empty", "data-empty": ""}, h("strong", {text: title}), line ? h("span", {text: line}) : null);
}
function meterCell(value, max, name, tone, label) {
  return h("div", {class: "fv-meter"}, C.meter(value, max, name, tone), h("span", {text: label}));
}
// A list as a table on a wide screen and as cards on a phone: cols [{label, width, cls}], each row an array of cells.
function rows(cols, list, attr) {
  const ul = h("ul", {class: "fv-rows"});
  ul.style.setProperty("--cols", cols.map(c => c.width || "1fr").join(" "));
  ul.append(h("li", {class: "fv-row fv-row-h", "aria-hidden": "true"}, cols.map(c => h("div", {class: "fv-c", text: c.label}))));
  list.forEach((r, i) => {
    const li = h("li", {class: "fv-row", ...attr(r.item)});
    li.style.setProperty("--i", String(Math.min(i, 14)));
    r.cells.forEach((cell, j) => li.append(h("div", {class: "fv-c " + (cols[j].cls || "")},
      cols[j].tag ? h("span", {class: "fv-cl", text: cols[j].label}) : null, cell)));
    ul.append(li);
  });
  return ul;
}

// ---- the view frame: loading, ready, error with a retry, late answers dropped, events re-read at most once a gap ----
// gap (ms): the least time between event re-reads. Ten machines report every 15 s each: a view of their reports re-reads
// once a gap, not once a report; a re-read already due takes the events that come before it.
function view(id, title, order, events, load, draw, gap) {
  const wait = gap != null ? gap : (GAPS[id] || 0);
  return {id, title, order, events, gap: wait, render(ctx) {
    adopt();
    const el = ctx.el, api = ctx.api || fetchApi, on = ctx.on || (() => () => {}), org = ctx.org;
    const life = {alive: true, stops: [], ends: [], seq: 0};
    const root = h("div", {class: "fv", "data-fv": id, "data-area": AREA[id] || null});  // not a class: "fv-trains" is the trains grid
    const head = h("header", {class: "fv-head"});
    const sub = h("p", {class: "fv-sub"});
    const body = h("div", {class: "fv-body"});
    const again = h("button", {class: "fv-btn ghost small", type: "button", text: "Refresh"});
    const cut = h("p", {class: "fv-sub", "data-cut": "", hidden: ""});  // said when a view draws a list of machines that is not whole
    head.append(h("div", {}, sub, cut), again);  // the page heading (#title) names the view; this line is the count
    root.append(head, body);
    el.replaceChildren(root);
    const stopCharts = () => { life.stops.splice(0).forEach(f => { try { f(); } catch (e) { /* a chart already gone */ } }); };
    const self = {org, api, scopes: ctx.scopes || [], life, sub, memo: {}, refresh: () => fetchAll(false), keep: f => life.stops.push(f),
                  end: f => life.ends.push(f)};  // keep: until the next draw; end: until the view is left
    let timer = 0, loading = false, due = false;
    const shownOnce = () => [body.querySelector("[data-once]")].filter(x => x && x.firstChild);  // a token shown its one time outlives a failed read and the next try
    function fetchAll(first) {
      if (!life.alive) return;
      clearTimeout(timer); timer = 0;  // a manual read also covers any queued events
      if (loading && (id === "tree" || id === "changes")) {
        due = true;  // a slow read must get to paint before the next one starts
        return;
      }
      loading = true; due = false;
      const n = ++life.seq;
      life.last = Date.now();
      if (first) {
        el.dataset.state = "loading";
        const once = shownOnce();
        body.replaceChildren(h("div", {class: "fv-loading", "aria-busy": "true", "aria-label": "Loading " + title},
          h("div", {class: "fv-skel"}), h("div", {class: "fv-skel"}), h("div", {class: "fv-skel"})), ...once);
      }
      again.disabled = true;
      return Promise.resolve().then(() => life.alive && load(api, org)).then(data => {
        if (!life.alive || n !== life.seq) return;
        stopCharts();
        sync(body, [].concat(draw(data, self)).filter(Boolean));
        const reports = id === "projects" ? data.reports : load === machines || id === "pipeline" ? data : null;
        ctx.reports?.(reports);
        cut.textContent = F.cutNote(reports || data);
        cut.hidden = !cut.textContent;
        el.dataset.state = "ready";
      }).catch(err => {  // a reply that can't be drawn is said like one that did not come: neither may look like news still on its way
        if (!life.alive || n !== life.seq) return;
        ctx.reports?.(null);
        console.warn("factory view " + id + ": " + (err && err.message || err));
        stopCharts();
        const retry = h("button", {class: "fv-btn ghost", type: "button", "data-retry": "", text: "Try again"});
        retry.addEventListener("click", () => fetchAll(true));
        const once = shownOnce();
        life.kept = life.kept || !!(once.length || body.querySelector("form[data-form]"));
        body.replaceChildren(h("div", {class: "fv-card"},
          h("p", {class: "fv-alert", role: "alert", text: `Could not show ${title.toLowerCase()}: ${err && err.message || err}`}), retry), ...once);
        el.dataset.state = "error";
      }).finally(() => {
        if (!life.alive || n !== life.seq) return;
        loading = false;
        again.disabled = false;
        if (due) fetchAll(false);
      });
    }
    again.addEventListener("click", () => fetchAll(false));
    const offs = events.map(t => on(t, () => {
      if (!life.alive || timer || due) return;
      timer = setTimeout(() => fetchAll(false), Math.max(250, wait - (Date.now() - life.last)));
    }));
    fetchAll(true);
    const stop = () => {
      life.alive = false;
      clearTimeout(timer);
      offs.forEach(off => typeof off === "function" && off());
      stopCharts();
      life.ends.splice(0).forEach(f => { try { f(); } catch (e) { /* already gone */ } });
    };
    // [data-once]: where a token is shown its one time; kept: an error took the place of one, or of a form with what was typed
    stop.reread = () => (life.kept || !!root.querySelector("form[data-form], [data-once]")) && (fetchAll(false), true);
    return stop;
  }};
}

// Put kids in parent in order without moving a node that stays: a kept form keeps its focus and what is typed in it.
function sync(parent, kids) {
  const keep = new Set(kids);
  for (const c of [...parent.childNodes]) if (!keep.has(c)) c.remove();
  kids.forEach((k, i) => { if (parent.childNodes[i] !== k) parent.insertBefore(k, parent.childNodes[i] || null); });
}

function fetchApi(method, path, body) {  // the shell's api when it gives none: same origin, the session cookie, a timeout
  const opt = {method, credentials: "same-origin", headers: {"Accept": "application/json"}};
  if (body != null) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
  if (typeof AbortSignal !== "undefined" && AbortSignal.timeout) opt.signal = AbortSignal.timeout(15000);
  return fetch(path, opt).then(r => r.text().then(t => {
    let j = {}, json = true;
    if (t) { try { j = JSON.parse(t); } catch (e) { json = false; } }  // an empty answer (204) is fine; a page is not
    if (r.ok) {
      if (!json) throw new Error("the hub answered without JSON (HTTP " + r.status + "): the session may have expired");
      return j;
    }
    const failure = (j && j.error) || {};
    const e = new Error(failure.message || "HTTP " + r.status);
    e.status = r.status; e.code = failure.code;
    throw e;
  }));
}
const list = (j, k) => Array.isArray(j) ? j : (j && Array.isArray(j[k]) ? j[k] : []);
// A report's list fields are read as lists whatever the hub sent: one machine's bad field must not throw the whole view.
// The hub answers a page of machines at a time; `next` asks for the rest.
// One that enrolls again under a new name meanwhile comes twice: its later row stands. The list ends at MACHINES_MOST rows, and is
// then marked `cut`, which cutNote puts in words.
F.MACHINES_MOST = 5000;
F.everyMachine = async (get, path) => {
  const byId = new Map();
  let next = "", read = 0;
  do {
    const j = await get(path + (next && "?after=" + enc(next))), page = list(j, "machines");
    for (const m of page) {
      const id = m && typeof m.id === "string" ? m.id : Symbol("no id");
      byId.delete(id);
      byId.set(id, m);
    }
    read += page.length;
    next = page.length && typeof j.next === "string" ? j.next : "";
  } while (next && read < F.MACHINES_MOST);
  return Object.assign([...byId.values()], next ? {cut: true} : null);
};
F.cutNote = ms => Array.isArray(ms) && ms.cut ? `Only the first ${ms.length.toLocaleString("en-US")} machines are read: the list is cut there.` : "";
const machines = (api, org) => F.everyMachine(path => api("GET", path), PATHS.machines(org)).then(ms => Object.assign(ms.map(m =>
  Object.assign({}, m, {sessions: list(m, "sessions"), lanes: list(m, "lanes")})), {cut: ms.cut}));
// A machine's rows as this page draws them: objects alone, and their text as text. The hub keeps only such rows (report.py); this
// is what holds a view up when one of them is not.
const rowsOf = (m, k) => (Array.isArray(m && m[k]) ? m[k] : []).filter(r => r && typeof r === "object" && !Array.isArray(r))
  .map(r => { const o = {}; for (const f of Object.keys(r)) o[f] = PARTS.has(f) ? partOf(r[f]) : plain(r[f]); return o; });
const PARTS = new Set(["train", "gates"]);  // the fields of a row that hold an object: a lane's train, a train's gates
const plain = v => ["string", "number", "boolean"].includes(typeof v) ? v : null;
const partOf = v => v && typeof v === "object" && !Array.isArray(v)
  ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, k === "gates" ? partOf(x) : plain(x)])) : null;
// The first rows of a long list and the button for the next ones: a full fleet has 150,000 sessions, and each is a dozen nodes.
const PAGE = 100;
function paged(v, key, all, redraw = v.refresh) {
  const cap = Math.min(all.length, v.memo[key] || PAGE), left = all.length - cap;
  const more = left ? h("button", {class: "fv-btn ghost", type: "button", "data-more": "", text: `Show ${Math.min(PAGE, left)} more`}) : null;
  if (more) more.addEventListener("click", () => { v.memo[key] = cap + PAGE; redraw(); });
  return {rows: all.slice(0, cap), more, note: left ? ` · showing ${cap} of ${all.length}` : ""};
}
const FOLD = 8, FOLD_PROJECTS = 20;  // the bars a chart keeps apart; the rest are one, called "other"
const presence = m => m.state === "online" ? ["online", "green", true] : [m.state ? human(m.state) : "never reported", "other", false];
const MACHINE_EVENTS = ["machine.online", "machine.offline", "machine.report"];
const MACHINE_GAP = 3000, USAGE_GAP = 10000;  // a report comes every 15 s from each machine
const GAPS = {projects: MACHINE_GAP, pipeline: MACHINE_GAP, sessions: MACHINE_GAP, tasks: MACHINE_GAP, lanes: MACHINE_GAP, trains: MACHINE_GAP, costs: USAGE_GAP};

// ---- sessions: every live session, by machine ----
// Each view's area: its accent everywhere in the view (a stat tile's ring, a row's tint, the bars): design-system tokens.
const AREA = {pipeline: "lanes", sessions: "lanes", tasks: "tasks", lanes: "lanes", trains: "trains", claims: "tasks", costs: "costs", deployments: "deploy"};
const sessions = view("sessions", "Sessions", 10, MACHINE_EVENTS, machines, (ms, v) => {
  const byMachine = new Map(ms.map(m => [m, rowsOf(m, "sessions").sort((a, b) => secs(b.seen) - secs(a.seen)).map(s => ({s, m}))]));
  const all = [...byMachine.values()].flat(), page = paged(v, "sessions", all), drawn = new Set(page.rows);
  const online = ms.filter(isOnline).length;
  v.sub.textContent = `${plural(all.length, "session")} on ${plural(ms.length, "machine")}, ${online} online`;
  if (!ms.length) return empty("No machine has reported yet", "A machine shows up here once its agent enrolls with a token and sends a report.");
  const live = all.filter(x => isOnline(x.m));
  const ctx = live.map(x => x.s.context_pct).filter(fin);
  const out = [h("div", {class: "fv-kpis"},
    kpi("Live sessions", String(live.length),
      `across ${plural(new Set(live.filter(x => x.s.project).map(x => x.s.project)).size, "project")}`, "blue"),
    kpi("Machines online", `${online}/${ms.length}`, ms.length > online ? plural(ms.length - online, "machine") + " silent" : "all reporting", online === ms.length ? "green" : "amber", null, online / ms.length),
    kpi("Busiest context", ctx.length ? ctx.reduce((a, b) => Math.max(a, b)) + "%" : "—", ctx.length ? "of the window, the fullest session" : "no session reports it", ctx.some(c => c >= 80) ? "orange" : "violet", null, ctx.length ? ctx.reduce((a, b) => Math.max(a, b)) / 100 : undefined))];
  const cols = [{label: "Session", width: "minmax(0,1.1fr)", cls: "wide"}, {label: "Project", width: "minmax(0,.9fr)", tag: 1},
                {label: "Task", width: "minmax(0,.8fr)", tag: 1}, {label: "Model", width: "minmax(0,.8fr)", tag: 1},
                {label: "Context", width: "minmax(0,1.1fr)", cls: "wide", tag: 1}, {label: "Seen", width: "minmax(0,.7fr)", tag: 1}];
  for (const m of ms) {
    const [word, tone, on] = presence(m), its = byMachine.get(m), mine = its.filter(x => drawn.has(x)).map(x => x.s);
    const c = card(m.name || m.id, `${word} · last report ${ago(m.last_report_at || m.last_seen)}`);
    c.dataset.machine = m.id;
    c.querySelector(".fv-card-t").prepend(dot(tone, on));
    if (m.state !== "online") c.classList.add("off");
    c.append(mine.length ? rows(cols, mine.map(s => ({item: s, cells: [
      h("span", {class: "fv-mono fv-main", text: s.id}),
      typeof s.project === "string" && s.project ? h("a", {class:"ch-go", href:projectHref(v.org, s.project), title:s.project, text:projectLabel(s.project)}) : "—",
      h("span", {class: "fv-mono", text: s.task || "—"}),
      h("span", {class: "fv-dim", text: model(s.model)}),
      fin(s.context_pct) ? meterCell(s.context_pct, 100, `Context of ${s.id}`, s.context_pct >= 80 ? "orange" : "blue", s.context_pct + "%")
                         : h("span", {class: "fv-mut", text: "—"}),
      h("span", {class: "fv-mut", text: ago(s.seen)})]})), s => ({"data-session": s.id}))
      : h("p", {class: "fv-mut", text: its.length ? plural(its.length, "session") + " further down the list" : m.state === "online" ? "No live sessions on this machine." : "No sessions: the machine is " + word + "."}));
    out.push(c);
  }
  return [...out, page.more];
});

// The organization's project registry controls access and repositories. It can be
// empty while the agents report substantial work. Index only the project keys
// already present in the org's reports. Never infer an omitted session project.
const projectLabel = key => key.replace(/-[0-9a-f]{6}$/, "") || key;
const projectHref = (org, key) => `#/orgs/${enc(org)}/tasks?project=${enc(key)}`;
const fromQuery = key => new URLSearchParams(location.hash.split("?")[1]).get(key);
const isOnline = m => m.online === true || (m.online == null && m.state === "online");
function reportedProjects(ms) {
  const map = new Map();
  for (const m of ms) {
    const online = isOnline(m);
    function add(kind, item) {
      const key = typeof item?.project === "string" && item.project.trim();
      if (!key) return;
      if (!map.has(key)) map.set(key, {key, sessions:[], focus:[], lanes:[], queue:[], jobs:[], bigs:[], latest:0, online:false});
      const p = map.get(key);
      p.online ||= online;
      const at = secs(item.seen || item.started || item.since) || 0;
      if (online) p.latest = Math.max(p.latest, at);
      p[kind].push({item, machine:m.name || m.id, online, at});
    }
    add("focus", m.focus);
    for (const kind of ["sessions", "lanes", "queue", "jobs", "bigs"]) {
      if (Array.isArray(m[kind])) for (const item of m[kind]) add(kind, item);
    }
  }
  const projects = [...map.values()];
  const labels = new Set(), duplicates = new Set();
  for (const p of projects) {
    p.label = projectLabel(p.key);
    if (labels.has(p.label)) duplicates.add(p.label);
    labels.add(p.label);
  }
  for (const p of projects) {
    if (duplicates.has(p.label)) p.label = p.key;
    p.live = p.sessions.filter(x => x.online).length;
    p.current = p.focus.find(x => x.online)?.item;
    p.running = p.jobs.filter(x => x.online).length;
  }
  return projects.sort((a,b) => b.live - a.live || !!b.current - !!a.current || b.running - a.running ||
    b.online - a.online || b.latest - a.latest || a.key.localeCompare(b.key));
}
// Search only the reports already loaded by the active view. Build the project
// index on the first query and discard it on a refresh or a change of view.
function reportSearch(org, machines) {
  let projects;
  return collect => {
    projects ||= reportedProjects(machines);
    for (const p of projects) {
      collect({title:p.label, key:p.key, detail:"Project", href:projectHref(org, p.key)});
      for (const {item:f} of p.focus) {
        if (!f.id || p.lanes.some(x => x.item.task === f.id)) continue;
        collect({title:[f.id, f.title].join("  "), detail:p.label + " · In focus", href:projectHref(org, p.key)});
      }
    }
    for (const m of machines) {
      for (const view of ["queue", "lanes"]) {
        if (!Array.isArray(m[view])) continue;
        for (const row of m[view]) {
          const task = view === "lanes" ? row?.task : row?.id;
          if (typeof task !== "string" || !task) continue;
          const key = typeof row.project === "string" ? row.project : "";
          collect({title:[task, row.title].join("  "), key:[key, row.model, row.why].join(" "),
            detail:[projectLabel(key), view === "queue" ? "Queue" : row.stage, m.name].filter(Boolean).join(" · "),
            href:reportHref(org, view, task, key)});
        }
      }
      const f = m.focus;
      if (f?.id && !f.project) collect({title:[f.id, f.title].join("  "), detail:"In focus", href:changeHref(org, "task", f.id)});
    }
  };
}
function projectIndex(v, projects) {
  const page = paged(v, "detected", projects);
  return card("Reported projects", plural(projects.length, "project") + page.note,
    ...page.rows.map(p => {
      const detail = p.current ? [p.current.id, p.current.title].filter(Boolean).join(" · ") :
        p.running ? plural(p.running, "job") + " running" : p.live ? "Session in progress" :
        !p.online ? "Last report · offline" : p.latest ? "Updated " + ago(p.latest) : "In the latest report";
      const stats = [p.live && plural(p.live, "session"), p.lanes.length && plural(p.lanes.length, "lane"),
        p.queue.length && plural(p.queue.length, "queue entry", "queue entries")].filter(Boolean);
      return h("a", {class:"fv-project-link", href:projectHref(v.org, p.key), "data-reported-project":p.key},
        h("span", {}, h("strong", {text:p.label}), h("small", {text:detail})),
        h("span", {class:p.live ? "fv-now" : "", text:stats.join(" · ")}), h("span", {"aria-hidden":"true", text:"›"}));
    }), page.more);
}
function projectWork(v, projects, key) {
  const p = projects.find(row => row.key === key);
  const back = h("a", {class:"fv-btn ghost small", href:`#/orgs/${enc(v.org)}/projects`, text:"All projects"});
  v.sub.textContent = p ? p.key : "Project activity";
  if (!p) return [back, empty("No matching project in the latest reports", "Check the project name and machine connection.")];
  const out = [h("div", {class:"fv-head"}, h("h2", {text:projectLabel(key)}), back)];
  const section = (name, entries, describe, destination) => {
    if (!entries.length) return;
    const page = paged(v, name, entries);
    out.push(card(name, String(entries.length) + page.note, ...page.rows.map(({item, machine, online}) => {
      const [title, subtitle] = describe(item);
      const href = destination && destination(item);
      return h(href ? "a" : "div", {class:"fv-project-link", href},
        h("span", {}, h("strong", {text:title}), h("small", {text:subtitle})),
        h("span", {text:[machine, !online && "Offline"].filter(Boolean).join(" · ")}),
        href ? h("span", {"aria-hidden":"true", text:"›"}) : null);
    }), page.more));
  };
  const title = item => [item.id || item.task, item.title].filter(Boolean).join(" · ");
  section("Focus", p.focus, f => [title(f), [f.stage, f.step_text].filter(Boolean).join(" · ")]);
  section("Sessions", p.sessions, s => [[s.task, s.model && model(s.model)].filter(Boolean).join(" · ") || s.id,
    [ago(s.seen), fin(s.context_pct) && s.context_pct + "% context"].filter(Boolean).join(" · ")]);
  section("Jobs", p.jobs, j => [j.name || j.kind, j.last || ago(j.since)]);
  section("Queue preview", p.queue, t => [title(t), t.stage || t.status], t => reportHref(v.org, "queue", t.id, key));
  section("Lanes", p.lanes.sort((a,b) => b.at - a.at), l => [title(l),
    [l.stage, l.why, ago(l.started)].filter(Boolean).join(" · ")], l => reportHref(v.org, "lanes", l.task, key));
  section("Larger tasks", p.bigs, t => [title(t), fin(t.total) ? (t.done || 0) + " of " + t.total : t.tier]);
  return out;
}

// ---- tasks: compare one status at a time. A lane, a queue entry and a closure can overlap. ----
const taskCount = (m, key) => {
  const n = m.tasks?.[key];
  return Number.isSafeInteger(n) && n >= 0 ? n : null;
};
function taskReading(m, column) {
  const {key, label, peak, tone} = column, value = taskCount(m, key);
  const name = `${m.name || m.id} · ${label}`;
  const props = {class: "fv-task-reading t-" + tone, "data-task-count": key};
  if (value == null) return h("span", props, h("span", {class: "fv-mut", role: "img", text: "—",
    title: "Not reported", "aria-label": name + " not reported"}));
  const summary = `${name} · ${value}`;
  const bar = sv("svg", {role: "img", "aria-label": summary, width: "100%", height: 6},
    sv("title", {text: summary}), sv("rect", {width: (peak ? value / peak * 100 : 0) + "%", height: 6, rx: 3}));
  const figure = h("span", {class: "fv-mono", "aria-hidden": "true", text: value});
  figure.style.minWidth = String(peak).length + "ch";  // the bars in one column share the same scale
  return h("span", props, bar, figure);
}
const tasks = view("tasks", "Tasks", 20, MACHINE_EVENTS.concat(["task.updated"]), machines, (ms, v) => {
  const projects = reportedProjects(ms), selected = fromQuery("project");
  if (selected) return projectWork(v, projects, selected);
  const notes = {active: "Working lanes", queued: "Runnable tasks", blocked: "Lanes on hold", done_today: "Closed today", done: "Reported closures"};
  const columns = TASK_ORDER.concat("done").map(key => {
    const values = ms.map(m => taskCount(m, key)).filter(n => n != null);
    return {key, label: human(key).replace(/^./, c => c.toUpperCase()), tone: TASK_TONE[key] || "other",
            total: values.reduce((a, b) => a + b, 0), peak: Math.max(0, ...values), reporting: values.length};
  }).filter(col => col.reporting);
  if (!columns.length) {
    v.sub.textContent = projects.length ? "Machines reported project activity without task counts." : "Waiting for task counts";
    return projects.length ? projectIndex(v, projects) :
      empty("No task counts yet", "Each machine's agent reports its task counts with every report.");
  }
  const online = ms.filter(isOnline).length;
  v.sub.textContent = `Latest reports from ${plural(ms.length, "machine")} · ${online} online. Counts can overlap.`;
  const summary = h("div", {class: "fv-kpis"}, columns.map(({key, label, total, tone, reporting}) =>
    kpi(label, String(total), notes[key] + (reporting === ms.length ? "" : ` · ${reporting}/${ms.length} reporting`), tone, key)));
  const page = paged(v, "taskMachines", ms);
  const cols = [{label: "Machine", width: "minmax(0,1.6fr)", cls: "wide"}].concat(
    columns.map(({label}) => ({label, cls: "fv-task-cell", tag: 1})));
  const table = rows(cols, page.rows.map(m => {
    const [word, tone, on] = presence(m);
    const who = h("span", {class: "fv-main"}, dot(tone, on), m.name || m.id,
      h("span", {class: "fv-task-seen fv-mut", text: [word, ago(m.last_report_at || m.last_seen)].filter(s => s !== "—").join(" · ")}));
    return {item: m, cells: [who, ...columns.map(col => taskReading(m, col))]};
  }), m => ({"data-machine": m.id}));
  return [summary, card("By machine", "Bars compare machines within each status. A dash means no report." + page.note, table, page.more),
          ...(projects.length ? [projectIndex(v, projects)] : [])];
});

// A live report can precede the first recorded event. Show matching rows on
// every machine (two projects can both have a T-001), even outside page one.
function reportHref(org, view, task, project) {
  return `#/orgs/${enc(org)}/${view}` + (task ? "?task=" + enc(task) + (project ? "&project=" + enc(project) : "") : "");
}
function reportSelection(org, view, items) {
  const task = fromQuery("task"), project = fromQuery("project");
  const blocked = view === "lanes" && fromQuery("status") === "blocked";
  if (!task && !project && !blocked) return {items, banner: []};
  const found = items.filter(row => (!project || row.project === project) && (!blocked || row.stage === "blocked") &&
    (!task || (view === "lanes" ? row.task : row.id) === task));
  const clear = h("a", {class: "fv-btn ghost small", href: reportHref(org, view), text: view === "lanes" ? "All lanes" : "All previews"});
  const label = [project && projectLabel(project), task, blocked && "blocked lanes"].filter(Boolean).join(" · ");
  const text = found.length ? "Showing " + label : label + " is no longer in this report.";
  return {items: found, banner: [h("div", {class: "fv-head", "data-selection": task},
    h("strong", {text}), clear)]};
}

// ---- queue: a bounded preview of the next tasks on each machine ----
function queueReport(ms) {
  // Match the live map. Counts and previews overlap on each machine, never across machines.
  let total = 0, counted = 0, any = false;
  const rows = ms.flatMap(m => {
    const items = rowsOf(m, "queue"), n = taskCount(m, "queued");
    total += Math.max(items.length, n ?? 0);
    if (n != null && n >= items.length) counted++;
    if (n != null || Array.isArray(m.queue)) any = true;
    return items.map((q, i) => ({m, q, place: i + 1}));
  });
  const partial = counted < ms.length || ms.cut;
  if (!any) return {rows, summary: "Queue data unavailable", note: "Waiting for machines to send task counts or previews."};
  if (!total && partial) return {rows, summary: "Queue total unavailable",
    note: "No tasks in the preview. Some machines have not reported a queue count."};
  if (!total) return {rows, summary: "Nothing queued", note: "Active sessions can keep working while the queue is empty."};
  const qualifier = partial ? "At least " : "", summary = qualifier + total + " queued";
  const missing = total - rows.length;
  if (!rows.length) return {rows, summary, missing, note: "No task details in the latest reports."};
  return {rows, summary: summary + " · " + rows.length + " in the machine preview", missing,
    note: missing ? qualifier + plural(missing, "more task") + " outside the preview." : ""};
}
function queueNote(report, org) {
  if (!report.note) return null;
  const link = report.missing ? h("a", {class: "ch-go", href: reportHref(org, "tasks"), text: "See counts by machine"}) : null;
  return h("p", {class: "fv-sub fv-queue-note"}, report.note, " ", link);
}
const queue = view("queue", "Queue", 22, MACHINE_EVENTS.concat(["task.updated"]), machines, (ms, v) => {
  // T-10555: what a machine holds for a yes. It is told here and answered only at that machine: a page can't prove who reads it
  const asks = ms.flatMap(m => rowsOf(m, "asks").map(a => h("li", {"data-ask": a.id}, h("span", {text: a.text}), h("span", {class: "fv-mut", text: m.name || m.id}))));
  const held = paged(v, "asks", asks);
  const waits = asks.length ? [card("Waiting for you", plural(asks.length, "ask") + held.note, h("ul", {class: "ch-rows"}, held.rows), ...[held.more].filter(Boolean))] : [];
  const report = queueReport(ms);
  const {items: next, banner} = reportSelection(v.org, "queue",
    report.rows.map(({m, q, place}) => ({...q, machine: m.name || m.id, place})));
  if (banner.length) {
    if (!next.length) { v.sub.textContent = ""; return banner; }
    waits.length = 0;
    waits.push(...banner);
    v.sub.textContent = plural(next.length, "matching task");
  } else {
    v.sub.textContent = next.length ? report.summary : "Latest machine reports";
    if (!next.length && !report.missing) return [...waits, empty(report.summary, report.note)];
    if (!next.length) return [...waits, card(report.summary, null, queueNote(report, v.org))];
    if (report.note) waits.push(queueNote(report, v.org));
  }
  const cols = [{label: "#", width: "minmax(0,.4fr)", tag: 1}, {label: "Task", width: "minmax(0,2.2fr)", cls: "wide"},
                {label: "Type", width: "minmax(0,.6fr)", tag: 1}, {label: "Tier", width: "minmax(0,.5fr)", tag: 1},
                {label: "Stage", width: "minmax(0,.9fr)"}, {label: "Machine", width: "minmax(0,1fr)"}];
  const page = paged(v, "queue", next);
  return [...waits, card("Next up", plural(next.length, "task") + page.note, rows(cols, page.rows.map(q => ({item: q, cells: [
    h("span", {class: "fv-mono", text: String(q.place)}),
    h("span", {class: "fv-main"}, [q.id, q.title].filter(Boolean).join(" · "),
      q.project ? h("a", {class:"ch-go", href:projectHref(v.org, q.project), text:" · " + projectLabel(q.project)}) : null),
    h("span", {class: "fv-mono", text: String(q.type || "")}),
    h("span", {class: "fv-mono", text: String(q.tier || "")}),
    h("span", {text: human(q.stage || q.status || "queued")}),
    h("span", {class: "fv-mut", text: q.machine})]})), q => ({"data-queue-task": q.id || ""}))), page.more];
});

// ---- pipeline (T-12761): every lane by stage, the trains and the queue preview, and the orders a machine takes from here ----
// A machine takes only what its owner listed there (its report's `orders`); the hub asks for the scope again. [label, what it does]
const ORDERS = {raise: ["Move up", "first in the queue"], lower: ["Move down", "back to its own place in the queue"],
                hold: ["Hold", "kept out of the queue and the merges"], release: ["Release", "back in the queue"],
                merge: ["Merge now", "its lane is merged now, with every gate and audit a merge has"],
                pause: ["Pause", "nothing unattended starts on this machine until it is let go on; a merge that runs stops at its next step"],
                resume: ["Go on", "the pause that was set from here is lifted; one set at the machine stays"]};
const ORDER_ASKED = new Set(["merge", "pause"]);  // asked once more
const BUILT = new Set(["review", "verify", "verifying", "documenting", "auditing", "closing", "parked"]);  // a lane with something to merge, unless its train runs
const ORDER_TONE = {__proto__: null, waiting: "amber", sent: "blue", started: "blue", done: "green", failed: "red", "not taken": "red", "no answer": "red", withdrawn: "red"};
const ORDER_OPEN = ["waiting", "sent", "started"];  // not over yet
const PIPE = ["planning", "ready", "building", "executing", "verify", "verifying", "documenting", "auditing", "review", "closing", "in train", "gating",
              "landing", "landed", "parked", "blocked"];
const pipeline = view("pipeline", "Pipeline", 8, MACHINE_EVENTS.concat(["machine.order", "task.updated"]), (api, org) =>
  Promise.all([machines(api, org), api("GET", PATHS.orders(org))]).then(([ms, j]) => Object.assign(ms, {given: list(j, "orders")})), (ms, v) => {
  const ui = v.memo.ui || (v.memo.ui = {note: say(), alert: warn()});
  const can = a => v.scopes.includes("deploy:run") && (a !== "merge" || v.scopes.includes("orgs:write"));
  const button = (m, a, r) => {
    if (!can(a) || !Array.isArray(m.orders) || !m.orders.includes(a)) return null;
    const [label, does] = ORDERS[a], where = m.name || m.id;
    const b = h("button", {class: "fv-btn small " + (a === "merge" || a === "pause" ? "warn" : "ghost"), type: "button", "data-order": a, "data-for": r ? r.id : m.id,
      text: label, title: does, "aria-label": `${label}: ${r ? r.id : where}`});
    const give = () => act(b, ui.note, ui.alert, () => v.api("POST", PATHS.order(v.org, m.id), r ? {action: a, project: r.project, task: r.id} : {action: a}),
      () => { v.refresh(); return `${label} was sent to ${where} for ${r ? r.id : "the whole machine"}. It is fetched at its next report.`; });
    b.addEventListener("click", ORDER_ASKED.has(a) ? () => confirmBox(b.closest(".fv"), "order", `${label}?`,
      [...(r ? [["Task", [r.id, r.title].filter(Boolean).join(" · ")], ["Project", r.project || "—"]] : []), ["Machine", where], ["What happens", does]], label, give) : give);
    return b;
  };
  const acts = (m, names, r) => h("span", {class: "fv-acts"}, names.map(a => button(m, a, r)));
  const all = ms.flatMap(m => rowsOf(m, "lanes").map(l => ({m, l})));
  const report = queueReport(ms), next = report.rows;
  // a held task with a lane is among the blocked lanes; one without is in no other list
  const inLane = new Set(all.map(({m, l}) => JSON.stringify([m.id, l.project, l.task])));
  const held = ms.flatMap(m => rowsOf(m, "held").filter(r => !inLane.has(JSON.stringify([m.id, r.project, r.id]))).map(r => ({m, r})));
  v.sub.textContent = `${plural(all.length, "lane")} in the pipeline · ${report.summary}`;
  const takes = ms.some(m => (m.orders || []).length);
  const where = h("ul", {class: "ch-rows"}, ms.map(m => {
    const t = m.tests || {}, [word, tone, busy] = presence(m);
    return h("li", {"data-pipe-machine": m.id}, h("span", {class: "fv-mach", text: m.name || m.id}), pill(word, tone, busy),
      fin(t.slots) ? h("span", {class: "fv-mut", text: `${fin(t.used) ? t.used : 0} of ${t.slots} test slots`}) : null, acts(m, ["pause", "resume"]));
  }));
  const stages = new Map();
  all.forEach(x => { const s = String(x.l.stage || "").trim() || "unknown"; stages.set(s, (stages.get(s) || []).concat(x)); });
  const rank = s => (PIPE.indexOf(s) + 1) || 99;
  const lane = ({m, l}) => h("li", {"data-pipe-lane": l.task || ""},
    h("a", {class: "fv-mono fv-main ch-go", href: changeHref(v.org, "lane", l.task), text: l.task || "—"}), h("span", {text: l.title || ""}),
    h("span", {class: "fv-mut", text: [l.project, m.name || m.id, fin(l.steps) && l.steps > 0 ? `step ${l.step || 0} of ${l.steps}` : null, l.train ? `train ${l.train.id}` : null,
                                      laneAge(l)].filter(Boolean).join(" · ")}),
    l.why ? h("span", {class: "fv-dim", "data-why": "", text: l.why}) : null,
    acts(m, [l.stage === "blocked" || l.stage === "parked" ? "release" : "hold", ...(BUILT.has(l.stage) && !(l.train && l.train.state === "running") ? ["merge"] : [])], {id: l.task, title: l.title, project: l.project}));
  const board = [...stages.keys()].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b)).map(s => {
    const page = paged(v, "stage " + s, stages.get(s)), word = human(s),
      box = card(word[0].toUpperCase() + word.slice(1), null, h("ul", {class: "ch-rows"}, page.rows.map(lane)), page.more);
    box.dataset.stage = s;  // its colour is the one the stage has on every page
    box.querySelector(".fv-card-h").append(pill(plural(stages.get(s).length, "lane") + page.note, STAGE_TONE[s] || "other", AT_WORK.includes(s)));
    return box;
  });
  const riding = new Map();  // a machine names its running trains, or an older one's lanes do
  all.forEach(({m, l}) => { if (l.train && l.train.id) riding.set(l.train.id, {m, t: l.train}); });
  ms.forEach(m => rowsOf(m, "trains").forEach(t => { if (t.id) riding.set(t.id, {m, t: Object.assign({}, (riding.get(t.id) || {}).t, t)}); }));
  const trains_ = [...riding.values()].sort((a, b) => (b.t.state === "running") - (a.t.state === "running"));
  const page = paged(v, "next", next), heldPage = paged(v, "held", held), given = paged(v, "given", rowsOf(ms, "given"));
  return [ui.note, ui.alert,
    card("Machines", takes ? "what each one takes from here" : "none takes orders from here yet", where,
      takes || !can("hold") ? null : h("p", {class: "fv-mut", "data-how": ""}, "To steer a machine from this page, list what it may take in ", h("code", {class: "fv-mono", text: "factory-orders.json"}),
        " in Sampo's state folder there: ", h("code", {class: "fv-mono", text: '{"take": ["raise", "lower", "hold", "release", "merge", "pause", "resume"]}'}))),
    ...(trains_.length ? [card("Trains", `${trains_.filter(x => x.t.state === "running").length} running of ${trains_.length}`, h("ul", {class: "ch-rows"}, trains_.slice(0, PAGE).map(({m, t}) => h("li", {"data-pipe-train": t.id || ""},
      h("span", {class: "fv-mono fv-main", text: t.id || "—"}), pill(human(t.state || "unknown"), t.state === "running" ? "green" : "other", t.state === "running"),
      h("span", {class: "fv-mut", text: [m.name || m.id, t.started ? `started ${ago(t.started)}` : null, t.gates && fin(t.gates.total) ? `${t.gates.done || 0} of ${t.gates.total} gates` : null].filter(Boolean).join(" · ")})))))] : []),
    ...(board.length ? board : [empty("No lane is running", "A lane appears here when a machine's builder starts a task.")]),
    card("Next up", next.length ? plural(next.length, "task") + page.note : null,
      queueNote(report, v.org),
      h("ul", {class: "ch-rows"}, page.rows.map(({m, q, place}) => h("li", {"data-pipe-next": q.id || ""},
      h("span", {class: "fv-mono fv-mut", text: String(place)}), h("span", {class: "fv-mono fv-main", text: q.id || "—"}), h("span", {text: q.title || ""}),
      h("span", {class: "fv-mut", text: [q.project, m.name || m.id].filter(Boolean).join(" · ")}), acts(m, ["raise", "lower", "hold"], q)))), page.more),
    ...(held.length ? [card("Held", plural(held.length, "task") + heldPage.note, h("ul", {class: "ch-rows"}, heldPage.rows.map(({m, r}) => h("li", {"data-pipe-held": r.id || ""},
      h("span", {class: "fv-mono fv-main", text: r.id || "—"}), h("span", {text: r.title || ""}),
      h("span", {class: "fv-mut", text: [r.project, m.name || m.id].filter(Boolean).join(" · ")}), acts(m, ["release"], r)))), heldPage.more)] : []),
    ...(ms.given.length ? [card("Orders given", "the newest first", h("ul", {class: "ch-rows"}, given.rows.map(o => h("li", {"data-given": o.id || ""},
      o.state === "started" && o.machine_state && o.machine_state !== "online" ? pill(`started, the machine is ${human(o.machine_state)}`, "amber")
        : pill(human(o.state || "unknown"), ORDER_TONE[o.state] || "other", ORDER_OPEN.includes(o.state)),
      h("span", {class: "fv-main", text: [(ORDERS[o.action] || [o.action])[0], o.task].filter(Boolean).join(" · ")}),
      h("span", {class: "fv-mut", text: [o.machine_name, o.by, ago(o.at)].filter(Boolean).join(" · ")}), o.output ? h("span", {class: "fv-dim", text: o.output}) : null))), given.more)] : [])];
});

// ---- lanes: every builder lane, its stage and step, and its train when it is in one ----
// the stages a machine reports (executing, verifying, ...) and the shorter names a builder gives its lane
const STAGE_TONE = { __proto__: null, building: "blue", review: "violet", verify: "amber", "in train": "green", parked: "other", blocked: "red", landing: "green",
                    executing: "blue", verifying: "amber", documenting: "violet", auditing: "violet", closing: "green",
                    ready: "other", planning: "other"};
const AT_WORK = ["building", "review", "verify", "in train", "landing", "executing", "verifying", "documenting", "auditing", "closing"];
// The agent sends the brief's update timestamp, including on old lanes with an active stage.
const laneAge = l => AT_WORK.includes(l.stage) ? ago(l.started) : `idle ${span(l.started)}`;
const lanes = view("lanes", "Lanes", 30, MACHINE_EVENTS, machines, (ms, v) => {
  const {items: all, banner} = reportSelection(v.org, "lanes",
    ms.flatMap(m => rowsOf(m, "lanes").map(l => Object.assign({}, l, {machine: m.name || m.id}))));
  if (banner.length && !all.length) { v.sub.textContent = ""; return banner; }
  v.sub.textContent = `${plural(all.length, "lane")} on ${plural(new Set(all.map(l => l.machine)).size, "machine")}`;
  if (!all.length) return empty("No lane is running", "A lane appears here when a machine's builder starts a task.");
  const byStage = { __proto__: null };
  all.forEach(l => { byStage[l.stage || "unknown"] = (byStage[l.stage || "unknown"] || 0) + 1; });
  // Keep the newest updates first. An explicit filter also opens older matches.
  const dayAgo = Date.now() / 1000 - 86400, idleStale = l => !banner.length && !AT_WORK.includes(l.stage) && secs(l.started) < dayAgo;
  all.sort((a, b) => (secs(b.started) || 0) - (secs(a.started) || 0));
  const stale = all.filter(idleStale), live = all.filter(l => !idleStale(l));
  const cols = [{label: "Task", width: "minmax(0,2.2fr)", cls: "wide"}, {label: "Stage", width: "minmax(0,.8fr)", tag: 1},
                {label: "Step", width: "minmax(0,1fr)", cls: "", tag: 1}, {label: "Model", width: "minmax(0,.6fr)", tag: 1},
                {label: "Machine", width: "minmax(0,.7fr)", tag: 1}, {label: "Updated", width: "minmax(0,.7fr)", tag: 1}];
  // a page of rows, not all of them (audit B15: 627 lanes were 15,046 DOM nodes at once); more on request
  const page = paged(v, "lanes", live), oldPage = paged(v, "olderLanes", stale);
  const laneRow = l => ({item: l, cells: [
      h("div", {}, l.task ? h("a", {class: "fv-mono fv-main ch-go", href: changeHref(v.org, "lane", l.task), text: l.task, title: "Open this lane's change page"})
        : h("span", {class: "fv-mono fv-main", text: "—"}), " ", h("span", {class: "fv-dim", text: l.title || ""}),
        h("div", {class:"fv-mut", text:[l.project, l.train && "in train " + l.train.id].filter(Boolean).join(" · ")}),
        l.why ? h("div", {class:"fv-dim", text:l.why}) : null),
      pill(human(l.stage || "unknown"), STAGE_TONE[l.stage] || "other", l.stage === "building" || l.stage === "in train"),
      fin(l.step) && fin(l.steps) && l.steps > 0 ? meterCell(l.step, l.steps, `Steps of ${l.task}`, "violet", `${l.step}/${l.steps}`)
        : l.step ? h("span", {class: "fv-dim", text: String(l.step)}) : h("span", {class: "fv-mut", text: "—"}),
      h("span", {class: l.model ? "fv-dim" : "fv-mut", text: l.model ? model(l.model) : "not briefed"}),
      h("span", {class: "fv-mach", text: l.machine, title: l.machine}),  // T-12776: one line, cut with an ellipsis
      h("span", {class: "fv-mut", text: laneAge(l)})]});
  const staleGroup = stale.length ? h("details", {class: "fv-stale", "data-stale": String(stale.length)},
    h("summary", {text: `${plural(stale.length, "lane")} idle over a day`}),
    // a lane may hold work, so the page offers the command, not a button: the lane's own machine lists what is safe to remove
    h("p", {class: "fv-mut", "data-cleanup": ""}, "To clean up, run ", h("code", {class: "fv-mono", text: "sampo lane prune"}),
      " on the lane's machine. It lists the lanes that are safe to remove; ", h("code", {class: "fv-mono", text: "--apply"}), " removes them."),
    rows(cols, oldPage.rows.map(laneRow), l => ({"data-lane": l.task || ""})), oldPage.more) : null;
  if (staleGroup) {
    staleGroup.open = !!v.memo.olderOpen;
    staleGroup.addEventListener("toggle", () => { if (staleGroup.isConnected) v.memo.olderOpen = staleGroup.open; });
  }
  return [...banner,
    h("div", {class: "fv-kpis"}, Object.entries(byStage).slice(0, 4).map(([s, n]) => kpi(human(s), String(n), null, STAGE_TONE[s] || "other"))),
    card(banner.length ? "Matching lanes" : "All lanes", "latest update first" + page.note, rows(cols, page.rows.map(laneRow), l => ({"data-lane": l.task || ""}))), page.more, ...(staleGroup ? [staleGroup] : [])];
});

// ---- trains: lanes merged together, grouped by the train each lane names ----
const trains = view("trains", "Trains", 40, MACHINE_EVENTS.concat(["train.updated"]), machines, (ms, v) => {
  const by = new Map();
  // a machine reports each running train once, with its state and start; its lanes name it by id alone (T-11463)
  for (const m of ms) for (const t of rowsOf(m, "trains")) if (t.id) by.set(t.id, {train: t, members: []});
  for (const m of ms) for (const l of rowsOf(m, "lanes")) {
    if (!l.train || !l.train.id) continue;
    const t = by.get(l.train.id) || {train: {}, members: []};
    t.train = Object.assign({}, t.train, l.train);
    t.members.push(Object.assign({}, l, {machine: m.name || m.id}));
    by.set(l.train.id, t);
  }
  const all = [...by.values()].sort((a, b) => (a.train.state === "running" ? 0 : 1) - (b.train.state === "running" ? 0 : 1)
                                           || secs(b.train.started) - secs(a.train.started));
  const running = all.filter(t => t.train.state === "running").length;
  v.sub.textContent = all.length ? `${plural(all.length, "train")}, ${running} running` : "no train";
  // T-12605: the trains that ended, from each machine's own ledger, so the page has content between two trains
  const past = ms.flatMap(m => rowsOf(m.landed, "recent_trains").map(t => Object.assign({}, t, {machine: m.name || m.id})))
    .sort((a, b) => secs(b.at) - secs(a.at)).slice(0, 12);
  const took = s => !fin(s) ? "—" : s < 90 ? `${s} s` : `${Math.round(s / 60)} min`;
  const longest = Math.max(1, ...past.map(t => fin(t.seconds) ? t.seconds : 0));
  const recent = past.length ? card("Recent trains", "the last 24 hours, newest first", rows(
    [{label: "Ended", width: "minmax(0,.8fr)"}, {label: "Merged", width: "minmax(0,.7fr)", tag: 1},
     {label: "Left out", width: "minmax(0,.6fr)", tag: 1}, {label: "Time", width: "minmax(0,1.6fr)", tag: 1},
     {label: "In gates", width: "minmax(0,.7fr)", tag: 1}, {label: "Machine", width: "minmax(0,.8fr)", tag: 1}],
    past.map(t => ({item: t, cells: [h("span", {class: "fv-main", text: ago(t.at)}),
      pill(plural(t.lanes || 0, "lane"), t.lanes ? "green" : "other"),
      h("span", {class: t.left_out ? "fv-dim" : "fv-mut", text: String(t.left_out || 0)}),
      fin(t.seconds) ? meterCell(t.seconds, longest, "Time of this train", "blue", took(t.seconds)) : h("span", {class: "fv-mut", text: "—"}),
      h("span", {class: "fv-dim", text: took(t.gate_s)}), h("span", {class: "fv-mach", text: t.machine, title: t.machine})]})),
    t => ({"data-past-train": String(t.at || "")}))) : null;
  if (!all.length) return [empty("No train is running", "Finished lanes ride a train: one gate run merges them together."), ...(recent ? [recent] : [])];
  const page = paged(v, "trains", all);
  const riding = h("div", {class: "fv-trains"}, page.rows.map(({train: t, members}) => {
    const g = t.gates || {}, c = card(t.id, `${t.round ? `round ${t.round}` : "round not reported"} · started ${ago(t.started)}`);
    c.dataset.train = t.id;
    c.querySelector(".fv-card-h").append(pill(human(t.state || "unknown"), TRAIN_TONE[t.state] || "other", t.state === "running"),
      h("a", {class: "ch-go", href: changeHref(v.org, "train", t.id), text: "Change page"}));
    if (fin(g.done) && fin(g.total) && g.total > 0)
      c.append(h("div", {class: "fv-gates"}, C.meter(g.done, g.total, `Gates of ${t.id}`, TRAIN_TONE[t.state] || "blue"), h("span", {text: `${g.done}/${g.total} gates`})));
    if (members.length > PAGE) c.append(h("p", {class: "fv-mut", text: `The first ${PAGE} of its ${members.length} lanes`}));
    c.append(h("ul", {class: "fv-members"}, members.slice(0, PAGE).map(l => h("li", {"data-member": l.task || ""},
      h("span", {class: "fv-mono fv-main", text: l.task || "—"}), h("span", {class: "fv-dim", text: l.title || ""}),
      h("span", {class: "fv-mut", text: `${l.project || ""} · ${l.machine}`})))));
    return c;
  }));
  return [riding, page.more, recent];
});

// ---- claims: who holds which task of a linked repository, as its claims remote says (T-11261) ----
// One read for the org: a linked project whose claims can't be read says why, and the others still show.
const claims = view("claims", "Claims", 45, [], (api, org) => api("GET", PATHS.claims(org)).then(j => list(j, "projects")), (ps, v) => {
  const held = ps.flatMap(p => list(p, "claims").map(c => Object.assign({}, c, {project: p.name})));
  const live = held.filter(c => !c.expired);
  v.sub.textContent = `${plural(live.length, "task")} claimed in ${plural(ps.length, "linked project")}`;
  const notes = ps.filter(p => p.error).map(p => h("p", {class: "fv-mut", "data-unread": p.name, text: `${p.name}: ${p.error}`}));
  if (!ps.length) return empty("No repository is linked", "sampo factory link PROJECT ROOT --org NAME, typed on this hub, shows a project's claims here.");
  if (!held.length) return [empty("Nothing is claimed", "A machine that starts a task of a shared repository claims it, and it shows here."), ...notes];
  held.sort((a, b) => (a.expired ? 1 : 0) - (b.expired ? 1 : 0) || secs(b.at) - secs(a.at));
  const cols = [{label: "Task", width: "minmax(0,1.1fr)", cls: "wide"}, {label: "Project", width: "minmax(0,1fr)", tag: 1},
                {label: "Held by", width: "minmax(0,1.2fr)", tag: 1}, {label: "Since", width: "minmax(0,.9fr)", tag: 1},
                {label: "State", width: "minmax(0,.7fr)", tag: 1}];
  return [card("Claims", "newest first", rows(cols, held.map(c => ({item: c, cells: [
    h("span", {class: "fv-mono fv-main", text: c.key || "—"}), h("span", {class: "fv-dim", text: c.project}),
    h("span", {class: "fv-mach", text: c.name || c.machine || "—", title: c.session ? `session ${c.session}` : null}),
    h("span", {class: "fv-mut", text: ago(c.at)}), pill(c.expired ? "expired" : "held", c.expired ? "other" : "green")]})),
    c => ({"data-claim": c.key || ""}))), ...notes];
});

// ---- costs: usage by project, provider, account and reported model (T-6403, T-10514) ----
const norm = v => v == null ? "" : String(v);  // one key for a null, an absent and an empty field, grouped and filtered alike
// A revoked machine's usage counts on until it is 400 days old, or until someone with the right to revoke removes it here.
function goneUi(v, gone) {
  const ui = v.memo.gone || (v.memo.gone = {note: say(), alert: warn()});
  if (!gone.length && !ui.note.textContent && !ui.alert.textContent) return null;
  const may = v.scopes.includes("tokens:admin"), page = paged(v, "revoked", gone);
  const item = m => {
    const who = [h("span", {class: "fv-mach", text: m.name || m.id}), h("span", {class: "fv-mono fv-mut", "data-id": "", text: m.id})];  // two may share a name
    if (!may) return h("li", {"data-gone": m.id}, who);  // the hub would refuse it
    const b = h("button", {class: "fv-btn warn small", type: "button", "data-forget": m.id, text: "Remove its usage", "aria-label": `Remove the usage of ${m.name} (${m.id})`});
    b.addEventListener("click", () => confirmBox(b.closest(".fv"), "forget", "Remove this machine's usage?",
      [["Machine", m.name || m.id], ["Id", m.id], ["What goes", `${fin(m.rows) ? `${m.rows.toLocaleString("en-US")} usage ${m.rows === 1 ? "row" : "rows"}` : "every usage row"}, for good`]], "Remove", () =>
        act(b, ui.note, ui.alert, () => v.api("DELETE", PATHS.forget(v.org, m.id)),
          r => { v.refresh(); return `Removed ${plural(r && r.rows || 0, "usage row")} of ${m.name}.`; })));
    return h("li", {"data-gone": m.id}, who, b);
  };
  return card("Revoked machines", "their usage still counts above" + (may ? "" : "; an owner can remove it") + page.note,
    h("ul", {class: "ch-rows"}, page.rows.map(item)), ...[page.more].filter(Boolean), ui.note, ui.alert);
}
// Work from a single bounded response. Zero USD can mean that a machine did not get a price.
function usageRows(j) {
  const amount = n => fin(n) && n >= 0 ? n : 0;
  return rowsOf({usage: list(j, "usage")}, "usage").map(r => {
    const tin = amount(r.tokens_in), tout = amount(r.tokens_out), folded = amount(r.groups);
    return {project: norm(r.project), account: norm(r.account), provider: norm(r.provider),
      model: folded ? "" : norm(r.model), cost: amount(r.cost_usd), tin, tout, tokens: tin + tout,
      entries: amount(r.rows), folded};
  });
}
const usageSum = (rs, metric) => rs.reduce((n, r) => n + r[metric], 0);
const usageCost = value => value > 0 && value < .01 ? "<$0.01" : money(value);
const providerLabel = name => KIND[name]?.name || name || "Unknown provider";

// Rank and fold for the selected measure. A literal project or account called "other" is still its own group.
function usageGroups(data, key, metric, limit) {
  const groups = new Map(), rest = [];
  for (const row of data) {
    if (row.folded) { rest.push(row); continue; }
    const id = key(row);
    if (!groups.has(id)) groups.set(id, {id, items: [], value: 0});
    const g = groups.get(id);
    g.items.push(row);
    g.value += row[metric];
  }
  const top = [...groups.values()].sort((a, b) => b.value - a.value);
  if (limit && top.length + Number(!!rest.length) > limit) {
    for (const group of top.splice(limit - 1)) rest.push(...group.items);
  }
  if (rest.length) top.push({id: null, items: rest, value: usageSum(rest, metric)});
  return top;
}

function projectUsage(v, data, totals) {
  const labels = {cost: "Cost", tokens: "Tokens", entries: "Usage entries"};
  const metrics = ["cost", "tokens"].filter(k => totals[k] > 0);
  if (!metrics.length && totals.entries) metrics.push("entries");
  if (!metrics.length) return card("By project", null,
    h("p", {class: "fv-mut", text: "These reports have no dollar amounts, token counts or entry counts."}));
  const chart = h("div", {class: "fv-chart", "data-chart": "cost"}), legend = h("div");
  const box = card("By project", null, chart, legend);
  const buttons = h("div", {class: "ch-mode", role: "group", "aria-label": "Project chart measure"});
  let stop;
  function show(metric) {
    const fmt = metric === "cost" ? n => n >= 1000 ? "$" + compact(n) : usageCost(n) : compact;
    const tick = metric === "cost" ? n => "$" + (n < 1 ? String(n) : compact(n)) : compact;
    const providers = usageGroups(data, r => r.provider, metric, FOLD);
    const tones = providers.map(({id}) => id === null ? "other" : KIND[id]?.tone);
    const spare = C.TONES.filter(t => !tones.includes(t));
    const keys = providers.map(({id}, i) => ({key: "p" + i, name: id === null ? "Other providers" : providerLabel(id),
      tone: tones[i] || spare.shift()}));
    const provider = new Map();
    providers.forEach((group, i) => group.items.forEach(r => provider.set(r, i)));
    const projects = usageGroups(data, r => r.project, metric, FOLD_PROJECTS).map(({id, items}) => {
      const parts = keys.map(k => ({key: k.key, value: 0}));
      for (const r of items) parts[provider.get(r)].value += r[metric];
      return {label: id === null ? "Other projects" : id || "no project", parts};
    });
    const label = labels[metric] + " by project";
    box.querySelector(".fv-card-t").textContent = label;
    for (const b of buttons.children) b.setAttribute("aria-pressed", String(b.dataset.usageMetric === metric));
    legend.replaceChildren(C.legend(keys, Object.fromEntries(providers.map((g, i) => [keys[i].key, fmt(g.value)]))));
    if (stop) stop();
    stop = C.stacked(chart, {label, keys, rows: projects, fmt, tick});
  }
  if (metrics.length > 1) {
    for (const key of metrics) {
      const b = h("button", {type: "button", class: "fv-btn ghost small", "data-usage-metric": key, text: labels[key]});
      b.addEventListener("click", () => { v.memo.metric = key; show(key); });
      buttons.append(b);
    }
    box.querySelector(".fv-card-h").append(buttons);
  }
  v.keep(() => stop && stop());
  queueMicrotask(() => {
    if (v.life.alive && box.isConnected) show(metrics.includes(v.memo.metric) ? v.memo.metric : metrics[0]);
  });
  return box;
}

function accountUsage(data, totals) {
  const metric = totals.cost ? "cost" : totals.tokens ? "tokens" : "entries";
  const accounts = usageGroups(data, r => r.account, metric, FOLD_PROJECTS);
  return card("By account", null, rows(
    [{label: "Account", width: "minmax(0,1.2fr)", cls: "wide"}, {label: "Cost", width: "minmax(0,.7fr)", tag: 1},
     {label: "Tokens", width: "minmax(0,.8fr)", tag: 1}],
    accounts.map(({id, items, value}) => {
      const name = id === null ? "Other accounts" : id || "no account";
      const bar = h("span", {class: "fv-share", "aria-hidden": "true"}, h("span"));
      bar.firstChild.style.width = (totals[metric] ? value / totals[metric] * 100 : 0).toFixed(1) + "%";
      return {item: name, cells: [h("div", {}, h("span", {class: "fv-main", text: name}), bar),
        h("span", {class: "fv-mono", text: usageCost(usageSum(items, "cost"))}),
        h("span", {class: "fv-mut fv-usage-tokens"},
          h("span", {text: compact(usageSum(items, "tin")) + " in"}), h("span", {text: compact(usageSum(items, "tout")) + " out"}))]};
    }), name => ({"data-account": name})));
}

function modelUsage(v, data, projects) {
  const body = h("div", {class: "fv-usage-models"}), box = card("By model", null, body);
  const cols = [{label: "Model", width: "minmax(0,2fr)", cls: "wide"}, {label: "Provider", width: "minmax(0,1.2fr)"},
    {label: "Tokens in", tag: 1}, {label: "Tokens out", tag: 1}, {label: "Cost", tag: 1}];
  const number = value => h("span", {class: "fv-mono", text: value});
  function draw(project) {
    const selected = project ? data.filter(r => !r.folded && r.project === project) : data;
    const note = selected.some(r => r.model) ? null : h("p", {class: "fv-mut",
      text: "No model names in these reports. Check Sessions for active workers."});
    const groups = usageGroups(selected, r => JSON.stringify([r.provider, r.model]), "tokens");
    const page = paged(v, "modelLimit", groups, () => draw(project));
    const table = rows(cols, page.rows.map(({id, items}) => {
      const first = items[0], label = id === null ? "Other groups" : first.model || "Unreported";
      return {item: label, cells: [h("span", {class: "fv-main", text: label}),
        h("span", {class: "fv-dim", text: id === null ? "—" : providerLabel(first.provider)}),
        number(usageSum(items, "tin").toLocaleString("en-US")), number(usageSum(items, "tout").toLocaleString("en-US")),
        number(usageCost(usageSum(items, "cost")))]};
    }), label => ({"data-usage-model": label}));
    body.replaceChildren(...[note, table, page.more].filter(Boolean));
  }
  if (!projects.has(v.memo.modelProject)) v.memo.modelProject = "";
  if (projects.size > 1) {
    const select = h("select", {"data-model-project": "", "aria-label": "Filter models by project"},
      h("option", {value: "", text: "All projects"}),
      [...projects].sort().map(p => h("option", {value: p, text: p})));
    select.value = v.memo.modelProject;
    select.addEventListener("change", () => { v.memo.modelProject = select.value; draw(select.value); });
    box.querySelector(".fv-card-h").append(h("div", {class: "fv-f fv-usage-filter"}, select));
  }
  draw(v.memo.modelProject);
  return box;
}

const costs = view("costs", "Costs", 50, ["usage.recorded", "machine.report"],
  (api, org) => api("GET", PATHS.usage(org) + "?models=1").then(j => ({data: usageRows(j), gone: list(j, "revoked")})), ({data, gone}, v) => {
  const removable = goneUi(v, gone);
  if (!data.length) {
    v.sub.textContent = "No usage yet";
    return [empty("No usage recorded yet", "Machine reports supply usage history. Check Sessions for active workers."), removable];
  }
  const totals = Object.fromEntries(["cost", "tokens", "tin", "tout", "entries", "folded"].map(k => [k, usageSum(data, k)]));
  const projects = new Set(data.filter(r => !r.folded && r.project).map(r => r.project));
  const named = data.filter(r => r.model), labels = new Set(named.map(r => r.model));
  const coverage = totals.folded ? "Visible groups only" : totals.entries ? `${usageSum(named, "entries").toLocaleString("en-US")} of ${totals.entries.toLocaleString("en-US")} entries`
    : "From machine reports";
  v.sub.textContent = (projects.size ? plural(projects.size, "project") + " · " : "") + "Reported usage history"
    + (totals.folded ? ` · ${plural(totals.folded, "smaller group")} counted as other` : "");
  const cost = kpi("Reported cost", usageCost(totals.cost), "USD · known prices", "amber");
  cost.querySelector(".fv-kpi-v").dataset.total = "";
  return [h("div", {class: "fv-kpis"}, cost,
      kpi("Tokens in", compact(totals.tin), "prompt and context", "blue"),
      kpi("Tokens out", compact(totals.tout), "generated", "violet"),
      kpi("Model labels", labels.size ? String(labels.size) : "—", coverage, "green")),
    h("div", {class: "fv-grid2"}, projectUsage(v, data, totals), accountUsage(data, totals)),
    modelUsage(v, data, projects), removable];
});

// ---- deployments: start one, roll a live one back, read the log ----
function deployLoad(api, org) {
  const places = F.everyMachine(path => api("GET", path), PATHS.machines(org)).then(ms => ms.flatMap(m =>  // T-12211: the targets the machines' owners list
    rowsOf(m, "targets").filter(t => [t.name, t.kind, t.project].every(x => typeof x === "string" && x)).map(t => ({machine: m.id, name: t.name, kind: t.kind, project: t.project, label: `${t.name} on ${m.name || m.id}`}))), () => []);
  return Promise.all([api("GET", PATHS.deployments(org)), api("GET", PATHS.environments(org)), api("GET", PATHS.org(org)), places])
    .then(([d, e, o, at]) => ({deps: list(d, "deployments"), envs: list(e, "environments"), projects: list(o, "projects").map(p => p.name), places: at, ids: new Map(list(o, "projects").map(p => [p.name, p.id]))}));
}
function form(name, label, fields, submit) {
  const f = h("form", {class: "fv-form", "data-form": name, novalidate: true, "aria-label": label});
  f.append(...fields, h("div", {}, h("button", {class: "fv-btn", type: "submit", text: submit})));
  return f;
}
const field = (label, control, hint) => h("label", {class: "fv-f"}, h("span", {text: label}), control, hint ? h("span", {class: "fv-mut", text: hint}) : null);
const say = () => h("p", {class: "fv-note", role: "status", "aria-live": "polite"});
const warn = () => h("p", {class: "fv-alert", role: "alert"});
function act(button, note, alert, run, done) {  // one action: the button waits, the answer or the hub's reason is shown
  button.disabled = true;
  note.textContent = "";
  alert.textContent = "";
  return Promise.resolve().then(run).then(r => { note.textContent = done(r); }).catch(e => {
    if (e && e.status === 503 && e.code === "no_runner") note.textContent = "No deploy runner is wired to this hub, so nothing ran.";  // a hub with no runner answers this, not a fault
    else alert.textContent = e && e.message || String(e);
  })
    .finally(() => { button.disabled = false; });
}
function deployUi(v) {  // built once per render: what is typed and the last answer survive each re-read
  const note = say(), alert = warn(), slot = h("div");
  const project = h("select", {name: "project"}), env = h("select", {name: "env"});
  const ref = h("input", {name: "ref", type: "text", placeholder: "tag or commit", autocomplete: "off", spellcheck: "false"});
  const f = form("deploy", "Start a deployment", [field("Project", project), field("Environment", env), field("Ref", ref)], "Deploy");
  const none = empty("No environment to deploy to", "Add one to a project below: a docker, compose or systemd target.");
  let envs = [];
  const pick = (sel, values, label) => { const keep = sel.value;
    sel.replaceChildren(...values.map((x, i) => h("option", {value: x, text: label ? label[i] : x})));
    if (values.includes(keep)) sel.value = keep; };
  const fillEnv = () => { const mine = envs.filter(e => e.project === project.value);
    pick(env, mine.map(e => e.name), mine.map(e => `${e.name} · ${e.machine ? "on " + (e.machine_name || "a machine that is gone") : e.target_kind}`)); };
  project.addEventListener("change", fillEnv);
  f.addEventListener("submit", ev => {
    ev.preventDefault();
    const body = {project: project.value, env: env.value, ref: ref.value.trim()};
    if (!body.project || !body.env) { alert.textContent = "Pick a project and one of its environments."; note.textContent = ""; return; }
    if (!body.ref) { alert.textContent = "Name a ref to deploy: a tag, branch or commit."; note.textContent = ""; ref.focus(); return; }
    act(f.querySelector("button[type=submit]"), note, alert, () => v.api("POST", PATHS.deployments(v.org), body),
      r => { ref.value = ""; v.refresh(); const d = r && (r.deployment || r) || {};
             return `Deploying ${body.project} ${body.ref} to ${body.env}: ${human(d.status || "queued")}.`; });
  });
  const c = card("Deploy", null, slot, note, alert);
  return {card: c, note, alert, set(list_) {
    envs = list_;
    pick(project, [...new Set(envs.map(e => e.project))]);
    fillEnv();
    const want = envs.length ? f : none;
    if (slot.firstChild !== want) slot.replaceChildren(want);
    let s_ = c.querySelector(".fv-card-s");
    if (!s_) c.querySelector(".fv-card-h").append(s_ = h("span", {class: "fv-card-s"}));
    s_.textContent = envs.length ? "runs behind the gate, then on the environment's target" : "no environment yet";
  }};
}
const TARGETS = {docker: "a container's name", compose: "a compose file's path", systemd: "a unit's name"};
function envUi(v) {  // T-13537 (audit B16): built once per render, as deployUi: the page could only say "add an environment first"
  const note = say(), alert = warn(), slot = h("div");
  const project = h("select", {name: "project"}), name = h("input", {name: "name", type: "text", placeholder: "prod", autocomplete: "off", spellcheck: "false"});
  const kind = h("select", {name: "target_kind"}, Object.keys(TARGETS).map(k => h("option", {value: k, text: k})));
  const ref = h("input", {name: "target_ref", type: "text", autocomplete: "off", spellcheck: "false"});
  const where = field("Target", ref);
  let all = [], ids = new Map(), places = [];  // places: the targets listed for the picked project, the only ones the hub takes for it
  const place = () => places[/^at:/.test(kind.value) ? +kind.value.slice(3) : -1];
  const hint = () => { where.hidden = !!place(); ref.placeholder = TARGETS[kind.value] || ""; };
  kind.addEventListener("change", hint);
  const offer = () => {
    const at = all.filter(p => p.project === project.value || p.project === ids.get(project.value));
    if (JSON.stringify(at) === JSON.stringify(places)) return;
    const was = place(), picked = kind.value, fresh = !places.length;
    places = at;
    kind.replaceChildren(...places.map((p, i) => h("option", {value: "at:" + i, text: `${p.label} (${p.kind})`})), ...Object.keys(TARGETS).map(k => h("option", {value: k, text: k})));
    const want = was ? "at:" + places.findIndex(p => p.machine === was.machine && p.name === was.name) : fresh ? "at:0" : picked;
    kind.value = [...kind.options].some(o => o.value === want) ? want : kind.options[0].value;
    hint();
  };
  project.addEventListener("change", offer);
  hint();
  const f = form("environment", "Add an environment", [field("Project", project), field("Name", name), field("Runs on", kind), where], "Add environment");
  const none = empty("No project yet", "Add a project to the organization first.");
  f.addEventListener("submit", ev => {
    ev.preventDefault();
    const at = place(), body = Object.assign({project: project.value, name: name.value.trim()}, at ? {machine: at.machine, target_ref: at.name} : {target_kind: kind.value, target_ref: ref.value.trim()});
    if (!body.name || !body.target_ref) { alert.textContent = at ? "Give the environment a name." : `Give the environment a name and its target: ${TARGETS[kind.value]}.`; note.textContent = ""; return; }
    act(f.querySelector("button[type=submit]"), note, alert, () => v.api("POST", PATHS.environments(v.org), body),
      () => { name.value = ""; ref.value = ""; v.refresh(); return `Added ${body.name} to ${body.project}.`; });
  });
  return {card: card("Add an environment", "where a project's deployments run", slot, note, alert), set(names, at, of) {
    all = at;
    ids = of;
    const keep = project.value;
    project.replaceChildren(...names.map(x => h("option", {value: x, text: x})));
    if (names.includes(keep)) project.value = keep;
    offer();
    const want = names.length ? f : none;
    if (slot.firstChild !== want) slot.replaceChildren(want);
  }};
}
// The ref a rollback of the live deployment `d` goes back to, by the hub's rule (deploy.py, _rollback_target): the newest other
// ref that was live before it and that no later rollback took out of service. null when this list (newest first) holds none.
function rollbackTarget(deps, d) {
  const out = new Set();
  let past = false;
  for (const x of deps.filter(x => x.project === d.project && x.env === d.env)) {
    if (x.id === d.id) past = true;
    else if (past && x.status === "live" && x.ref !== d.ref && !out.has(x.ref)) return x.ref;
    else if (x.status === "rolled_back") out.add(x.ref);
  }
  return null;
}

// An act that can't be taken back is asked once more, with what it will do in words. `facts` are [name, text] pairs.
function confirmBox(root, id, question, facts, act_, go) {
  const yes = h("button", {class: "fv-btn warn", type: "button", "data-confirm": "", text: act_});
  const no = h("button", {class: "fv-btn ghost", type: "button", "data-cancel": "", text: "Cancel"});
  const box = h("dialog", {class: "fv-card fv-confirm", "aria-label": question, "data-dialog": id}, h("h3", {text: question}),
    h("ul", {class: "ch-rows"}, facts.map(([k, text]) => h("li", {}, h("span", {class: "fv-mut", text: k}), h("span", {class: "fv-mono", text})))),
    h("div", {class: "fv-acts"}, no, yes));
  box.addEventListener("close", () => box.remove());
  no.addEventListener("click", () => box.close());
  yes.addEventListener("click", () => { box.close(); go(); });
  root.append(box);
  box.showModal();
  no.focus();
}
// The hub refuses a rollback when the deployment shown here is no longer the live one.
const confirmRollback = (root, d, target, go) => confirmBox(root, "rollback", "Roll back this deployment?", [["Project", d.project], ["Environment", d.env],
  ["Live now", d.ref || "—"], ["Goes back to", target || "the last earlier ref that was live"]], "Roll back", go);

const deployments = view("deployments", "Deployments", 60, ["deploy.queued", "deploy.started", "deploy.updated", "deploy.finished", "deploy.rolled_back"],
  deployLoad, ({deps, envs, projects, places, ids}, v) => {
  const live = deps.filter(d => d.status === "live"), busy = deps.filter(d => ["queued", "gating", "building", "deploying"].includes(d.status));
  v.sub.textContent = `${plural(deps.length, "deployment")}, ${live.length} live`;
  const ui = v.memo.deploy || (v.memo.deploy = deployUi(v)), note = ui.note, alert = ui.alert, start = ui.card;
  ui.set(envs);
  const add = v.memo.env || (v.memo.env = envUi(v));
  add.set(projects, places, ids);
  const out = [h("div", {class: "fv-kpis"},
    kpi("Live", String(live.length), live.length ? live.map(d => `${d.project}/${d.env}`).slice(0, 3).join(", ") : "nothing live", "green"),
    kpi("In flight", String(busy.length), busy.length ? busy.map(d => human(d.status)).join(", ") : "none", "blue"),
    kpi("Failed", String(deps.filter(d => d.status === "failed").length), "in this list", "red")), start, add.card];
  if (!deps.length) { out.push(card("History", null, empty("Nothing deployed yet", "A deployment you start shows here with its gate, status and log."))); return out; }
  const target = Object.fromEntries(envs.map(e => [e.project + "\u0000" + e.name, e]));
  // an earlier deployment keeps the word live: the one that serves is the newest of its environment, and only it rolls back
  const serving = new Map();
  for (const d of live) if (!serving.has(d.project + "\u0000" + d.env)) serving.set(d.project + "\u0000" + d.env, d.id);
  const sorted = deps.slice().sort((a, b) => secs(b.at) - secs(a.at));
  const cols = [{label: "Status", width: "minmax(0,.8fr)"}, {label: "Deployment", width: "minmax(0,1.4fr)", cls: "wide"},
                {label: "Gate", width: "minmax(0,1fr)", tag: 1}, {label: "When", width: "minmax(0,.7fr)", tag: 1}, {label: "", width: "minmax(0,.8fr)"}];
  out.push(card("History", "newest first", rows(cols, sorted.map(d => {
    const t = target[d.project + "\u0000" + d.env], acts = h("div", {class: "fv-acts"});
    if (serving.get(d.project + "\u0000" + d.env) === d.id) {
      const b = h("button", {class: "fv-btn warn small", type: "button", "data-rollback": d.id, text: "Roll back",
                             "aria-label": `Roll back ${d.project} ${d.env} ${d.ref}`});
      b.addEventListener("click", () => confirmRollback(b.closest(".fv"), d, rollbackTarget(deps, d), () =>
        act(b, note, alert, () => v.api("POST", PATHS.rollback(v.org, d.id), {}),
          r => {  // the hub answers with the deployment it started, which may have failed: then the one before still serves
            v.refresh();
            if (r && r.status === "failed") throw new Error(`The roll back of ${d.project} ${d.env} failed: ${d.ref} still serves. Its log says why.`);
            if (r && r.status === "queued") return `The roll back of ${d.project} ${d.env} from ${d.ref} waits for its machine: the list below shows how it goes.`;
            return `Rolled back ${d.project} ${d.env} from ${d.ref}.`;
          })));
      acts.append(b);
    }
    const log = d.log ? h("details", {class: "fv-log"}, h("summary", {text: "Log"}), h("pre", {text: d.log})) : null;
    return {item: d, cells: [
      pill(human(d.status || "unknown"), DEPLOY_TONE[d.status] || "other", ["queued", "gating", "building", "deploying"].includes(d.status)),
      h("div", {}, h("span", {class: "fv-main", text: `${d.project} · ${d.env}`}), " ", h("span", {class: "fv-mono", text: d.ref || ""}),
        t ? h("div", {class: "fv-mut", text: `${t.target_kind} · ${t.target_ref}${t.machine ? " · on " + (t.machine_name || "a machine that is gone") : ""}`}) : null, log),
      h("span", {class: d.gate && /^red/.test(d.gate) ? "fv-dim" : "fv-mut", text: d.gate || "not gated yet"}),
      h("span", {class: "fv-mut", text: ago(d.at)}), acts]};
  }), d => ({"data-deployment": d.id}))));
  return out;
});

// ---- providers: add one (its key goes to the hub once and is never shown again), probe it ----
function providerUi(v) {  // built once per render: what is typed and the last answer survive each re-read
  const note = say(), alert = warn();
  const kind = h("select", {name: "kind"}, KINDS.map(([k, name]) => h("option", {value: k, text: name})));
  const name = h("input", {name: "name", type: "text", placeholder: "work-anthropic", autocomplete: "off", spellcheck: "false"});
  const key = h("input", {name: "key", type: "password", autocomplete: "off", spellcheck: "false", placeholder: "never shown again"});
  const base = h("input", {name: "base_url", type: "url", autocomplete: "off", spellcheck: "false"});
  const baseLabel = h("span");
  const hint = () => { const local = LOCAL.has(kind.value);  // a server of your own needs its address; a vendor has its own
    base.placeholder = local ? "server address" : "vendor default";
    baseLabel.textContent = local ? "Base URL (required)" : "Base URL (optional)"; };
  kind.addEventListener("change", hint);
  hint();
  const f = form("provider", "Add a provider", [field("Kind", kind), field("Name", name), field("API key", key),
    h("label", {class: "fv-f"}, baseLabel, base)], "Add provider");
  f.addEventListener("submit", ev => {
    ev.preventDefault();
    const body = {kind: kind.value, name: name.value.trim(), key: key.value};
    if (base.value.trim()) body.base_url = base.value.trim();
    key.value = "";  // the key leaves the page with this request, refused or not: it is typed again, never kept
    if (!body.name) { alert.textContent = "Give the provider a name."; note.textContent = ""; return; }
    if (LOCAL.has(body.kind) && !body.base_url) { alert.textContent = `${KIND[body.kind].name} needs a base URL.`; note.textContent = ""; return; }
    act(f.querySelector("button[type=submit]"), note, alert, () => v.api("POST", PATHS.providers(v.org), body),
      r => { name.value = ""; base.value = ""; v.refresh(); const p = r && (r.provider || r) || {};
             return `Added ${p.name || body.name} (${KIND[body.kind].name}); its key is stored on the hub.`; });
  });
  return {card: card("Add a provider", "Anthropic, OpenAI, OpenRouter, LiteLLM, local servers or any compatible API", f, note, alert)};
}
const providers = view("providers", "Providers", 70, ["provider.added", "provider.removed", "provider.probed"],
  (api, org) => api("GET", PATHS.providers(org)).then(j => list(j, "providers")), (ps, v) => {
  v.sub.textContent = `${plural(ps.length, "provider")} · keys stay on the hub`;
  const ui = v.memo.add || (v.memo.add = providerUi(v));
  const out = [ui.card];
  if (!ps.length) { out.push(card("Providers", null, empty("No provider yet", "Add one above: the hub keeps its key and routes calls through it."))); return out; }
  const cols = [{label: "Provider", width: "minmax(0,1.4fr)", cls: "wide"}, {label: "Endpoint", width: "minmax(0,1.3fr)", tag: 1},
                {label: "Added", width: "minmax(0,.6fr)", tag: 1}, {label: "", width: "minmax(0,1fr)"}];
  out.unshift(h("div", {class: "fv-kpis"}, kpi("Providers", String(ps.length), plural(new Set(ps.map(p => p.kind)).size, "kind"), "violet"),
    kpi("Self-hosted", String(ps.filter(p => LOCAL.has(p.kind)).length), "your servers and proxies", "green"),
    kpi("Hosted", String(ps.filter(p => !LOCAL.has(p.kind)).length), "vendor APIs", "orange")));
  out.push(card("Providers", "probe one to check its key and endpoint", rows(cols, ps.map(p => {
    const k = KIND[p.kind] || {name: p.kind, tone: "other"}, got = h("span", {class: "fv-probe", role: "status"});
    const b = h("button", {class: "fv-btn ghost small", type: "button", "data-probe": p.id, text: "Probe", "aria-label": `Probe ${p.name}`});
    b.addEventListener("click", () => {
      b.disabled = true; got.className = "fv-probe"; got.textContent = "probing…";
      v.api("POST", PATHS.probe(v.org, p.id), {}).then(r => {
        if (!v.life.alive) return;
        const ok = r && r.ok !== false;
        got.className = "fv-probe " + (ok ? "ok" : "bad");
        got.textContent = ok ? ["ok", fin(r.latency_ms) ? r.latency_ms + " ms" : null, fin(r.models) ? plural(r.models, "model") : null].filter(Boolean).join(" · ")
                             : "failed" + (r && r.error ? ": " + (r.error.message || r.error) : "");
      }, e => { if (v.life.alive) { got.className = "fv-probe bad"; got.textContent = "failed: " + (e && e.message || e); } })
        .finally(() => { b.disabled = false; });
    });
    return {item: p, cells: [
      h("div", {}, pill(k.name, k.tone), " ", h("span", {class: "fv-main", text: p.name})),
      h("span", {class: p.base_url ? "fv-mono fv-dim" : "fv-mut", text: p.base_url_hidden ? "hidden" : (p.base_url || "vendor default")}),
      h("span", {class: "fv-mut", text: ago(p.created_at)}),
      h("div", {class: "fv-acts"}, got, b)]};
  }), p => ({"data-provider": p.id}))));
  return out;
});

// ---- work tree (T-10619): a request, its tasks, their lanes, the lanes' commits and trains, and the trunk they land on ----
// The hub folds the org's recorded lane events into the tree (GET orgs/{org}/tree[/{n}]); this draws it as SVG, built with DOM
// calls (no innerHTML, no style attributes: the page runs under a strict CSP). A node's colour is its state-* class
// (factory.css). requestAnimationFrame moves nodes to their new place when the tree changes, grows a new one in and runs a
// pulse along the edge of each lane that is working. The zoom control scales the drawing; the scrubber replays the
// recorded events up to any point (the hub answers each cut), and Replay steps through them.
const SVGNS = "http://www.w3.org/2000/svg";
const TREE_EVENTS = ["lane.new", "lane.stage", "lane.commit", "lane.land", "train.gate"];
const COL = 200, ROW = 30, MARGIN = 28, MOVE_MS = 420, STEP_MS = 520;
const DEPTH = {request: 0, task: 1, lane: 2, commit: 3, train: 3, trunk: 4};
function sv(tag, props, ...kids) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in props || {}) {
    const v = props[k];
    if (v == null || v === false) continue;
    if (k === "text") e.textContent = String(v);
    else if (/^(style|on)/i.test(k)) throw new Error("views: no " + k + " attribute under the CSP");
    else e.setAttribute(k, String(v));
  }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c);
  return e;
}
const clipName = (s, n) => s.length > n ? s.slice(0, n - 1) + "…" : s;
const reduced = () => !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
const ease = t => 1 - Math.pow(1 - t, 3);

// where each node goes: depth picks the column, the leaves take the rows in order, a parent sits at the middle of its children
function treeLayout(tree) {
  const nodes = [], edges = [];
  let row = 0;
  const place = (n, parent) => {
    const rec = {n, id: n.kind + ":" + n.id, x: MARGIN + (DEPTH[n.kind] || 0) * COL, y: 0};
    nodes.push(rec);
    const kids = (n.children || []).map(c => place(c, rec));
    rec.y = kids.length ? (kids[0].y + kids[kids.length - 1].y) / 2 : MARGIN + (row++) * ROW;
    if (parent) edges.push({a: parent, b: rec});
    return rec;
  };
  const root = place(tree.root, null);
  const trunk = {n: tree.trunk, id: "trunk:trunk", x: MARGIN + DEPTH.trunk * COL, y: root.y};
  nodes.push(trunk);
  const landed = new Set(tree.trunk.landed || []);
  for (const r of nodes) if (r.n.kind === "lane" && landed.has(r.n.id)) edges.push({a: r, b: trunk});
  if (landed.size) trunk.y = Math.max(MARGIN, nodes.filter(r => r.n.kind === "lane" && landed.has(r.n.id)).reduce((s, r) => s + r.y, 0) / landed.size);
  const bottom = nodes.reduce((y, r) => Math.max(y, r.y), -Infinity);
  return {nodes, edges, width: MARGIN * 2 + 4 * COL + 150, height: bottom + MARGIN * 2};
}
const edgePath = (a, b) => {
  const x1 = a.x + 8, x2 = b.x - 8, m = (x1 + x2) / 2;
  return `M${x1} ${a.y}C${m} ${a.y} ${m} ${b.y} ${x2} ${b.y}`;
};
const nodeTip = n => [n.kind, n.label, n.stage && "stage " + n.stage, n.project, n.machine, n.subject,
  n.gates && n.gates.length && n.gates.map(g => `${g.gate} ${g.result}`).join(", ")].filter(Boolean).join(" · ") + " · " + n.state;

function treeWidget(v) {
  const w = {cut: null, total: 0, upto: 0, shown: null, busy: false, asked: 0, zoom: 100, play: 0, marks: new Map(), links: [], raf: 0, beat: 0};
  const svg = sv("svg", {class: "wt-svg", role: "group", "aria-label": "Work tree drawing", focusable: "false"});
  const gEdges = sv("g", {class: "wt-edges"}), gPulse = sv("g", {class: "wt-pulses"}), gNodes = sv("g", {class: "wt-nodes"});
  svg.append(gEdges, gPulse, gNodes);
  const stage = h("div", {class: "wt-stage", "data-scroll": "", tabindex: "0", role: "region", "aria-label": "Work tree, scrolls both ways"}, svg);
  const note = h("p", {class: "fv-mut wt-note", role: "status", "aria-live": "polite"});
  const zoomIn = h("input", {type: "range", min: "40", max: "220", step: "10", value: "100", id: "wt-zoom", class: "wt-range"});
  const scrub = h("input", {type: "range", min: "0", max: "0", step: "1", value: "0", id: "wt-scrub", class: "wt-range", "aria-valuetext": "no events"});
  const where = h("span", {class: "wt-where", "aria-hidden": "true"});
  const playBtn = h("button", {class: "fv-btn ghost small", type: "button", "data-play": "", text: "Replay"});
  const bigger = h("button", {class: "fv-btn ghost small", type: "button", "aria-label": "Zoom in", text: "+"});
  const smaller = h("button", {class: "fv-btn ghost small", type: "button", "aria-label": "Zoom out", text: "−"});
  const fit = h("button", {class: "fv-btn ghost small", type: "button", text: "Fit"});
  const live = h("button", {class: "fv-btn ghost small", type: "button", "data-live": "", text: "Live"});
  const bar = h("div", {class: "wt-bar"},
    h("div", {class: "wt-ctl"}, h("label", {for: "wt-zoom", text: "Zoom"}), smaller, zoomIn, bigger, fit),
    h("div", {class: "wt-ctl wt-ctl-scrub"}, h("label", {for: "wt-scrub", text: "Replay"}), playBtn, scrub, where, live));
  w.root = h("div", {class: "wt", "data-tree": ""}, bar, stage, note);

  const setZoom = z => {
    w.zoom = Math.max(40, Math.min(220, Math.round(z / 10) * 10));
    zoomIn.value = String(w.zoom);
    if (w.size) {  // CSSOM sizes (the shell's icon rule sets every svg to 18px, and beats a width attribute)
      const px = k => String(Math.round(w.size[k] * w.zoom / 100));
      svg.setAttribute("width", px(0)); svg.setAttribute("height", px(1));
      svg.style.width = px(0) + "px"; svg.style.height = px(1) + "px";
    }
  };
  zoomIn.addEventListener("input", () => setZoom(+zoomIn.value));
  bigger.addEventListener("click", () => setZoom(w.zoom + 20));
  smaller.addEventListener("click", () => setZoom(w.zoom - 20));
  fit.addEventListener("click", () => { if (w.size) setZoom(100 * Math.max(40, stage.clientWidth - 8) / w.size[0]); });

  function drawFrame(now) {  // moves what is moving, pulses along the working lanes; stops itself when nothing moves
    w.raf = 0;
    if (!v.life.alive) return;  // the view was left: no loop outlives it
    let moving = false;
    for (const m of w.marks.values()) {
      if (m.t0 == null) continue;
      const p = Math.min(1, (now - m.t0) / MOVE_MS), e = ease(p);
      m.x = m.fx + (m.tx - m.fx) * e;
      m.y = m.fy + (m.ty - m.fy) * e;
      m.g.setAttribute("transform", `translate(${m.x.toFixed(1)} ${m.y.toFixed(1)})`);
      m.g.setAttribute("opacity", String(m.born ? e : 1));
      if (p >= 1) m.t0 = null; else moving = true;
    }
    if (moving) for (const l of w.links) l.path.setAttribute("d", edgePath(l.a, l.b));
    if (!moving && now - w.beat < 33) { w.raf = requestAnimationFrame(drawFrame); return; }  // pulses at about 30 a second
    w.beat = now;
    for (const l of w.links) {
      if (!l.pulse) continue;
      const len = l.path.getTotalLength(), t = ((now % 2400) / 2400);
      const pt = l.path.getPointAtLength(len * t);
      l.pulse.setAttribute("cx", pt.x.toFixed(1));
      l.pulse.setAttribute("cy", pt.y.toFixed(1));
    }
    if (moving || w.links.some(l => l.pulse)) w.raf = requestAnimationFrame(drawFrame);
  }
  const kick = () => { if (!w.raf && !document.hidden) w.raf = requestAnimationFrame(drawFrame); };

  function paint(tree) {
    const lay = treeLayout(tree), still = reduced(), seen = new Set();
    w.size = [lay.width, lay.height];
    svg.setAttribute("viewBox", `0 0 ${lay.width} ${lay.height}`);
    setZoom(w.zoom);
    const now = performance.now();
    for (const r of lay.nodes) {
      seen.add(r.id);
      let m = w.marks.get(r.id);
      const first = !m;
      if (first) {
        const g = sv("g", {class: "wt-n", "data-kind": r.n.kind, "data-id": r.n.id},
          sv("title"), sv("circle", {r: r.n.kind === "request" ? 9 : r.n.kind === "trunk" ? 8 : 6}),
          sv("text", {x: -6, y: -12}));
        gNodes.append(g);
        m = {g, x: r.x, y: r.y, fx: r.x, fy: r.y, tx: r.x, ty: r.y, t0: null, born: false};
        w.marks.set(r.id, m);
      }
      m.rec = r;
      m.g.setAttribute("class", `wt-n state-${r.n.state}`);
      m.g.firstChild.textContent = nodeTip(r.n);
      m.g.lastChild.textContent = clipName(r.n.label, 22);
      m.fx = first ? r.x - (first && !still && r.n.kind !== "request" ? 24 : 0) : m.x;
      m.fy = first ? r.y : m.y;
      m.tx = r.x; m.ty = r.y; m.born = first && !still;
      if (still || (!first && Math.abs(m.x - r.x) < .5 && Math.abs(m.y - r.y) < .5)) {
        m.x = r.x; m.y = r.y; m.t0 = null;
        m.g.setAttribute("transform", `translate(${r.x} ${r.y})`);
        m.g.setAttribute("opacity", "1");
      } else { m.t0 = now; if (first) m.g.setAttribute("opacity", "0"); }
    }
    for (const [id, m] of [...w.marks]) if (!seen.has(id)) { m.g.remove(); w.marks.delete(id); }
    gEdges.replaceChildren(); gPulse.replaceChildren(); w.links = [];
    for (const e of lay.edges) {
      const a = w.marks.get(e.a.id), b = w.marks.get(e.b.id);
      const path = sv("path", {class: `wt-e state-${e.b.n.state}`, d: edgePath(a, b)});
      gEdges.append(path);
      const working = !still && gPulse.childNodes.length < 24 && (e.b.n.kind === "lane" || e.b.n.kind === "train") && ["running", "review", "train"].includes(e.b.n.state);
      const pulse = working ? sv("circle", {class: `wt-pulse state-${e.b.n.state}`, r: 2.6}) : null;
      if (pulse) gPulse.append(pulse);
      w.links.push({a, b, path, pulse});
    }
    kick();
  }

  const label = () => {
    const c = w.counts || {};
    const text = w.total ? `event ${w.upto} of ${w.total}${w.at ? " · " + w.at.replace("T", " ").replace(/Z$/, " UTC") : ""}` : "no events recorded";
    where.textContent = text;
    scrub.setAttribute("aria-valuetext", text);
    note.textContent = !w.shown ? "" : !c.tasks ? "Nothing recorded yet. Lanes, commits and trains appear here as machines report them."
      : `${plural(c.tasks, "task")}, ${plural(c.lanes, "lane")}, ${plural(c.commits, "commit")}, ${plural(c.trains, "train")}`
        + (c.commits ? "" : " · no commit event recorded yet, so none is drawn") + (w.shown.cut ? " · the drawing keeps the latest tasks" : "");
    live.disabled = w.cut === null;
    playBtn.textContent = w.play ? "Pause" : "Replay";
  };
  const take = (j, n) => {
    w.shown = j.tree; w.counts = j.tree.counts; w.upto = j.upto; w.at = j.at || "";
    w.total = n == null ? j.total : Math.max(w.total, j.total);  // a cut can arrive after a newer live count
    scrub.max = String(w.total); scrub.value = String(j.upto);
    paint(j.tree);
    label();
  };
  function ask(n) {  // the tree after n events; an answer for an older ask is dropped
    const mine = ++w.asked;
    if (n == null) { w.busy = false; return v.refresh(); }  // Live shares the event read and invalidates older cuts
    w.busy = true;
    return v.api("GET", PATHS.tree(v.org, n)).then(j => { if (v.life.alive && mine === w.asked) take(j, n); },
      e => { if (v.life.alive && mine === w.asked) note.textContent = "Could not read that cut: " + (e && e.message || e); })
      .finally(() => { if (mine === w.asked) w.busy = false; });
  }
  scrub.addEventListener("input", () => { stopPlay(); w.cut = +scrub.value >= w.total ? null : +scrub.value; ask(w.cut == null ? null : w.cut); });
  live.addEventListener("click", () => { stopPlay(); w.cut = null; ask(null); });
  function stopPlay() { if (w.play) { cancelAnimationFrame(w.play); w.play = 0; } playBtn.textContent = "Replay"; }
  playBtn.addEventListener("click", () => {
    if (w.play) { stopPlay(); return; }
    if (!w.total) return;
    w.cut = w.cut == null || w.cut >= w.total ? 0 : w.cut;
    let last = 0;
    const step = now => {
      if (!v.life.alive) return;
      if (now - last >= STEP_MS && !w.busy) {
        last = now;
        w.cut = Math.min(w.total, w.cut + 1);
        const done = w.cut >= w.total;
        const reading = ask(w.cut);
        if (done) {
          w.play = 0;
          const mine = w.asked;
          reading.then(() => {
            if (!v.life.alive || mine !== w.asked) return;
            w.cut = null; stopPlay(); label();
            if (w.upto < w.total) v.refresh();  // a live refresh advanced the end during the last frame
          });
          return;
        }
      }
      w.play = requestAnimationFrame(step);
    };
    w.play = requestAnimationFrame(step);
    playBtn.textContent = "Pause";
  });
  w.feed = j => {  // the latest tree from the view's refresh: shown unless a replay holds an earlier cut
    if (w.cut === null) take(j, null);
    else { w.total = Math.max(w.total, j.total); scrub.max = String(w.total); label(); }
  };
  const wake = () => { if (!document.hidden) kick(); };
  document.addEventListener("visibilitychange", wake);
  v.end(() => {
    document.removeEventListener("visibilitychange", wake);
    if (w.raf) cancelAnimationFrame(w.raf);
    stopPlay();
  });
  return w;
}

const tree = view("tree", "Work tree", 25, TREE_EVENTS, (api, org) => api("GET", PATHS.tree(org)), (j, v) => {
  const w = v.memo.tree || (v.memo.tree = treeWidget(v));
  const c = j.tree.counts;
  v.sub.textContent = c.tasks ? `${plural(c.tasks, "task")}, ${plural(c.lanes, "lane")}, ${plural(j.total, "event")} recorded` : "nothing recorded yet";
  w.feed(j);
  if (!c.tasks && w.cut === null) return empty("Nothing recorded yet", "Lanes, their commits and trains appear here as machines report them.");
  return w.root;
}, 1500);

// ---- changes (T-10618): a page for each change, a task, a lane, a commit or a train, with its diff, evidence, findings and tests ----
// The list is the work tree's tasks, lanes and trains; the page is GET orgs/{org}/changes/{kind}/{id} (the address keeps the choice:
// #/orgs/{org}/changes?kind=lane&id=T-1). A diff is drawn only when the hub recorded one with the commit; nothing is invented.
const CHANGE_KINDS = ["task", "lane", "commit", "train"];
const CHANGE_TONE = { __proto__: null, queued: "pale", running: "blue", review: "violet", train: "amber", landed: "green", failed: "red"};
const NOTE_TITLE = { __proto__: null, evidence: "Evidence", finding: "Review findings", test: "Tests"};
const NOTE_TONE = { __proto__: null, pass: "green", fail: "red", open: "amber"};
const LIST_CAP = 400;
const KEYWORDS = new Set(("abstract and as assert async await break case catch class const continue def default del do elif else enum except " +
  "export extends false finally fn for from func function global if impl import in interface is lambda let match new nil none not null of or " +
  "pass pub raise return self static struct super switch this throw true try type typeof undefined use var void while with yield").split(" "));
const HASH_LANGS = new Set(["py", "sh", "bash", "yml", "yaml", "toml", "rb", "mk", "conf"]);
const SLASH_LANGS = new Set(["js", "mjs", "ts", "tsx", "jsx", "c", "h", "cc", "cpp", "go", "rs", "java", "css", "json"]);
const TOKEN = /("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|(\b\d[\d_.]*\b)|([A-Za-z_][A-Za-z0-9_]*)/g;
const changeHref = (org, kind, id) => `#/orgs/${enc(org)}/changes?kind=${enc(kind)}&id=${enc(id)}`;

function commentAt(text, mark) {  // where a line comment starts outside a string, or -1
  let q = "";
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === "\\") i++; else if (c === q) q = ""; continue; }
    if (c === '"' || c === "'" || c === "`") q = c;
    else if (text.startsWith(mark, i)) return i;
  }
  return -1;
}
function highlight(text, ext) {  // a line's text as nodes: comments, strings, numbers and keywords in spans; text is never HTML
  const hash = HASH_LANGS.has(ext), slash = SLASH_LANGS.has(ext);
  if (!hash && !slash) return [text];
  const at = commentAt(text, hash ? "#" : "//"), code = at < 0 ? text : text.slice(0, at), out = [];
  let last = 0;
  for (const m of code.matchAll(TOKEN)) {
    const cls = m[1] ? "tk-s" : m[2] ? "tk-n" : KEYWORDS.has(m[3]) ? "tk-k" : "";
    if (!cls) continue;
    if (m.index > last) out.push(code.slice(last, m.index));
    out.push(h("span", {class: cls, text: m[0]}));
    last = m.index + m[0].length;
  }
  if (last < code.length) out.push(code.slice(last));
  if (at >= 0) out.push(h("span", {class: "tk-c", text: text.slice(at)}));
  return out;
}
function parseDiff(text) {  // a unified diff as files [{path, add, del, lines: [{t: hunk|ctx|add|del, a, b, text}]}]
  const files = [], rows = String(text).split("\n"), name = s => s.replace(/^[ab]\//, "").replace(/\t.*$/, "");
  let f = null, a = 0, b = 0;
  const start = (path, git) => { f = {path, git, add: 0, del: 0, lines: [], body: false}; files.push(f); };
  for (let i = 0; i < rows.length; i++) {
    const raw = rows[i], git = /^diff --git a\/(.+?) b\/(.+)$/.exec(raw);
    if (git) { start(git[2], true); continue; }
    // a file without a "diff --git" line starts at its --- / +++ pair; inside a hunk a lone "--- x" is a deleted line
    if (raw.startsWith("--- ") && (!f || !f.body || (!f.git && (rows[i + 1] || "").startsWith("+++ ")))) {
      if (!f || f.body || !f.git) start(name(raw.slice(4)), false);
      continue;
    }
    if (!f || !f.body && !raw.startsWith("@@")) {
      if (f && raw.startsWith("+++ ") && raw.slice(4, 13) !== "/dev/null") f.path = name(raw.slice(4));  // the header names the new path
      continue;
    }
    const hunk = /^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@/.exec(raw);
    if (hunk) { f.body = true; a = +hunk[1]; b = +hunk[2]; f.lines.push({t: "hunk", text: raw}); continue; }
    if (raw === "" || raw[0] === "\\" || !f.body) continue;
    if (raw[0] === "+") { f.lines.push({t: "add", b: b++, text: raw.slice(1)}); f.add++; }
    else if (raw[0] === "-") { f.lines.push({t: "del", a: a++, text: raw.slice(1)}); f.del++; }
    else f.lines.push({t: "ctx", a: a++, b: b++, text: raw.slice(1)});
  }
  return files.filter(x => x.lines.length);
}
const extOf = path => (/\.([A-Za-z0-9]+)$/.exec(path) || [])[1] || "";
function unifiedRows(file) {
  const ext = extOf(file.path);
  return file.lines.map(l => h("div", {class: "ch-line " + l.t},
    h("span", {class: "ch-n", text: l.a == null ? "" : l.a}), h("span", {class: "ch-n", text: l.b == null ? "" : l.b}),
    l.t === "hunk" ? h("span", {text: l.text}) : h("span", {}, l.t === "add" ? "+" : l.t === "del" ? "-" : " ", highlight(l.text, ext))));
}
function splitRows(file) {  // each run of deletions sits beside the run of additions that follows it
  const ext = extOf(file.path), rows = [];
  const half = (l, side) => l ? h("div", {class: "ch-half " + l.t}, h("span", {class: "ch-n", text: l[side] == null ? "" : l[side]}),
    h("span", {}, highlight(l.text, ext))) : h("div", {class: "ch-half"}, h("span", {class: "ch-n"}), h("span"));
  for (let i = 0; i < file.lines.length;) {
    const l = file.lines[i];
    if (l.t === "hunk") { rows.push(h("div", {class: "ch-half hunk"}, h("span", {class: "ch-n"}), h("span", {text: l.text}))); i++; continue; }
    if (l.t === "ctx") { rows.push(half(l, "a"), half(l, "b")); i++; continue; }
    const dels = [], adds = [];
    while (i < file.lines.length && file.lines[i].t === "del") dels.push(file.lines[i++]);
    while (i < file.lines.length && file.lines[i].t === "add") adds.push(file.lines[i++]);
    for (let k = 0; k < Math.max(dels.length, adds.length); k++) rows.push(half(dels[k], "a"), half(adds[k], "b"));
  }
  return rows;
}
const diffMode = () => { try { return localStorage.getItem("sampo-factory-diff") === "split" ? "split" : "unified"; } catch (e) { return "unified"; } };
function diffBlock(text, cut, blocks) {  // one commit's diff: a folded card per file, repainted when the mode switches
  const files = parseDiff(text), root = h("div", {class: "ch-diff", "data-diff": ""});
  const paint = mode => root.querySelectorAll(".ch-code").forEach((c, i) => {
    c.className = "ch-code" + (mode === "split" ? " ch-split" : "");
    c.replaceChildren(...(mode === "split" ? splitRows(files[i]) : unifiedRows(files[i])));
  });
  for (const f of files) {
    root.append(h("details", {class: "ch-file", open: true},
      h("summary", {}, h("span", {text: f.path}), h("span", {class: "ch-add", text: "+" + f.add}), h("span", {class: "ch-del", text: "-" + f.del})),
      h("div", {class: "ch-code", role: "region", "aria-label": "Changes in " + f.path, "data-scroll": "", tabindex: "0"})));
  }
  if (!files.length) root.append(h("p", {class: "fv-sub", text: "The recorded diff holds no changed lines."}));
  if (cut) root.append(h("p", {class: "fv-sub", "data-cut": "", text: "The diff is longer than the hub keeps: it is cut here."}));
  blocks.push({paint});
  paint(diffMode());
  return root;
}
function noteCards(notes) {
  return ["evidence", "finding", "test"].map(k => {
    const mine = notes.filter(n => n.note === k);
    return h("section", {class: "ch-sec", "data-notes": k}, h("h4", {text: NOTE_TITLE[k]}),
      mine.length ? h("ul", {class: "ch-rows"}, mine.map(n => h("li", {}, pill(n.result, NOTE_TONE[n.result] || "other"),
        h("span", {text: n.text}), h("span", {class: "fv-mut", text: n.lane})))) : h("p", {class: "fv-sub", text: "None recorded."}));
  });
}
const RUN_TONE = { __proto__: null, closed: "green", blocked: "amber", error: "red"};
function runCard(runs) {  // T-2740: a task's `sampo code` runs, as its machines last reported them
  const line = r => [plural(r.steps || 0, "step"), r.fixes ? plural(r.fixes, "fix round") : null, `${r.refused || 0} refused`,
    r.checks ? `${r.passed || 0} of ${r.checks} checks passed` : "no check ran", r.machine].filter(Boolean).join(" · ");
  return h("section", {class: "ch-sec", "data-runs": ""}, h("h4", {text: plural(runs.length, "code run")}),
    h("ul", {class: "ch-rows"}, runs.map(r => h("li", {}, pill(human(r.state), RUN_TONE[r.state] || "blue"),
      h("span", {text: line(r)}), h("span", {class: "fv-mut", text: r.at ? ago(r.at) : ""})))));
}
function changeDetail(c, org) {
  const blocks = [], crumbs = h("nav", {class: "ch-crumbs", "aria-label": "Where this change sits"},
    c.crumbs.flatMap((k, i) => [i ? "›" : null, h("a", {href: changeHref(org, k.kind, k.id), text: `${k.kind} ${k.label}`})]));
  const box = h("div", {}, c.crumbs.length ? crumbs : null,
    h("div", {class: "ch-title"}, pill(c.kind, "other"), h("h3", {text: c.label}), pill(human(c.state), CHANGE_TONE[c.state] || "other")));
  if (c.lanes.length) box.append(h("section", {class: "ch-sec", "data-lanes": ""}, h("h4", {text: plural(c.lanes.length, "lane")}),
    h("ul", {class: "ch-rows"}, c.lanes.map(l => h("li", {}, h("a", {class: "ch-go fv-mono", href: changeHref(org, "lane", l.id), text: l.id}),
      pill(human(l.state), CHANGE_TONE[l.state] || "other"), h("span", {class: "fv-mut", text: [l.stage, l.project, l.machine].filter(Boolean).join(" · ")}),
      l.train ? h("a", {class: "ch-go", href: changeHref(org, "train", l.train), text: "train " + l.train}) : null)))));
  if (c.gates) box.append(h("section", {class: "ch-sec", "data-gates": ""}, h("h4", {text: plural(c.gates.length, "gate")}),
    c.gates.length ? h("div", {class: "fv-chips"}, c.gates.map(g => h("span", {class: "fv-chip", text: `${g.gate} · ${g.result}`}))) : h("p", {class: "fv-sub", text: "No gate has reported yet."})));
  const modes = h("div", {class: "ch-mode", role: "group", "aria-label": "How a diff is drawn"}, ["unified", "split"].map(m => {
    const b = h("button", {class: "fv-btn ghost small", type: "button", "data-mode": m, text: m[0].toUpperCase() + m.slice(1), "aria-pressed": String(diffMode() === m)});
    b.addEventListener("click", () => {
      try { localStorage.setItem("sampo-factory-diff", m); } catch (e) { /* kept for this page only */ }
      blocks.forEach(x => x.paint(m));
      modes.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
    });
    return b;
  }));
  if (c.kind === "lane" || c.kind === "commit") {
    box.append(h("div", {class: "ch-sec"}, h("h4", {text: plural(c.commits.length, "commit")}), c.commits.length ? modes : null));
    if (!c.commits.length) box.append(h("p", {class: "fv-sub", "data-nocommits": "", text: "No commit has been recorded for this change yet."}));
    for (const k of c.commits) {
      const head = h("div", {class: "ch-title"}, h("a", {class: "ch-go fv-mono", href: changeHref(org, "commit", k.sha), text: k.sha.slice(0, 7)}),
        h("span", {text: k.subject || "(no subject)"}), h("span", {class: "fv-mut", text: ago(k.ts)}));
      box.append(h("section", {class: "ch-sec", "data-commit": k.sha}, head,
        k.has_diff ? diffBlock(k.diff, k.cut, blocks) : h("p", {class: "fv-sub", "data-nodiff": "", text: "No diff was recorded with this commit."})));
    }
  } else if (c.commits.length) {
    box.append(h("section", {class: "ch-sec", "data-commits": ""}, h("h4", {text: plural(c.commits.length, "commit")}),
      h("ul", {class: "ch-rows"}, c.commits.map(k => h("li", {}, h("a", {class: "ch-go fv-mono", href: changeHref(org, "commit", k.sha), text: k.sha.slice(0, 7)}),
        h("span", {text: k.subject || "(no subject)"}), h("span", {class: "fv-mut", text: k.has_diff ? "diff recorded" : "no diff recorded"}))))));
  }
  if (c.runs && c.runs.length) box.append(runCard(c.runs));
  box.append(...noteCards(c.notes));
  return box;
}
function changeList(tree, org, sel, crumbed) {
  const rows = [], trains = new Set();
  for (const t of tree.root.children) {
    rows.push(["task", t.id, t.state, 0]);
    for (const l of t.children) {
      rows.push(["lane", l.id, l.state, 1]);
      for (const k of l.children) if (k.kind === "train" && !trains.has(k.id)) { trains.add(k.id); rows.push(["train", k.id, k.state, 1]); }
    }
  }
  const shown = rows.slice(0, LIST_CAP);
  return h("div", {}, h("ul", {class: "ch-list", "data-list": ""}, shown.map(([kind, id, state, depth]) => {
    const here = sel && ((sel.kind === kind && sel.id === id) || crumbed.some(c => c.kind === kind && c.id === id && sel.kind === "commit"));
    return h("li", {}, h("a", {class: "ch-d" + depth, href: changeHref(org, kind, id), "aria-current": here ? "page" : null, "data-kind": kind, "data-id": id},
      h("span", {class: "ch-k", text: kind}), h("span", {class: "ch-name", text: id, title: id}), pill(human(state), CHANGE_TONE[state] || "other")));
  })), rows.length > LIST_CAP ? h("p", {class: "fv-sub", text: `${rows.length - LIST_CAP} more are left out of this list: open one by its address.`}) : null);
}
function wantedChange() {
  const q = /\?(.*)$/.exec(location.hash || ""), p = new URLSearchParams(q ? q[1] : "");
  const kind = p.get("kind"), id = p.get("id");
  return kind && id && CHANGE_KINDS.includes(kind) ? {kind, id} : null;
}
const changes = view("changes", "Changes", 26, TREE_EVENTS.concat(["lane.note"]), (api, org) => {
  const sel = wantedChange();
  const one = sel ? api("GET", PATHS.change(org, sel.kind, sel.id)).then(j => j.change, e => e && e.status === 404 ? null : Promise.reject(e)) : Promise.resolve(undefined);
  // A failed detail can leave the tree read running (and vice versa). Keep the pair together until both finish.
  return Promise.allSettled([api("GET", PATHS.tree(org)), one]).then(([tree, detail]) => {
    if (tree.status === "rejected") throw tree.reason;
    if (detail.status === "rejected") throw detail.reason;
    return {tree: tree.value.tree, total: tree.value.total, sel, change: detail.value};
  });
}, (d, v) => {
  const c = d.tree.counts;
  v.sub.textContent = c.tasks ? `${plural(c.tasks, "task")}, ${plural(c.lanes, "lane")}, ${plural(c.commits, "commit")}, ${plural(c.trains, "train")}` : "nothing recorded yet";
  if (!c.tasks) return empty("Nothing recorded yet", "Each task, lane, commit and train gets a page here once machines report lane events.");
  let detail;
  if (d.change) detail = changeDetail(d.change, v.org);
  else if (d.sel) detail = empty("No such change", `The hub holds no ${d.sel.kind} ${d.sel.id} in its recorded lane events.`);
  else detail = empty("Pick a change", "Open a task, lane or train on the left: its page holds its commits, diffs, evidence, findings and tests.");
  return h("div", {class: "ch", "data-sel": d.sel ? "" : null}, card("Changes", plural(c.tasks, "task"), changeList(d.tree, v.org, d.sel, d.change ? d.change.crumbs : [])),
    h("section", {class: "fv-card fx-panel", "data-detail": ""}, detail));
}, 1500);

// ---- panels: the custom panels `sampo board panel add` saved on this machine (T-3740), read again at their own cadence ----
const scheme = () => document.documentElement.dataset.scheme || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
const panels = view("panels", "Panels", 90, [], (api, org) => api("GET", PATHS.panels(org)), (d, v) => {
  const list = d.panels || [];
  v.sub.textContent = list.length ? plural(list.length, "panel") : "none yet";
  if (d.hidden) return empty("Not shown here", "Custom panels show this machine's own files, so only its owner sees them, on that machine.");
  const notes = (d.notes || []).map(n => h("p", {class: "fv-sub", role: "status", text: n}));
  if (!list.length) return [empty("No panel yet", "Add one with sampo board panel add NAME --kind KIND --title TEXT --file DATA.json"), ...notes];
  const pics = [];
  const draw = () => pics.forEach(([img, svg]) => img.setAttribute("src", "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg[scheme()])));
  const cards = list.map(p => {
    let inside = h("p", {class: "fv-sub", role: "alert", text: (p.errors || []).join("; ") || "not drawn"});
    if (p.svg) { inside = h("img", {class: "fv-panel", alt: p.title}); pics.push([inside, p.svg]); }
    const box = card(p.title, p.project || "yours", inside);
    box.setAttribute("data-panel", p.name);
    return box;
  });
  draw();
  const look = new MutationObserver(draw);  // the page's light and dark switch
  look.observe(document.documentElement, {attributes: true, attributeFilter: ["data-scheme"]});
  const next = setTimeout(v.refresh, 1000 * Math.max(5, Math.min(...list.map(p => p.every || 60))));
  v.keep(() => { look.disconnect(); clearTimeout(next); });
  return [h("div", {class: "fv-panels"}, cards), ...notes];
});

// ---- members (T-6407): who belongs to the org, with which role; an admin adds and removes them, an owner makes their sign-in tokens ----
const ROLES = [["viewer", "Sees everything in the org."], ["member", "Sees everything and proposes changes."], ["maintainer", "What a member does, and deploys, steers machines and writes to sessions."],
               ["admin", "What a maintainer does, and manages members, projects, providers and settings."], ["owner", "What an admin does, and revokes machines and makes tokens."]];
const TOKEN_DAYS = 7;  // a token can't outlive the sign-in that made it, which has 30 days at most
function memberUi(v) {  // built once per render: what is typed and the last answer survive each re-read
  const note = say(), alert = warn(), once = h("div", {"data-once": ""});
  const name = h("input", {name: "name", type: "text", autocomplete: "off", spellcheck: "false"});
  const role = h("select", {name: "role"}, ROLES.map(([r]) => h("option", {value: r, text: human(r)}))), does = h("p", {class: "fv-mut", "data-does": ""});
  const tell = () => { does.textContent = ROLES.find(([r]) => r === role.value)[1]; };
  role.value = "member";
  role.addEventListener("change", tell);
  tell();
  const f = form("member", "Add a member", [field("Name", name), field("Role", role)], "Add member");
  f.addEventListener("submit", ev => {
    ev.preventDefault();
    const body = {name: name.value.trim(), role: role.value};
    if (!body.name) { alert.textContent = "Give the member a name."; note.textContent = ""; return; }
    act(f.querySelector("button[type=submit]"), note, alert, () => v.api("POST", PATHS.members(v.org), body),
      () => { name.value = ""; v.refresh(); return `Added ${body.name}. Make a sign-in token for them in the list.`; });
  });
  return {note, alert, once, form: card("Add a member", "they sign in with a token that an owner makes", f, does)};
}
const members = view("members", "Members", 2, ["member.added", "member.updated", "member.removed"], (api, org) => api("GET", PATHS.members(org)).then(j => list(j, "members")), (ps, v) => {
  const ui = v.memo.ui || (v.memo.ui = memberUi(v)), may = v.scopes.includes("orgs:write"), owner = v.scopes.includes("tokens:admin");
  v.sub.textContent = plural(ps.length, "member");
  const root = b => b.closest(".fv"), path = m => `${PATHS.members(v.org)}/${enc(m.id)}`;
  const row = m => {
    const role = h("select", {"aria-label": `Role of ${m.name}`, "data-role": m.id}, ROLES.map(([r]) => h("option", {value: r, text: human(r), selected: r === m.role})));
    role.addEventListener("change", () => {
      const to = role.value;
      role.value = m.role;  // it shows what the hub holds until the hub has changed it
      confirmBox(root(role), "role", "Change this member's role?", [["Member", m.name], ["From", m.role], ["To", to],
        ["What happens", "tokens and sessions that hold more than the new role end at once"]], "Change", () =>
        act(role, ui.note, ui.alert, () => v.api("PATCH", path(m), {role: to}), () => { v.refresh(); return `${m.name} is ${to} now.`; }));
    });
    const token = h("button", {class: "fv-btn ghost small", type: "button", "data-token": m.id, text: "New sign-in token", "aria-label": `New sign-in token for ${m.name}`});
    token.addEventListener("click", () => act(token, ui.note, ui.alert, () => v.api("POST", PATHS.tokens(v.org), {member: m.id, ttl: TOKEN_DAYS * 86400}), r => {
      const done = h("button", {class: "fv-btn ghost small", type: "button", "data-done": "", text: "Done"});
      done.addEventListener("click", () => ui.once.replaceChildren());
      ui.once.replaceChildren(card(`Sign-in token of ${m.name}, shown this once`, `it works for ${TOKEN_DAYS} days, and ends when you sign out here`, h("p", {}, h("code", {class: "fv-mono", "data-secret": "", text: r.token})),
        h("p", {class: "fv-mut", text: "Give it to them over a channel you trust: whoever holds it is this member."}), done));
      return `Made a sign-in token for ${m.name}.`;
    }));
    const remove = h("button", {class: "fv-btn warn small", type: "button", "data-remove": m.id, text: "Remove", "aria-label": `Remove ${m.name}`});
    remove.addEventListener("click", () => confirmBox(root(remove), "remove", "Remove this member?", [["Member", m.name], ["Role", m.role],
      ["What happens", "their tokens and sessions end at once, and every token they made"]], "Remove", () =>
      act(remove, ui.note, ui.alert, () => v.api("DELETE", path(m)), () => { v.refresh(); return `${m.name} is removed.`; })));
    return {item: m, cells: [h("span", {class: "fv-main", text: m.name}), may ? role : h("span", {text: human(m.role)}),
      h("span", {class: "fv-acts"}, owner ? token : null, may ? remove : null)]};
  };
  const page = paged(v, "members", ps);
  return [ui.note, ui.alert, ui.once, card("Members", plural(ps.length, "member") + page.note,
    !ps.length ? empty("No member yet", may ? "Add one below, then make a sign-in token for them." : "An admin of the organization adds its members.") : rows([{label: "Name", width: "minmax(0,1.4fr)", cls: "wide"}, {label: "Role", width: "minmax(0,1fr)", tag: 1}, {label: "", width: "minmax(0,1.6fr)"}], page.rows.map(row),
      m => ({"data-member": m.id})), page.more), ...(may ? [ui.form] : [])];
});

// ---- projects and teams (T-6407): a member adds a project, its owner sets its repos and what each member may do on it, an admin runs the teams ----
const PROJECT_ROLES = ["viewer", "developer", "reviewer", "maintainer", "owner"];  // orgs.PROJECT_ROLES
const OWNS_ALL = new Set(["owner", "admin"]);  // these roles of the org own every project: the hub refuses to set one for them
const orgLoad = (api, org) => api("GET", PATHS.org(org)).then(o => ({members: list(o, "members"), teams: list(o, "teams"), projects: list(o, "projects")}));
function orgUi(v) {  // built once per render: what is typed and the last answer survive each re-read
  const note = say(), alert = warn();
  const send = (b, run, done) => act(b, note, alert, run, r => { v.refresh(); return done(r); });
  // a form of text fields [name, label, placeholder, type]; run gets what is typed once every field holds something
  const adder = (id, title, sub, fields, button, run, done, start) => {
    const inputs = fields.map(([name, , hint, type]) => h("input", {name, type: type || "text", placeholder: hint, autocomplete: "off", spellcheck: "false"}));
    if (start) inputs[0].value = start;
    const f = form(id, title, fields.map(([, label], i) => field(label, inputs[i])), button);
    f.addEventListener("submit", ev => {
      ev.preventDefault();
      const body = Object.fromEntries(inputs.map(i => [i.name, i.value.trim()])), empty_ = fields.find(([name]) => !body[name]);
      if (empty_) { alert.textContent = `Fill in: ${empty_[1].toLowerCase()}.`; note.textContent = ""; return; }
      send(f.querySelector("button[type=submit]"), () => run(body), () => { if (!start) inputs.forEach(i => { i.value = ""; }); return done(body); });
    });
    return card(title, sub, f);
  };
  return {note, alert, send, adder,
    project: adder("project", "Add a project", "its tasks, claims, costs and deployments are kept apart", [["name", "Name"]], "Add project",
      b => v.api("POST", PATHS.projects(v.org), b), b => `Added ${b.name}.`),
    team: adder("team", "Add a team", "a group of members", [["name", "Name"]], "Add team", b => v.api("POST", PATHS.teams(v.org), b), b => `Added ${b.name}.`)};
}
function projectForms(v, ui, p) {  // the two forms of the open project, kept while it stays open
  const kept = v.memo.forms, titles = [`Add a repo to ${p.name}`, `Rename ${p.name}`];
  if (kept && kept.id === p.id) {
    // A rename and a machine report can land while someone is entering a repo.
    // Keep the actual controls, including focus, selection and pending submits.
    if (kept.name !== p.name) {
      const input = kept.cards[1].querySelector("input[name=name]");
      if (input.value === kept.name) input.value = p.name;
      kept.cards.forEach((c, i) => {
        c.querySelector(".fv-card-t").textContent = titles[i];
        c.querySelector("form").setAttribute("aria-label", titles[i]);
      });
      kept.name = p.name;
    }
    return kept.cards;
  }
  const current = {id: p.id, name: p.name};
  current.cards = [ui.adder("repo", titles[0], "an https, ssh or git address with no password in it", [["name", "Name"], ["url", "Address", "git@host:group/repo.git", "url"]], "Add repo",
                   b => v.api("POST", PATHS.repos(v.org, p.id), b), b => `Added ${b.name}.`),
                 ui.adder("rename", titles[1], "its environments and deployments follow", [["name", "New name"]], "Rename",
                   b => v.api("PATCH", PATHS.project(v.org, p.id), b), b => `${current.name} is called ${b.name} now.`, p.name)];
  v.memo.forms = current;
  return current.cards;
}
function projectDetail(v, ui, p, members, mine) {
  const repos = list(p, "repos"), given = new Map(list(p, "roles").map(r => [r.member, r.role]));
  const repoRow = r => {
    const off = h("button", {class: "fv-btn warn small", type: "button", "data-repo-remove": r.id, text: "Remove", "aria-label": `Remove ${r.name} from ${p.name}`});
    off.addEventListener("click", () => confirmBox(off.closest(".fv"), "repo", "Remove this repo?", [["Repo", r.name], ["Project", p.name],
      ["What happens", "the hub forgets its address; the repo itself is not touched"]], "Remove", () =>
      ui.send(off, () => v.api("DELETE", PATHS.repo(v.org, p.id, r.id)), () => `${r.name} is removed.`)));
    return {item: r, cells: [h("span", {class: "fv-main", text: r.name}), h("span", {class: "fv-mono", text: r.url || "—"}), h("span", {class: "fv-acts"}, mine ? off : null)]};
  };
  const roleRow = m => {
    const own = OWNS_ALL.has(m.role), now = given.get(m.id) || "";
    if (own || !mine) return {item: m, cells: [h("span", {class: "fv-main", text: m.name}), h("span", {text: human(m.role)}), h("span", {text: own ? "owner, as an " + human(m.role) + " of the organization" : human(now || "from the organization")})]};
    const pick = h("select", {"aria-label": `Role of ${m.name} on ${p.name}`, "data-project-role": m.id},
      h("option", {value: "", text: "from the organization", selected: !now}), PROJECT_ROLES.map(r => h("option", {value: r, text: human(r), selected: r === now})));
    pick.addEventListener("change", () => {
      const to = pick.value;
      pick.value = now;  // it shows what the hub holds until the hub has changed it
      if (to === now) return;
      ui.send(pick, () => to ? v.api("PUT", PATHS.projectRole(v.org, p.id, m.id), {role: to}) : v.api("DELETE", PATHS.projectRole(v.org, p.id, m.id)),
        () => to ? `${m.name} is ${to} on ${p.name} now.` : `${m.name} has the role of the organization on ${p.name} again.`);
    });
    return {item: m, cells: [h("span", {class: "fv-main", text: m.name}), h("span", {text: human(m.role)}), pick]};
  };
  const page = paged(v, "roles", members);
  return [card(`Repos of ${p.name}`, plural(repos.length, "repo"), repos.length ? rows([{label: "Name", width: "minmax(0,1fr)", cls: "wide"}, {label: "Address", width: "minmax(0,2fr)", cls: "wide"}, {label: "", width: "minmax(0,.7fr)"}],
      repos.map(repoRow), r => ({"data-repo": r.id})) : empty("No repo yet", mine ? "Add its first repo below." : "The project's owner adds its repos.")),
    card(`Who may do what on ${p.name}`, plural(members.length, "member") + page.note, rows([{label: "Name", width: "minmax(0,1.2fr)", cls: "wide"}, {label: "In the organization", width: "minmax(0,1fr)", tag: 1},
      {label: "On this project", width: "minmax(0,1.3fr)", tag: 1}], page.rows.map(roleRow), m => ({"data-role-of": m.id})), page.more), ...(mine ? projectForms(v, ui, p) : [])];
}
async function projectsLoad(api, org) {
  const [registry, reports] = await Promise.allSettled([orgLoad(api, org), machines(api, org)]);
  if (registry.status === "rejected" && reports.status === "rejected") throw registry.reason;
  return {...registry.value, registryFailed:registry.status === "rejected", reports:reports.value};
}
const projects = view("projects", "Projects", 3, [...MACHINE_EVENTS, "project.created", "project.updated", "project.deleted", "project.role_set", "project.role_removed", "repo.added", "repo.updated", "repo.deleted",
  "team.created", "team.deleted", "team.member_added", "team.member_removed", "member.added", "member.updated", "member.removed"], projectsLoad, ({members, teams, projects: ps, registryFailed, reports}, v) => {
  const detected = reportedProjects(reports || []);
  const reported = detected.length ? projectIndex(v, detected) : reports ?
    empty("No project activity reported", "Projects appear here when a machine reports a session, task, job or lane with a project name.") :
    empty("Machine reports unavailable", "Refresh to retry loading project activity.");
  const summary = reports ? detected.length + " reported" : "Reports unavailable";
  if (registryFailed) {
    v.sub.textContent = summary;
    return [reported, empty("Registration details unavailable", "Refresh to retry loading the organization's projects and teams.")];
  }
  const ui = v.memo.ui || (v.memo.ui = orgUi(v)), runs = v.scopes.includes("orgs:write"), writes = v.scopes.includes("projects:write");
  if (detected.length && !ps.length && !teams.length) {
    v.sub.textContent = summary + " · 0 registered";
    const info = "Machine activity appears automatically. Register a project to manage its repositories and access.";
    if (!writes && !runs) return [reported, h("p", {class:"fv-mut", text:info})];
    // A report can arrive mid-edit. Reuse the disclosure and its forms.
    if (!ui.setup) ui.setup = h("details", {class:"fv-setup"},
      h("summary", {text:writes && runs ? "Set up projects and teams" : writes ? "Register a project" : "Set up teams"}),
      h("p", {class:"fv-mut", text:info}), writes ? ui.project : null, runs ? ui.team : null);
    return [ui.note, ui.alert, reported, ui.setup];
  }
  ui.setup = null;
  v.sub.textContent = `${summary} · ${ps.length} registered · ${plural(teams.length, "team")}`;
  const open = ps.find(p => p.id === v.memo.open), mine = p => writes && p.role === "owner";
  const projectRow = p => {
    const look = h("button", {class: "fv-btn ghost small", type: "button", "data-open": p.id, "aria-pressed": String(p === open), text: p === open ? "Close" : "Open", "aria-label": `${p === open ? "Close" : "Open"} ${p.name}`});
    look.addEventListener("click", () => { v.memo.open = p === open ? null : p.id; v.refresh(); });
    const off = h("button", {class: "fv-btn warn small", type: "button", "data-delete": p.id, text: "Delete", "aria-label": `Delete ${p.name}`});
    off.addEventListener("click", () => confirmBox(off.closest(".fv"), "project", "Delete this project?", [["Project", p.name], ["Repos", String(list(p, "repos").length)],
      ["What happens", "its repos and roles go from this hub for good; nothing on a machine is deleted"]], "Delete", () =>
      ui.send(off, () => v.api("DELETE", PATHS.project(v.org, p.id)), () => `${p.name} is deleted.`)));
    return {item: p, cells: [h("span", {class: "fv-main", text: p.name}), h("span", {text: plural(list(p, "repos").length, "repo")}), h("span", {text: human(p.role || "—")}),
      h("span", {class: "fv-acts"}, look, mine(p) ? off : null)]};
  };
  const teamRow = t => {
    const its = list(t, "members"), on = new Set(its.map(m => m.id)), page = paged(v, "team:" + t.id, its), rest = members.filter(m => !on.has(m.id));
    const chips = page.rows.map(m => {
      if (!runs) return h("span", {class: "fv-chip", text: m.name});
      const b = h("button", {class: "fv-chip", type: "button", "data-leave": m.id, "aria-label": `Take ${m.name} off ${t.name}`}, m.name, h("span", {"aria-hidden": "true", text: "×"}));
      b.addEventListener("click", () => ui.send(b, () => v.api("DELETE", PATHS.teamMember(v.org, t.id, m.id)), () => `${m.name} is off ${t.name}.`));
      return b;
    });
    const join = h("select", {"data-join": t.id, "aria-label": `Put a member on ${t.name}`}, h("option", {value: "", text: "Add a member"}), rest.map(m => h("option", {value: m.id, text: m.name})));
    join.addEventListener("change", () => {
      const m = rest.find(x => x.id === join.value);
      if (m) ui.send(join, () => v.api("POST", PATHS.teamMembers(v.org, t.id), {member: m.id}), () => `${m.name} is on ${t.name} now.`);
    });
    const off = h("button", {class: "fv-btn warn small", type: "button", "data-disband": t.id, text: "Delete", "aria-label": `Delete the team ${t.name}`});
    off.addEventListener("click", () => confirmBox(off.closest(".fv"), "team", "Delete this team?", [["Team", t.name], ["Members", String(its.length)],
      ["What happens", "its members stay in the organization with their roles"]], "Delete", () => ui.send(off, () => v.api("DELETE", PATHS.team(v.org, t.id)), () => `${t.name} is deleted.`)));
    return {item: t, cells: [h("span", {class: "fv-main", text: t.name}), h("div", {class: "fv-chips"}, chips.length ? chips : h("span", {class: "fv-mut", text: "nobody yet"}), page.more),
      h("span", {class: "fv-acts"}, runs && rest.length ? join : null, runs ? off : null)]};
  };
  const pp = paged(v, "projects", ps), tp = paged(v, "teams", teams);
  return [ui.note, ui.alert, reported,
    card("Registered projects", plural(ps.length, "project") + pp.note, ps.length ? rows([{label: "Name", width: "minmax(0,1.4fr)", cls: "wide"}, {label: "Repos", width: "minmax(0,.7fr)"}, {label: "Your role", width: "minmax(0,.8fr)", tag: 1}, {label: "", width: "minmax(0,1.2fr)"}],
      pp.rows.map(projectRow), p => ({"data-project": p.id})) : empty("No registrations yet", "Registration sets up repositories and access. Machine activity appears above automatically."), pp.more),
    ...(open ? projectDetail(v, ui, open, members, mine(open)) : []), ...(writes ? [ui.project] : []),
    card("Teams", plural(teams.length, "team") + tp.note, teams.length ? rows([{label: "Name", width: "minmax(0,1fr)", cls: "wide"}, {label: "Members", width: "minmax(0,2fr)", cls: "wide"}, {label: "", width: "minmax(0,1.2fr)"}],
      tp.rows.map(teamRow), t => ({"data-team": t.id})) : empty("No team yet", runs ? "Add the first one below." : "An admin of the organization adds its teams."), tp.more), ...(runs ? [ui.team] : [])];
});

// ---- what floor-looks.js (the Floor and its mechanisms, T-12280) builds its view from ----
F.kit = {view, h, sv, empty, card, pill, plural, human, model, secs, ago, span, changeHref, reportHref, reportSearch, projectLabel, projectHref, reportedProjects, atWork: stage => AT_WORK.includes(stage), machines, fin, reduced, ease, STAGE_TONE, sheet: C.sheet,
  ask: (...a) => { adopt(); confirmBox(...a); }};  // the question before an act, for the shell's own pages, which load no view's sheet

// ---- the view table ----
F.fmt = Object.assign(F.fmt || {}, {ago, span, secs});  // the shell's time wording is this one (T-12179: no second copy)
F.views = F.views || {};
for (const v of [members, projects, pipeline, sessions, tasks, queue, tree, changes, lanes, trains, claims, costs, deployments, providers, panels]) F.views[v.id] = v;
document.dispatchEvent(new CustomEvent("sampo-factory:views", {detail: {ids: Object.keys(F.views)}}));
})();
