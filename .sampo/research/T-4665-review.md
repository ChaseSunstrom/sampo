**Verdict** — changes needed. Two robustness defects can corrupt scoring (a race, and a starvation loop), and one AC3 item is not met as written. The rest is nits.

## lens: intent
- MED — plugin/web/live/board.js (sampo panel foot stat, ~266-273) — AC3 asks for one Board row "only when rows exist". The diff swaps the existing foot stat to `caught before you noticed: N of M`, and only when `d.caught.scored` is truthy. When it fires it hides the existing `ok/total` commands stat, and no JS test covers it. — add a separate row, or say in the brief that the stat was replaced on purpose — high
- LOW — plugin/lib/sampo/ahead.py (`tells`, `act_captures` ~664-697) — a muted `tell` row is hidden by `tells()` but never captured, while AC2 says a muted class "only captures". — capture muted tells like muted do-rows, or document the gap — medium

## lens: adversary
- No finding. Scoring uses only the local model. The sensitive flag is honoured. Steer text is already redacted and clipped to 160 characters. Quotes are stripped and the texts are labelled as data in the prompts.

## lens: edge
- MED — plugin/lib/sampo/ahead.py:~469 with `_next_message` (~697-735) — a row's `at` is taken after the model call, and `_next_message` requires `t0 < t`. A user reply that arrives during the tick is excluded. The row is then scored against the next, unrelated message, which gives a false miss or hit. Fix: store the triggering reply's own timestamp in the row. — medium-high
- MED — plugin/lib/sampo/ahead.py `score` (~790-800, `if said is None: continue`) — a reply that is not exactly YES or NO (for example "YES, because…" cut at 8 tokens) is never booked. It is retried on every steer tick and eats the SCORE_MAX=5 call budget, so later rows starve. Fix: match the leading word, and add a retry cap or an "unread" event. — high
- MED — plugin/lib/sampo/ahead.py `trim` (~499-515) with `classes` (~702) — `trim` keeps about 170 rows. A rare class cannot reach PREC_N=10 scored rows, and a muted class silently un-mutes once its old scores are trimmed. Fix: keep per-class tallies or mute state outside the trimmed file. — medium
- MED — plugin/lib/sampo/ahead.py `score` (~799) with `act_captures` — `said_anyway` counts as wrong. A muted class only captures, so its correct predictions score `said_anyway` and can never become `hit`. Only `prevented` can release a mute, so the mute is nearly absorbing. Fix: count `said_anyway` as right-but-late for precision, or document it. — medium
- LOW — rows with no `session` (direct `tick(reply=...)`, older rows) are never scored. They stay open forever. Fix: age them out as `stale`. — medium

## lens: operator
- LOW — plugin/lib/sampo/ahead.py `top`/`tells` (via `muted_keys`) and hooks.py:5922-5947 — every Stop hook and `sampo next` (twice) now reads the whole rows file (up to 256 KB), and `rows()` re-runs `check_do` per do-row. It does this before any candidate exists. Fix: compute `muted_keys` lazily, after a candidate is found. Cost not measured. — medium
- LOW — plugin/lib/sampo/steermeter.py `tick` — `ahead.score` runs inside the steers.lock hold, adding up to SCORE_S=120 s plus the model-call overrun (about 210 s worst case) to a lock other steer work waits on. Fix: run it after the lock is released. — medium
- LOW — CHANGELOG.md — there is no T-4665 entry, though T-4662 and T-4664 have one. Fix: add it. — high

## lens: maintainer
- LOW — plugin/tests/test_ahead.py (helper `scored`) — it writes `"match": "NO"`, but production writes `"said"`, so the fixture drifts from the real row shape. Fix: use the production field name. — medium
- LOW — no tests cover the tick race, malformed-reply starvation, trim un-muting, or the JS stat. The `Score`, `Mute` and `Board` classes cover the main paths only. — add them — medium

## Acceptance criteria
- AC1 (scored as hit, miss, said anyway, prevented) — met in code. The four outcomes are in `score`, and `Score` covers them. I did not run `-k score`.
- AC2 (a low-precision class stops interrupting and only captures, from the rows alone) — met, with the trim, `said_anyway` and muted-tell caveats above. `classes` and `muted_keys` read the rows only. I did not run `-k mute`.
- AC3 (`sampo ahead`, status line, Board row) — partly met. The `sampo ahead` table and the one status line are present. The Board change is a stat swap, not a row. I did not run `-k board`.

## Implicit decisions
- Events are folded into write-once JSONL rows.
- PREC_N=10, PREC_FLOOR=0.3, SCORE_MAX=5, SCORE_S=120.
- The scoring question is YES/NO only (`max_tokens=8`, `think=False`).
- `said_anyway` counts as wrong.
- A row's `root` is the newest avoidable steer's root, shared by all rows of a tick.
- The next-message window is 6 h.
- Scoring is triggered by the steer tick.

## Not checked
No tests were run, since I have no execution tools. I did not measure the `check_do` cost, render board.js, or read cli.py in full.

**Noticed:**
- No test covers the board.js sampo-panel stat.
- `steermeter.tick` now makes model calls while it holds its lock, a pattern worth its own task.
- The trim window is smaller than PREC_N times the number of classes, so rare classes can never be judged.
