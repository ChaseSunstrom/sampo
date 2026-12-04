# Brainstorm — lens: user value

- **Show the review-worthy three** — FEATURE — value 5 — effort M — risk low — category: attention
  Why: assumption: with unattended towers merging all night, the user can't read every diff, and only a few carry risk. Hand-closes and "rubber-stamp reviewers" show up in the pack.
  Done when: `sampo review next` lists at most 3 merged changes since the last look, each with a one-line reason it ranks (touches guard files, no red-first test, high-churn file) and a fixture proves a planted risky diff ranks first.

- **Measure ask-to-live latency** — FEATURE — value 5 — effort M — risk low — category: scorecard
  Why: the user's asks about unshipped merges (GitHub got no code for ~10h), the stale live server and sessions that never saw a new skill are all the same failure: a change that is merged but not live. No single number covers it.
  Done when: `sampo scorecard` prints the median and p95 hours from steer capture to "live in a fresh session, the server and GitHub", per stage, and flags any change stuck past a bar for two ticks.

- **Fail over across harnesses at a usage limit** — FEATURE — value 4 — effort L — risk med — category: agents
  Why: the user's rule is to wait out real limits; the project lists Codex, Gemini CLI and opencode as supported. Waiting costs hours when another harness could carry on from the brief.
  Done when: in a fake-limit test the task continues on a second harness from its brief and Approach, with the same Ward and done-gate, and the receipt names both runners.

- **Scope each steer as global, per-project or per-tower** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: the steers list mixes rules for every project with rules that only make sense for Sampo itself (rename, Kalevala). Assumption: a rule meant for one repo can leak into another.
  Done when: `sampo decide` records a scope, the digest injects only matching steers, and a test shows a Sampo-only rule is absent in another repo's first reply.

- **End every failed verb with a runnable next line** — FEATURE — value 4 — effort S — risk low — category: developer experience
  Why: refusals and non-zero exits cost the user a lookup; the docs and doctor already name fixes in places.
  Done when: a lint runs every verb's failure paths with no model and fails if a nonzero exit lacks a `next:` line that parses as a real verb.

- **Show the budget runway** — FEATURE — value 4 — effort S — risk low — category: spend
  Why: the budget is $1000 with a Kalevala spend cap per round; the user asks about spend and sessions per round but nothing projects how long the money lasts.
  Done when: the statusline and `sampo scorecard` print "$X left, about N days at the 7-day burn", and the figure matches the ledger in a replay test.

- **Hold a monthly 5-question priority interview** — FEATURE — value 3 — effort M — risk low — category: intake
  Why: the keep-or-leave check-in is deferred (T-0864). Assumption: asking five questions picked by where Sampo is most uncertain about the user's priorities beats inferring priorities from steers alone.
  Done when: one card with 5 questions appears once per month, answers become steers via the existing pipeline, and it never interrupts a live session.

- **Install a one-hour regret window on unattended merges to main** — SECURITY — value 4 — effort M — risk med — category: safety
  Why: the user granted push to main and wants the queue to keep going; unattended pushes are outward-facing and hard to reverse.
  Done when: an unattended merge sits in a holding ref for the configured window, a one-key hold or revert works inside it, and the push happens automatically after it if untouched.

- **Wild: Issue weekly priority tokens** — FEATURE — value 3 — effort M — risk low — category: attention
  Why: wild. The user states priorities in prose and Sampo guesses. Giving the user 100 tokens a week to spread across towers and open items makes the weighting explicit and cheap.
  Done when: the Board has a token spread control and `sampo next` ordering changes in a test when the tokens move.

- **Wild: Make a morning voicemail of the three things that moved** — FEATURE — value 3 — effort M — risk low — category: surfaces
  Why: wild. The user is away for hours at a stretch. A 30-second local text-to-speech summary, played on demand, names what shipped, what failed and what needs a yes.
  Done when: `sampo morning --say` produces an audio file locally with no network, and its text matches the morning card.

- **Wild: Offer an "explain it to a stranger" button on any closed task** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: wild. The user shows Sampo to others (README visuals, release notes). One verb turns any closed task into three plain sentences and one screenshot-ready card.
  Done when: `sampo explain T-id` prints a no-jargon summary under 60 words that a cold read scores as understandable.

- **Wild: Run a "sleep tight" mode that guarantees quiet** — PERFORMANCE — value 3 — effort S — risk low — category: privacy
  Why: wild. Assumption: sometimes the user wants every background job, polling loop and local model idle. One switch pauses them and prints what was deferred.
  Done when: with the switch on, no Sampo process uses CPU above a floor for 10 minutes in a test, and turning it off resumes the deferred jobs.

- **Keep a plain-words changelog per user-visible change** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: `sampo update` is being built (T-3874) and the user needs to know what changed for them, not for the repo.
  Done when: each user-visible merge adds one line to a file that `sampo update` prints, and a check fails a merge touching a verb or hook without an entry.

Next question: What does the user look at first each day, and is that surface the one carrying the review-worthy three and the runway?
Next question: Which of the user's recent asks were really one need, "make sure it's live and I know", and could a single end-to-end receipt replace the six separate asks?
