**Verdict: approve with nits.** Nothing that was refused on trunk now passes. I read the code only and ran nothing.

## lens: security

1. The `cat <<'EOF' | bash` exemption is fully removed.
   - `_heredoc_piped_in` has no remaining match anywhere in `plugin/`.
   - The refusal at `fmguard.py:6189-6194` is the untouched trunk "system" finding, and its text already names `bash <<'EOF'`.
   - `plugin/tests/test_guard_overrefusal.py:455-459` pins the function, alias, `PATH=`, `./cat` and `command cat` shadow forms as refused.
   - The `bash <<'EOF'` / `bash -s` / `sh` form is not new. `_stdin_scripts` (`fmguard.py:1357-1371`) is unchanged, and `plugin/tests/test_guard_pipes.py:271-299` already pins it (T-0589/T-0590).
   - `_stdin_scripts` reads every heredoc body on the line as commands, so every body line is judged.

2. The rules fallback holds in the cases I traced.
   - `sampo rule add` is not user-only, but an agent can only add rules. A pattern that backtracks forever times out (`core.py:5714`, 0.25 s) and returns `timed_out=True`. The hook then refuses the call (`hooks.py:2796-2807`), so it fails closed.
   - I found no way for an agent to shape `rules.json` or `rules.json.good`: the state directory is a "core" root (`fmguard.py:881`).
   - A credential read is refused by the guard's own block (`hooks.py:2704`) before the rule check, so it never reaches the fault path.

3. `_reads_only` (`fmguard.py:5033-5058`) matches only exact reader forms. Any dash flag other than `--json` fails, extra words fail, and `printf -v` is still caught.
   - Remaining side effects are nits. `sampo next` writes `predict_noted` to the brief under the state lock (`cli.py:7500-7504`). `resolve()` can run `init_project` in an uninitialised git repo (`cli.py:68`, `core.py:2228`). Neither writes into the folder python imports from. I did not check what `init_project` writes.

- SHOULD-FIX — `plugin/lib/sampo/hooks.py:3831` (via `fmguard.py:4883-4891`) — `lone_fm_call` is not exact. It uses `fm_calls`, which strips wrappers and matches by basename, not the real path (`_real_fm`, `:2079`). During a fault, `./sampo rule list`, `env X=1 sampo rule list` and `python3 x/fm rule list` pass as "the one fault-showing call". They bypass the user's block rules only for commands the guard already allows. Fix: in `_rules_down_allows`, require the argv to be exactly `["sampo"|"fm","rule","list"]` with no wrapper or assignment, or require `_real_fm`. — confidence: medium

- NIT — `hooks.py:2790` — with no copy, any read-only command passes, even one the user's own block rule would have refused (for example a rule against `grep -r token`). The guard's credential rules still apply. Fix: say so in the user message. — confidence: high

- NIT — `core.py:5627-5635`, `cli.py:716` — the copy is written outside the lock, so a slower hook can overwrite a newer copy. `add_rule` and `drop_rule` don't refresh the copy, so a removed rule comes back if the file then breaks. The "fix or delete" advice leaves `rules.json.good`, so deleting only `rules.json` brings the rules back from the copy. Fix: write the copy in `add_rule`/`drop_rule` and mention it in the message. — confidence: medium

- NIT — `core.py:5636` — an entry with a typo (for example `"action":"blokc"`) is dropped silently and the copy keeps it. Fix: call `_rule_fault` for each dropped entry. — confidence: high

- NIT — `core.py:5611` — `RecursionError` from deeply nested JSON isn't caught. The hook handles it (writes refused). `rule list/add/rm` tracebacks. Fix: catch `RecursionError`. — confidence: medium

- NIT — `core.py:5629` — each load parses the copy only to compare it. Compare the raw strings instead. — confidence: medium

**Not checked:** SIGALRM behaviour off the main thread, what `init_project` writes, and the full test suite.

**Noticed:** `fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add` stays open. A catastrophic pattern added by an agent can only be removed by the user, and no test pins it.
