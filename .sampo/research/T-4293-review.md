**Verdict: changes needed.** One MEDIUM defect (set-aside criteria lost silently), one MEDIUM (a lossy second replacement taken unmarked), and some LOW items. Nothing was run; this is from reading the code.

**Findings**

- **MEDIUM — `smith.py:7526-7527` and `7550`.** The one-field repair silently loses criteria that `_set_aside` removed from the first plan.
  - Input: the first slot raises `NoValidSlot`, so line 7489 trims the plan and sets `aside` and `mine`. `_plan_problem` then refuses a remaining criterion, and `_repair_field` returns `fixed`, a new dict.
  - Line 7550 reads `pl is mine`, which is now false, so `run.unproven` is never set and the "set aside … nothing proved it" notes are never emitted. Under the old whole re-plan this was deliberate, because a fresh plan could bring the criteria back. A merged plan cannot.
  - Fix: `if aside: mine = fixed` when `fixed` is taken.

- **MEDIUM — `smith.py:1792-1799`.** A second lossy replacement in `_whole` is taken with no mark.
  - It is still checked: `slot` runs `check`, and `_plan_problem` runs after `_whole` at line 7539. But when `again` still drops criteria, or `slot` raises `NoValidSlot`, or `again` is an answer, the result carries no note, no `form_gap` and no friction line.
  - The note at line 1798 fires whenever `again` is returned, even if it still dropped criteria, so it reads as success.
  - Fix: recompute `_lost(first, again, named)` after the second ask, and emit a note and friction line naming what stayed dropped on every path that returns `new` or a still-lossy `again`.

- **LOW — `smith.py:1721-1724`.** `_lost` counts an unnamed criterion as kept if its text or its verify appears anywhere in the new plan.
  - A whole-plan reply that keeps criterion 1's text but swaps in a weak verify (`grep -q . Makefile`) is not treated as a loss. The `check`/`problem` re-check still applies, and it refuses `true`/`echo` verifies. Weaker-but-passing verifies get through, as they do in a first plan.
  - Fix: compare the (text, verify) pair.

- **LOW — `smith.py:1795-1799`.** On the `NoValidSlot` path, `msgs` ends with a dangling user turn, and the failed second `slot` can cost up to `REPAIRS+1` plus the ladder's field calls.
  - The worst case is roughly double the old re-plan, though still bounded: one field call, one whole slot and one more whole slot.

- **LOW — `smith.py:1743` and `1084`.** The title branch is unreachable from `_plan`. `_plan_problem` never returns a `_title_flaw`, and a text-only criterion flaw never reaches the one-field path either, because the echo refusal comes from `check` inside `slot`. Only `verify` flaws and `named` flaws reach `_repair_field`. Harmless dead code.

**Your five questions**

1. **Merged plan.** Safe. Only `keys` are read from the patch, so extra fields are ignored. The criterion index is fixed by `n`. A reply holding `criteria` goes to the whole-plan path. The merge passes `fit_plan`, `check` (including `_cant_fail` and echo) and `_plan_problem`. Two gaps: `prob` runs without a profile, so `_own_failure` is skipped (as it was on trunk's re-plan), and a weak but non-trivial verify passes.
2. **`echoes`.**
   - **False refusals matter.** A short request such as "make the tests pass" with the single criterion "make the tests pass" and a real verify is refused. If it is the only criterion, `_set_aside` cannot drop it (`len(crit) < 2`), so the run ends (`7401`).
   - **Misses are cheap to produce.** An inserted word, a reordering, a split over two criteria, or a long suffix all slip through. This is acceptable, because the rule reads only lengths and text.
   - **Consideration.** Apply the echo refusal only when the criterion's verify has no concrete content, or let it go to `_set_aside`.
3. See the second MEDIUM above.
4. **Budget.** A model error pops the question and falls back with the first plan intact. An unreadable reply costs one call. The message order stays user/assistant. Conversation growth is small.
5. **Tests.**
   - **Test 3 would fail without the change**, because the echo plan would be taken.
   - **The exam's two plans are not replayed.** The tests use a calc plan, not the Makefile plan.
   - **Test 3 passes through the whole-plan path.** The scripted reply is a whole plan, so it never exercises the one-field merge.
   - **Missing tests:** a `ModelError` on the field question, a patch with `true` as the verify, extra keys in the patch, and a short-request false refusal.
   - **The second-lossy test** (`82-86`) asserts only that the criterion is absent, not that the result is marked.

**Noticed**
- `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads `run.plan["criteria"]` and raises `KeyError`. This predates the commit.
- `_plan_problem(run)` inside the re-check runs every verify again, so each repair attempt costs another full verify pass.
