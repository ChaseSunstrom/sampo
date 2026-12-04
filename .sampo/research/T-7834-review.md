# T-7834 review (sampo:fm-reviewer, one pass over the audit brief)

Verdict: changes needed (one HIGH intent gap, one MEDIUM data-loss gap). Disposition per finding:

## intent
- HIGH: the child's HOME redirect does not stop model code reading ~/.config (absolute paths and the passwd db ignore HOME). Disposition: the claim is narrowed to an env redirect in code (_child_env docstring, grade-run comment) and stated in the audit and a decision; a sandbox (unshare/bwrap) is the upgrade path.
- Sibling: the grade run makes the same claim. Already worded as an env redirect only.

## adversary
- MEDIUM: an ignored build/ or dist/ tree with a non-source file (build/notes.md, dist/style.css, build/Makefile) is cache under a committed .gitignore; git worktree remove deletes it. Disposition: kept as the T-0833 rule (git-ignored output is build output); follow-up captured to decide whether ignored text is work.
- LOW: FOREMAN_HOME links every install entry except state/ (backups/, local/ readable). Disposition: follow-up, contents unverified.

## edge
- LOW: a landed lane with no recorded base takes the root commit as fork, over-keeping ignored build/ when .gitignore changed since the root. Fails closed. Accepted.

## operator
- MEDIUM: build patterns Sampo writes into .git/info/exclude (smith.py) now count as lane work, so fm lane rm refuses. Pinned by test_lanes (test_a_build_folder_hidden_only_by_the_clones_exclude_is_kept_and_named). Disposition: safe direction (refuses, names the path); follow-up appended to exempt Sampo's own exclude lines.

## maintainer
- LOW: unused loop variable key in _git_identity; _child_env docstring over 120 columns. Fixed (commit 37cf0a0be9).

## other
- _child_env copies the projects tree on every shadow run (44 MB+). Not measured (NUMBERS: none).
- _ignored and _left_work spawn check-ignore and about two git calls per fork per ignored line, memoised 5 s. Not measured.
- os.killpg at shadow.py _kill_group and drill.py:468 fails test_killguard TheShape; both sites are on base, so the red predates T-7834. Follow-up appended.
