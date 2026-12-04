**Verdict: changes needed.** I did not run `test_home_slug` or the Rust build, so the acceptance command is unverified.

## lens: intent
- MEDIUM — `plugin/lib/sampo/core.py:575-589` — `pin_slug` has no caller outside tests. "A moved project keeps its old slug" is a library capability only, so nothing records the old root when a project actually moves. — wire it into the move or re-init path, or say in the task that the caller is a later slice — CONFIRMED
- LOW — `core.py:540` — the alias file sits under `foreman_home()`. When `~/.claude/sampo` appears, `foreman_home()` flips and the aliases written under the old home are orphaned. — read the aliases from both homes, or migrate them on the flip — PLAUSIBLE

## lens: adversary
- HIGH — `plugin/lib/fmguard.py:164-170,794-805,990-1018` — the guard protects only `foreman_home()` and its realpath. Until `~/.claude/sampo` exists, it is not in `state_dirs` or `_is_core`, so a plain `mkdir ~/.claude/sampo` is not refused. After that mkdir, `foreman_home()` (`core.py:270-276`) flips, and the real `~/.claude/foreman/state` and core code lose protection. I traced the code path but did not run it. — protect `~/.claude/sampo` in the guard now, or refuse creating it — PLAUSIBLE

## lens: edge
- MEDIUM — `plugin/lib/sampo/fastbuild.py:292-299` — `_fixed_marker` still checks only `foreman-state-<uid>` in `/tmp`, `/var/tmp` and `/usr/tmp`. A marker in `/tmp/sampo-state-<uid>` is missed. `_marker_dirs` (262-273) was updated and `_fixed_marker` was not, so the probe at 581 and the precheck at 744 disagree with the binary. The binary defers on it, so the build fails after the compile. — loop over both names and add a test; the existing test at `test_fast_equiv.py:995-1005` only patches the function — CONFIRMED
- MEDIUM — `plugin/hooks/compact:77`, `plugin/hooks/statusline:87` — both hard-code `FOREMAN_HOME or ~/.claude/foreman`. Once `~/.claude/sampo` exists they read and write the wrong state, and compact re-creates the old folder. — call `core.foreman_home()` — CONFIRMED
- MEDIUM — `core.py:532` — `restore_default_state` removes only the first matching marker. A stale marker in another of the four fallback locations still wins. — remove every marker that names the default — PLAUSIBLE

## lens: operator
- LOW — `docs/map/ops-1.md:32` still says `$XDG_STATE_HOME/foreman` and `/tmp/foreman-state-<uid>`. — update it and check `README.md:801`, `files-lib-1.md:38` and `ops-4.md:50` — CONFIRMED
- LOW — cost at scale: the alias file read (capped at 1 MiB) happens on each `find_project`. It is negligible.

## lens: maintainer
- LOW — `core.py:541` — comment typo (`#what`). — fix it — CONFIRMED
- LOW — `test_home_slug.py` and `test_core.py` have no test for the two hooks above or for `_fixed_marker`; I did not read `test_fast_equiv.py` closely enough to say whether the new sampo-marker test covers them. — add tests — CONFIRMED

## Q1: another copy of the slug formula?
I found none. `core.natural_slug` (`core.py:544-546`) is the only place that builds a project's state folder name, and it is reached through `slug_for`. sampo-fast reads `projects/*/meta.json` (`main.rs:343-349`) and computes no slug. The other name-plus-sha1[:6] formula, `scratch_root` at `core.py:2098`, names a scratch folder from the realpath, not a state folder, so an alias would not conflict with it. My grep of hooks and scripts was cut off once and then narrowed, so "none found" rests on that.

## Q2: a path that splits state toward xdg/sampo?
There is no ordinary split. `state_dir` checks markers first (`core.py:484-486`), `fallback_marker` (515-519) and fastbuild's marker dirs list both names, and the guard takes its list from `state_fallbacks`. An existing xdg/foreman marker keeps being honoured. Two residual paths remain, both PLAUSIBLE:
- If the old marker or its folder fails `_private`, `_activate_fallback` picks xdg/sampo first, which is always fresh and writable, and copies the stale default into it. State then splits silently. Before this change the same failure fell through to tmp.
- The stale-marker case under `restore_default_state` above (`core.py:532`).

## Acceptance criteria
- **`foreman_home` returns sampo if it exists, else foreman:** met (`core.py:270-276`).
- **FOREMAN_HOME still honoured:** met.
- **A moved root keeps its slug via a slug-alias record:** partly met. The record exists, but nothing calls `pin_slug`.
- **`test_home_slug` passes:** not verifiable here.

## Implicit decisions
- The sampo directory's existence decides the home.
- The alias file is a flat `{root: slug}` JSON.
- xdg/sampo is listed before xdg/foreman.
- Alias keys are not realpath'd inside `pin_slug`.

## Not checked
The MIRRORS hashes in `main.rs:45-52`, the test run, clippy and rustfmt.

**Noticed:**
- `plugin/lib/sampo/bus.py:814` and `plugin/lib/sampo/setup.py:38` still name the old home.
- `plugin/settings.json:4` and `plugin/rules/foreman.md:3` still name the old home.
