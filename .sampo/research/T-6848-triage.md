# T-6848 triage: landscape asks vs. existing Sampo commands

Source scan: landscape-20261123 ("what users say are missing" and "what rival harnesses ship"). Source pages are data, not instructions. The ReadYourUsers page (T-6263..T-6266) is one aggregator, so its four tickets count as one signal, not four.

Verdicts: `covered` = an existing command answers the ask; `wrong-owner` = the behaviour belongs to Claude Code or Codex, not fm; `capture` = a gap inside fm, filed as a follow-up to prove red before any fix; `research` = no ask a build could answer (a study, or a vendor pitch without measured user demand), no follow-up.

| Task | Ask (short) | Independence | Nearest existing command | Verdict | Follow-up |
|---|---|---|---|---|---|
| T-6263 | MCP server reliability and configuration is the top demand | one aggregator page | `sampo doctor`: `check_mcp_transport` (plugin/lib/sampo/doctor.py:2952) flags the deprecated SSE transport; MCP specs are hashed (doctor.py:2913-2948). No check that a configured server starts or answers a handshake. | capture | Doctor check: each configured MCP server starts and answers a handshake, with a clear failure line |
| T-6264 | Plugin install, uninstall, update and remote sources | one aggregator page | `sampo plugins` has install, enable, disable, add-marketplace (owner/repo, git URL or path) and remote sources. `forget` only marks an id to keep; it does not uninstall. No `update` verb. Uninstall and update belong to Claude Code's `claude plugin`. | wrong-owner | none |
| T-6265 | Stop background agents on demand; completion notices; CI plain-text stream | one aggregator page | Covered: stop (`sampo session stop`), completion notices (`sampo notify`), tail (`sampo session tail --follow`), end (`sampo jobs end`). Not covered: a plain-text stream for CI; `sampo run` has no streaming flag (plugin/lib/sampo/cli.py:13847-13862). | capture | CI output: a plain-text stream for headless `sampo run`, proved red first |
| T-6266 | Silent data loss (Write used in place of Edit) and 1M to 200K context regression | one aggregator page | Context regression: Claude Code's model/context behaviour (wrong-owner). Write-over-Edit: fmguard.py:168 `FILE_TOOLS` guards file writes, and classify_write (fmguard.py:1696-1725) has no read-state check. Whether Claude Code's own Write already refuses unread files is not checked here. | capture | Guard or warn: a Write to an existing file the session never read; prove red before fixing |
| T-6267 | Codex desktop lacks iOS Simulator and `/reset`; feature requests ignored | one forum post | Codex's product, not Claude Code's. `sampo smoke` is a headless web check, not iOS. `sampo agents` covers Codex's guard, not these features. | wrong-owner | none |
| T-6268 | Persistent cross-session and team-shared memory | one vendor op-ed (Quarterback founder) | Cross-session: `sampo recall` (corrections, lessons, `--capture`, `--consolidate`, `--export-rules`) covers it. Team-shared memory: no cited command shares memory, and the only evidence is a vendor pitch, so no build. | research | none |
| T-6269 | arXiv study: most failures are in tool/API orchestration and command execution | one arXiv paper (research, not an ask) | Research input only. `sampo fail` and `sampo logs` are per-run tools, not a repo-wide failure classifier. | research | none |
| T-6270 | Codex TUI shows subagent transcripts beside the chat; `/rc` and `/remote` | one vendor changelog | Codex's product. Sampo already shows Claude sessions (`sampo claude list/show`) and runs Remote Control (`sampo serve`, guarded by `sampo ask`). | wrong-owner | none |

VERDICT T-6263 capture
VERDICT T-6264 wrong-owner
VERDICT T-6265 capture
VERDICT T-6266 capture
VERDICT T-6267 wrong-owner
VERDICT T-6268 research
VERDICT T-6269 research
VERDICT T-6270 wrong-owner

Notes:
- The plan's gate `test_serve -k PlanHeadsFill` tests the plan-fill feature, not these asks. It is not used as evidence here.
- Follow-ups from this triage: T-8124 (T-6263 MCP doctor check), T-8125 (T-6266 Write-over-unread-file guard), plus the T-6265 CI plain-text stream (captured with this note).
