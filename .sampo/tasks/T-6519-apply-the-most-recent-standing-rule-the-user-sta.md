---
id: T-6519
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T19:41:46Z
updated: 2026-11-30T08:29:42Z
asked: derived
steer_method_rate: 0.218
group: user steers on cost and automation
done_in: T-6634
---
# Apply the most recent standing rule the user stated, whatever it covers, to logos as…
## Raw request
> and also the same for like logos or whatever, and just in general, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Apply the most recent standing rule the user stated, whatever it covers, to logos as well as to what it already covered. Treat "the same" as that rule, unchanged in strictness and scope.
- Extend it to every comparable asset, not just logos: brand marks, wordmarks, icons, favicons, app and social-share images, illustrations, screenshots, fonts, and any other visual or branding asset.
- Find every place these assets appear: source files, templates, stylesheets, config and manifests, docs and READMEs, tests and fixtures, build output, and generated files. Update all of them together instead of fixing only the one instance the user mentioned.
- Treat the rule as general. When a new case turns up that is not on the list but follows the same pattern, apply the rule to it without being asked again.
- Add or update tests, checks, or lint rules so the rule is verified for logos and the other assets. Run them and report the actual results, including failures.
- Update docs and contributor guidance so the rule is written down once and applies to logos and similar assets.
- Do the work directly. Don't stop to suggest it or ask whether to extend the rule, unless the earlier rule is genuinely ambiguous. In that case, state the interpretation you chose and proceed.
- Don't take outward-facing, destructive, or irreversible steps (publishing, deleting or overwriting assets, pushing, sending anything to external services) without the user's explicit grant. Look at a target before changing it.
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
- 2026-11-25T19:41:46Z created
- 2026-11-26T01:49:52Z batched into T-6634
- 2026-11-30T08:29:42Z done in T-6634 (batch)
## Follow-ups captured
