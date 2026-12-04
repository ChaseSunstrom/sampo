# Brainstorm — lens: unspoken needs

- **Let the user's next ask be pre-drafted from their recent asks** — FEATURE — value 5 — effort M — risk low — category: unspoken needs
  Why: The user’s own words show a pattern: they ask for cards, then perf, then automation of the same chore. The need behind the words is “stop me from having to say the same thing twice.” A `sampo next` that shows 3 likely next asks (from ask-history + open tasks) lets them confirm instead of type.
  Done when: after any session with ≥2 asks, `sampo next` shows 3 ranked drafts; the user confirms one with `sampo accept N`.

- **Show the one thing only they can do, once, then stay silent** — FIX — value 5 — effort S — risk low — category: unspoken needs
  Why: Standing rules say “never interrupt mid-run” and “only user-can-do goes in final report.” The user’s unspoken need is trust: they want to know what Sampo is blocked on *now*, not in a post-run dump. A single “I need you to: X” line, max once per run, removes the anxiety of “is it stuck?”
  Done when: a run that hits a user-only blocker prints exactly one line naming the blocker; no further interruptions until the user acts.

- **Give them a “what would you do if you were me” opinion line** — FEATURE — value 4 — effort S — risk low — category: unspoken needs
  Why: The user keeps asking “why isn’t there a faster way?” — they want Sampo to *advise*, not just execute. After each closed task, one line: “I’d skip the review round next time because the diff was <50 lines.” This surfaces Sampo’s judgment without a full receipt.
  Done when: every closed task appends a one-line `opinion` to the task record; `sampo show --last` prints it.

- **Let them set an alarm, not watch the Board** — FEATURE — value 4 — effort M — risk low — category: unspoken needs
  Why: The Board is for Sampo’s state, but the user’s need is “tell me when it’s done or stuck.” A `sampo watch --notify` that fires one notification at a user-defined condition (done, red, blocked-on-me) means they can walk away. No polling, no screenshots.
  Done when: `sampo run` with `--notify done,blocked` sends a notification at each condition; no notification for intermediate states.

- **Replay their last run as the cost proof** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Why: The user asks “incredibly fast and cheap” repeatedly but doesn’t trust the metric. Replaying their *own* last 3 tasks with the new pipeline and showing the delta (“was 12 turns, now 3”) makes the saving concrete and personal.
  Done when: `samo replay --last 3` runs a dry-run comparison and prints turns/tokens/cost before vs after.

- **Surface “I almost stopped you” as a first-class signal** — FEATURE — value 3 — effort S — risk low — category: unspoken needs
  Why: The user’s “dropped” requests are often corrections mid-run. If Sampo logs “user interrupted at step N” and shows a monthly “you interrupted me X times, mostly during Y,” it reveals the real friction without the user articulating it.
  Done when: `sampo doctor` shows a 30-day “interruption map”: count, task kind, and the step that caused it.

- **A “boring mode” they can flip without fear** — FEATURE — value 4 — effort M — risk low — category: unspoken needs
  Why: The user wants autonomy but also control. A single flag `--boring` that skips all wild/creative paths and only does the minimum safe loop addresses the unspoken fear: “what if it does something weird and expensive?” The mode is safe by definition.
  Done when: `sampo run --boring` completes any task using only the shortest pipeline; no brainstorm, no wild ideas, no speculative review.

- **Show “what changed since you last looked,” not full state** — FEATURE — value 4 — effort S — risk low — category: unspoken needs
  Why: The Board is a full snapshot, but the user’s habit is glance-and-continue. A `sampo delta` that shows only what changed since their last session (tasks closed, costs, blockers) respects their attention without a full read.
  Done when: `sampo delta` prints ≤5 lines of changes since the user’s last `sampo show` call.

- **Trust receipt: hand a colleague one line** — FEATURE — value 3 — effort S — risk low — category: unspoken needs
  Why: The user is building for themselves, but the unspoken need is accountability: “show me it didn’t waste money or break things.” A one-line receipt after each run (“12 tasks, $0.42, 0 red, 0 interruptions”) is shareable and auditable without a full report.
  Done when: every run ends with a one-line receipt in the log; `sampo receipt --last` prints it.

- **Let the user’s correction become a test, not just a steer** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Why: The user corrects Sampo mid-run (dropped requests, “no, do X instead”). The unspoken need is “never repeat this mistake.” Auto-filing a regression test from the correction (the ask + the correction as a pass/fail case) makes the fix durable without the user writing a test.
  Done when: after a user correction, `sampo decide --record` files a test case that fails if the same mistake recurs; `sampo doctor` runs it.

- **Predict their next ask and draft it overnight** — FEATURE — value 3 — effort L — risk med — category: unspoken needs
  Why: The user’s asks cluster around the same 5 chore types. A nightly job that drafts the next 3 likely asks (from ask-history + open gaps) and waits for morning confirmation means they don’t even have to type the request.
  Done when: `sampo night --predict` produces 3 draft asks in the inbox; the user confirms with `sampo accept N` before the run.

- **A “would a card / a hook have caught this” tag on every miss** — FEATURE — value 3 — effort M — risk low — category: unspoken needs
  Why: The user keeps asking for cards and automation, but the unspoken need is “tell me what I’m still doing by hand.” Tagging every tool call that had a card/hook alternative with a “this was a missed card” flag in the ledger shows the gap concretely.
  Done when: `samo card why-not` shows a count of missed opportunities per session; the top 3 are filed as card requests.

- **Let them set “cheap” as a number, not a vibe** — FEATURE — value 4 — effort S — risk low — category: unspoken needs
  Why: The user says “incredibly fast and cheap” but never defines cheap. A `--max-cost $0.50` flag that hard-caps the run and degrades gracefully (local models, fewer reviews) makes the budget explicit and the violation visible.
  Done when: `samo run --max-cost 0.50` stops or degrades when the projected cost exceeds the cap; the Board shows the live burn vs cap.

- **Time-machine: branch any finished run at a decision point** — FEATURE — value 3 — effort L — risk med — category: unspoken needs
  Why: The user’s unspoken need is “what if I’d made a different call at step 3?” A replayable run log with branchable decisions lets them explore alternatives without re-running. This is the ultimate “trust” feature: full transparency into Sampo’s choices.
  Done when: `sampo replay --at T-5718 step 3 --branch` creates a forked run from that decision; the user can inspect or re-run it.

- **A “no-lead” drill that proves the gap** — FEATURE — value 4 — effort M — risk low — category: unspoken needs
  Why: The user’s core ask is “no tool calls.” The unspoken need is proof: “show me it actually works without me.” A standing `samo exam no-lead` that runs a full task with the lead’s tool calls forbidden and fails loudly at the first gap makes the remaining work visible and bounded.
  Done when: `samo exam no-lead` completes a 3-task run with zero lead tool calls; any failure names the exact missing chore.
