---
description: Build Sampo (or resume building it) from ~/.claude/sampo/BUILD_PROMPT.md
disable-model-invocation: true
argument-hint: "[optional extra instructions for this run]"
---
Build Sampo. Use the installed checkout in place of `~/.claude/sampo` below if it lives elsewhere.

1. Read `~/.claude/sampo/BUILD_PROMPT.md` in full. It is the spec: follow it exactly, including its settings block and Appendix A.
2. If `~/.claude/sampo/local/PLAN.md` exists, this is a resume. Read `local/PLAN.md` and `local/recon.md`; if Phase 2 is finished, run `sampo state` for the `foreman` project. State the resume point in one line, then continue from there.
3. Otherwise, start at Phase 0.

Extra instructions for this run (may be empty): $ARGUMENTS
