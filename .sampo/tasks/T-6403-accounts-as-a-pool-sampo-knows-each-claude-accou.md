---
id: T-6403
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T13:45:03Z
updated: 2026-12-01T06:32:10Z
asked: verbatim
inferred_deps: [T-3343, T-5646]
inferred_why: T-3343: named in its request; T-5646: named in its request
done_in: T-6823
---
# Accounts as a pool: Sampo knows each Claude account (its own config dir, its weekly…
## Raw request
> FEATURE: Accounts as a pool: Sampo knows each Claude account (its own config dir, its weekly reset: the second one resets Saturday 09:00 local) and its measured usage; the pacer, sampo run and lane launches pick the account with headroom, fail over at a usage limit (extends T-5646, T-3902, T-3343), and sampo top/next show both windows. One login per account is the only hand step. Works for the CC plugin and headless runs.
> CONTEXT: the user, 2026-11-25: "I have another account who's usage resets Saturday 9 am, also is everything being automated? Etc? Also can we have the ability for multiple sampo sessions to collaborate and work together on features for their own projects and planning/communicating? For example, kith being able to work with you, parlor, and Jarvis to implement features that make those things compatible with kith, stuff like that, dont launch those sessions yet though. And also sampo working with any harness like codex, any API, etc. Every feature, not just a few things"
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
- 2026-11-25T13:45:03Z created
- 2026-11-25T14:02:01Z steer (user 2026-11-25): "and integrations with organizations, claude, codex, openrouter, litellm, local, basically everything": provider and harness integrations are first-class: org accounts (Anthropic/OpenAI org keys, members, spend limits), Claude (Code + API), Codex, OpenRouter, LiteLLM, local servers (Ollama, llama.cpp, vLLM), plus a generic OpenAI/Anthropic-compatible adapter; each with keys stored server-side, usage and cost per org/project, routing and failover between them
- 2026-11-26T01:51:38Z batched into T-6823
- 2026-11-27T01:22:42Z set priority=urgent
- 2026-12-01T06:32:10Z done in T-6823 (batch)
## Follow-ups captured
