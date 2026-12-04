## lens: self
What I tried: ran the IsolatedHelpers suite (10 tests) green; added test_find_probes_no_relative_path_entry, red on the relative PATH entry, then fixed py.find to probe absolute PATH entries only; dropped the vacuous cwd assertion in the refresh test.
Result: clean after the fix. No open findings.

## lens: intent
What I tried: compared the diff with the brief's three named sites (prove.py, relproof.py, infra.py) and the cwd=/ rule.
Result: LOW. EXEMPT grows from the named three to nine (decision recorded with sampo decide, marked costly so the user confirms it). louhi.py and racemetrics.py keep the caller's cwd (the repo, and an empty temp dir) instead of /, because louhi's runner resolves relative paths and git calls from src; -I alone blocks the planted import. Decision recorded.

## lens: adversary
What I tried: traced the relative PATH entry through py.find, and the spawn cwd and env for each -I site.
Result: LOW, fixed. A relative PATH entry (PATH=bin:...) passed the caller-cwd os.access check, but the probe ran from / and could execute /bin/python3.12 or return a relative path for callers. Fixed: only absolute PATH entries are probed; test added.

## lens: edge
What I tried: traced XDG_STATE_HOME and PYTHONHOME through the detached env and the -I verify probe.
Result: LOW, captured for later. XDG_STATE_HOME stays relative in detached_env (only FOREMAN_STATE and FOREMAN_HOME are absolutized). -I implies -E, which ignores PYTHONHOME, so a verify command that needs PYTHONHOME to find the stdlib is refused. Both are edge cases; captured, not fixed in this task.

## lens: operator
What I tried: looked at the per-spawn cost of one extra flag and whether any new hook or default path was added.
Result: clean. One flag per spawn at unchanged frequency; no new hook or default cost.

## lens: maintainer
What I tried: checked whether each test assertion can fail on a revert.
Result: LOW, fixed. The assertion that the refresh child did not import the planted json from the cwd was vacuous (the plant is in self.tmp/cloned, never the child's cwd). Removed; the rerun from the cloned repo is the check that catches a revert.
