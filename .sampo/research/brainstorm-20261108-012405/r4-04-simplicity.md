# Brainstorm — lens: simplicity

- **Collapse the six session steps into two kinds** — CLEAN — value 4 — effort M — risk low — category: tower steps
  Why: the gen-1 seed, Mission docs, briefs, critique, drift and sweep each carry their own template and failure handling, and T-3843 had to patch each (caps, holds, "files nothing failed"). Assumption: the steps really differ only in their inputs and role line. A `build` step writes something and a `judge` step reads something and files findings.
  Done when: the session-step runner has two templates, every former step runs through one of them, and the existing tower tests pass unchanged.

- **Make one prompt plus a role sentence replace the per-step templates** — CLEAN — value 3 — effort S — risk low — category: prompts
  Why: assumption: the templates mostly repeat the same fences, standing intent and output rules. Every rule fix, such as the cap and file-editing-tool ban in the recent commits, is currently edited in several places.
  Done when: the shared rules text exists once, and a test shows each step's rendered prompt contains it byte for byte.

- **Let SESSION_K go: spend is the only throttle** — CLEAN — value 4 — effort S — risk med — category: concurrency
  Why: the user's 2026-11-08 steer says the 5-hour window is gone, so SESSION_K's rationale went with it (it was just moved from 2 to 4). The remaining real limits are the spend cap and the box's load. Assumption: the load check already exists in the drive.
  Done when: no `SESSION_K` constant remains. A round launches every unblocked step the cap and load allow, and a test shows the wave size follows from the cap.

- **Have a session write one `result.md` and let the driver do the filing** — FIX — value 5 — effort M — risk low — category: session contract
  Why: "a session that files nothing failed" was a fix, and judging success by the side effects of an LLM calling filing verbs is fragile. A fixed three-heading file (found, filed-as, nothing-because) gives an observable pass. Assumption: no-file-editing sessions can still write a result path.
  Done when: a session that writes `result.md` with "nothing because: X" is booked as "examined, empty" rather than failed. One with no file is booked failed, and both cases have a test.

- **Run Kalevala from the hourly tick only** — CLEAN — value 3 — effort M — risk med — category: scheduling
  Why: the hourly tick already exists for scorecard measures, and the drive has its own loop for the same cadence. Assumption: the two can be merged without losing the wait-out-usage-limit behaviour.
  Done when: one scheduler entry point starts both, and killing it stops both. A tick test shows a tower step launching from it.

- **Use one pause file as the only brake** — FEATURE — value 3 — effort S — risk low — category: control
  Why: holds, caps, quiet rules and "stop" now live in several places. A `.sampo/PAUSE` file (empty means all towers, a name means one) is something the user can touch from a phone shell or any editor. Assumption: it can be implemented as a check at the top of the step launcher.
  Done when: creating the file stops new session launches within one tick, deleting it resumes, and no in-flight session is killed.

- **Retry once on a different model, then hold** — CLEAN — value 3 — effort S — risk low — category: failure policy
  Why: recent commits added "held after two failures" and "timeouts booked at the cap" as separate rules. One rule covers both and also separates a model-specific failure from a step-specific one.
  Done when: a fake `claude` that fails twice on model A and works on model B completes the step, and one that fails on both holds the tower with the two reasons recorded.

- **Edit the plan in a text editor as the control surface** — FEATURE — value 4 — effort M — risk med — category: plan format
  Why: the user's habit is to steer by sentence ("steered: …"). A `plan.md` of checkbox lines, where ticking, deleting, adding or reordering a line is a valid input, needs no verb at all. Assumption: the tower's ledger can be rebuilt from the file plus git.
  Done when: adding a line to `plan.md` yields a task on the next tick, and unticking a done line re-opens its step.

- **Wild: Make a tower a task of kind GOAL, not a separate system** — CLEAN — value 4 — effort L — risk high — category: model — wild
  Why: the do-less approach. Towers duplicate the task queue's dependencies, holds and ledger, and a GOAL task with sub-tasks would inherit lanes, `fm next` and the Board for free. Assumption: nothing tower-specific, such as exam splits, cannot be a task field.
  Done when: one tower runs end to end with no tower-only state file, and `sampo next` offers its steps.

- **Wild: Make the folder the tower, so removing it abandons the goal** — FEATURE — value 2 — effort S — risk low — category: lifecycle — wild
  Why: no abandon, archive or retire verbs. Deleting `.sampo/towers/NAME` moves it to a trash that expires in 30 days, and moving it back restores it.
  Done when: removing the folder stops the tower within one tick, and `mv` back resumes it with no lost steps.

- **Wild: Write the finish line as at most five lines and refuse longer ones** — FEATURE — value 3 — effort S — risk low — category: done-when — wild
  Why: a finish line nobody can hold in their head can't be checked by a stranger or voided by a thin sweep. Assumption: five lines suffices for goal-level finish lines, with detail kept in the plan.
  Done when: writing a six-line finish line fails with "merge or move to the plan", and the existing towers' finish lines fit or are split.

- **Print `climbing | waiting | done | stopped` as the only status words** — CLEAN — value 3 — effort S — risk low — category: legibility
  Why: assumption: tower status today is spread over holds, spec state and sweep results, and the user has to infer which one means "will anything happen tonight".
  Done when: every status line in the CLI and Board uses one of the four words, with the reason after a dash.

- **Delete the generation ceremony for a goal that fits one round** — CLEAN — value 4 — effort M — risk med — category: goal sizing
  Why: the gen-1 seed, Missions and critique are heavy for a goal that is a handful of tasks, like the T-3874 update work, which the user split into three parts by hand. A rule routes goals of at most five steps straight to a plain task list.
  Done when: a goal estimated at five or fewer steps gets tasks and no tower, and a larger one gets a tower, with a test on each side of the line.

Next question: Which tower files or session steps have never changed an outcome (never filed, never caused a fix), so they could go without a replacement?
Next question: If the user touched only one file to steer a climb for a week, which file would they choose, and does the tower already honour edits to it?
