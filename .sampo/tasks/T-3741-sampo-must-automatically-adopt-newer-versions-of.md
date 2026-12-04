---
id: T-3741
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:20:07Z
updated: 2026-11-26T01:49:31Z
steer_method_rate: 0.218
batched_in: T-6608
---
# Sampo must automatically adopt newer versions of the model the user is using, across…
## Raw request
> also can you add the ability, if it doesn't exist in sampo, to automatically select new versions of a model from whatever provider if they're available (in CC/Codex or whatever), as a setting, enabled by default, that will for exmaple switch to Opus 6 automatically if it comes out and such? and if a model ever downgrades for whatever, like Fable -> Opus because of a prompt or something, auto reupgrade it back
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Sampo must automatically adopt newer versions of the model the user is using, across every provider and harness it drives (Claude Code, Codex, and any other supported runtime). When a newer model in the same family or tier becomes available (e.g. Opus 5.5 → Opus 6), Sampo switches to it without the…
- First check whether Sampo already has this capability. If it exists, extend or fix it to meet every clause here rather than adding a duplicate. If it does not exist, build it.
- Expose this as a user-visible setting, **enabled by default**, in Sampo's existing settings/config system, with the same surface (file, CLI flag, UI) as other settings. Document the setting and its default in the docs and the config reference or schema, and cover the on and off states in the change…
- Discover new versions through each provider's or harness's own model listing or availability signal, not a hardcoded list. Discovery must be refreshed periodically and on session start. A model counts as available only if the provider reports it usable for the user's account, plan and harness. Neve…
- Define "newer" and "same family" explicitly and consistently per provider (version ordering, tier/name matching), and make this table extensible so new providers and naming schemes can be added. Never move across tiers or families by this mechanism (Opus does not become Sonnet or Haiku).
- Auto-upgrade also covers unintended downgrades. If the active model is changed to a lower one without the user choosing it (e.g. Fable → Opus because of a prompt, a fallback, a rate limit or a harness default), Sampo detects it and re-upgrades to the model the user intended once it is available aga…
- Distinguish intent: a model the user picks explicitly (pinned by command, setting, flag or per-task config) is never overridden. Track the user's intended model separately from the currently active one, and record what chose each switch (user, auto-upgrade, auto-restore, provider fallback).
- Guard against loops and surprises: debounce and rate-limit switches, don't thrash if the provider keeps forcing a downgrade (back off and surface a notice), and never switch mid-turn or mid-task. Apply the change at a safe boundary, such as between tasks or turns.
- Make every switch visible: log it and show a short notice (old model → new model, reason). Allow an opt-out per project or per session, and a one-step revert to the previous model.
- Respect cost, quota and permission limits. If the new model's pricing tier or access differs materially from the old, or exceeds budget, don't switch silently: follow the user's configured policy or ask. Switching model never changes sandbox, permission or approval settings.
- Add tests: version-ordering and family matching, new model appears, setting off, pinned model respected, downgrade then restore, unavailable model, lookup failure, backoff and no-loop, mid-task deferral, and cost-gate behavior. Run them and report the real results.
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
- 2026-11-07T22:20:07Z created
- 2026-11-26T01:49:31Z batched into T-6608
## Follow-ups captured
