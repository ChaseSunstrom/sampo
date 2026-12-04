# Brainstorm — lens: deepen: delight

- **Turn goal-page margin notes into checked steers** — FEATURE — value 5 — effort M — risk low — category: goal page
  Why: standing rule says every steer becomes a rule plus an automatic check (`fm decide --check`). A note written beside the plan item it concerns carries its own context, and the plan item shows a small "steered" mark.
  Done when: a note added to a plan line appears in `fm decide` list with a stored check, and `fm genesis sweep` runs it.

- **Drive one honest doneness thermometer from DONE-WHEN** — FEATURE — value 5 — effort M — risk low — category: statusline
  Why: the aspect promises "knows when it's actually done rather than merely stopped". One bar, filled only by satisfied DONE-WHEN clauses, shown in the statusline, goal page and Board. A stopped tower gets a different colour and a "stopped, not done" label.
  Done when: a tower paused at 70% of its clauses renders as stopped, a test fails if stopped ever renders as full, and the bar equals clauses met / total.

- **Write the morning captain's log as one card** — FEATURE — value 4 — effort M — risk low — category: morning card
  Why: this merges the captain's-log read, the "what changed for you" note and the streak flame. It lists what climbed overnight, what waits only on the user, spend, and one thing worth a look. The 2026-11-08 asks (merged lanes unshipped for hours, unmerged lanes refusing builders) show overnight state the user had to dig for.
  Done when: `sampo morning` prints the card from stored facts alone with zero model calls, and each line cites a task or tower id.

- **Show the unattended streak as a flame that can go out** — FEATURE — value 3 — effort S — risk low — category: motivation
  Why: Kalevala climbing unattended is the goal. The flame counts hours with no human step, and when it dies it names the cause (a usage limit, a held tower, a red sweep), which turns it into a diagnostic. Relit by the next green sweep.
  Done when: the flame shows the hours since the last human-needed event, and a forced hold ends it with the reason shown.

- **Give every tower a mission patch that gains a stitch per generation** — FEATURE — value 3 — effort M — risk low — category: tower identity
  Why: the Sampo look is a Kirjokansi astrolabe (steer 2026-11-03). Generate the patch deterministically from the aspect name and generation, so the same tower always gets the same patch, with a ring added per generation and a gilt border when DONE. The site's tower page and README show them.
  Done when: the same tower inputs give a byte-identical SVG, and a generation bump changes it.

- **Close every tower with a finish receipt** — FEATURE — value 4 — effort M — risk low — category: closure
  Why: the "done vs stopped" distinction needs a ceremony. A one-screen receipt lists the proof commands run, what moved to not-yet with its blocker, and what the user did by hand. It merges the forge bell and the patch's gilt border into one moment.
  Done when: DONE produces a receipt naming each DONE-WHEN clause with a command exit code, and a missing proof blocks the DONE state.

- **Strike a forge bell and sonify the climb, off by default** — FEATURE — value 2 — effort S — risk low — category: sound — wild
  Why: assumption: one terminal bell at DONE, and an optional ambient pitch that rises with the thermometer on the live page. A setting is needed because the user runs headless and unattended.
  Done when: with the setting off, nothing is emitted. With it on, DONE emits one bell and the page plays a tone whose pitch is a function of the bar.

- **Write the Kalevala verse card from facts only** — FEATURE — value 2 — effort M — risk med — category: voice — wild
  Why: the project is named after a Finnish epic and Sampo after its forged artefact. A template-driven verse where every line is bound to a real number (tasks closed, towers held) turns the morning card into something to screenshot. Meter and imagery from fixed templates, with no model-invented claims.
  Done when: a checker rejects any verse line not traceable to a field of the card.

- **Write the release notes first, then build to match** — FEATURE — value 4 — effort M — risk med — category: goal definition — wild
  Why: a vague goal needs a picture of "finished". The plan starts with a draft user-facing release note, and the final diff is cold-read against it. Every sentence in the note must map to a plan item or be struck out, so a vague goal gets concrete.
  Done when: a goal can't leave planning without a note whose sentences each link to a plan item, and a cold read flags any sentence with no proof.

- **Open a toil museum fed by repeated hand work** — FEATURE — value 3 — effort M — risk low — category: skills history — wild
  Why: T-3857, T-3859 and T-3867 are all hand work (train triage, close-prep, README visuals). Each exhibit shows the manual steps, how often it was done, the time cost, and the skill or macro that retired it. This makes `sampo repeats` visible and rewarding.
  Done when: each skill drafted from repeats gets a museum entry with a before and after step count, taken from recorded sessions.

- **Time-lapse how the architecture grew from git history** — FEATURE — value 3 — effort L — risk med — category: visualization
  Why: the README visuals ask wants diagrams of the loop and lanes. A module graph replayed per commit, with churn as heat (reusing `sampo hotfn`'s churn data), shows how a tower grew. It could become the centrepiece of the site.
  Done when: `sampo film --range A..B` writes an SVG or video from git alone, deterministic for the same range.

- **Cut a round reel from real UI runs** — FEATURE — value 3 — effort L — risk med — category: demos
  Why: `demo/live.svg` is already a recorded run. Cutting a 20-second reel per round, with the time bars and Activity lanes sped up and the failed-then-fixed moment held, would show the loop more convincingly than a static picture.
  Done when: a round yields a reel under a fixed size, and a script rebuilds it from the recorded session log.

- **Say what changed for you after each update** — FEATURE — value 4 — effort S — risk low — category: updates
  Why: T-3874 adds auto-update with migrations. The user shouldn't discover changes by surprise, so a three-line plain-words summary shows user-visible changes only, plus a one-line undo command.
  Done when: after `sampo update` the summary lists only user-visible changes from the commit range, and the undo line restores the prior version in a test.

- **Keep delight free in tokens and headless-safe** — CLEAN — value 4 — effort S — risk low — category: guardrail
  Why: the user's lean-context ask and the 70% cache-read finding say extras must cost nothing. Every item above renders from stored facts, with no model call and nothing in resident context. `bench_hooks.py` measures this.
  Done when: a test fails if any delight surface calls a model, adds a resident token, or writes to a non-TTY stream.

Next question: Which of these surfaces does the user open daily without being asked (Board, statusline, the morning card), so delight goes where they already look?
Next question: Does a finish receipt change how often the user reopens a "done" tower, and is each reopen recorded against it so the stop rule can be scored?
