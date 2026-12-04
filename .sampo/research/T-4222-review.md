**Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection path, but the base-branch claim for dependent children is wrong, and there is a dangling command and a per-turn cost.

## Findings

- HIGH — intent — big.py:116-117, lanes.py:2151-2155 — `unmet` treats a closed sibling as landed, yet nothing lands a child on `big/<ID>`. `lane merge` is unchanged and merges into the main checkout's HEAD, and `big_base` is written (lanes.py:2219) but never read. A dependent child is therefore cut from a tip that lacks its predecessor's work, while the brief tells the builder the tip "has every child this one comes after already on it". Once main moves on, the fm-builder contract (fm-builder.md:19-21) tells the builder to stop, because neither commit is an ancestor of the other. Fix: make landing on the integration branch part of this task, or hold a dependent child until `_landed` is true and fix the brief wording. Confidence: medium-high. This may be meant for a later part, but the criteria and brief text claim it now.
- MEDIUM — operator — big.py:337 and big.py:376 — The "close the parent, sampo big close ID" line names an action that does not exist. The parser choices are plan, check, expand, run and sync only (cli.py:8732 in the diff). The test asserts the text (test_big_run.py:258), so it passes while the command fails. Fix: name a real verb (`sampo task finish`), or add `close`. Confidence: high.
- MEDIUM — operator — core.py:5776 — `wave_line(p, b)` takes no `briefs`. `wave_state` therefore calls `load_briefs` again, plus `_slots`, `stop_causes` and a 2000-subject `git log`, on every `sampo next` while a big task is focused. The store holds about 2,400 tasks, so that is one full re-read per turn. Fix: pass the `briefs` that `_next_for` already holds, and also pass `by_id` through. Confidence: high on the code, medium on the size of the cost.
- MEDIUM — edge — big.py:285-296 — `big run` and `big sync` do not refuse inside a lane. With `p.lane` set, `stop_causes` returns `{}` and `finished_lanes` returns `[]` (lanes.py:580, core.py:5444). Dead lanes then vanish from "problems", finished lanes count as working, and the cap is miscounted. Fix: `if p.lane: raise UsageError("run from the main checkout")`. Confidence: medium.
- LOW — edge — big.py:161-169 — `merge-tree --write-tree` needs git 2.38 or later. On an older git the failure is reported as "conflict" with a stderr snippet. The conflict text also says to "land it on the branch", and no verb does that (big.py:191). Fix: check `git --version`, or give the manual command.
- LOW — edge — big.py:37 — `NEW_REF` is 40 zeros, so it fails on a sha256 repository. It also fails if a ref named `big` already exists, though that case is reported cleanly.
- LOW — maintainer — big.py:239 — Dropped children are in `c.CLOSED`, so they count as "landed", and `all_landed` then says "landed on big/ID". Fix: count only done children.
- LOW — maintainer — lanes.py:2219 — `big_base` is written and read nowhere. Use it or drop it.

**(a) Merge coherence.** `_children` and `_sig` are byte-identical in both versions, so a textual conflict is unlikely. They differ in meaning. T-4221's tip uses `_have` (meta `big_key` plus `parent`) as the truth and the Children record as secondary (tip big.py:438-457). This branch reads only the Children record, in `wave_state`, `unmet`'s `sib`, `_need_expanded` and `wave_line`. A kill between child creation and the parent's record leaves a child that `anchor` finds by meta `parent` but `_children` misses, so `all_landed` never turns true and the sibling check misses it. After merging, switch these four readers to `_have` and count `gone` entries as problems.

**(b)** `_main(p)` resolves to the main checkout's HEAD whatever branch is checked out there, and detached HEAD works. Creating `big/<ID>` with `update-ref` ignores other worktrees and a dirty tree. `sync` never touches a worktree and refuses a checked-out branch (big.py:156) unless it is already up to date. A conflict leaves nothing mid-merge. This is fine, apart from the lane case above.

**(c)** A dead builder, meaning a stopped process, maps through `stop_causes` to a problem (`uncommitted`, `no_report` or `usage_limit`), and its retry is a lane recover. A parked lane maps to a problem via `lanes.parked`. A finished-but-unmerged lane maps to "running: waits on a merge" while its process is alive. With a dead process and commits it maps to the `no_report` problem. None of these is started twice, because `lane` or `builder` is set on the brief. A child briefed but never launched is "running" for 30 minutes and then ready again (`never_started`), which is intended and tested (test_big_run.py:241). Dead and stalled children have no test; parked does (:313). One risk is that a fresh lane cut from an integration branch that is ahead of main looks "finished" when `builder_proc` is not alive, which frees a slot and can exceed the cap.

**(d)** Not reachable. `builder` is only ever written by `c.now()`, which ends in Z.

**(e)** `test_lane_brief.py` does not exist. The cut-from-branch behaviour is covered by `Lane` (test_big_run.py:139-170) and `Unchanged` (:338-364). Criterion 3's evidence cannot be confirmed from the code.

Ordinary tasks go through `big.anchor` and get None, and `waits` takes the same expression as before. The only differences are an extra parent lookup when `meta.parent` is set, and `x.meta.pop("big_base", None)`, which is a no-op for them. Git calls use argument lists, so there is no shell injection path, and the load gate, unmerged cap and builder cap all still run through `builder_brief`.

## Acceptance criteria
1. Wave (launch every ready child, capped, none twice): not verifiable by reading. Tests `test_wave_*` exist and the logic looks right.
2. Order: partly. The wait and the failed-child-does-not-stop-siblings behaviour look right, but see the HIGH finding on what a waiting child's base contains.
3. Unchanged: met by reading, with the tests at :338-364.
4. Lane suites: not verifiable. The named module is missing.

## Implicit decisions
- The integration branch is local only.
- Children are read from the Children section.
- A closed sibling counts as landed.
- The wave is capped by `builders_cap` minus working lanes, and `--dry-run` writes no brief.
- A dropped child counts as done.
- `sync` makes its merge commit with plumbing, with a fallback identity of Sampo.
- `sampo next` shows the wave line only for a focused big task that is ready or executing.

**Noticed:**
- `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's base. That is wrong for lanes cut from a non-main base.
- `sampo big sync` has no scheduled or prompted use, so nothing reminds the user to run it.
- `_merged_in_head` now walks with `--` and a `rev` argument. A test that pins its old call shape would need checking.
