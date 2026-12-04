**return to builder**

I read the code and tests and ran nothing.

## lens: adversary / edge / intent

- BLOCKER — `triggers.py:455-458` — An eviction leaves only a `capture_folded` event with `kind: "evicted"` (`_record`, `triggers.py:417-419`). The event holds source and type, not the text, and `fold_counts` and the state line ignore it, so no one is told. Held-list inflow is far above the drain. Each day's room is 2 to 12 per trigger, against the roughly 50 a day (340 a week) that caused this task. The list reaches 200 in days and then evicts on every capture, which is the steady state, not a corner case. `_rank` is `-SOURCE_VALUE/TIER_EFFORT` (`core.py:4082`), so an L-tier discovered item scores -0.5 and ranks worse than any S-tier item, then M-tier; the rank ignores type except FIX-vs-rest and has no age term. Sequence: `sampo capture "SECURITY: …auth bypass in the export endpoint" --source discovered` (L-tier via `_L_WORDS`). The trigger is at its allowance, so the item is held, and the next 40 captures evict it. `cmd_capture` returned "Not filed yet: held", and the text exists nowhere. Items from `research add` survive in the report file. Captured items do not. Fix: evict nothing, or write the evicted text and raw to `held-overflow.md` and a ledger row that names it. Also rank by age so a held item is never starved, and make the state line show the overflow.

- BLOCKER — `triggers.py:517-523`, `cli.py:326` — Exemption is `source in FOLDED` plus the `--urgent` and `FIX!:` flags. A type of SECURITY, or a baseline-breaking finding from a builder (`hooks.py:1401` and the rules tell them `--source discovered` without `--urgent`), is folded or held behind the allowance. At the floor of 2 a day it waits a day or more, which is a critical item delayed. Fix: exempt by recorded fields, meaning type SECURITY, `priority == "urgent"` and the URGENT triggers, before `_room`. Also never evict those.

- should-fix — `triggers.py:311,428,433,445` — Folding or appending writes `_one_line(text)`, which is redacted, whitespace-collapsed and cut to 240 characters, and `raw` is never used. A multi-line finding with its reproducer from `capture` is cut to one line, and two long findings with the same first 240 characters dedupe as one (`:432`, `:444`). A held item is cut to 1000 for text and 8000 for raw (`:530-531`), also silently. Fix: attach the full text, or save the raw to a file and link it.

- should-fix — nothing reads `Follow-ups captured` or the folded Log line when the host closes; the only reader is `split.py:139`. The host can finish and drop with an item unread, so "done or consciously dropped" is not enforced. Fix: have `task finish/done` list unresolved follow-ups (the way `incident.followups` does) and require capture or drop.

- should-fix — `triggers.py:430-435` — A fold doesn't exclude `deferred` hosts, while `_place` does for appends (`:439`). It also folds across types (`same or other`), so a FIX lands on a deferred FEATURE and goes nowhere. An append targets any open task whose scope globs the path, oldest first when the active task isn't named (`under` is None for `cmd_capture`), so one directory-scoped task absorbs every finding in that directory. Fix: skip deferred and blocked hosts, prefer the active task, and require the same type or the narrowest scope.

- should-fix — `triggers.py:724-725` — The state line shows only today's folded, appended and held counts. A standing held list of 150 from earlier days shows nothing on a quiet day. Fix: show `len(held(p))` and the evicted count.

- nit — `triggers.py:452` — `_hold` dedupes on text plus source, so a re-run `research add --append` with the same group text drops the new steps. `_record(...held)` still fires on a duplicate, which inflates the count.

- nit — `held()` returns `[]` on a bad or unreadable file, and the next `_hold` overwrites it.

- nit — Direct creators (`train.py:1233`, `cli.py:1444/6177`, `incident.py:105`, `find.py`) still file with source `discovered` or `followup`. Those filings eat `filed_today`, so real captures are held. `replay` also counts them as foldable, so its "after" figure is overstated. Not a loss.

## Checked and fine

- **Locking:** all callers (`cmd_capture:328`, `cmd_research:5414`, `capture_promises:5471`, `cost.py:1116`) hold the project lock around the read-modify-write.
- **Append race:** it cannot interleave with a close.
- **Allowance:** it is per project, and a new project gets 12 a day until it has 5 closed captures.
- **No-capture day:** the digest drains at `cost.py:1115`.
- **Near match:** it is strict (2 or more shared stems, Jaccard at least 0.6, identical name sets, scopes that overlap).
- **Cost:** brief loads are memoized and drain only reads when something is overdue; the cost under 500 open tasks is unmeasured.
- **Callers:** none parse "Captured as" (only the skill text and evals).
- **Capturing session:** it is told the host id or `triggers --held`.

## Acceptance criteria

- **Fold and append, readable:** met by the tests, with the loss and read-back limits above.
- **Allowance, held, shown, filed first next day; user and ci-red never held:** partly. Held, shown and best-first draining work, but SECURITY and critical items are not exempt and eviction loses items.
- **Followup source through the same fold:** met for `capture` and `capture_promises`.
- **Replay figure:** not verifiable without running it; it is approximate.

Noticed: no test shows an evicted item staying readable; `test_discovered_fold.py:164` only asserts that it is gone.
