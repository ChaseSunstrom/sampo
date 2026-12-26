# Work that is not a code change

Sampo's task kinds are not only code. A request for a document, an analysis, an operation on a machine or a service, or a message to a person is a task like any other: it has a type, a done-when, a verify command, a review and a record in the ledger. `plugin/lib/sampo/kinds.py` holds the one table, `KINDS`; `core.TYPES` and `core.WORK_TAGS` take their names from it, and `tests/test_beyond_code_docs.py` fails when this page and the table disagree.

## How a request becomes a task

Put the kind's tag first on a line and `sampo intake` (or `sampo capture`) makes the task, with the kind's done-when and verify command already in its first criterion. Naming the file the work lives in (`@path`) turns the kind's generic verify command into one that checks that file.

```
sampo intake "DOCUMENT: write the onboarding guide @docs/onboarding.md"
sampo task new "ANALYSIS: why did build time double in November" --type ANALYSIS --tier M
sampo capture "OPS: rotate the staging certificate"
```

Then the usual loop runs: `sampo next` names the one required action, `sampo task evidence` records the verify run, `sampo task finish` closes it.

## Task workspaces

Use the workspace named by `sampo lane brief ID`. Each project has its own
`state/projects/SLUG/work/T-N` directory for the task. Reopening a brief keeps
the output files. History and finish read the same project directory.

Older unscoped `state/work/T-N` folders stay untouched. Task IDs and titles can
repeat across projects, so history and finish never claim those files automatically.
To reuse an older result, confirm the assignment, save the reviewed output and
its sources in the correct workspace, and repeat the checks there.

### Store a returned report

The lead can store a reviewed return without giving a worker permission to
edit state. In the main checkout, run `sampo lane brief ID` and focus that
assignment with `sampo focus ID`. Replace ID with its task number. The
assignment must still match the current brief.

For DOCUMENT or OPS, pipe up to 64 KiB of nonempty UTF-8 into a new file.

```sh
sampo task submit ID report.md < report.md
```

An OPS report needs separate Read-back and Undo sections. Pending approval
still blocks completion. The command never authorizes an operation.

For ANALYSIS, prepare the workbook, the input CSV and `checks.json` beside
one another. The spec names the CSV and at least one cell to recompute.
For example, the following checks the sum of the amount column.

    {"source":"amounts.csv","table":{"cell":"Summary!B7","agg":"sum","column":"amount"}}

Create the archive with `zip -q report.zip totals.xlsx amounts.csv checks.json`
in the directory holding the three files, then run the following from the main checkout.

```sh
sampo task submit ID totals.xlsx --analysis < report.zip
```

The ZIP must contain exactly those three top-level files, with a 2 MiB limit
on both the archive and the sum of its three file sizes. Use plain filenames with letters, digits,
underscores, dots and hyphens. If the task names a scope, include every
file and no others. The lead command checks the values in a temporary
directory before storing any file. A retry can reuse identical supporting
files. The workbook is published last. Existing outputs are never replaced.
If an input conflicts, inspect the assignment and retain the existing data.

Submission leaves the task active. Review the result and follow the ordinary
finish checks. Storing a file alone gives no verification credit.

## The kinds

| Kind | Tag | Reaches outside the repo | Policy | Done when | Review lens |
| --- | --- | --- | --- | --- | --- |
| DOCUMENT | `DOCUMENT:` | no | auto | the document is written in full at its path, for its reader, with no placeholder text left | the reader: does it answer what they came for, in the order they need it |
| ANALYSIS | `ANALYSIS:` | no | auto | the analysis is written with its conclusion, and every number in it can be traced to its source | the evidence: each claim rests on data that was read, not recalled |
| OPS | `OPS:` | yes | ask | the operation ran, a read-back shows the new state, and the way to undo it is written down | the blast radius: what it touches, who sees it, how it is undone |
| MESSAGE | `MESSAGE:` | yes | ask | the message is drafted in full, shown to the user, and sent only after their yes | the recipient: tone, accuracy, and nothing sent that was not approved |

The code kinds (RESEARCH, CLEAN, PERFORMANCE, SECURITY, FIX, FEATURE) have no entry in the table and are always auto: the guard already judges what they run.

### One worked example per kind

DOCUMENT: ask for the file, and the criterion verifies it exists and holds no placeholder.

```
sampo intake "DOCUMENT: write the release notes for 2.0 @docs/release-2.0.md"
sampo task evidence T-1 --step 1 --run "test -s docs/release-2.0.md && ! grep -qEi 'TODO|TBD|FIXME|lorem ipsum' docs/release-2.0.md"
```

ANALYSIS: the verify is that the file exists; the proof is the review, which reads each number back to its source.

```
sampo intake "ANALYSIS: what share of builds hit the cache last month @notes/cache-share.md"
sampo check
```

OPS: an outward kind. It asks before it acts, and its done-when requires a read-back and an undo.

```
sampo intake "OPS: add the new worker box to the registry @ops/worker-box.md"
sampo workers list
```

MESSAGE: an outward kind. The draft is shown to the user; nothing is sent without their yes.

```
sampo intake "MESSAGE: tell the team the freeze starts Friday @drafts/freeze.md"
sampo task show T-1
```

## Settings

The registry answers `policy(kind, meta)` as `ask` or `auto`. Two settings override the table, and a value that is not `ask` or `auto` is ignored, never read as a yes:

- `policy` in a task's own metadata: this task only.
- `kind_policy` in the project's metadata: a table such as `{"MESSAGE": "auto"}`, for every task of that kind.

A kind the table does not know asks, so a typo never runs on its own. An outward kind (MESSAGE, OPS) asks whatever these settings say. The work gate reads the policy to decide whether a non-code task waits for a yes. Whatever the policy is, a standing order marks each OPS or MESSAGE task it files as a draft that asks. The run history is `sampo work history`. Standing requests are `sampo orders`, and `sampo orders test N` runs one into a scratch folder and sends nothing. Held drafts of outward kinds are listed by `sampo connect outbox`.
