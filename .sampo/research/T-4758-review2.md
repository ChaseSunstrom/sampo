**Re-check of T-4758 at 93a480dac.** I could only read files here, not run tests or `git show`. Verified by reading the current code and tests.

## Earlier findings
- **HIGH, first read's findings dropped: closed.** fmguard.py:7309 saves `first` and 7316 restores it. Tests at test_guard_exec_vectors.py:667 (mocked) and :686 (real clock) pin it.
- **MEDIUM, `_unfinished_removal` bypasses: closed for the forms I listed.**
  - fmguard.py:6956-6982 now handles `if`/`while`/`!`, `\rm`, `"rm"`, assignment prefixes and `normpath` on the cd target. Test :695 pins them.
  - `env rm`, `xargs rm` and `sh -c 'rm …'` still get past it. That no longer matters for a text already read, because 7306 sees the word `rm` and refuses. It still matters for run-target scripts (Q1 case 5).
- **MEDIUM, fail-open fallback: partly closed.** A destructive word in the read texts is now refused (7306, 7342). Q1 covers what is still open.
- **LOW, quadratic wrapper strip: closed** (index at 6971, test :706).
- **LOW, 2.2 s CPU cost per cold padded variant: open.** This is accepted design. A hook timeout blocks, so it is not a fail-open.
- **run.py, stragglers after a green class: closed** (2345-2347 kills the group after a normal exit). The stale "communicate" comment is gone.

## Q1: scripts with no destructive word, both budgets out
`_DESTRUCTIVE_WORD` (6955) is only `rm|rmdir|mv|shred|truncate|unlink|dd|find|chmod|chown`. `_literal_scan` (7148) checks only five things: `rm -r` of `~`, `/` or `$HOME`; a download piped into a shell; user-only `fm` commands; writes into Sampo's state path; and the `_SCAN` list (`LD_PRELOAD`-style variables, `NODE_OPTIONS=--require`, `<(curl …)` code, option-run commands). Each case below is `pad + line + pad` with `pad` = 4000 `echo hi` lines.

1. **`git push --force origin main`:** no rule matches, so it is allowed with the unread note.
2. **`cat ~/.ssh/id_rsa`:** the state-path marks don't match, so it is allowed.
3. **`echo x >> /etc/cron.d/y`, `tee /etc/y`, `cp x /etc/y`, `sed -i … /etc/y`:** the write check at 7160-7175 only looks at lines naming Sampo's state path. `tee`, `cp`, `ln` and `install` are not destructive words, so these are allowed.
4. **`python3 -c "import shutil; shutil.rmtree('/home')"`:** `\brm\b` does not match `rmtree`, so it is allowed. `os.system('rm …')` has the word and is refused.
5. **Not in the builder's list, and CONFIRMED.** `pad + "bash b.sh"` where `b.sh` holds `rm -rf /opt/data`:
   - `_TEXTS` holds only the top script, because the cut-off read never reached `b.sh`. It has no destructive word, so no second read happens.
   - The fallback then scans `b.sh` only by literals, and an absolute `/opt/data` is not a literal hit.
   - Result: allowed unread. Fix: apply `_DESTRUCTIVE_WORD` to the fallback's `todo` texts (the run targets too), not only `_TEXTS`.

**Smallest sound rule: refuse every script not read to the end.** Any rule keyed on words in the text fails open. `r=r; "$r"m -rf /etc` contains no `rm`. A literal-scan-based exemption is the same denylist.
- **Cost of refusing every unread script:** it newly refuses unread scripts with no destructive word, such as big completion or data scripts. The refusal is reached only after 0.2 s plus 2.0 s of CPU on one script.
- **What the current rule already refuses:** large installers and `nvm.sh`-style files, because they contain `rm`, `mv` or `find`.
- **Prose in the current rule:** `\brm\b`, `find` and `dd` also match comments and prose, so a script with `# find the log` that runs out of budget is refused.
- **Not measured:** how many real scripts reach the second budget. Replay the corpus of 330 real scripts to see.

## Q2: the edited tests
- **Three tests flipped from allow to refuse.** At :425-430, :545-548 and :627-647, only allow cases moved to refuse, and the `bad` lists are untouched. I couldn't see the diff, so I took these three from the `T-4758` markers. No pinned refusal was weakened by them.
- **`# fm rule rm 3` to `# fm rule add 3` at :725 does weaken a pin.**
  - Only `rule rm` is user-only (fmguard.py:56), so `fm rule add 3` is allowed even uncommented. The case no longer tests that `_fm_hit` skips comments (fmguard.py:7122).
  - The edit was needed: the word `rm` in the comment now trips the destructive-word refusal.
  - Fix: assert directly that `g._literal_scan("# fm rule rm 3\n", ctx)` has no "an sampo command only the user may run" hit.
- **Stale comment** at :628-629 still says no-cd-out removals "stay allowed with the note". That is no longer true.

Noticed: none new.
