# Brainstorm — lens: unspoken needs

- **Make "closed" mean "live"** — FEATURE — value 5 — effort M — risk low — category: close gates
  Why: merged work stayed invisible for hours: the live page server ran old code (T-3659, T-3662), a running session never saw a skill that landed after it started, and the merged lanes sat unshipped. In each case the merge happened but nothing was seen to change.
  Done when: a task close names its activation path (immediate, restart a named service, new session, or reinstall). Auto-safe paths are executed. The rest sit on the morning card until an observed probe shows the effect, and a fixture with a stale service keeps the task "merged, not live".

- **Answer "why is nothing happening?" in one verb** — FEATURE — value 5 — effort M — risk low — category: developer experience
  Why: 22 mostly-merged lanes counted against UNMERGED_MAX and silently refused every builder on 2026-11. The user found out by hand. Sampo already has caps, holds, pace, usage waits and dependencies, but nothing lists them together.
  Done when: `sampo why-idle` lists every open task with its single blocking reason and holder (cap slot, hold, dependency, usage limit). Idle ticks that refuse work for N ticks while the holders are idle file a task, tested with a seeded 22-lane fixture.

- **Reserve a share of every round for the user's own words** — FEATURE — value 4 — effort S — risk med — category: agents
  Why: the standing rules hold Sampo-filed items back until round 1 is done, but the user's recent asks (T-3874, T-3857…) compete with tower work for the same builders. The user wants both to progress.
  Done when: each Kalevala round and builder pool guarantees a floor for user-origin items. A fixture with a full tower queue and one new user ask shows the ask started within the round, and tower spend is unchanged outside the floor.

- **Drain before an update lands** — FEATURE — value 4 — effort M — risk med — category: updates
  Why: T-3874 adds auto-update from SessionStart or the drive's idle tick. The merge train, lane lands and Kalevala sessions are code that updates mid-run could swap underneath them.
  Done when: `sampo update` stops new builders and sessions, waits for the current land or train boundary, applies and migrates, then resumes. A test updates during a fake in-flight land and the land finishes on one consistent version.

- **Re-land innocent work after a revert** — FEATURE — value 4 — effort L — risk med — category: recovery
  Why: wild. A bad merge today means hand-sorting everything that landed after it. The evidence is the hand closes and the train-triage skill the user asked for (T-3857).
  Done when: `sampo revert <task> --reland` reverts the culprit on a scratch branch, replays the later non-dependent merges onto it in lanes, and lists which ones conflicted. A fixture with 3 later merges, 1 dependent, re-lands 2 and flags 1.

- **Turn any "this broke" sentence into a standing probe** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: wild. Almost every ask is an observation, e.g. "GitHub got no code from 13:16 to 23:5x", "the page server serves old code", "prove passes on the start tree". The steer pipeline stores rules but not observations of failure.
  Done when: `sampo watch "<sentence>"` drafts a runnable probe with cost and cadence and shows it for one-key keep. The kept probe fails on a recreated copy of the broken state and passes on the fixed one.

- **Label the tree every verdict was computed on** — FIX — value 4 — effort S — risk low — category: developer experience
  Why: `task prove` in a lane reported "start tree + 0 test file(s)" and passed a test that was red before the fix (T-3841, T-3842). The user couldn't tell which tree was judged.
  Done when: every gate or prove verdict opens with `evaluated: <lane|main>@<sha> base <sha>`, and a lane fixture shows the lane sha rather than the start tree.

- **Audit what a Kalevala session actually wrote** — SECURITY — value 4 — effort S — risk low — category: unattended safety
  Why: sessions are meant to run with no file-editing tools and a spend cap, and a session that files nothing counts as failed. Nothing checks that the restriction held.
  Done when: before and after each session, the worktree, the home sampo/claude state and the git refs are snapshotted. A write outside the filed outputs quarantines the session and holds the tower. A fixture session with a planted shell write is caught.

- **Replace identity and home paths in outbound packs with reversible tokens** — SECURITY — value 3 — effort M — risk low — category: privacy
  Why: this pack carries the owner's name-bearing paths (`~`), mail-adjacent context and the full steer list to tool-less children and possibly other model families. The existing ideas cover secrets, not identity.
  Done when: before any child or non-local harness call, the owner's email, username and home path are pseudonymised. Replies are mapped back and the map never leaves the box. A fixture shows zero raw hits in the outbound capture.

- **Age the decisions made on the user's behalf** — FEATURE — value 4 — effort S — risk low — category: unattended autonomy
  Why: the rule "never block on the user; record with `fm decide --kind costly`" means many costly calls pile up for the final report, with nobody seeing them until the end.
  Done when: each decision gets a reversibility class. A weekly card lists costly decisions older than 7 days, sorted by cost-to-undo times age, each with a one-key keep or reverse. A reversed decision opens its undo task.

- **Show the climb's critical path** — PERFORMANCE — value 3 — effort M — risk low — category: unattended speed
  Why: a round now runs four sessions in waves, then drift, review and sweep jobs, then the merge train. Nobody can see which stage actually dominates wall-clock and spend.
  Done when: every Kalevala round writes a timeline (session, gate, train, wait). `sampo scorecard` prints the longest chain and the biggest stall, and a fixture round with an injected 10-minute train wait names it.

- **Descend step models one rung at a time, on a sample** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: the commits show "cheapest model that does it" chosen once and by hand. Claude Code changed (no 5-hour window, SESSION_K 2 to 4), and the same drift will hit the model choice.
  Done when: 1 in N rounds shadow-runs a step on the next cheaper model and compares what it filed (count, survival, cold-read pass). The cheaper rung is adopted only past a sign test with the old rung kept as control. An injected weaker model is rejected.

- **Dry-run tomorrow's likely asks tonight** — FEATURE — value 3 — effort L — risk med — category: initiative
  Why: wild. The user's asks cluster by theme (updates, skills, lean context, rename). Idle hardware could rehearse the plan for the next likely one and file where it would stumble.
  Done when: a nightly job drafts 3 predicted asks from the last week's words, dry-plans each, and files only the stumbles. Next-day hit rate against real asks is logged, and the job turns itself off if hits stay at chance for 3 weeks.

Next question: Which of the user's recurring hand interventions (hand close, hand restart, hand merge, hand rename) happened because a safety cap or check refused wrongly, and which because nothing existed to do it?
Next question: When a tower reaches DONE, what does the user then check by hand first, and is that check part of the finish line?
