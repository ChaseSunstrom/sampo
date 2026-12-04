T-7848 review (sampo:fm-reviewer, one pass). Verdict: changes needed on intent only; the rest ok.

intent: step 1 (retire run --service) has no hunk. Its premise is wrong: run_service_on / cmd_run_service still write a live user unit (fmguard.py:146, MASTER.md, cli.py run --service). AC1's live-writer clause holds. Decision recorded: keep it, delete nothing. stats.json run lines are historical decision records, kept. Confirmed by reading.
intent: hooks.py builders set dropped: a behaviour change for a lone builder subagent. It is the T-6705 rule (test_drive_wait_queue.test_a_lone_builder_subagent_names_the_queued_task_too pins it), which e0914805c4 had set. Decision recorded, supersedes the earlier step-2 decision.
intent (low): test_repeats.FailureTextIsDefanged filter and assert changed. Cause: the defang marker (80 chars) leads the title and _title cuts at 90, so "ignore previous" falls past the cut. Logged.
intent (low): AC2 (control.py != 0 with ALLOWED) already holds on base; no edit needed. Recorded.
adversary: ok (callcards.py:1035,1041,1418 act only on files this call wrote; repeats.py:414,472,503 stay strict).
edge: ok (damaged list: --all-projects shows names leniently at repeats.py:289; --file refuses at repeats.py:558-559).
operator: ok (no install, default or hook change).
maintainer: ok (landed ALLOWED entry matches lanes.py:1729-1730; train.py merged entry was stale, dropped).

Verify: python3 plugin/tests/run.py test_sentinel test_pm_reopen test_repeats test_drive_wait_queue: 57 tests OK.
Pre-existing, not in this diff: test_guard PluginChanges and DataPythonAfter red after the T-8041 guard commits; captured as T-8091.
