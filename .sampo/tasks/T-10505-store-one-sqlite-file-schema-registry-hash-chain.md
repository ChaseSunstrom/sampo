---
id: T-10505
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/factory/__init__.py, plugin/lib/sampo/factory/store.py, plugin/tests/test_factory_store.py]
depends_on: []
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-04T01:03:51Z
asked: derived
parent: T-6407
big_key: c1
big_sig: 24312df9
harness_plan: big
builder: 2026-12-04T00:46:16Z
builder_model: haiku
big_base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-125
lane_branch: worktree-wf_6d4234eb-e87-125
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:02:04Z
plan0_scope: [plugin/lib/sampo/factory/__init__.py, plugin/lib/sampo/factory/store.py, plugin/tests/test_factory_store.py]
lane_started: 2026-12-04T01:02:22Z
---
# Store: one SQLite file, schema registry, hash-chained audit
## Raw request
> Child c1 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Store: one SQLite file, schema registry, hash-chained audit
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
Reading 1 (chosen): the first slice of the Sampo Factory (parent T-6407, read its Design section): a new package plugin/lib/sampo/factory/ whose store.py is the one SQLite file every later child builds on. Store(path) opens sqlite3 in WAL mode with foreign keys on and one writer lock; Store.ensure(module, version, sql) applies a module's schema once and records it; Store.tx() is a context manager; Store.audit(actor, action, target, detail) appends a row whose hash covers the previous row; Store.verify_chain() returns (ok, first_bad_row); a helper makes 12-character lowercase base32 ids from secrets. The __init__.py imports nothing. Reading 2 (ruled out): a top-level module sampo/factory_store.py: test_rename_aliases demands an fm shim and test_docs a MASTER.md bullet for every top-level module, and the parent chose a package to avoid both. Reading 3 (ruled out): an ORM or a new dependency: the repo is stdlib only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Store reopens the file with its rows, ensure() applies a module schema once, and audit rows chain so a changed row is named by verify_chain — verify with `python3 plugin/tests/run.py test_factory_store`
## Non-goals
## Approach (options → choice → why)
Option 1: stdlib sqlite3 with a small Store class, schema registry table (module, version), audit table (seq, at, actor, action, target, detail json, prev_hash, hash) where hash = sha256 of prev_hash plus the canonical row; likely outcome: small, testable here, every later child uses ensure() for its own tables. Option 2: use-what-exists: reuse the project's JSON-lines ledger (ledger.py) for audit and no SQLite; likely outcome: no relational queries for orgs and usage, and the ledger is per project not per hub, so it does not carry the multi-org model. Option 3: do-less: a bare sqlite connection with no audit chain yet; fails if later children (c2 denials, c4 writes, c14 tamper detection) need the chain, forcing a schema migration of a live file. Option 4: a key-value store on files; fails if concurrent writers and transactions are needed (the API is threaded). Choice 1 (80%): the stdlib Store; the chain is verified by recomputation so editing one row names it.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests plugin/tests/test_factory_store.py: persistence across reopen, ensure idempotent for the same module and version, audit chain intact then broken by editing one row with raw sql and named by verify_chain, ids are 12 lowercase base32 characters, tx rolls back on an exception
2. [x] write plugin/lib/sampo/factory/store.py (Store, ensure, tx, audit, verify_chain, new_id) and an __init__.py that imports nothing
3. [ ] run python3 plugin/tests/run.py test_factory_store test_rename_aliases test_docs and fix what the package layout trips  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_factory_store` → ✗ exit 1 · Ran 19 tests in 5.2s (1 jobs, 16 at a time; slowest: FactoryStore 0s; cpu 1.4 s) / FAILED (1 classes: test_factory_store.FactoryStore) [ran] [tree 86d351cfa1d9] [world c30dcdb9a4] (2026-12-04T01:03:37Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_factory_store` → exit 0 · Ran 20 tests in 4.1s (1 jobs, 16 at a time; slowest: FactoryStore 0s; cpu 2.2 s) / OK [ran] [tree 9bd8af24014e] [world c30dcdb9a4] (2026-12-04T01:03:51Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_factory_store` → exit 0 · Ran 20 tests in 4.1s (1 jobs, 16 at a time; slowest: FactoryStore 0s; cpu 2.2 s) / OK [ran] [tree 9bd8af24014e] [world c30dcdb9a4] (2026-12-04T01:03:51Z)
## Log
- 2026-12-03T19:04:09Z created
- 2026-12-04T00:46:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10505.builder.md
- 2026-12-04T01:02:04Z focused
- 2026-12-04T01:02:04Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:02:17Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10520 [FEATURE S, planned, 2 steps] Docs and the container end-to-end test
- T-10508 [FEATURE M, planned, 3 steps] Organizations, teams, members, roles, projects and repos
- T-10517 [FEATURE M, planned, 3 steps] Deployment targets: docker, compose and systemd runners
- decision 2026-11-27: Widen the inventory walk to plugin/lib's top level; cap 242 measured (was 238 on the sampo package)
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
