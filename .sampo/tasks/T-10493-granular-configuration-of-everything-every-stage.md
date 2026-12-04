---
id: T-10493
type: FEATURE
tier: HUGE
status: captured
priority: normal
scope: []
depends_on: [T-10562, T-10563, T-10564, T-10565, T-10566, T-10567, T-10568, T-10569, T-10570, T-10571, T-10572]
source: user
created: 2026-12-03T19:01:12Z
updated: 2026-12-04T00:45:24Z
asked: verbatim
big_branch: big/T-10493
big_cut: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Granular configuration of everything: every stage, gate, model route, budget, cap,…
## Raw request
> FEATURE: Granular configuration of everything: every stage, gate, model route, budget, cap, schedule and integration has a named setting, layered (global, organization, project, task), shown and editable in one place, each with its default and what it changes
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
Reading 1 (chosen): one settings system for all of Sampo and the things it will grow into (non-code work T-10491, connectors T-10492, human-in-the-loop modes T-10494, the Factory T-6407): every stage, gate, model route, budget, cap, schedule and integration is a named setting in one registry, with a default and a line on what it changes; values live in four layers (machine, organization, project, task), the narrowest wins, a higher layer can pin a setting so narrower ones only tighten it; one verb (sampo config) and one local page show and edit it all, with the winning layer and the reason. It wraps the stores Sampo already has instead of moving them.
Reading 2 (ruled out): a single big config file that replaces budget.json, the profile, triggers and the UI settings. It would fork every reader and break the guard that protects settings.json; the registry points at the old stores.
Reading 3 (ruled out here): the behaviour behind the stage modes (auto, ask first, notify after, off) and where an ask is delivered: that is T-10494. This task gives those settings a home; T-10494 registers them and acts on them.
What it must reuse: settings.py and settingsserve.py (T-1496, T-1659: the UI settings schema, history, undo, share codes, and the loopback page with one-time token, cookie, Host and Origin checks), budget.py (set_caps, set_stop_percent, set_horizon), profile.py (set_standing_autonomy), triggers.py (set_row), orders.py, grants.py, models.py (resolve), core.py effective_autonomy.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every setting has a named key, a type, a default and a plain line on what it changes, held in one registry that other features register into; a secret setting holds a reference, never a value
- [ ] a value can be set at the machine, organization, project or task layer; the narrowest layer wins; explain shows each layer's value, the winner and the default
- [ ] the settings Sampo already has (spend caps, weekly stop, autonomy, drive, trigger budgets, model routes, gates, standing orders, schedules) appear in the registry and are read and written through their present stores, so nothing is migrated and nothing forks
- [ ] sampo config lists, gets, sets, unsets, explains and diffs against the defaults, at any layer, and refuses a bad value naming the key and the choices
- [ ] one local page shows every setting with its default, what it changes, the layer that wins and where each value came from, and edits post back through the same setter as the verb
- [ ] a higher layer can pin a setting so a narrower layer may only tighten it, and a loosening is refused with the reason and who pinned it
- [ ] every change is recorded with who, when, layer, old and new; the last change can be undone; named presets (for example cautious, frugal, full-auto) apply many keys at one layer after a preview
- [ ] running code reads the effective value: a task-layer budget, autonomy or route changes that one task's run and nothing else, and with no layer set behaviour is exactly as before
- [ ] the organization layer can come from the Factory's organizations (T-6407) and is served by its API
## Non-goals
- Stage modes (auto, ask first, notify after, off), ask delivery channels and run-waits: T-10494. This task provides the registry and layers those keys live in; T-10494 registers its keys through knobs.registry.register and reads them through knobs.layers.resolve.
- Connectors and their credentials: T-10492. A connector registers connector.ID.* keys; a credential key holds a reference only. No connector code here.
- Non-code task kinds and their proofs: T-10491; it registers its own gates as keys.
- The Factory hub, its store, roles and API: T-6407 (children T-10505 to T-10520). Child k11 only binds the organization layer to them and adds one route; the web page stays local until the Factory UI (T-10515, T-10518) embeds it.
- Cross-machine propagation of machine-layer values: T-4311 and T-6403 (pooled accounts). The machine layer is this machine's.
- Free-text allow and ask rules: T-10494.
- Moving or rewriting any existing store; changing settings.json (Claude Code's own file; the guard protects it).
## Approach (options → choice → why)
Complete version has: a registry of every setting with default and "what it changes"; four layers plus pins; a verb and a page; history, undo, presets; readers that honour the layers; an organization layer from the Factory; secrets never shown; sibling features that register their own keys.
Approaches: (A) one new store replacing the old ones (clean, but forks every reader and risks the guard); (B) a registry of adapters over the existing stores plus new layered files only for the layers that do not exist yet (chosen); (C) generate the page from scanning environment variables and files (177 env names found, no types or meaning, so no defaults or help); (D) extend settings.py (it is tied to the code app's tui.toml and settings.json, and two surfaces; reuse its history and page security patterns, do not stretch its schema).
Choice B. The registry is a package (plugin/lib/sampo/knobs/) so test_docs and test_rename_aliases, which demand a shim and a MASTER.md bullet per top-level module, see one entry. The machine layer for a key is the key's own existing store when it has one; layers that do not exist (organization, project, task) are small JSON files under state/config/. Order: registry, layers, the spend and autonomy catalogue, the verb (first usable), then the rest of the catalogue, history, pins, the page, readers, presets, the Factory binding.
## Risks and rollback
- A reader that switches to resolved values could change behaviour with no layer set: k9 pins "no layer, same value" with a test per reader before switching it, and keeps the old read as the fallback.
- A write to a store that the guard protects (settings.json, standing autonomy) must go through the existing setter and its guard, never around it: an adapter without a setter is read-only and says so.
- A loosening through a narrower layer defeats a pin: pins are checked in the one write path (layers.set), not in each caller.
- A secret leaking through list, export, history or the page: the secret type stores a reference name only; tests grep every output for the planted value.
- Rollback: every child adds files under plugin/lib/sampo/knobs/ and one verb; deleting the package and the verb restores today. Layer files are state, not code.
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:01:12Z created
- 2026-12-03T19:05:06Z set tier=XL
- 2026-12-03T19:05:07Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-12-03T19:07:46Z set tier=HUGE
- 2026-12-03T19:07:51Z big expand: k1=T-10562, k2=T-10563, k3=T-10564, k5=T-10565, k4=T-10566, k9=T-10567, k6=T-10568, k8=T-10569, k7=T-10570, k10=T-10571, k11=T-10572
## Follow-ups captured
## Design
note: Done = every setting Sampo has (and the ones sibling features add) is one named key in one registry; its value is resolved across machine, organization, project and task layers with pins; the verb sampo config and one local page show and edit it; running code reads the resolved value.
note: existing, reused and not copied: settings.py and settingsserve.py (T-1496, T-1659: schema checks, history and undo pattern, share codes, the loopback page with one-time token, cookie, Host and Origin checks: the page subclasses its Handler), budget.py (set_caps, set_stop_percent, set_horizon), profile.py (standing_autonomy, set_standing_autonomy), triggers.py (set_row), orders.py (load, run), grants.py, models.py (resolve), core.py (effective_autonomy), ledger.py (change events). Overlaps: T-10494 (stage modes) and T-10492 (connectors) and T-10491 (non-code kinds) register keys here and do not build a second settings store; T-6407 supplies organizations (T-10508) and the API (T-10507); T-6403 and T-4311 own cross-machine and pooled-account state, so the machine layer here is this machine only.
note: the code is a PACKAGE, plugin/lib/sampo/knobs/ with an __init__.py that imports nothing (test_docs and test_rename_aliases demand a shim and a MASTER.md bullet for every top-level module of plugin/lib/sampo; a package needs neither). Tests are plugin/tests/test_knobs_*.py, run as python3 plugin/tests/run.py NAME. Stdlib only. Catalogue modules are named cat_*.py in the package and are imported by registry.load_catalog().
note: later children never edit an earlier child's file unless they wait on it (the breakdown's after lines); one owner per file at a time.
interface: registry.Knob(key, type, default, help, changes, area, choices=None, lo=None, hi=None, secret=[REDACTED], tighten=None, layers=(machine, org, project, task), store=None); key is area.name in lowercase dotted form (budget.day, autonomy.level, route.builder, gate.coverage, stage.plan.mode, connector.slack.enabled); type is one of bool, int, float, str, choice, list, secret_ref; help is one line, changes is one line starting with the effect (for example "caps the dollars one day of agent work may spend").
interface: registry.register(knob) adds a key (a second register of the same key with a different type is an error; the same definition twice is a no-op); registry.get(key), registry.all(), registry.areas(); registry.validate(key, value) returns the cleaned value or raises registry.BadValue naming the key, the value and the choices; registry.load_catalog() imports every cat_*.py of the package and each calls register. Sibling features call register from their own module and are found by listing their module in registry.EXTRA_MODULES.
interface: tighten: None means the key has no safe direction (a pin fixes the exact value); "lower" or "higher" means a smaller or larger value is the safer one (budget.day lower, autonomy.level is a choice with an order list), so a pin sets a bound a narrower layer may move toward but not past.
interface: store: an optional Adapter(read(p) -> value or MISSING, write(p, value) or None for read-only, unset(p)); the machine layer of a key with an adapter is that adapter, so the old stores stay the source of truth; a key with no adapter keeps its machine value in state/config/machine.json.
interface: layers.resolve(key, p=None, task=None, org=None) returns Resolved(value, layer, default, chain) where chain lists (layer, value) for every layer that sets it, narrowest first; precedence task over project over org over machine over default; a pin (layer pins in state/config/pins.json for org and project) bounds the narrower layers.
interface: layers.set(layer, key, value, p=None, task=None, org=None, who=None, why=None) validates, checks the pin, writes (adapter for machine when present, else the layer file under state/config/: machine.json, org/NAME.json, project/PROJECT.json, task/T-N.json), appends one line to state/config/log.jsonl, and returns the Resolved; layers.unset likewise; the layer files hold only keys that are set, never defaults. Every refusal is layers.Refused with a reason a person can act on.
interface: layers.org_provider: an object with read(org) -> dict, write(org, key, value) and orgs() -> list; the default is the file layer; knobs/factory binding (k11) installs a Factory-backed one.
interface: secret_ref values are a name like keyring:slack-token or env:SLACK_TOKEN; every output (list, get, explain, export, history, page) prints the name, never a resolved secret.
interface: cli: knobs/cli.py main(args) behind one verb sampo config (list [AREA], get KEY, set KEY VALUE --layer L, unset, explain KEY, diff, check) with --json; later children add subcommands by adding to cli.COMMANDS in their own file and wait on the one that owns cli.py.
decision: adapters over the existing stores, not a migration: budget.json, standing autonomy, triggers rows, orders and models.json stay where they are and keep their own setters (and the guard on them).
decision: ask wins and narrower may only tighten under a pin: the same rule the safety guards use; a pin is itself set only at the org or project layer and only by the actor the layer's store allows.
decision: the task layer is read by lanes and builders through the task id in their environment (SAMPO_TASK), so a task's override follows the work into its lane without editing briefs.
decision: no value is ever read from a web request into a shell; the page and the API set through layers.set and nothing else.
## Breakdown
[k1] Setting registry: key, type, default, what it changes
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/__init__.py, plugin/lib/sampo/knobs/registry.py, plugin/tests/test_knobs_registry.py
covers: 1
criterion: the registry registers a key once, refuses a clashing second definition, validates and cleans a value by type (bool, int range, choice, list, secret_ref), names the key and the choices on a bad one, lists keys by area, and loads a sibling module listed in EXTRA_MODULES :: python3 plugin/tests/run.py test_knobs_registry
step: write the failing tests: register twice, clash, validate each type, secret_ref accepts a name and refuses a literal that looks like a token, areas(), EXTRA_MODULES load
step: write registry.py (Knob, register, get, all, areas, validate, BadValue, load_catalog, EXTRA_MODULES) and an empty-importing __init__.py
step: run the tests and the import check

[k2] Layers: machine, organization, project, task; resolve and explain
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/layers.py, plugin/tests/test_knobs_layers.py
after: k1
covers: 2
criterion: the narrowest layer wins, unset falls back one layer, explain lists every layer's value with the default, a bad value is refused before any write, layer files hold only set keys, and a key with an adapter reads and writes through it :: python3 plugin/tests/run.py test_knobs_layers
step: write the failing tests over a scratch home: four layers, precedence, unset, chain order, adapter read and write, bad value, org_provider swapped for a fake
step: write layers.py (Resolved, resolve, set, unset, Refused, the file layers under state/config/, the org_provider interface, one log line per change)
step: run the tests

[k3] Catalogue: spend, autonomy, drive and pause
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/cat_spend.py, plugin/tests/test_knobs_cat_spend.py
after: k1
covers: 3
criterion: budget.day, budget.run, budget.stop_percent, budget.horizon, autonomy.level, drive.on and the risk budget are registered with defaults equal to the code's own, and set then read through each adapter changes the same file the existing verb changes :: python3 plugin/tests/run.py test_knobs_cat_spend
step: write the failing tests: every key present with help and changes, default equals budget.DEFAULTS and budget.STOP_PERCENT, adapter write is seen by budget.py and profile.standing_autonomy
step: read budget.py, profile.py and the drive and risk code with sampo outline; write cat_spend.py with one adapter per store, read-only where no setter exists
step: run the tests

[k4] The sampo config verb: list, get, set, unset, explain, diff, check
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/cli.py, plugin/lib/sampo/cli.py, docs/config.md, MASTER.md, plugin/tests/test_knobs_cli.py
after: k2, k3
covers: 4
criterion: sampo config list shows each key with value, default and layer; set at project and task layers then explain shows both and the winner; diff lists only keys that differ from the default; a bad value exits non-zero naming the choices; a secret_ref prints its name only :: python3 plugin/tests/run.py test_knobs_cli
step: write the failing tests that run the verb in a scratch home (bin/fm as the helpers do) for each subcommand and --json
step: write knobs/cli.py (COMMANDS table, main) and register the verb in cli.py in one small hunk; add docs/config.md and the MASTER.md bullet
step: run the tests and test_docs

[k5] Catalogue: model routes, gates, stages, schedules and standing orders
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/cat_flow.py, plugin/tests/test_knobs_cat_flow.py
after: k1
covers: 3
criterion: route.* (the model per role from models.json), gate.* (which gates sampo gates names and their on or off), trigger.* budgets (triggers rows), orders.* (standing orders period and on or off), night.* schedule keys are registered with their real defaults and set through each existing setter, and a read-only one refuses a write :: python3 plugin/tests/run.py test_knobs_cat_flow
step: write the failing tests: key list per area against the stores in a scratch home, adapter round trips, read-only refusal
step: read models.py resolve, triggers.set_row, orders.load, night.py and sampo gates output; write cat_flow.py
step: run the tests

[k6] History, undo and diff: who changed what, when, and put it back
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/history.py, plugin/tests/test_knobs_history.py
after: k4
covers: 7
criterion: every set and unset has a history row (who, when, layer, key, old, new, why), config history lists them newest first, config undo restores the previous value through the same write path (a pinned or secret key is handled), and the log never holds a secret value :: python3 plugin/tests/run.py test_knobs_history
step: write the failing tests: three changes then undo twice, undo of a refused change, secret ref never logged in clear
step: write history.py over state/config/log.jsonl (read, undo) and add the history and undo subcommands to cli.COMMANDS
step: run the tests

[k7] Pins: a higher layer fixes a setting, narrower layers may only tighten
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/pins.py, plugin/lib/sampo/knobs/layers.py, plugin/tests/test_knobs_pins.py
after: k2, k6
covers: 6
criterion: an org pin on budget.day lower than a project value clamps nothing silently: the write that loosens is refused with who pinned it and why, a tighter value is accepted, a key with tighten none is fixed exactly, and explain shows the pin :: python3 plugin/tests/run.py test_knobs_pins
step: write the failing tests: pin lower and higher keys, choice order for autonomy.level, fixed key, unpin, explain output
step: write pins.py (state/config/pins.json, check(layer, key, value)) and call it from layers.set; add the pin subcommands to cli.COMMANDS
step: run the tests and test_knobs_layers

[k8] The settings page: every setting, its default, what it changes, who wins
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/page.py, plugin/tests/test_knobs_page.py
after: k4
covers: 5
criterion: sampo config serve binds loopback, the one-time token and cookie, Host and Origin checks hold, the page lists every registered key with default, changes text, winning layer and per-layer values, a posted edit goes through layers.set and a refused one shows the reason, and a secret value is never in the HTML :: python3 plugin/tests/run.py test_knobs_page
step: write the failing tests with the same socket pattern as test_settings_serve: auth, listing, edit, refused edit, secret, a key from a sibling module listed
step: write page.py as a subclass of settingsserve's Handler and Server with the registry as its schema; group by area with a search box; add the serve subcommand
step: run the tests and test_settings_serve

[k9] Readers honour the layers: budget, autonomy and routes
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/consume.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/models.py, plugin/lib/sampo/core.py, plugin/tests/test_knobs_consume.py
after: k3, k5, k2
covers: 8
criterion: with no layer set budget caps, standing autonomy and model resolution return exactly today's values, and with a task-layer value set for one task id that task's run sees it and another task does not :: python3 plugin/tests/run.py test_knobs_consume
step: write the failing tests: a before and after table of today's values per reader, then task-layer overrides read through SAMPO_TASK
step: write consume.py (effective(key, p) using SAMPO_TASK and the project) and change each reader in one small hunk with the old read as fallback
step: run the tests plus test_budget, test_profile_autonomy and the model tests

[k10] Presets and share codes: many settings at once, previewed
type: FEATURE
tier: M
files: plugin/lib/sampo/knobs/presets.py, plugin/tests/test_knobs_presets.py
after: k7
covers: 7
criterion: the presets cautious, frugal and full-auto each list the keys they set, config preset NAME --layer L --dry-run prints the diff and writes nothing, applying it is one history entry that one undo reverses, pinned keys are skipped with the reason, and a share code round trips every key and refuses an unknown one before writing :: python3 plugin/tests/run.py test_knobs_presets
step: write the failing tests: dry run writes nothing, apply, undo, pinned skip, export then import, unknown key
step: write presets.py (PRESETS table only over registered keys, apply, export, import) and the preset, export and import subcommands
step: run the tests

[k11] Organization layer from the Factory, and its API route (waits on T-10507, T-10508: set after expand)
type: FEATURE
tier: M
files: plugin/lib/sampo/factory/config.py, plugin/tests/test_factory_config.py
after: k2, k7
covers: 9
criterion: with the Factory's store installed as layers.org_provider, an org owner sets and pins a key through GET and PUT /api/v1/orgs/{org}/config, a viewer can read and not write, a member of another org sees nothing, and every write is in the audit chain and the event stream :: python3 plugin/tests/run.py test_factory_config
step: write the failing tests over a real socket against a fake store following the Factory route-table interface in T-6407's Design
step: write factory/config.py (routes(), the Store-backed org_provider, scope config:read and config:write)
step: run the tests
## Integration
criterion: set budget.day at the org layer, tighten it at the project layer, override the route at one task: explain shows the winner and every layer, a loosening past the org pin is refused, the page shows the same winner, the task's reader sees it and another task does not, and undo restores it :: python3 plugin/tests/run.py test_knobs_integration
covers: 2, 5, 6, 8
criterion: the repo's doc and alias tests still pass with the new package, verb and docs page :: python3 plugin/tests/run.py test_docs test_rename_aliases
covers: 4
## Children
k1 → T-10562  Setting registry: key, type, default, what it changes  (block 1ef5f46d)
k2 → T-10563  Layers: machine, organization, project, task; resolve and e…  (block be1ae36d)
k3 → T-10564  Catalogue: spend, autonomy, drive and pause  (block 6d30023e)
k5 → T-10565  Catalogue: model routes, gates, stages, schedules and stand…  (block 4fc5b103)
k4 → T-10566  The sampo config verb: list, get, set, unset, explain, diff…  (block e464d8ea)
k9 → T-10567  Readers honour the layers: budget, autonomy and routes  (block 67188b9e)
k6 → T-10568  History, undo and diff: who changed what, when, and put it …  (block 9fb7bb9b)
k8 → T-10569  The settings page: every setting, its default, what it chan…  (block 6bde6599)
k7 → T-10570  Pins: a higher layer fixes a setting, narrower layers may o…  (block 735afa60)
k10 → T-10571  Presets and share codes: many settings at once, previewed  (block a2065e54)
k11 → T-10572  Organization layer from the Factory, and its API route (wai…  (block 2f6961a3)
