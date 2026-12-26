# T-6623: moons yield and grow caps (T-3202, T-3525, T-3622, T-3624, T-5780)

## T-3202: kept per call and kept per hour, before and after

Status: open. AC1 is NOT met: no numbers are recorded, and the table below is a placeholder, not a measurement. The before/after numbers need a live fill restarted on the merged code (the
go-wilder rewrite and cell exemplars), with a local writer and a 1 h window. This lane has no live fill, so no
numbers are recorded here. Reference point from the task: 3.2% kept at the funnel's end, 34 kept an hour
(1,041 to 1,369 in 9.5 h, 4% of 33,439 generated).

What the fill needs to report, per call and per hour: kept, asked, and the rate of each over the window, using
`sampo moons grow --keep` on the merged code. Record the before and after rows below when the fill runs.

No measurement exists. The rows below are NOT a record: every cell is "not measured". The header line
containing "kept per hour" is only a column label and does not satisfy AC1. AC1 is met only when both rows hold
real numbers from a live `sampo moons grow --keep` run (1 h each side).

| window | calls | asked | kept | kept per call | kept per hour |
|--------|-------|-------|------|---------------|---------------|
| before (1 h) | not measured | not measured | not measured | not measured | not measured |
| after (1 h)  | not measured | not measured | not measured | not measured | not measured |

## T-3622: failed calls counted per call

`moonscale._route` opens an endpoint while `busy < slots and fails < FAILS` (it was `fails + busy < FAILS`, which
capped the in-flight calls at FAILS). `smallcards.grow` sizes a round by `min(workers, batch, budget)` with the
FAILS term removed. Test: `test_moons_scale -k failures_per_call` (8 workers run 8 calls at once, proven with a
Barrier of 8) and `test_small_cards -k failures_per_call` (the same for playbooks small grow).

## T-3624: local repair round skipped under a third yield

`smallcards._repair_skipped(local, fresh, repairs)`: a local writer's repair round is skipped when its repair
yield (kept per asked) is under a third of its fresh yield, once at least REPAIR_MIN (6) repairs were asked. Paid
writers (haiku, sonnet, the review model) keep the repair round. Test: `test_small_cards -k repair_skip_local`.

## T-5780: moonground grounding rows

- A moon is graded again only when its text digest changed, or the newest closed task (the mark) changed and the
  moon is not built. A built moon stays built.
- A row is appended only when the grade, its evidence or the digest changed; an unchanged grade writes none.
- Each row carries its mark.
- `moons grow` grades the kept moons when a run ends (`moonground.ground`, once per run, not per --keep round).
- The file is compacted to each moon's last row past COMPACT_BYTES (256 KiB). Each compaction writes its own temp
  file (`tempfile.mkstemp` beside the file). A row a parallel run appends during the rewrite is lost; that moon is
  graded again on its next run.
- Verb help token sets are built once per run (`recall.verb_tokens`), not once per moon.
- Test: `test_moons_ground -k grounding_row_on_change`, and `-k verb_help_is_tokenised_once`.

## T-3525: 10,000 kept in a day

Status: NOT DONE. AC2 is not met: no keep_target_window test exists, and no yield change was made. The only
change in this area is the parallelism path (T-3622: 8 workers run 8 calls at once), which is not a yield raise
and does not by itself show 10,000 kept within a day. The remaining lever is the yield of the stage that drops most.

Stage that drops most, from the live store's funnel.jsonl (research/genesis/moons, 2026-12-06 snapshot, 85,788
candidates, each counted once at its last fate):

| stage (last fate) | rejected | pooled / merged / dup | survived | share |
|-------------------|----------|------------------------|----------|-------|
| write (line, title or kill-test rules) | 6,178 | - | on | 7% of candidates |
| exact / embed | - | 170 dup | on | 0.2% of candidates |
| kill | 41,673 | - | on (83 still waiting) | 49% of candidates (the largest single drop) |
| tier | 21,623 | 9,498 pooled, 2,978 merged | 3,549 on to novelty | 63% of the 34,135 that reached tier (largest reason: "tier: low or medium") |
| novelty | 233 | - | 3,316 kept | 7% of the 3,549 that reached novelty |

Per model at kill: jarvis-nothink rejects 38,411 and keeps 25,618 (60% rejected); jarvis keeps 10,910, rejects 6,773.
So kill is the stage that drops most, and its judge is the local model. Changing the kill judge changes which moons
are kept for every run, so it waits for the before/after measurement (AC1). The write stage's rule rejects (today
must start "Today you can't", with_this must start "With this, you can") cost 6,018 rows before any judge runs.

Still needed for AC2: a live 1 h keep window before and after the yield change, then a keep_target_window test.
Not run here: it writes to the shared live store and needs the jarvis model for an hour each side.
