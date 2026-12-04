# T-8641: why builder reports "never returned" and why landed tasks waited over 1 h

Copied from Sampo's research store (sampo research show T8641-builder-returns-and-tail) for T-8697's review.

Source: the ledger ~/.claude/foreman/state/projects/foreman-4a056f/ledger.jsonl, events since 2026-11-22. Code read: plugin/lib/sampo/hooks.py (_mark_builder, subagent_start, SendMessage resume).

## Count 1: 381 builder marks "not returned" (205 tasks)

The mark is `builder_mark` with `returned: false`. The code writes it on SubagentStart (hooks.py:10331) and on a SendMessage resume (hooks.py:7859). So it marks a builder starting or restarting, not a lost report. A `returned: true` mark comes from SubagentStop (hooks.py:10859).

- 381 false marks, 205 tasks. 380 of 381 are followed by a true mark from the same agent. Median gap 0.12 h (7 min). 1 is still open at the end of the ledger.
- Preceding event for the 381 false marks: finding 196 (51%), pilot_done 56, changes_asked 38, lane_stop 20, accepted 18, audit_prepped 14, subagent 10, checkpoint 6, none 1 (the open one).
- So the 381 are rework restarts after review findings, pilot exceptions and asked changes. They are not unread reports.
- Split by the user's four classes: Agent-tool builder reports the lead never read: 0 of 381 (every one has a later return). Headless runs that died: not in this count (headless runs write no SubagentStart mark). Lanes remade under a running builder: not in this count. Closes queued behind a land: not in this count.

The metric is the defect: it names restarts "never returned". Fix: count open builders from the brief's builder_returned stamp (as the watchdog already does), and label restarts as restarts.

## Count 2: 261 pilot exceptions "its builder has not returned" (23 tasks)

- 261 `pilot_done` exceptions with this why, on 23 tasks since 11-22. Three tasks carry 32-35 each (T-5105, T-5838, T-5283). 9 repeat_andon records.
- 10 of the 23 tasks have no builder_mark at all. Their lane events are lane_start, lane_new and lane_builder, with no SubagentStart or SubagentStop. These are the headless or pilot-made lane paths: the pilot never sees a return stamp for them. This is the real "never returned" class in the data.
- Only 4 of the 261 fall inside a restart window (a false mark not yet followed by true). Restarts do not explain the exceptions.
- The other 13 tasks have marks, and their exceptions are not inside a restart window. Cause not yet established; it is open, not claimed.

## Count 3: landed-to-done tail (31 tasks over 1 h since 11-22, about 1,440 h)

The brief's figures (174 tasks, 5,243 h) did not reproduce from the ledger: I get 31-34 tasks and about 1,440-1,457 h, with the window and pairing (first lane_landed, first task_done after it) as the likely difference. Medians are 0.03 h, so the tail is a few long closes.

Events inside the long gaps (25 of 31 have gate_refused):
- "its audits predate the lane tip ...: review it again": 103 refusals. Cause: the lane moved after its audit ran, and nothing re-runs the audit. Share: the largest.
- Missing close fields: "--why-not-caught" 55, "--docs" 38. Cause: the close asks the builder for fields that prep did not fill.
- Failing acceptance at close: "T-5864 / T-6869 not finished; failing (recorded)", 46 and 44. Cause: the criteria were still red at close. This is a true gate, not a queue; it is not one of the four classes asked about, and is reported as found.
- close_steps verify 156 s on the longest close: cost, not the tail.

## Fixes filed, one per cause

1. T-8825: Restart marks read as "never returned" (count 1): metric and label fix.
2. T-8826: Pilot "its builder has not returned" on lanes with no builder marks (count 2): headless and pilot-made lanes must stamp builder_returned when their run exits.
3. T-8827: Audit predates the lane tip (count 3a): re-run the audit when the tip moves, or let the close re-check it.
4. T-8828: Close fields missing (count 3b): prefill --why-not-caught and --docs in close prep.
5. T-8829: Acceptance red at close (count 3c): run the acceptance before the close is offered.

Limits: the 13 tasks in count 2 are unexplained. The brief's totals did not reproduce, so the figures here are from my own pairing.
