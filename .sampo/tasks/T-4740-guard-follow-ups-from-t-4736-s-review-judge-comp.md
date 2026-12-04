---
id: T-4740
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T18:51:27Z
updated: 2026-11-29T17:41:18Z
done_in: T-6625
---
# Guard follow-ups from T-4736's review: judge computed-path writes in interpreter code…
## Raw request
> Guard follow-ups from T-4736's review: judge computed-path writes in interpreter code with a task active too; move the open() opener and positional-argument gate from a regex to the AST walk; a proc-folder secret path assembled from several variables passes the literal-text gate; builtins.open, dbm.open and io.FileIO are not seen as writers
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-15T18:51:27Z created
- 2026-11-16T08:39:45Z from T-4774's review (2026-11-16), existing guard gaps: (1) in scripts, keep pipe-shell when the downloader is literal even if the shell name is a variable (curl x | $SH passes in a script; typed it is refused); (2) bash <<< "$(curl …)", . /dev/stdin <<< …, and curl -o f; sh f pass typed; (3) the dropped 'reads its program from a pipe' finding lets … | base64 -d | sh through in scripts; (4) python -c with urllib and exec; (5) scripts reached through make, npm run, timeout or sudo -u wrappers are not resolved
- 2026-11-26T01:49:45Z batched into T-6625
- 2026-11-29T17:41:18Z done in T-6625 (batch)
## Follow-ups captured
