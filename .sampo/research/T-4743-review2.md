**Verdict: approve with fixes.** Both earlier blockers are fixed. Two small loss paths remain (bulk `--done`, batch close), plus a lost-text path when the held file is corrupt.

**Earlier items (new code only)**
- Eviction loss: fixed. `_hold` only appends (`triggers.py:545-561`), the list is unbounded, and overdue items go first (`:451-464`).
- Exemption: SECURITY and `priority == "urgent"` are fixed (`:328-333`, used at `cli.py:5448`). A baseline-breaking finding is still partly open, see F4.
- Text kept in full: fixed (`:516-540`, `:640-643`).
- Deferred and blocked hosts, cross-type folds, narrowest scope, active host first: fixed (`:315`, `:501`, `:535-536`).
- State line: fixed (`:866-872`). `_hold` step merge: fixed. `held()` raising instead of being overwritten: fixed (`:425-440`).
- Follow-ups forced at close: fixed for appended items (`cli.py:989`, `:1665`). Folded Log lines are not gated.

## lens: loss
- MEDIUM — `triggers.py:1001-1006` — `task follow ID --done` with no keys settles every open follow-up with no reading and no `--why`. One command satisfies the close gate, so an item can be "done" unread. Fix: require `--why` for `--done`, or require keys.
- MEDIUM — `cli.py:4000` — `_settle_batch(done=True)` closes batch members as "done in host" with no `refile_follow` and no gate. A captured member that hosted an appended follow-up loses it. `--done-in` already refiles (`:3352`). Fix: call `triggers.refile_follow(p, b)` before `c.save_brief` there.
- MEDIUM — `cli.py:326-338` and `:5458` — an unreadable held file raises `CorruptState`. `main` prints the message and exits 4 (`:10661-10664`) without echoing or saving the finding. `capture_promises` catches this and files the item (`:5514`), but `cmd_capture` does not. In `cmd_research`, the research file is written and earlier items are filed, then the loop aborts before `log_event` and `regen_views`. Fix: on `CorruptState`, file the item as a captured task, or print the full text. Wrap the research fold the same way.
- LOW — `eco.py:443-453`, `cli.py:4157` — `inbox swipe` drops deferred tasks without `refile_follow`. `task set status=deferred` also skips it, because only the drop/defer verb refiles (`cli.py:1203`). A task deferred that way can have open follow-ups swept away. Fix: call `refile_follow` in both.
- LOW — `plugin/rules/foreman.md:27`, `hooks.py:1401` — the guidance still says `--source discovered` with no `--urgent`, and the exemption (`triggers.py:328-333`) reads only recorded fields. A baseline-breaking finding is still foldable or holdable unless the session says `--urgent`. Fix: say `--urgent` in that guidance.

**The five points**
1. Starvation: the overdue rule drains oldest first, at most 40 looked at per drain (`:668`). A pile larger than that takes several days but is not lost. Corrupt file: see the third finding above.
2. Gate: it fails open (`:915-928`), so it cannot deadlock. State is shared across lanes (`p.dir`), so `task follow` writes in a lane. Lane and train closes go through `done()` (the only status writers are `cli.py:998` and `:3348`), so the gate applies to them. How a train handles a refused close is not verified.
3. `task set status=dropped` is refused (`SETTABLE_STATUS`, `cli.py:25`), so that path does not exist. Batch close and swipe are the real paths (findings 2 and 4). Folds onto Log lines are acceptable: they are readable and near-duplicate by definition.
4. Sidecars: KEY is 8 hex characters and the host is a brief id, so the path is safe. The text is redacted and written atomically. Nothing ever removes them. That is LOW and acceptable at this size, but it needs a task.
5. Yes, exemptions use recorded fields (type, priority, source).

**Acceptance criteria:** nothing lost is met except the paths above. The tests cover eviction, urgent items, the close gate and a corrupt file (`test_discovered_fold.py:183-387`). No tests exist for batch close, bulk `--done` or swipe.

**Implicit decisions:** the held list has no cap, the allowance is per trigger per local day, and the fold key is a sha1 prefix of the redacted text.

**Not checked:** how a train handles a refused close, the rest of `test_discovered_fold.py`, and sidecar growth over time.

**Noticed:** `cli.py:359` counts a `--anyway` capture against the allowance although it skipped the fold.
