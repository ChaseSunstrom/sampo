---
id: T-7517
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/mcp.py, plugin/lib/sampo/smallcards.py, plugin/cards/_lib/cardkit.py, plugin/tests/test_callcards.py, plugin/tests/test_small_cards.py, plugin/cards/git-ignore-add/card.json, plugin/cards/json-set-key, plugin/cards/md-append-bullet, plugin/cards/json-remove-key]
depends_on: []
source: discovered
created: 2026-11-27T23:58:47Z
updated: 2026-12-02T04:20:55Z
asked: derived
deferred_from: T-3157
inferred_deps: [T-3157]
inferred_why: T-3157: named in its request
done_in: T-8369
---
# Review findings left on T-3157 after its fix rounds
## Raw request
> The lane pilot accepted T-3157 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/cards/git-ignore-add/gen.py:1 The user asked for a card that does a git operation, but the seed git-ignore-add only appends a line to .gitignore with plain text reads and writes, and no git command runs anywhere in its card, gen.py or check.py, so the 'git operation' seed is a 
> - intent: MEDIUM plugin/cards/json-set-key/card.json:10 The lane's diff touches only the four new seed cards and one test case, so the Part 2 to Part 4 acceptance criteria have no change here, and no recorded 27B with-and-without-cards numbers exist in the plugin tree outside the web assets.
> - intent: LOW plugin/cards/git-ignore-add/card.json:4 The purpose says the card adds the pattern 'unless the file already lists it', which reads as a no-op, but gen.py refuses with a generator_failed error when the pattern is already listed, so a model reading the purpose gets a failure where it expec
> - intent: LOW plugin/cards/json-set-key/card.json:11 The value must be JSON text, so the common case of setting a plain string such as python3 -m pytest is refused, and a small model has to double-quote it inside its JSON call; the goal was for small models to need no code or careful encoding.
> - adversary: MEDIUM plugin/lib/sampo/callcards.py:2410 The CLI verb `sampo card call` passes no guard to call(), and _rel_ok (callcards.py:438-449) excludes only .git and credential files, so json-set-key or json-remove-key can rewrite the project's .claude/settings.json, which Smith's Write guard (sm
> - adversary: MEDIUM plugin/cards/json-set-key/gen.py:9 A value of NaN, Infinity or 1e400 is accepted by Python's json.loads and written back as a bare NaN or Infinity token, and the checker's json.loads (check.py:11 and the parse of the new file) accepts that token too, so the card reports applied wit
> - adversary: MEDIUM plugin/cards/git-ignore-add/gen.py:6 The pattern is written as given, with nothing refusing a leading '!', so '!.env' re-includes a file the .gitignore hides and a later git add stages the credential file.
> - adversary: LOW plugin/cards/json-set-key/check.py:21 The checker compares json.dumps of the original and the new object, which drops number spelling (1.50 becomes 1.5), \u escapes and duplicate keys from the file, so unrelated lines change and the check still passes.
> - adversary: LOW plugin/cards/json-set-key/check.py:9 The checker requires inp['changed'] to equal the raw input path, but the runner reports the normalized path, so a spelling the schema accepts such as ./package.json always fails.
> - adversary: LOW plugin/cards/git-ignore-add/card.json:9 The pattern regex [^\r\n] lets U+2028 and \x0b through, which Python's splitlines (used by the checker) treats as line breaks, so the input is caught only at the checker and reported as checker_failed, not bad_input.
> - edge: MEDIUM plugin/cards/json-set-key/gen.py:27 A CRLF JSON file comes back with LF endings on every line, because json.dumps always writes \n and save() writes the text unchanged, so a one-key edit becomes a whole-file diff (json-remove-key/gen.py:24 does the same); md-append-bullet and git-ignore
> - edge: MEDIUM plugin/cards/json-set-key/gen.py:14 The file is parsed into Python floats and written back, so unrelated numbers change: 1.10 becomes 1.1 and 1e5 becomes 100000.0, and json-remove-key (gen.py:7-8, 24) does the same; check.py compares json.dumps of both sides, which are normalised the sa
> - edge: MEDIUM plugin/cards/json-set-key/gen.py:9 json.loads accepts NaN and Infinity, so the value is written as a bare NaN or Infinity, which is not JSON and is refused by JSON.parse in node and npm; the checker's json.loads accepts it too, so the call is applied.
> - edge: LOW plugin/cards/json-set-key/check.py:9 When the key already holds the requested value, the rewrite is byte-identical, so callcards.py's _diff leaves it out of writes and changed is [], and the checker then fails with 'the card changed [], not just package.json' for a state that is already co
> - edge: LOW plugin/cards/json-set-key/gen.py:26 The indent is detected only from lines starting with a space, so a tab-indented JSON file falls back to two spaces and is rewritten, although the docstring promises the file's indentation is kept; json-remove-key/gen.py:23 has the same fallback.
> - edge: LOW plugin/cards/md-append-bullet/gen.py:8 The HEADING regex strips a trailing '#', so the heading '## C#' is titled 'C' and a request for section 'C' writes the bullet under 'C#' without any error; the checker uses the same headings() function and passes it.
> - edge: LOW plugin/cards/md-append-bullet/gen.py:20 The heading regex does not skip a UTF-8 byte-order mark, so a Markdown file that starts with a BOM has its first heading invisible and a call for that section is refused as missing.
> - edge: LOW plugin/cards/json-set-key/gen.py:27 A JSON file holding a lone surrogate escape makes save() raise UnicodeEncodeError, which is an uncaught traceback instead of the one-line failure cardkit promises, and save() has already truncated the scratch file by then.
> - operator: MEDIUM plugin/cards/git-ignore-add/card.json:4 Four of the new seed cards declare kinds the code refuses (git-ignore-add, json-set-key and json-remove-key say "exam:config", md-append-bullet says "exam:docs"), so cardgap.card_kinds drops their kinds and report()["left_out"] lists all four,
> - maintainer: MEDIUM plugin/cards/md-append-bullet/gen.py:27 A text of only spaces (accepted by card.json's `[^\r\n]{1,300}` pattern) makes gen.py write an empty `- ` bullet, and check.py accepts it because `new.splitlines()` drops the newline, so the card admits an empty bullet where its sibling git-
> - maintainer: LOW plugin/cards/json-set-key/gen.py:26 json-set-key and json-remove-key each carry the same indent-detection line, the same dotted-key walk and the same only-path-changed guard in their checkers, so a fix to the JSON rules has to be made in two cards.
> - maintainer: LOW plugin/cards/md-append-bullet/check.py:8 The Markdown heading parser (HEADING regex and headings()) is copied verbatim from gen.py, and check.py rebuilds the difflib opcode loop instead of calling cardkit.edits(), which py-none-guard/check.py already uses, so the generator and checke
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
- 2026-11-27T23:58:47Z created
- 2026-11-29T23:26:53Z batched into T-8369
- 2026-12-02T04:20:55Z done in T-8369 (batch)
## Follow-ups captured
