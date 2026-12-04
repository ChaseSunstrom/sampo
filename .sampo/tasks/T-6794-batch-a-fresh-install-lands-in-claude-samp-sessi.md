---
id: T-6794
type: FEATURE
tier: M
status: planned
priority: normal
scope: [install.sh, plugin/lib/sampo/bus.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala_journal.py, plugin/lib/sampo/models.py, plugin/lib/sampo/setup.py, plugin/settings.json, plugin/tests/test_box_repair.py, plugin/tests/test_boxes.py, plugin/tests/test_home_text.py, plugin/tests/test_kalevala_journal.py, plugin/tests/test_keys.py, plugin/tests/test_setup_home.py, reset-claude.sh]
depends_on: [T-3881, T-4867, T-5018, T-5048, T-5059, T-5060, T-5061, T-5212, T-5217, T-5232, T-5248, T-5291]
source: user
created: 2026-11-26T01:51:21Z
updated: 2026-11-26T01:51:21Z
asked: derived
batch: [T-5296, T-5297, T-5313, T-5315, T-5317, T-5318, T-5319, T-5332]
---
# Batch: A fresh install lands in ~/.claude/samp…; Session start points the PATH and rules…; Box health record: each adde…
## Raw request
> T-5296: Child c3a of T-4334 (Always current): A fresh install lands in ~/.claude/sampo and every fallback finds either home
> T-5297: Child c4 of T-4334 (Always current): Session start points the PATH and rules links at the home they resolve to, the rules link takes the Sampo name, and the CLAUDE.md block names both
> T-5313: Child c1 of T-4335 (Operations): Box health record: each added box reach, disk and pause read over ssh, refreshed past ten minutes
> T-5315: Child c3 of T-4335 (Operations): Keys read: the secrets file, each profile key_env and refused answers, never a value
> T-5317: Child c5 of T-4335 (Operations): Box health shown: sampo conductor remote and the doctor boxes line
> T-5318: Child c6 of T-4335 (Operations): Keys shown and tightened: the doctor keys line and sampo doctor --fix
> T-5319: Child c7 of T-4335 (Operations): Box repair command: registered by the user, judged by the guard, run over ssh
> T-5332: Child journal of T-4339 (Depth): The depth journal: the stack runs on across sessions and compactions
## Interpretation
Reading 1: do T-5296, T-5297, T-5313, T-5315, T-5317, T-5318, T-5319, T-5332 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6794. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5296: install.sh in a scratch HOME with no SAMPO_HOME, no FOREMAN_HOME and no old home chooses ~/.claude/sampo; with an old ~/.claude/foreman checkout it updates that one in place and names sampo migrate home; with a moved home (the old path a link) it updates ~/.claude/sampo; the subagent status line command with CLAUDE_PLUGIN_ROOT unset and the bus remote fm command each reach their target in a scratch HOME holding only the sampo home and in one holding only the foreman home — verify with `python3 plugin/tests/run.py test_home_text`
- [ ] T-5297: in a scratch HOME where ~/.claude/foreman is a link to ~/.claude/sampo, the session start link step repoints ~/.local/bin/fm, ~/.local/bin/sampo and the rules link to the sampo path and leaves a foreign or another checkout link alone; the rules link is ~/.claude/rules/sampo.md, an own foreman.md link is moved there (never both, never a foreign file), doctor and the session start notice accept either name, uninstall removes both; the CLAUDE.md block names the home core.foreman_home returns and the sampo.md rules link — verify with `python3 plugin/tests/run.py test_setup_home`
- [ ] T-5313: a stub ssh on PATH answering with a box field, a publickey refusal, a host key failure, exit 127 and a timeout gives five health records named apart (ok, key refused, host key changed, no sampo, unreachable); a box added with FM_PATH none reads its disk from df -Pk; an older box answering without the box field reads disk not reported; bus.box_stale is true only past ten minutes and then starts one detached refresh — verify with `python3 plugin/tests/run.py test_boxes`
- [ ] T-5315: models.key_check names a secrets file others can read or another user owns, a configured profile whose key_env is unset, and a profile whose stub http.server on loopback (no model) answered 401 or 403, recorded through models.note_refused from complete and embed; a later answer that is neither clears it; no key value appears in any line or JSON — verify with `python3 plugin/tests/run.py test_keys`
- [ ] T-5317: sampo conductor remote names each box with its one health line (reach, disk free and level, pause owner and lift, age) and a box never read says not read yet; the doctor boxes line reads the records only (a stub ssh that records its calls is never called), fails on a box at disk fail, warns on a refused key, an unreachable box or a record older than an hour, and passes with no box added — verify with `python3 plugin/tests/run.py test_boxes`
- [ ] T-5318: the doctor keys line lists the models.key_check findings and each box whose record reads key refused, by name and status only; sampo doctor --fix sets a secrets file the user owns to 600 and says so, leaves one another user owns untouched and named, and the line passes once nothing is found; no key value appears in the output — verify with `python3 plugin/tests/run.py test_keys`
- [ ] T-5319: sampo conductor remote set NAME repair CMD stores the command only once cli.guard_stored passes it and shows it in sampo conductor remote; sampo conductor remote repair NAME runs sampo tidy --apply --lanes-only on that box over a stub ssh (with no NAME, each box whose record is at disk fail), or for a box with no Sampo its stored command after cli.guard_stored passes it again; a command the guard refuses is named and never run; a second repair of the same box within the hour starts nothing, and none starts when its stamp cannot be written; each run logs box_repair with the box name, what ran and the free space before — verify with `python3 plugin/tests/run.py test_box_repair`
- [ ] T-5332: append writes one row per level and round to kalevala/depth.jsonl and refuses a second; a fresh process reads resume_point from the journal alone; a torn last line is skipped; mark_compaction and the rows session ids give across() its sessions and compactions; lines() prints one row per level (round, last choice or not enough signal, spent of its share); after a compaction SessionStart adds one line naming the next tick at depth 3 or more and nothing otherwise; PreCompact with no journal does one existence check and returns — verify with `python3 plugin/tests/run.py test_kalevala_journal`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5296: failing tests in a scratch HOME with a stub git and claude: the three install cases and the two fallbacks  <- CURRENT
2. [ ] T-5296: the install.sh default home; the settings.json and bus.REMOTE_FM fallbacks sampo first then foreman; the reset-claude.sh next line
3. [ ] T-5297: failing tests on a scratch HOME
4. [ ] T-5297: _link_one repoints an own link whose target runs through the old home link; ensure_fm_links also keeps the rules link; the block lines from the home helper; doctor.check_rules_symlink and the hooks.py session start check take either name
5. [ ] T-5313: failing tests: a stub ssh script on PATH per outcome, a fixture state folder and a stand-in for the detached start
6. [ ] T-5313: bus.ssh_reason; the box field in sampo conductor --json (lanes.disk_usage, lanes.disk_level, c.pause_info); refresh stores reach, disk, pause and at in remote-NAME.json; the df -Pk probe for FM_PATH none; bus.box_health and bus.box_stale with BOX_S 600
7. [ ] T-5315: failing tests with a temporary SAMPO_SECRETS file, a fixture models.json and a loopback stub answering 401, then 403, then 200
8. [ ] T-5315: models.key_check and models.note_refused (a small state file of profile name, status and time; names and statuses only)
9. [ ] T-5317: failing tests over seeded remote-NAME.json records
10. [ ] T-5317: bus.box_line and its use in the conductor remote listing (text and --json); doctor check_boxes registered with the other doctor checks
11. [ ] T-5318: failing tests with a 644 secrets file, seeded box records and a stand-in owner for the other-user case
12. [ ] T-5318: doctor check_keys and its --fix repair (chmod 600 only when the user owns the file); a login or a new key named with its one step
13. [ ] T-5319: failing tests with a stub ssh on PATH that records its argv, and a stored command the guard refuses
14. [ ] T-5319: the remote set and remote repair words in cmd_conductor (no new parser choice), the guard call at store and at run, the per-box hourly stamp written first, the box_repair ledger line
15. [ ] T-5332: tests first, then kalevala_journal.py: append, rows, resume_point, mark_compaction, across, lines, note
16. [ ] T-5332: hooks.py: pre_compact calls kalevala_journal.mark_compaction and the compact branch of SessionStart appends kalevala_journal.note(p), each inside try, one existence check when there is no journal
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:21Z created
## Follow-ups captured
