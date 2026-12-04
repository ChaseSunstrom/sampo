**Verdict: changes needed.** The core path works as the criteria describe. Two drafted "none" claims are wrong for common inputs, so the close record would state false things.

## lens: intent
- MEDIUM — plugin/lib/sampo/train.py:5930-5936 — `_drafts` drafts docs impact only from `*.md` files (`n.endswith(".md")`). A lane that touched `.rst`, `.txt` or an extensionless doc gets `docs impact=none: the lane's commits change no docs file`. The criterion says "docs files its commits touched". — Use the project's docs predicate (docs.py:39 already lists docs files) or drop the extension filter. — confirmed by reading — siblings: none found (grepped `endswith\("\.md"\)`; docs.py:39 is the reusable predicate).
- MEDIUM — plugin/lib/sampo/train.py:5908-5917 (`_drafts`, why-not-caught branch) — a FIX lane gets `why-not-caught=none: … drafted by the land`. cli.py:3277 says a missing why-not-caught "becomes a follow-up", and cli.py:2154 files "Catch it earlier" when a why is given. I did not trace whether the `none:` prefix suppresses that follow-up (lead). The T-0598 question is answered by the land, not the builder. — Say so in the close record, or file the catch task. — lead — siblings: none found.
- LOW — plugin/lib/sampo/train.py:5863 — `derive = "close lines not stored" not in Log` is not in the criteria. Lanes whose stop hook wrote that line (hooks.py:10158) now stay hand closes, the opposite of the request. — Add it to the criteria with a test, or remove it. — confirmed by reading — siblings: none found.
- LOW — plugin/lib/sampo/train.py:5915-5917 — every builder-less lane's owed lesson becomes `none: … drafted by the land`, so the lesson gate is always satisfiable for lanes the land closes. The criterion asks for this, so it is a surprise rather than a defect. — Note it in the record and the land's summary. — confirmed by reading — siblings: none found.

## lens: adversary
Destructive sinks: pilotsig.py:307 and :310 (`_kill_group(proc)`) are cleared. killsafe.safe needs `type(pid) is int and pid > 1`, so a Mock, None, 0, 1, -1 or "" is refused before any kill, and killpg also needs `_ours`. This is from my earlier read, not re-read this turn.
- LOW — plugin/lib/sampo/lanes.py:4700 — `_subject_text` uses an unanchored `re.search` for `T-NNNN:`, so "Fix parser, see T-7329: drop x" feeds "drop x" into the CHANGELOG. The test name says "starts with". The input is the lane's own commits and the output still passes close_line, `_TAG` and defang. — Anchor it at the start, allowing "Batch " and "(…)". — PLAUSIBLE — siblings: none found (grepped `_subject_text`).

## lens: edge
- MEDIUM — plugin/lib/sampo/train.py:5930-5936 — if `path` is not a directory or `base` is not 7–40 hex, `_drafts` writes `docs impact=none: the lane's commits change no docs file`. Reproducer by reading: `train._drafts("/no/such/dir", "", '1. docs impact missing: --docs "x"', [])` returns `['--docs=none: the lane\'s commits change no docs file (drafted by the land)']`. — Return [] (leave the gap) when the docs list can't be read. — confirmed — siblings: lanes.py lane_trailers accepts {7,64}, so the two hex checks disagree (grepped `[0-9a-f]{7`).
- LOW — plugin/lib/sampo/train.py:6331-6337 — finish logs each missing gate before the drafted rerun (cli.py:38-40), so the Log keeps refusals the successful land cleared. — Log after the final run. — lead — siblings: none found.
- LOW — plugin/lib/sampo/train.py:6333-6334 — the drafted rerun repeats the whole finish. If finish runs `--run` tests before its gap check, each draftable lane pays a second test run (T-4576 took 45 min). — Check the gap check precedes the test run (cli.py near 2040). — lead.

## Acceptance criteria
- Drafted gaps: met by reading (`_drafts`, `_close` rerun at train.py:6333). Depends on finish's numbered LOGGED_RC text. Not run.
- CHANGELOG from the `T-NNNN: subject` commit: met by reading (`_subject_text`, `_subject_changelog`). Not run.
- Cached refusal retries at once: met (train.py:6008, capped at two identical refusals).
- Lane closes in the same land: met by reading (rerun, then commit).
- Numbers never invented: met (`_DRAFTABLE` excludes numbers; any non-draftable row returns []).
- MASTER.md skill: descoped, not in the diff.
- Verify command `test_close_fields_trailer -k CloseFieldsTrailer`: not run (read-only).

## Implicit decisions
- Docs drafting: `.md` only, CHANGELOG.md excluded, existing files only.
- Drafted lesson and why-not-caught are the literal "none: … drafted by the land".
- Cached refusals retry at once for up to two identical refusals.
- Batch member `T-NNNN:` prefixes are accepted as the batch's own subjects.
- Review-round subjects rank last; a "none" subject gives no line.
- A "close lines not stored" lane takes no subject line.
- Drafts run only on LOGGED_RC.
- `_land_trains` and `accept` are silent about draftable gaps.

## Not checked
- The test file was not run and I did not confirm the 6 past nits (test_close_fields_trailer assertion) against this diff.
- Performance: the lane has no NUMBERS line. Nothing was measured and no "faster" claim was checked. Read-only cost: lane_trailers is bounded by TRAILER_WALK, and git log runs only on draftable refusals.
- The builder's lens pass is missing (no LENSES line).
- Disk copy `~/.claude/foreman/plugin/lib/sampo/lanes.py` predates the diff, so I used the lane worktree `~/.claude/foreman.lanes/T-7329`.

Noticed: `_drafts` returns [] if one gap appears twice across stdout and stderr (`flag in given`, train.py:5914); lead. hooks.py:10158 is the "close lines not stored" writer; not reviewed in this diff.
