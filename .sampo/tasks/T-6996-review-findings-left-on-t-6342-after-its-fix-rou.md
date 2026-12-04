---
id: T-6996
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:18:09Z
updated: 2026-12-02T04:20:55Z
asked: derived
deferred_from: T-6342
inferred_deps: [T-6342]
inferred_why: T-6342: named in its request
done_in: T-8369
---
# Review findings left on T-6342 after its fix rounds
## Raw request
> The lane pilot accepted T-6342 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM ANDON.md:1 The fix delta touched only hooks.py and test_hooks.py, so the ANDON.md question file is still committed at the branch root, serving none of the requested steps.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:1203 The leads room is computed from tail without reserving the room for `own` (the standing goal or mandate line), so when the leads fill the room, the final _fit_bytes(tail + own, TAIL_CAP) at line 1208 cuts from the end and drops the user's goal or mandate
> - intent: MEDIUM plugin/lib/sampo/hooks.py:1238 The repo-config note is persisted as told only when the full note fits the cap, but the user's systemMessage at line 1267 shows repo_note whenever the stored digest differs (line 1104), so in a busy session where the full note never fits, the user is sho
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:1208 The earlier adversary finding is still open: on a headless start with nothing queued and a standing goal, mandate or expired-mandate notice, the leads fill up to TAIL_ROOM (lines 1203-1206), so tail is already about 740 bytes when `own` is appended, a
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:219 The earlier adversary finding is only partly fixed: session_context (1493, 1495) no longer raises, but a title or goal holding a lone surrogate still reaches `print(json.dumps(out, ensure_ascii=False))` at 219, which raises UnicodeEncodeError on a UTF-
> - edge: MEDIUM plugin/lib/sampo/hooks.py:2123 A tracked file whose name holds a non-UTF-8 byte (find.py:232 os.fsdecode gives a lone surrogate) that has a finder hit makes _lead_row return a string with that surrogate (json.dumps with ensure_ascii=False), so row.encode() at line 2123 (and again at 212
> - edge: MEDIUM plugin/lib/sampo/hooks.py:1208 Not fixed by the delta: the leads room at line 1203 is sized without reserving the standing goal or mandate line (own), which is appended after the leads, so on a headless start with nothing queued, a 300-character ASCII mandate and any finder lead, the le
> - edge: MEDIUM plugin/lib/sampo/hooks.py:1208 The tail is capped at 740 bytes (TAIL_CAP) but the goal or mandate is capped only in characters (c.fit(..., 300)), so a 300-character non-ASCII standing goal (3 bytes per CJK character, about 980 bytes with its prefix) is cut by _fit_bytes to about 220 cha
> - operator: MEDIUM plugin/lib/sampo/hooks.py:1238 On a busy project (core filled to about 1240 bytes, a profile present, a repo with hooks), the full repo-config note (about 287 bytes) never fits the 260-byte room, so _within_cap keeps only the short form, the gate at 1238 is false, and meta['repo_con
> - operator: LOW ANDON.md:1 A new ANDON.md question file at the repo root ships in the branch; it serves none of the requested steps and changes no behaviour, so the file map gains an unrequested root file.
> - operator: LOW plugin/lib/sampo/hooks.py:1254 On a compact-source SessionStart the open-requests note (cap up to REQUEST_TEXT_CAP, 6000 bytes, at line 1824) is appended after _within_cap (line 1234), so the injection on that path can exceed the 1500-byte session_start budget that lead-context-budget.
> - maintainer: MEDIUM plugin/lib/sampo/hooks.py:1203 The fix for the earlier mandate-cut finding is not in the code: the leads room at line 1203 is TAIL_ROOM minus only the unattended line, so with a standing mandate the leads fill about 470 bytes, then the mandate line (about 366 bytes) is cut by _fit
> - maintainer: LOW plugin/tests/test_hooks.py:938 test_a_full_mandate_and_the_unattended_line_fit_the_tail_cap_whole does not call session_start: it rebuilds the production mandate and unattended strings inline and checks constant arithmetic, and the last assertion (TAIL_CAP + ADDON_ROOM + CORE_FLOOR =
> - maintainer: LOW plugin/lib/sampo/hooks.py:2111 _leads_note now measures its bytes with len(x.encode()) at lines 2111, 2120, 2123 and 2126, although the helper _size (hooks.py:986-989) defined earlier in the same file does exactly this with the replace-safe encoding, so the two can diverge on a lone 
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
- 2026-11-26T23:18:09Z created
- 2026-11-29T23:26:53Z batched into T-8369
- 2026-12-02T04:20:55Z done in T-8369 (batch)
## Follow-ups captured
