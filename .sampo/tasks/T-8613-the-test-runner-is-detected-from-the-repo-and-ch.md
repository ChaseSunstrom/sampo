---
id: T-8613
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-03T06:07:38Z
asked: verbatim
---
# The test runner is detected from the repo and checked for presence: no "python3 -m…
## Raw request
> FIX: The test runner is detected from the repo and checked for presence: no "python3 -m pytest" where pytest is not installed
>   48 pytest misses; "is unresolved" 72 events on 21 tasks; 184 open briefs contain "m pytest".
>   Cause: map.py:41-44 picks pytest from pytest.ini, conftest.py or tox.ini; miss.py _present (miss.py:53-63) checks Sampo's own interpreter; the cli.py:9344 template and cards/lang/python.md line 12 stamp it into briefs.
>   Fix: prefer tests/run.py and the repo's declared runner; drop pytest when its module is absent from the target interpreter; rewrite the 184 briefs.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a repo with conftest.py and tests/run.py but no pytest maps to its run.py :: python3 plugin/tests/run.py test_map
## Interpretation
Reading 1 (chosen): sampo/map.py _gates (line ~28-44) stops stamping 'python3 -m pytest -q' into gates when the repo has its own runner (tests/run.py, already added first) or when pytest is not importable by the interpreter; miss.py open_misses stops holding a task open on a pytest module miss once the project's gates no longer name pytest; the python card and CLI help examples stop teaching bare pytest. Reading 2 (ruled out): rewrite the 184 existing briefs in state and change miss._present to probe other interpreters; ruled out for tonight because a bulk rewrite of state task files is a separate migration and a probe adds a subprocess; the builder captures the rewrite as a follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a repo with conftest.py and tests/run.py but no pytest maps to its run.py, and conftest.py alone with pytest absent yields no pytest gate (pytest present still yields it) — verify with `python3 plugin/tests/run.py test_map -k MapRunner`
- [ ] the python card and the task ac/finish/prove help examples name the repo's runner first and no longer teach bare 'python -m pytest -q' as the one verify command — verify with `python3 plugin/tests/run.py test_map -k StampedRunner`
- [ ] a recorded pytest module miss no longer shows in miss.open_misses once the project's gates carry no pytest, and still shows while they do, and a new affected-tests template for a conftest.py plus tests/run.py repo names run.py — verify with `python3 plugin/tests/run.py test_map -k MissMoot`
## Non-goals
## Approach (options → choice → why)
Option 1: in map._gates add a small _has_module(name) (importlib.util.find_spec) and append the pytest gate only if no run.py runner was found and pytest is importable; bump map VERSION 14 to 15 so cached maps rebuild; in miss.open_misses treat a kind=module miss named pytest as moot when the project's map gates carry no pytest; reword cards/lang/python.md Verify and the cli.py task ac/finish/prove help examples; likely outcome: new briefs and affected templates (cli.py ~9739 follows gates) stop naming pytest where absent, and the stale misses stop blocking closes. Option 2: use-what-exists: reuse miss._present from map; likely outcome: works but couples map to miss and keeps the own-interpreter blind spot. Option 3: do-less: drop pytest only when run.py exists; fails if a repo has only conftest.py with no pytest installed (the 48 misses stay). Option 4: probe the repo venv python by subprocess; fails if it adds a subprocess on the map path (speed standing) and for repos with no venv. Choice 1 (70%): smallest change that fixes the class at the source, no subprocess, VERSION bump handles stale maps.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add classes MapRunner, StampedRunner and MissMoot to plugin/tests/test_map.py. MapRunner calls sampo.map._gates in-process with map._has_module patched: (a) conftest.py + tests/run.py, pytest absent -> run.py gate, no pytest; (b) conftest.py only, pytest absent -> no pytest; (c) conftest.py only, pytest present -> pytest gate. StampedRunner asserts plugin/skills/library/cards/lang/python.md Verify and the cli.py task ac/finish/prove help examples do not give bare 'python -m pytest -q' as the only command. MissMoot logs a pytest module miss in a temp project and asserts miss.open_misses drops it when gates lack pytest and keeps it when they have it, and that the cli.py affected template (~9739) is not pytest for a run.py repo. Run all three red  <- CURRENT
2. [ ] Implement in plugin/lib/sampo/map.py: _has_module helper, gate the pytest append on 'not runner and _has_module("pytest")', bump VERSION to 15 with its comment; relax test_the_map_names_gates_layout_hot_files_and_test_links so it no longer needs pytest installed (drop the 'pytest' needle)
3. [ ] In plugin/lib/sampo/miss.py open_misses: skip a kind=module miss named pytest when the project's map gates have no pytest gate (read via map, no subprocess); keep the T-4061 own_module logic as is
4. [ ] Reword plugin/skills/library/cards/lang/python.md line 12 (the repo's declared runner: tests/run.py, tox or make test, else python -m pytest -q when installed) and the three cli.py help examples (~11247-11249); run python3 plugin/tests/run.py test_map and test_cli, then sampo check --affected; log that rewriting the 184 stale briefs is a follow-up capture
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:46:42Z set tier=M
## Follow-ups captured
