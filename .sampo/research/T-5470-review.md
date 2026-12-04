**Verdict:** approve with nits. I could not run the tests or shellcheck (no Bash), so this is a static review of the diff and the tree at f8b256618.

## lens: intent
- MEDIUM — MASTER.md (diff line 30, dropped fmkalevala bullet) — the dropped bullet was the newest text and the only place documenting T-3843. That behaviour is: step sessions run as headless `claude -p` with no file-edit tools and a spend cap, Opus for seed/critique/report and Sonnet for the rest, at most 4 sessions a round, and a tower that fails a step twice is held 6 h. No shard carries it (the fmkalevala entries in `~/.claude/foreman/docs/map/files-lib-2.md` lines 35-36 lack it), and `plugin/lib/sampo/kalevala.py` still implements it (T-3843 at lines 181, 350, 363, 377, 388 and others). Fix: add that sentence to the fmkalevala entry in files-lib-2.md. Confidence high.
- LOW — MASTER.md (dropped fmgatemap bullet) — its "smallest fix each" wording appears nowhere under docs/map. It may be a rewording rather than lost content; I did not confirm. Fix: compare the dropped text with the fmgatemap shard entry and restore any lost clause. Confidence low.

## lens: maintainer
- LOW — `~/.claude/foreman/docs/map/files-lib-4.md:5` — the heading still reads "fmscene to fmwhich" after 17 modules moved to files-lib-8. Fix: change it to "fmscene to fmworksgrow". Confidence high.
- LOW — MASTER.md, the fmrecipe cut line — it ends inside an unclosed backtick span, which renders badly. Fix: cut before the backtick or close it. Confidence medium.

## lens: adversary, edge, operator
- No findings. Per focus item:
  1. **Dropped bullets (6+ modules sampled):** the kept bullet matches each shard's lead entry, and the dropped ones were older variants (for example fmbig). The exceptions are the two findings above.
  2. **Cut index lines:** all 18 still name the module, and each has an entry in the shard it links. Section 3 has no line over 160 characters.
  3. **files-lib-4 to files-lib-8 split:** whole entries moved. Exactly 17 module links were repointed. The modules that stay (fmupdate and others) still link files-lib-4. `.gitattributes` `merge=union` covers the new shard.
  4. **fmguard `_PLAIN_ARG = lazy(...)`:** `plugin/lib/fmguard.py:11872`, with its only use at line 11888 (`.fullmatch(w)`). `lazy.__getattr__` delegates to the compiled pattern, so `.fullmatch` works as with `re.compile`.
  5. **install.sh:109 `(umask 077 && mkdir -p "$SAMPO_HOME/state")`:** a new folder gets mode 700 and an existing one keeps its mode (mkdir -p does not chmod). The subshell stops the umask leaking, and `set -euo pipefail` (line 24) still catches a failure. SC2174 is cleared.

## Acceptance criteria
- Six test classes green (`test_guard.KnownVars`, `test_map_room`, `test_core.LazyPatterns`, `test_docs.PluginFiles`, `test_lane_train.PrivateTerm`, `test_docexamples`): not verifiable here. The static evidence is consistent with green, including the 160-character cap in `plugin/tests/test_map_room.py:52-62`.
- `shellcheck install.sh` passes: not verifiable here. The SC2174 fix looks correct.

## Implicit decisions
- Shards are the source of truth for module text, so a dropped MASTER bullet counts as safe only if a shard has it. That does not hold for T-3843.
- Index lines are cut with a trailing "…" at the first words, with no sentence boundary.
- The new shard is named files-lib-8, and the old files-lib-4 is not renumbered.
- A `code --search` entry was added to the KnownVars table.

## Not checked
- I did not run the tests or shellcheck.
- I did not run git, so I did not diff against the base myself. I worked from the saved diff.
- I did not verify all 23 dropped bullets, only a sample.
- I did not review the CHANGELOG.md hunk (not part of the commit).

**Noticed:**
- The union merge on MASTER.md can silently keep a stale bullet and drop the newer one, as happened with fmkalevala. A test that every MASTER bullet's module has a shard entry, or a lint for duplicate module bullets, would catch it.
