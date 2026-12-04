Review of T-7060 (intent, adversary, edge), verdict: changes needed on intent; no edit needed to the 32-line test diff.
intent: MEDIUM wake path is the 3 s pipewatch loop, not the hourly tick (decided: the 3 s loop, criterion 1 needs seconds). MEDIUM RunnerRemedy (T-7061) already on this branch (decided: kept, its tests pass). LOW test_finish_proved.py edits outside scope globs (logged: lane_base mock needed, 2 errors without it).
adversary: ok, the diff is test-only.
edge: LOW test_drill.py:170 unittest.main() before later classes; pre-existing, captured as T-9640.
Not checked: no shell, so no tests run; sentinel runtime behaviour not in the 32-line diff.
