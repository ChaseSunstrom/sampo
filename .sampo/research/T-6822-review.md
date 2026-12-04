# T-6822 audit: one sampo:fm-reviewer pass (intent, adversary, edge), first pass, before the fixes

Verdict: changes needed (1 HIGH, 2 MEDIUM, 1 MEDIUM intent, LOW items).

adversary: HIGH cli.py red leg cut at the cap counts as red (a slow passing test = false proof): kept by decision, T-8743 captured.
adversary: MEDIUM train.py _red_retry used the loose class regex: fixed (_failed_named, prose test added).
adversary: MEDIUM lanes.py changes_brief merged HEAD on a detached main: fixed (merge by sha, test added).
edge: LOW cli.py float() on a garbled FOREMAN_PROVE_RED_T raised: fixed (fallback, non-positive falls back).
intent: MEDIUM changes_asked added to stop_causes with no age, so the sweep and lane recover --all would merge trunk: fixed (unbuilt_causes, fm next only; sweep test added).
intent: MEDIUM placement (retry after the train) and per-test timeout: no change; the task asks to skip the retry and to cap the red run.
intent: LOW default-cap AC not exercised: the env override runs the same code path; not added.
