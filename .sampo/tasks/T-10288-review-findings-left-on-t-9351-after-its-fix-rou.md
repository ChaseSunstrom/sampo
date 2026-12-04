---
id: T-10288
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_bus.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-03T03:03:57Z
updated: 2026-12-03T03:03:57Z
asked: derived
deferred_from: T-9351
---
# Review findings left on T-9351 after its fix rounds
## Raw request
> The lane pilot accepted T-9351 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/bus.py:999 An edit to top-level code (for example a module constant `X = 1` above `def f`) in a file where a live peer changed any function is denied with a hint naming f, though the builder edits no function: enclosing() returns None at top level (bus.py:526-534), so
> - intent: LOW plugin/lib/sampo/hooks.py:5690 The request and CHANGELOG say the builder is 'told' to merge first, but the hook hard-denies the edit (permissionDecision deny, return 2), and a whole-file Write of any file with a peer-changed function is denied too, so the builder cannot edit that file un
> - intent: LOW plugin/tests/test_lanes.py:7419 AC1 (-k IntentPost) checks the bus record through bus.live_intents(), an internal state, not the observable the user sees (what a peer's edit is told or what the pick skips); AC2 and AC3 do check observables.
> - adversary: MEDIUM plugin/lib/sampo/bus.py:988 A bus/intents.json record for an open peer task whose `changed` is a number (or `planned` a number) makes intent_conflict raise TypeError, and the hook's broad except then allows every edit (fail open) while the runner's pick crashes; `until` as a string
> - adversary: LOW plugin/lib/sampo/bus.py:589 _lease_rel keys a file by os.path.relpath of the unresolved path, and hooks.py:5695 only normpaths it, so an Edit on a worktree symlink that points at a peer-changed file is keyed under the link's name and matches no peer post, so no merge hint is given.
> - adversary: LOW plugin/lib/sampo/hooks.py:5690 The merge hint runs only for FILE_TOOLS, so a Bash edit of a peer-changed function (sed -i, a python one-liner, a redirect) gets no hint at all.
> - adversary: LOW plugin/lib/sampo/bus.py:845 GIT_COMMIT's argument pattern stops at a quoted argument with a space, so a commit made as `git -C "my dir" commit` is not recognised and posts nothing.
> - adversary: LOW plugin/lib/sampo/bus.py:917 git quotes a changed file's name in the diff header when it has a double quote, backslash or control character, and _changed_functions accepts only an unquoted `+++ b/` prefix, so that file's changed functions are never posted.
> - adversary: LOW plugin/lib/sampo/bus.py:1005 A post's task and branch values from intents.json go unescaped into the deny reason shown to the model, so a branch value holding newlines and an instruction reaches the model prompt verbatim.
> - adversary: LOW plugin/lib/sampo/bus.py:996 The fail-closed fix (bus.py:998-999) only triggers when no region encloses a function; when one replace_all region is inside another function and another sits on a decorator above a peer-changed def, the decorator region is dropped and the peer function is 
> - edge: MEDIUM plugin/lib/sampo/bus.py:866 A lane that goes quiet for more than INTENT_S (40 min, e.g. a long Bash test run or a Monitor wait with no edit and no commit) has its post expire; _intents() drops expired records (bus.py:866-867), so the next edit's _renew_intent finds no record and returns
> - edge: LOW plugin/lib/sampo/bus.py:921 When a builder concludes a conflicted merge with a commit (git merge, resolve, git commit --no-edit), HEAD is a merge commit; git show prints its hunks as combined @@@ headers, which the regex at bus.py:921 does not match, so the functions the resolution changed
> - edge: LOW plugin/lib/sampo/bus.py:845 A commit whose git option holds a quoted value with a space, such as git -c user.name="Chase Dev" commit -m x or git -C "/a b" commit, does not match GIT_COMMIT, because the -c\s+\S+ alternative stops at the space; hooks.py:8023 then never calls post_commit and 
> - edge: LOW plugin/lib/sampo/bus.py:917 A file whose name contains a double quote, a backslash or a control character is quoted in git's diff header even with core.quotePath=false (+++ "b/a\"b.py"), so the startswith('+++ b/') test sets path to None and that file's changed functions are never posted.
> - edge: LOW plugin/lib/sampo/bus.py:863 A bus/intents.json that is empty or not a JSON object makes every writer's strict read raise (bus.py:862-864 and 885), so post_intent and post_commit never post again and drop_intents leaves the file (bus.py:1038-1039); nothing repairs it, and a lane sees only t
> - maintainer: MEDIUM plugin/lib/sampo/bus.py:998 The fix round's fail-closed fallback (no enclosing function, so every changed function of the file is held) has no test: with bus.py:998-999 deleted, names becomes an empty set and a decorator-start edit gets no hint, yet no IntentPost, IntentMergeHint 
> - maintainer: MEDIUM plugin/lib/sampo/bus.py:986 The per-edit renewal of the lane's post (the fix for the claim-expiry finding) has no test: removing the _renew_intent call leaves the Intent tests green, so a builder editing for over 40 minutes without a commit can lose its claim unnoticed.
> - maintainer: LOW plugin/lib/sampo/bus.py:844 The INTENT_S comment says a release or the task's close drops the post at once, but only release drops it: a closed task's post stays in intents.json until it lapses, hidden only by the status filter in live_intents.
> - maintainer: LOW plugin/lib/sampo/bus.py:945 post_commit's docstring says a commit renews the post, but the early return at 945-946 when no function changed skips _put_intent, so a commit touching only top-level code or docs does not renew the post.
> - maintainer: LOW plugin/lib/sampo/bus.py:960 The posts=None branch of intent_claims is dead: its only caller always passes posts, so `live_intents(p) if posts is None else posts` never takes the first arm.
> - maintainer: LOW plugin/lib/sampo/bus.py:884 Three functions repeat the same bus-lock, strict-read, mutate, write sequence with different error policies (_put_intent, _renew_intent, drop_intents), so the strict-read contract can drift between them.
> - maintainer: LOW plugin/lib/sampo/bus.py:941 post_commit re-inlines `_task_of_lane(_briefs_now(p), p.lane)` although _own_task_of(p) at 1010-1011 is the same helper, a duplicate in the same new section.
> - maintainer: LOW plugin/lib/sampo/bus.py:917 _changed_functions re-parses git -U0 headers with the same tab-after-path rule that cli.py:3947 (_hunks) already handles, so two parsers of one format now have to stay in step.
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
- 2026-12-03T03:03:57Z created
## Follow-ups captured
