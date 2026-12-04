---
id: T-3721
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-07T20:40:13Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# A heredoc write of a scratch .py that names sampo (cd X && cat > s/x.py <<'EOF' … from…
## Raw request
> FIX: a heredoc write of a scratch .py that names sampo (cd X && cat > s/x.py <<'EOF' … from sampo import …) is refused as 'interpreter code driving Sampo's modules' though nothing runs it in that command, and the refusal's own hint says 'the write alone is data': _writes_unrun_draft (fmguard.py ~2162-2192) accepts only Sampo sources and .txt/.patch/.diff/.md/.json drafts, and a leading cd X && keeps the body; accept any file the command never runs, and only print that hint when it holds (9 stops today)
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
- 2026-11-07T20:40:13Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
