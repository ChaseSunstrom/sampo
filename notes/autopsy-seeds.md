# Autopsy seeds (T-10708, step 1)

The six hand autopsies from the night of 2026-12-03/04. They are the miner's first test: the miner must find each
one from the ledger and transcripts alone, and name the same divergence, missing fact and smallest edit.

Fixture schema (one block per seed): `id`, `event` (the failure event kind), `shown` (what the agent got), `not_shown`
(the fact it lacked), `divergence` (the move it made), `edit` (the smallest prompt or context edit), `general` (does
the edit apply beyond this case).

## 1. T-10590 fast merge builder: fixtures as toy repos

- event: review finding (fast merge fixtures passed, then failed on the real train)
- shown: the brief asked for fixtures as toy repos with a `{tests}` template.
- not_shown: one real input the code meets: the train's last affected list with JS tests and helper files, the
  `{names}` runner, base reds, and a timed-out run.
- divergence: the builder wrote toy repos that matched the prose description, not the recorded shape.
- edit: a brief for code that consumes recorded data carries one real sample of that data in place of prose
  describing it.
- general: yes (any brief whose code reads recorded data).

## 2. ClosureReuse: a new run.py caller not registered

- event: red test (`test_run.ClosureReuse` failed on a new caller)
- shown: the builder brief named the function to change.
- not_shown: the test that lists the callers of `run.py` helpers (the site list in `test_run.ClosureReuse`).
- divergence: the builder added a caller and did not update the registry test.
- edit (general habit, builder prompt): grep the tests for each function you call or change; a test that names its
  callers is a registry you must update.
- general: yes.

## 3. T-10652 imported a lane's code in a child process (security HIGH)

- event: security review finding (HIGH)
- shown: the brief said to load the lane's module for the check.
- not_shown: the trust boundary: a lane's tree is untrusted and may run only inside its sandbox.
- divergence: the builder imported the lane's code in a child process on the host.
- edit: a brief whose code reads another tree states what may run from it (nothing outside its sandbox).
- general: yes (any code that reads another tree).

## 4. T-10574 accepted at a tip a security review had flagged

- event: refused land / accept at the tip with open findings
- shown: the accept prompt named the task and its criteria.
- not_shown: the open review findings for that tip (they reached only the lead).
- divergence: the accept went through at the tip the review had flagged.
- edit: the accept prompt carries the open findings for the tip.
- general: yes (any accept with open findings for the same tip).

## 5. T-10642 built half a feature (no cli.py registration)

- event: rework (the function's registration was missing)
- shown: the plan named the function but not the held dependency: T-10638 held it.
- not_shown: that the function the plan needs was held by T-10638, so the registration could not land yet.
- divergence: the builder built the function and stopped short of the registration with no report.
- edit: held functions the plan needs are named before the first edit, with "stop and report" as the move.
- general: yes (any plan that depends on a held function).

## 6. The lead shipped fast-merge fixes one per real 1-2 h run

- event: fix round (repeat failures of the same class across runs)
- shown: the one-review-round rule (sweep the whole class) exists in the lead's rules.
- not_shown: nothing new; the rule was not in front of the lead at the moment of action.
- divergence: each red was fixed alone; the class was not swept.
- edit: deliver the existing rule at the moment of action (after a red pipeline run, the Next line asks how the
  real input differs from the test's input), not a new rule.
- general: yes.

Pattern: 5 of 6 are missing facts, not bad instructions. The cheap lever is showing the right real fact at the
moment of action, paid for by cutting text that never fires.
