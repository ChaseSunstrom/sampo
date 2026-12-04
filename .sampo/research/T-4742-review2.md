**Verdict: approve with nits.** One design decision belongs to you before merge (finding A). I read the code only and ran nothing.

## Your two blockers and four should-fixes

- **B1, a similar call excuses an unrelated one: fixed.**
  - `risk.py:504-524` (`pick`) and `:480-501` (`_rewrite`) now need the same program and subcommand, no longer naming the block's detail paths (`_names`), and the same work. An `rm` must keep the flags and land inside the project (`_rm_inside`).
  - Credentials and self-authorize are never excused (`:251`). System and confine are excused only when the guard has its own rewrite (`:253`, `:451-453`).
  - `cd X && cat ~/.ssh/id_ed25519` then `cd X && ls`: the credentials block is never noted (`:573`), so there is nothing to excuse.
  - `rm -rf /out/x` then `rm -rf ./tmp/x`: the basenames differ (`_rm_like`, `:418-426`), so the ratio is below 0.45 and nothing is excused.
  - `rm -rf ~/a` then `rm -rf ./a` is still excused. That is the intended rewrite.
  - `rm -r -f` on the same target, `$HOME`, `//` or `../` spellings, quoting and `$(…)` all hit `_names` (`:361-386`) and are not excused.
  - A variable that is left unexpanded counts as naming the target.
- **B2, the excuse limit: fixed, but see A.** The limit is now per project, `floor(cap/2)` checked under a lock at `:603` and `:725`.
- **S3, forgiving before a later deny: fixed.** `forgive` is called from PostToolUse at `hooks.py:4124`, after the call ran. Test `:207-220` covers it. The call stays one `os.path.isdir` check until a block has ever been noted.
- **S4, synchronous notify: fixed.** `announce` (`risk.py:665-686`) starts a detached process (`_spawn_tell`, `:632`) and writes the day marker only after it starts. A notice that cannot start leaves no marker (test at `:354`). `announce` runs from the block path only (`hooks.py:2744`) and no longer runs from state reads.
- **S5, parallel writers: fixed.** One file per session under `risk/pending-<hash>.json`, all writes under `c.lock`. A busy lock keeps nothing, so the block spends, which is the safe side (`:577-581`). The concurrency test is at `:242-271`.
- **S6, retroactivity: not fixed, by design.** `_counts` still only subtracts new `guard_forgiven` events (`:114`). Kith's already-logged blocks stay counted today. `replay` reports the days that would change.

## Findings

- **A, should-fix, a decision.** `risk.py:603` and `:725`. The half-cap means kith's 2026-11-15 shape (10 of 10 collisions) still steps down: 10 minus 3 excused leaves 7, which is at or over 6 (`:71`). The test at `test_risk_collisions.py:34-44` only covers six blocks. That conflicts with the user's "a rewritten-and-passed refusal spends no risk". I recommended the half-cap against free probing, so this tension is mine too.
  - Options: let `excused` reach `cap - 1` (5 free at cap 6, so the 10-of-10 day reads 5 and stays full), or keep half and tell the user the real day still steps down.
  - Real probing is bounded either way. It spends nothing only when each block is followed by a similar allowed same-program call that does not name the target, and not past the cap.
- **nit** — `risk.py:474` and `:518-519`. The block's hashes (`ck`, `sk`) are made from redacted text, but the pass is hashed unredacted. A re-dressed call containing a token is not seen as cosmetic. Redact the pass before hashing.
- **nit** — `risk.py:665`. A step-down from failed closes or reverts, with no later destructive block, is never announced, because `announce` only runs on a block. The user asked for the step-down to be announced. Call it from the close and revert path too.
- **nit** — `risk.py:683` and `:653`. If the notice child's `selfcheck.notify` fails, the day is still marked as told.
- **nit** — `hooks.py:4120`. The `risk` directory never goes away, so every PostToolUse after the first block imports `sampo.risk` (about 800 lines, plus `difflib`, `shlex` and `hashlib`). The comment "no import" is only true before the first block. Move the heavy imports behind the pending-file stat.
- **nit** — `_rewrite`, file tools (`risk.py:483-486`). A blocked `Write` or `Edit` outside the project is excused by any later edit inside it. It is bounded by the paired-only rule and the half-cap.
- **nit** — `_rm_inside` (`risk.py:394`) trusts the path text, not symlinks inside the project. This only affects what is excused, never what the guard allows.

## Can the agent move the count?

No new way found.

- Pending files and the ledger sit in project state (`state/projects/<slug>`), behind state-direct. The one exemption, `state/cache/cargo-target/<slug>` (`core.py:1669-1681`), is a separate folder.
- `fmguard._cargo_assigned` (`:7445-7455`) is unchanged and still sound.
- `PAIRED_ONLY` comes from the guard's own `_hint`, not from the command text.
- `risk set` and `risk off` remain user-only.

## Not checked

I did not run tests or timings. I only skimmed the docs and CHANGELOG hunks.

**Noticed:** the `risk` directory is also read by other code. A one-line test that `forgive` stays cheap after the first block ever would pin the import cost.
