# T-6686 review (sampo:fm-reviewer, one pass)

Verdict: changes needed (before fixes).

## intent
- HIGH: T-3775 item (2), matplotlib P2P baseline exclusion, absent from the diff. Split to T-7604.
- MEDIUM: git add -u drops new untracked source files from the graded patch. Trade-off recorded (decision); follow-up T-7605.

## adversary
- HIGH: dockershim _sh returned stdout+stderr; fetch read container stderr and edit wrote it back into the file. FIXED: _sh now takes stdout only (docker out_only); test DjangoClobber.test_stderr_from_any_container_shell_is_not_read_as_file_text red before, green after.
- MEDIUM: core._map_links compares the map's recorded root HEAD, not the caller's worktree HEAD. Follow-up T-7602.
- Destructive sinks checked (doctor.py remove, serve.py, py.py unlink, models.py kill_group via killsafe): no issue.

## edge
- LOW: _sh has only a host-side timeout; the container process outlives it. Follow-up T-7603.

## operator
- ok: nothing in the diff touches install, enable or docs.

## maintainer
- LOW: map.py gates spacing. FIXED.

Not checked by the reviewer: test bodies, test runs, docs/CHANGELOG.
