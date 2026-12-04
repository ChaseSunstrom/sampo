# Brainstorm — lens: blind spots

- **Add a change-reach ladder to `sampo where <task>`** — FEATURE — value 5 — effort M — risk low — category: observability
  Why: Merged work stayed invisible for hours at several rungs: GitHub got no code from 13:16 to 23:5x on 2026-11-07, the live page ran stale code, and parlor's session never saw the new skill. The question a brainstorm should have asked is "after a task closes, where does its change actually exist?"
  Done when: for a merged task, one command prints each rung (committed, merged, pushed, installed, live service reloaded, running sessions aware) with ✓/✗, and a test with a stale service shows ✗ at the right rung.

- **Re-exec every long-lived Sampo process when its code changes** — FIX — value 5 — effort M — risk med — category: reliability
  Why: `sampo-live.service` served old code until a hand restart. The class question is "which resident processes outlive the code they started with?" That covers the drive, lane watchers, Kalevala towers and the update checker, not just the live page.
  Done when: a census lists each resident process with its start-time code hash, and changing a plugin file makes every stale one restart or flag itself within one tick, with a test per process kind.

- **Tell running sessions what changed since they started** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: "A running session never learns a skill that landed after it started, nor one renamed under a new plugin name." A hook can compare the session's start-time skill/plugin manifest hash with the current one and inject a one-line delta at the next prompt, only when it changed.
  Done when: a session started before a new skill is added gets a single "new: skill X, renamed Y→Z" line on its next prompt, and a session with no change gets nothing.

- **Add `sampo why-idle` to explain why no work is running** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: 22 mostly merged lanes counted as "unmerged" and refused every builder, and the user had to find out by hand. The question is "when nothing is happening, which cap or hold is responsible, and is its premise still true?"
  Done when: with a seeded merged-but-open lane, the command names the cap, the count, which lanes it counts, and flags merged lanes as miscounted. `sampo doctor` prints the same line when the queue is non-empty and idle.

- **Coordinate auto-update with trains, lands and open sessions** — FIX — value 4 — effort M — risk med — category: reliability
  Why: T-3874 adds automatic update checked from SessionStart or the drive's idle tick. Nothing in the pack says what happens mid merge train, mid `lane land`, or while a Kalevala wave is running on the old code. The question is "what else is running when the code under it changes?"
  Done when: an update requested during a train or land is deferred and logged with the reason, and it applies at the next idle tick. A test starts an update mid-train and sees the old code finish.

- **Give every rename alias a usage counter and an expiry date** — CLEAN — value 3 — effort M — risk low — category: simplicity
  Why: Sampo keeps all old Foreman names working through shims, `foreman` plugin dependencies and old env vars. The user is still asking for folder renames (mods/foreman-ui, `~/.claude/foreman`), so the rename was never tracked as a finishing job. Nothing counts which aliases are still used, so none can ever be retired.
  Done when: each alias increments a local counter on use, and `sampo doctor` lists aliases unused for 30 days as removable and aliases still hit with the caller.

- **Report the fleet of the user's other projects and sessions** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: The stale parlor session shows Sampo's effects differ per project. The question is "across everything the user runs Sampo on, which copy is old, differently named, or missing a skill?"
  Done when: `sampo fleet` lists each known project and session with plugin name, version, skill-set hash and hook generation, and marks the ones that differ from the current release.

- **Log hand-work against the tool it should have used** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: The 2026-11-08 hand closes, train triage and README visuals led to T-3857 to T-3859. They were found only because the user asked. The question is "what state changes bypassed a Sampo verb today?" Detect task or lane state edits with no matching verb event, such as a lane closed by hand or a branch merged by raw git, and log each with its before/after.
  Done when: a hand-closed lane in a fixture produces one entry naming the missing verb. The end-of-day digest lists the top three bypassed routines for T-3859 to draft from.

- **Add an installer idempotence and failure-point matrix** — PERFORMANCE — value 3 — effort M — risk low — category: reliability
  Why: T-3883 reorganises `install.sh` into numbered steps, with two steps currently labelled 6. Reordering steps is where partial-install bugs appear. Kill the script after each step, rerun, and require the same final state.
  Done when: a test kills the installer after each numbered step and a second run converges to a state identical to a clean install, with the summary line showing the same ✓/•/! counts.

- **Wild: Record the next hand routine as a macro** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: wild. T-3867 wants calling cards for routines Claude does by hand. Instead of authoring them, `sampo record` watches one hand-close or train triage (tool calls, files read, decisions) and drafts the verb with the variable parts parameterised. The user approves it once.
  Done when: recording a hand close yields a draft macro that, replayed on a second merged task in a fixture, produces the same close fields.

- **Wild: Write a "what changed for you" note after each update** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: wild. After `sampo update`, filter the release's changes against the user's last 30 days of asks and corrections. Show only what touches things they raised, such as "the live page now restarts itself, which you asked for on 11-08".
  Done when: after an update with three changes, only those matching a recent ask text are listed, each citing the ask's date, and an update with no match prints nothing.

- **Wild: Keep a daily "unasked but needed" report** — FEATURE — value 3 — effort M — risk med — category: user value
  Why: wild. Every request in the "missed" list was a fact about Sampo itself (staleness, shipping, naming) that the user noticed first. Each night a cold child reads the day's ledger, services and lane states, and lists the five things the user would most likely have to ask for tomorrow, each with a probe that ran.
  Done when: replayed against 2026-11-07's state, the report includes at least the ship-lag and stale-service items, each with a command output as proof.

Next question: Which resident things in Sampo (services, sessions, caches, counters, installed copies) can disagree with the repo's HEAD, and does anything compare them continuously?
Next question: When the user asks "why isn't X happening?", what is the shortest question Sampo could answer from its own state without the user opening a file?
