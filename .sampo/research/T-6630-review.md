**Verdict: changes needed.** Both fixes from the last pass hold. Two HIGH findings remain: the Landlock wrapper is write-only, and a learned name can later resolve to a private address. Tests were not run (no shell this session).

## lens: intent
- HIGH — sandbox.py:442 — The job-tier Landlock wrapper calls `landlock.prepare` (write-only ruleset), not `prepare_jail`, so credential reads are not denied and the ABI 4 TCP port rules and syscall filter are not applied inside the job. `LandlockInsideJob` (test_jobtier.py:110-140) passes on write refusal alone. Fix: use `prepare_jail(reads, writes)` plus the syscall filter in the wrapper, and add tests for read denial and TCP refusal under Landlock alone. — confidence high — siblings: none checked (no grep this pass)

## lens: adversary
- HIGH — sandbox.py:262-266 with vet() at sandbox.py:146 and :157 — `learn()` admits a name only if it resolves public at learn time (`_resolves_public`, 226-241). Vet's named-entry exception then lets that name reach any address it resolves to at connect time. Chain: a job asks for `evil.example`, which is refused and logged; learn sees a public record and proposes it; the name's owner later answers with 10.x or 192.168.x; the job connects to the LAN. Fix: keep the private-address exception for literal IPs or loopback only, or store learned entries separately without it. — confidence medium (needs an attacker-controlled name that flips after learn) — siblings: none checked
- MEDIUM — sandbox.py:196-210 `_record` — the command is written to jobs.jsonl as `cmd[:200]` with no redaction, so `curl -u admin:pw` in allow mode lands in the ledger. Repro: run a job with that command through allow mode, then read the ledger. Fix: pass `cmd` through `core.redact` (core.py:4401) before writing. — confidence high — siblings: sandbox.py:184 (shell_job finally), sandbox.py:385 (run)
- MEDIUM — smith.py:2623-2627 — when `sb.available()` is false, the job runs plain with only `clean_env` applied, so the job tier fails open. Fix: refuse unless `FOREMAN_JOB_TIER=0` is set explicitly, or record that the fallback is intended. — confidence high — siblings: sandbox.py:100-102 and :92-94 (the `fallback=True` plain returns)
- LOW — sandbox.py:416 and smith.py:371 — the refused-host text comes from the CONNECT target and is printed unsanitised, so escape sequences reach the terminal. Fix: strip control characters before output. — confidence medium — siblings: none checked

## lens: edge
- LOW — sandbox.py:250-269 — `learn()` does a DNS lookup for every ledger row before deduplicating. Fix: dedupe first, then resolve. — confidence high — siblings: none

## Acceptance criteria
- T-3231: not met in part. Fix 1 is verified (smith.py:2630-2632, test_jobtier.py:92-98). The Landlock read-deny and TCP criterion is not met (see intent HIGH).
- T-3232 (test_ship_sandbox.ScratchTreeRunsSandboxed): not verifiable from the code here; file not read.
- T-3233 (test_act_loop.ToolRunsThroughJobTier): not verifiable; file not read.
- T-3234: learn filters and fix 2 are verified at learn time. The NeverProposesPrivateRange criterion does not cover the connect-time DNS flip.
- T-6139 (test_run_cache.CoveredDocstringNamesGap): not verifiable; not read.
- T-6142 (test_audit_run.SafeRootHonoursXdgCache): not verifiable; not read.

## Implicit decisions
- Plain fallback when bwrap is missing (smith.py:2623-2627).
- Learn resolves names by DNS at learn time, and named allowlist entries may resolve to private addresses at connect time.
- `job.env` drops `secret()` names (smith.py:2630-2631).
- Ledger default is `state_dir/sandbox/jobs.jsonl`, unredacted.

## Not checked
test_act_loop.py, test_ship_sandbox.py, SafeRootHonoursXdgCache, `_unsafe_ancestor` with an absolute XDG_CACHE_HOME, skipUnless gating, docs/map/ops-1.md, performance numbers, and the test suite (not run).

Noticed: the `_tidy` destructive sinks (sandbox.py:288, :290) were cleared; no further action. Noticed: the "fallback" name is used for two different meanings in sandbox.py and smith.py.
