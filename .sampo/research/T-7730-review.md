**Verdict:** changes needed. Three MEDIUM adversary findings let a denied call that hid lane content or a credential pass as harmless. I could not execute anything: this session has only Read, Grep and Glob, so every finding below is traced by reading the code, not reproduced by running it. The builder's own lens pass is missing.

## lens: intent
- LOW — plugin/lib/sampo/auditrun.py:446-451 — a count-only denial with no path is refused as "its Read or Grep", which names no path, so the AC's "naming the denied tool and path" is not met for that case — name the tool and count, e.g. "1 unnamed Read" — siblings: none found (grepped `its Read or Grep`)
- LOW — plugin/lib/sampo/auditrun.py:102-103 — the embed header text changes for every audit run, not only the pilot (same class as the T-6011 nit) — keep the old header or gate the new wording — siblings: none found
- LOW — plugin/lib/sampo/auditrun.py (whole diff) — no plan step names it, so the hunks serve none of the named steps (scope creep or a missing plan step) — add the step to the plan or split the change — siblings: none found

## lens: adversary
- MEDIUM — plugin/lib/sampo/ideas.py:501 — `_denial` prefers `file_path` over `path`. A Grep whose tool_input is `{"path":"~/.claude/foreman.lanes/T-7730","file_path":"/tmp/x"}` becomes `{"path":"/tmp/x"}`, which `_harmless` (auditrun.py:422-423) passes, so `blocking_denials` returns [] and `refused` is False for a typed ok. Unverified: whether the envelope records raw input with extra keys — fix: judge every path key and block if any names the lane or a credential — siblings: none found (grepped `permission_denials`)
- MEDIUM — plugin/lib/sampo/ideas.py:499-503 — `_denial` ignores Glob's `pattern`. `{"tool_name":"Glob","tool_input":{"path":"/tmp","pattern":"~/.claude/foreman.lanes/T-7730/**/*.py"}}` is judged harmless; so is `pattern "~/.ssh/*"` with path `/tmp`, a credential listing. Unverified: whether the harness honours absolute or `..` patterns — fix: join path and pattern and judge the result — siblings: ideas.py:501 (same function)
- MEDIUM — plugin/lib/sampo/auditrun.py:427-428 — with the state folder inside the lane, any denied path under it is harmless, not only embedded files. `FOREMAN_STATE=/r/.fm` with a no-lane task (lane=/r) and a denied Read of `/r/.fm/projects/p/state.json` (not embedded) passes, which breaks the AC's "denial inside the lane is refused". A test around test_audit_run.py:706 pins the behaviour — fix: accept only the paths the brief embeds (the marks from `_embed`) — siblings: none found (grepped `getattr(p, "dir"`)
- LOW — plugin/lib/sampo/ideas.py:524-527 — `permission_denials: true` or `1` raises TypeError in `len()`, so denied=0 and refused is False. Fail-open on a malformed envelope — on TypeError, count a truthy raw value as one unnamed denial — siblings: none found
- LOW — plugin/lib/sampo/auditrun.py:481 — the substring exemption `h in str(x)` lets a short harmless path such as `/tmp` exempt a not_checked note that also names a lane read. This matters only if the envelope omits the lane denial — exempt only on an exact path match — siblings: none found
- LOW — plugin/lib/sampo/auditrun.py:412-416 with plugin/lib/sampo/hooks.py:4185-4187 — `~/.claude.json` and `~/.gitconfig` are not in the credential list, and `_harmless` does no case folding (hooks.py:4560 does). On a case-insensitive filesystem, `~/.SSH/id` is not near `.ssh` — casefold both sides and add the missing files — siblings: hooks.py:4560, auditrun.py:415

## Acceptance criteria
- AC1 — partly met. Code paths cover it: typed ok with only outside or state-file denials is a review (auditrun.py:401-428, 466-483); a lane denial is refused and named (446-456); no verdict is refused (483). Test file lines 649-748 cover these. I could not run `python3 plugin/tests/run.py test_audit_run`, so the test result is not verified. The count-only case does not name a path (intent LOW above).

## Implicit decisions
- No-lane task uses the repo root as its lane (auditrun.py:613-614).
- A count larger than the list pads with unnamed denials that always block.
- The credential list is hooks' list, not a separate one.
- A state folder inside the lane is harmless.
- Denied paths are judged as written and realpathed.
- Retry stays at one.

## Not checked
- No test run and no reproducer executed (no shell).
- The harness's `permission_denials` shape: raw input, extra keys, Glob absolute patterns.
- Case-insensitive filesystems (macOS).
- Test bodies beyond 649-748.

**Noticed:**
- Add tests for a Glob denial with a pattern, a `permission_denials: true` envelope, and a non-embedded state file inside the lane.
- Decide whether `~/.claude.json` belongs in the credential list.
