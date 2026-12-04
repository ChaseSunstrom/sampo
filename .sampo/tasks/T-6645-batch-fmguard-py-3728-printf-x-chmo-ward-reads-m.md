---
id: T-6645
type: SECURITY
tier: L
status: blocked
priority: urgent
scope: [CHANGELOG.md, MASTER.md, docs/map, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/plugins.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/settings.py, plugin/tests]
depends_on: [T-5378, T-5379]
source: discovered
created: 2026-11-26T01:50:00Z
updated: 2026-12-03T12:50:01Z
asked: derived
batch: [T-3401, T-3700, T-4846, T-5372, T-6417]
planned_by: run-plan
rival_at: 2026-11-29T14:45:06Z
rival_split: true
---
# Batch: fmguard.py:~3728: 'printf ... > x; chmo…; Ward reads most commands by their typed…; Guard: a script that writes …
## Raw request
> T-3401: SECURITY: fmguard.py:~3728: 'printf ... > x; chmod +x x; ./x' with an extensionless x is neither refused nor read (the write-then-run refusal covers only .sh-like suffixes); treat any file written in the same command line and then run by path as a script to read or refuse (T-3387 review)
> T-3700: Ward reads most commands by their typed name only: 'ln -s /bin/rm x; ./x -rf ~' passes the rm rules, a path-given ./c linked to curl isn't a download, and a script whose #! names perl or ruby isn't read; resolve a path-given program (and a link made earlier on the line) to the file it runs and judge it by that file's name, refusing a path-given program the guard can't resolve where a name rule would have applied (T-3693 builder's finding; about 20 name-only checks listed)
> T-4846: guard: a script that writes a file and then runs it (echo … > "$0"; bash "$0", or any target the guard reads as unresolvable) runs text no rule judged; fmguard drops $-targets (fmguard.py ~7219-7223). Applies to typed bash FILE and to evidence --run-file alike: refuse a script whose write target is also a later run target, or judge the written text where it is a literal
> T-5372: SECURITY: audit every consent, trust or allowlist file read through c.state_dir() (guard, hooks, core, standing grants) for the T-2282 flaw: FOREMAN_STATE or FOREMAN_HOME set by a session relocates state, so a planted file there could count as the user's consent; list each reader and make the consent ones fail closed under an override
> T-6417: SECURITY: sampo trust off under a state override prints 'Trust off' while the real trust.json stays on (cli.py cmd_trust; trusted() is None under an override, so end_trust never runs)
## Interpretation
Reading 1: do T-3401, T-3700, T-4846, T-5372, T-6417 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6645. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3401: fmguard.py:~3728: 'printf ... > x; chmod +x x; ./x' with an extensionless x is neither… works — verify with `python3 plugin/tests/run.py test_extensionless_run`
- [ ] T-3700: Ward reads most commands by their typed name only: 'ln -s /bin/rm x; ./x -rf ~' passes… works — verify with `python3 plugin/tests/run.py test_ward_resolve`
- [ ] T-4846: Guard: a script that writes a file and then runs it (echo … > "$0"; bash "$0", or any… works — verify with `python3 plugin/tests/run.py test_self_write_run`
- [ ] T-5372: With FOREMAN_STATE pointing at a folder holding a planted trust.json and a project meta.json with a standing core yes and autonomy full, the CLI-built guard context is neither trusted nor standing, and project_autonomy is not full — verify with `python3 plugin/tests/run.py test_state_override`
- [ ] T-5372: Under an override selfgate.approved ignores a planted approval_granted event, risk ignores a planted risk_off.json, a planted pause-stamp, vetoes.json, profile autonomy and plugin-trust.json grant nothing, and a PANIC in the real state counts as paused — verify with `python3 plugin/tests/run.py test_state_override`
- [ ] T-5372: The guard asks before a Bash command that sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (inline prefix, export, env, declare) and runs sampo, fm or plugin code; the test runner's own runs are unaffected — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard`
- [ ] T-5372: The existing guard, selfgate, risk, prove, profile and plugin suites still pass — verify with `python3 plugin/tests/run.py test_guard test_guard_sampo test_selfgate test_risk test_prove test_profile test_profile_autonomy test_plugins`
- [ ] T-6417: Sampo trust off under a state override prints 'Trust off' while the real trust.json… works — verify with `python3 plugin/tests/run.py test_trust_off_override`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend fmguard.py's existing name-based checks and its write-then-run refusal to resolve path-given programs, links made earlier on the line, shebang interpreters and $-targets, reusing the core.state_overridden() (T-2282) seam for the consent readers. Fails if: the resolver cannot follow links, shebangs or $-targets without a real shell parser, so T-3700 and T-4846 stay open for the cases it misses. 2. rewrite the guard as a separate resolver pass: parse each command line into writes, links and runs, resolve every path-given program to its file, judge that file by name or literal text, and refuse whatever stays unresolvable. Likely outcome: closes all five members, but it touches the core command parser, so the full replays and the review carry more risk. 3. do less: refuse any command that writes a file and then runs a path in the same line, and refuse any path-given program the guard cannot resolve, without reading shebangs or links. Likely outcome: closes T-3401 and T-4846 quickly and blocks the T-3700 cases by refusal, at the cost of some false refusals. 4. fail closed on state for T-5372 and T-6417: route each consent reader through core.state_overridden() and return no grant under an override, and make cmd_trust report the real trust.json rather than a None result. Fails if: a consent reader is missed, so the audit list in the T-5372 steps is the check. Choice 3 (60%): it blocks all five reported paths with the least parser risk, since refusal is safer than resolution when the guard is unsure; option 2 is the more complete fix and can follow if the false-refusal rate proves too high. Options 1 and 4 are used inside the chosen option for the state fixes.
## Risks and rollback
If the guard refuses too much, legitimate build scripts that write a helper and then run it will be blocked, and users who set FOREMAN_STATE for testing will lose sampo trust under the override by design. If the resolver misses a link or shebang, a path-given rm or curl can still run unjudged, so T-3700 would be only partly closed. To undo, revert the single commit for this batch, which restores the prior fmguard.py and state readers; the new test modules added first are removed with it. Because the batch is one commit, the rollback is one revert, but any sampo test scripts that relied on overrides to grant trust must be rewritten to use the real state.
## Execution prompt
## Steps
1. [ ] T-3401: fmguard.py:~3728: 'printf ... > x; chmod +x x; ./x' with an extensionless x is neither…  <- CURRENT
2. [ ] T-3700: Ward reads most commands by their typed name only: 'ln -s /bin/rm x; ./x -rf ~' passes…
3. [ ] T-4846: Guard: a script that writes a file and then runs it (echo … > "$0"; bash "$0", or any…
4. [ ] T-5372: Failing tests first: a new test_state_override module plants each consent file under a tmp FOREMAN_STATE or FOREMAN_HOME and asserts it grants nothing; a real-state PANIC counts
5. [ ] T-5372: Route each consent reader through core.state_overridden() (T-2282) and fail closed, with an in-process test seam; settle SAMPO_HOME between core and the guard
6. [ ] T-5372: Guard rule: ask before a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME for sampo, fm or plugin code, with test_guard_sampo cases
7. [ ] T-5372: Docs (MASTER.md, the files map), then the criteria modules
8. [ ] T-6417: Sampo trust off under a state override prints 'Trust off' while the real trust.json…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:00Z created
- 2026-11-29T14:43:18Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T22:30:06Z planning pass: wrote dissent from one model call
- 2026-12-03T12:50:01Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: implement all five tickets as one security batch: `plugin/lib/fmguard.py` must resolve executed paths, symlinks, shebangs, and same-line written-then-run targets; `plugin/lib/sampo/cli.py`, core, hooks, and standing grants must fail closed for consent/trust under `FOREMAN_STATE`/`FOREMAN…
- The fmguard reading is to change name-only checks around `fmguard.py` ~3728 and ~7219-7223 so `./x`, `./c`, `bash FILE`, and evidence `--run-file` are judged by the file actually run, including extensionless `x`, links made earlier on the line, and `# !` scripts naming perl/ruby.
- The write-then-run reading is that any file written in the same command line and later run by path is a script: judge literal written text where possible, otherwise refuse; the existing refusal should not cover only `.sh`-like suffixes.
- The trust reading is that `c.state_dir()` is not a consent boundary once `FOREMAN_STATE` or `FOREMAN_HOME` relocates it: every consent/trust/allowlist reader in guard, hooks, core, standing grants, and `cmd_trust` must be listed and made safe against a planted file.
Approaches:
- Patch `plugin/lib/fmguard.py` in place: replace the typed-name decision near ~3728 with a resolved-name lookup for path-given programs, and change ~7219-7223 so `$`-targets and same-line write/run targets are kept and correlated before refusal.
- Add a same-line command pre-pass in `fmguard` or a helper that builds dependencies for `ln -s`, redirections, and exec tokens; name rules, download rules, and script rules then consult the resolved target basename or `#!` interpreter.
- Make `fmguard` fail closed on ambiguous execution: refuse a path-given program that cannot be resolved where a name rule would apply, and refuse a script when a write target is later run unless the written text is literal and can be judged.
- Add a state-override marker around `c.state_dir()` in `plugin/lib/sampo/core.py` or the state module, call it from consent readers in hooks/core/standing grants, and change `cmd_trust` to distinguish `trusted() is None` from trust-off, forcing `end_trust` against the real `trust.json`.
Failure modes:
- The resolver checks only existing filesystem links, so `ln -s /bin/rm x; ./x` or `./c -> curl` is missed when the link is created earlier in the same command line, letting `rm`/`curl` rules bypass.
- Write/run correlation drops `$`-targets or misses `"$0"`, shell variables, typed `bash FILE`, and evidence `--run-file` around `fmguard.py` ~7219-7223, allowing `echo … > "$0"; bash "$0"` to run unjudged text.
- State-override fail-closed is attached to all `c.state_dir()` readers instead of consent/trust readers, breaking legitimate `FOREMAN_STATE`/`FOREMAN_HOME` sessions, or a planted `trust.json`/consent file in the override dir is still accepted.
- `cmd_trust` treats `trusted() is None` as already off and skips `end_trust`, so an override hides `trust.json`, prints `Trust off`, and leaves the real `trust.json` enabled; or the fix mutates only the override state, not the user's real trust file.
## Dissent
- [x] rival reading: The fmguard reading is to change name-only checks around `fmguard.py` ~3728 and ~7219-7223 so `./x`, `./c`, `bash FILE`, and evidence `--run-file` are judged by the file actually run, including extensionless `x`, links made earlier on the line, and `# !` scripts naming perl/ruby. — answered: adopted: the write-then-run and typed-name checks cover T-3401 and T-3700 under either reading, so judging the file actually run (extensionless x, links, shebang interpreters) is the goal; option 3 r…
- [x] rival reading: The write-then-run reading is that any file written in the same command line and later run by path is a script: judge literal written text where possible, otherwise refuse; the existing refusal should not cover only `.sh`-like suffixes. — answered: adopted: this is the T-4846 fix in option 3: a same-line write target that is later run by path is refused, and only literal written text may be judged; the file suffix no longer decides.
- [x] rival reading: The trust reading is that `c.state_dir()` is not a consent boundary once `FOREMAN_STATE` or `FOREMAN_HOME` relocates it: every consent/trust/allowlist reader in guard, hooks, core, standing grants, and `cmd_trust` must be listed and made safe against a planted file. — answered: adopted: T-5372 audits every consent, trust and allowlist reader (guard, hooks, core, standing grants, selfgate, risk, profile, plugin trust) and makes each fail closed under an override; the audit l…
- [x] rival approach: Patch `plugin/lib/fmguard.py` in place: replace the typed-name decision near ~3728 with a resolved-name lookup for path-given programs, and change ~7219-7223 so `$`-targets and same-line write/run targets are kept and correlated before refusal. — answered: rejected: the edits still land in plugin/lib/fmguard.py at ~3728 and ~7219-7223 as proposed, but a resolved-name lookup is option 2's resolver, and the chosen option 3 refuses path-given programs it …
- [x] rival approach: Add a same-line command pre-pass in `fmguard` or a helper that builds dependencies for `ln -s`, redirections, and exec tokens; name rules, download rules, and script rules then consult the resolved target basename or `#!` interpreter. — answered: rejected: a pre-pass that builds dependencies for ln -s, redirections and exec tokens is the full resolver of option 2; option 3 only needs to detect that a path-given program cannot be named to the …
- [x] rival approach: Make `fmguard` fail closed on ambiguous execution: refuse a path-given program that cannot be resolved where a name rule would apply, and refuse a script when a write target is later run unless the written text is literal and can be judged. — answered: adopted: this is option 3 itself: a path-given program the guard cannot resolve is refused where a name rule would have applied, and a script whose write target is later run is refused unless the wri…
- [x] rival approach: Add a state-override marker around `c.state_dir()` in `plugin/lib/sampo/core.py` or the state module, call it from consent readers in hooks/core/standing grants, and change `cmd_trust` to distinguish `trusted() is None` from trust-off, forcing `end_trust` against the real `trust.json`. — answered: adopted: T-5372 and T-6417 use the core.state_overridden() seam (T-2282) around state reads; consent readers return no grant under an override, and cmd_trust reports the real trust.json instead of tr…
