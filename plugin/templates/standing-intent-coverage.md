# Standing intent: coverage list

Each rule in standing-intent.md is marked covered, excluded (with reason) or open.
"Covered" means a deterministic check or code path exists and a test runs it.
Anything not marked covered is open; nothing here is asserted without a check.

## Rule 26: the custom model (T-3158)

The capability the user discussed ("that") is not named in the T-3158 brief, and
no custom-model definition exists for it in this worktree. Enumerating it here
would be guessing.

| Dimension | Status | Note |
|-----------|--------|------|
| Which capability is "that" | open | needs the user's antecedent; ask once |
| Custom model definition (single source of truth) | open | no model entry added yet |
| Coverage list for the capability | open | this table is the scaffold; rows come with the capability |
| Test per possibility | open | none until rows exist |
| Check that fails on an unhandled new possibility | open | none |

## Rules 21-25: behaviour (T-5448, T-5515, T-6167, T-6394)

| Rule | Status | Note |
|------|--------|------|
| 21 restart or continue at a stopping point | open | no handoff code written; needs a hook or driver plus a test |
| 22 automate before an agent turn | open | no pass/fail wrapper written; needs a script plus a test |
| 23 Haiku-first builders | open | no routing change written; needs the builder selector plus a test |
| 24 speed acceptance gate | open | no before/after timing gate written; needs a script plus a test |
| 25 mechanical work scripted | open | no script written; needs the script plus a test |

Each open row becomes covered only when its code and test land in the same task
(rule 8).
