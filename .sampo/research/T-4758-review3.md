**Verdict: approve with one change recommended.** I could only read the code, not run it.

## (1) The gate is gone: my case 5 and the four padded cases are refused
`_DESTRUCTIVE_WORD` no longer appears in fmguard.py. At 7337-7350 every cut-off script gets the second read. If that is cut off too, `too_long` is set. At 7390-7394, unless the exemption applies, the verdict gets a `system` finding and the note `refused: …`.
- **Padded `git push --force`, `cat ~/.ssh/id_rsa`, `>> /etc/…` and a `python3 -c` one-liner:** each is a user-owned file, so `_system_script` returns False and the script is refused at 7390-7394.
- **Case 5, `pad + "bash b.sh"`:** `b.sh` is added to `reached` at 7371 and read at 7373. It is user-owned, so it is refused too. Even if `_run_targets` missed it, `too_long` alone refuses.
- **Wrapper, chain and cache:** the specific literal-scan findings are kept at 7360-7361, so they still show in the refusal. Test :667 pins that the first read's findings survive.

## (2) Walking `_system_script` (fmguard.py:6939-6961)
Facts from the code: `access(W_OK)` is the kernel's check, so it covers group membership (supplementary groups included), ACLs and a read-only mount. Both the lexical and the resolved path are checked, up to and including `/`. The check is `st_uid != euid` plus `not access(W_OK)` on the file, and `st_uid != euid` plus `not access(W_OK)` on every directory above it.

- **Group-writable file or directory where the user is in the group** (for example `/usr/local` as `root:staff 2775`): refused, because `access` counts group membership.
- **ACLs:** refused, same check.
- **Sticky `/tmp` holding a root-owned file:** refused, because `access("/tmp", W_OK)` is true.
- **Hardlink from a user directory:** refused, because the lexical chain passes through the user's own directory. A hardlink to a root file can't change its content.
- **Any stat error, or running as root (euid 0, where every file fails the owner test):** refused.
- **`/proc/self/root/usr/bin/x`:** `realpath` resolves it to `/usr/bin/x`, so it is judged as the host file. `/proc/<pid>/cwd/x` resolves to the user's directory and is refused.
- **`/proc/<pid>/root` of a process in a user-created mount namespace**, with a bind mount over a big system script: allowed, because the host file is judged. Allowed and harmless: `/proc/P/root/usr/bin/ls` and `mount --bind evil /usr/bin/ls; ls` run unvetted payloads today with no exemption.
- **FUSE mounted by the user:** refused. A user-mounted FUSE point sits under a user-owned directory, so the chain check at 6953 fails. A userns bind mount exists only inside the command's own namespace, after the hook has run, so it is the same case as the `/proc/P/root` one above.
- **Payload taken from `source "$1"`, `. "$HOME/.config/x"`, an env var, stdin, `eval "$VAR"`, or `bash /usr/bin/sys-script user-arg` where the script execs its argument:** allowed and harmless.
  - `_script_verdict` returns `[]` for any name containing `$` (7269), and `_run_targets` can't resolve variables, so a fully read script has the same blind spot.
  - Direct `xvfb-run rm -rf ~` is not vetted either, and `eval "$(echo hi)"` is in the allowed list at test_guard.py:2656.
  - The exemption only widens this to system scripts that burn 2.2 s of CPU in the parse, and the agent can't edit those.
- **A literal `source ~/x` in a system script:** refused when `~/x` exists, because it is in `reached` and the chain check fails. If it is created in the same command line, it is allowed. The full read has the same gap: an absent file gives `[]` at 7286.
- **"Owned by another user" accepts any non-euid account, not just root.** This is allowed and a hole on multi-account hosts. A second unprivileged account the agent can reach (`ssh bob@localhost`, `sudo -u bob`) could plant a huge script in its own home. That script would count as a system script and run unread. Fix: require `st_uid == 0` on the file and on every directory above it. The cost is that Homebrew-style user-owned prefixes are refused, which is the conservative direction.

## One more finding
- **LOW — fmguard.py:7363-7366.** Targets past the eighth are checked only if they exist. They are never added to `_DEPS`, so a file that was absent at verdict time and created later does not invalidate the cached `system` allow (the `n` digests at 7296 and the `s` re-stat at 7297 don't cover it). It needs a root-owned script that exhausts both budgets and names more than 8 absent user-writable files. Fix: append `(lex, "")` to `_DEPS` for those too. Confidence: medium.

Noticed: none.
