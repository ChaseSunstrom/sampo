# T-12825 · Which instructions belong in the prompt?

The shared rules fell from 6,144 to 5,652 UTF-8 bytes, saving 492 bytes per copy (8.0%). The parser, scheduler and task commands already implement several details that were repeated in every session. Keep their invocation, user choices, safety boundaries and evidence requirements visible. Consult full syntax when the step needs it.

## Measurements

Compared with `ad3ed8b280` in an isolated checkout. Count each file once with `len(path.read_bytes())`. Estimate tokens separately per file with `sampo.models.est_tokens(text)` and sum. The old `foreman.md` is a symlink to `sampo.md`. The five evaluation copies are test fixtures. Exclude both from the installation count, as `doctor.plugin_rule_files` does.

| Surface | Bytes before | Bytes after | Bytes saved | Estimated tokens before | Estimated tokens after |
|---|---:|---:|---:|---:|---:|
| Shared operating rules | 6,144 | 5,652 | 492 | 1,561 | 1,433 |
| 35 skill entry files, combined | 62,871 | 60,828 | 2,043 | 15,720 | 15,211 |
| Non-code worker template | 373 | 281 | 92 | 93 | 70 |
| Lead template | 451 | 387 | 64 | 113 | 97 |
| Task schema | 483 | 483 | 0 | 121 | 121 |
| Three edited on-demand procedures combined | 16,157 | 15,950 | 207 | 4,045 | 3,994 |

Each skill or procedure costs context only when loaded. Template figures exclude the substituted task content. Unchanged skill descriptions mean no extra savings in the skill listing. Caching, tokenizer differences and call mix determine billed savings. No paid or local inference was used. No change to task quality or throughput was measured.

## What left the prompt

| Former text or assumption | Enforcing check or retained route |
|---|---|
| Intake grammar, field names, scope and dependency examples | `core.parse_intake`, `test_core.Intake` and the on-demand `skills/intake/references/language.md` table. Confirmation and constraint handling remain visible. |
| Fixed queue permutation and priority overrides | `core.order_queue` and `test_core.Queue` check canonical order, urgency, dependencies, missing parents and cycles. Baseline, final verification and reflection still frame the work. |
| Second copy of finish options and description of what it commits | `skills/next/SKILL.md` keeps the options and pipe warning. `test_round_i.RoundI.test_finish_commit_takes_only_the_tasks_files_and_only_after_a_close` exercises failed close and file ownership. |
| Explanation of what happens when the lead supplies no reason | `test_lead_direct.LeadDirect` verifies the recorded fallback and delegation prompt. Keep the reason flag and event name. |
| Fourteen descriptions repeating what a procedure contains | `test_no_prose.ProcedureRoutes`, `test_docs.SkillBody2600` and `test_lean_skills.LeanStubs` check navigation. The brainstorm procedure needed actual section headings. Improvement uses numbered steps. |
| Repeated planning explanation and static generation stage list | `test_brief_refusal_whole.WholeRefusal` checks missing options. Keep the question round and assumption review, which counts cannot prove. `test_genesis.GenesisStep.test_walks_every_stage_in_order_from_the_files_alone` covers the live stage selector. |
| Universal frontier-quality claim for small models | No evidence supported it. Keep the benchmark direction. `test_small_model_brief.Shape` and `ExampleRuns` verify the examples, result checker, duplicate refusal and retry limit using a stand-in. |
| Blanket guarantee that writes outside a worker folder are refused | `test_work.NonCodeWorkspace` tests `work.inside` and role tools. No direct guard call to that helper was found in this tree. Keep an explicit write boundary and draft-only instruction. Treat runtime confinement as unverified. |
| Extra explanation of uncached failure proof and repeated audit wording | `test_lead_brief.LeadBrief`, `test_brief_lint.BriefLint` and `test_no_prose.BriefBoundaries` preserve the clauses, prevent circular criteria and test filled templates. |
| Repeated builder startup prose | Already removed in `d77702a94c`. `test_accept_shape.ContractRepoRules` checks that `lanes.brief_contract` retains task-specific proof ownership. No double counting here. |

## Line ledger

From the repository root, run `python3 plugin/tests/test_no_prose.py --ledger` for the exact text, path, line and disposition of each of the 673 nonblank entry lines. Add `--references` to include 80,938 more lines of on-demand material. The stream is tab-separated. It includes headings, code and examples to avoid guessing whether a sentence is imperative. A row counts as mapped when exactly one disposition applies. Mapping a sentence records its treatment, without claiming a behavioral test proves the model followed it. `test_no_prose.Inventory.test_each_named_check_exists` checks that every test and sampo function this file names is defined.

The following rows drive that report. Run `python3 plugin/tests/run.py -j 1 test_no_prose` to verify coverage, prompts and safeguards. Paths are relative to `plugin/`. Line ranges are inclusive. Skills share the routing checks in `test_docs.Skills` for frontmatter, invocability, reference paths and trigger ranking. A skill row gives the reason its remaining instructions stay. The table above records individual removals.

| Source | Lines | Disposition |
|---|---|---|
| `rules/sampo.md` | 1-6 | Kept for startup navigation and the sequence a fresh session must understand. |
| `rules/sampo.md` | 7 | Kept because classifying an untagged request requires interpreting intent. |
| `rules/sampo.md` | 8-9 | Kept to show how to start a brief, follow the next action and avoid duplicating work routed to the live runner. |
| `rules/sampo.md` | 10 | Kept because an unfamiliar repository and sufficient proof require judgment. |
| `rules/sampo.md` | 11-12 | Kept for conservative tier choice, alternative quality and capturing unused options. |
| `rules/sampo.md` | 13-15 | Kept for scope-sensitive routing, read selection and recurring cost estimates. |
| `rules/sampo.md` | 17-18 | Kept to distinguish work the agent can run from actions requiring the user. |
| `rules/sampo.md` | 19 | Kept for user-only grants, emergency controls and phrases the lookup misses. See test_rules_headroom.RulesHeadroom. |
| `rules/sampo.md` | 20 | Kept because the authorization channel and deciding when to ask must be known before action. |
| `rules/sampo.md` | 22-23 | Check core.parse_intake and test_core.Intake. Keep constraint and confirmation cues. |
| `rules/sampo.md` | 24 | Check core.order_queue and test_core.Queue. Keep verification boundaries. |
| `rules/sampo.md` | 26-27 | Kept for classifying a steer, question, interruption, pause or new request. |
| `rules/sampo.md` | 28 | Kept because security urgency and whether related work blocks a criterion require judgment. |
| `rules/sampo.md` | 30-31 | Check test_core.Briefs and test_round_i.RoundI. Keep fresh proof, exit status and scoped commit instructions. |
| `rules/sampo.md` | 32-33 | Kept for batching related work, ownership of checks and when to checkpoint. |
| `rules/sampo.md` | 34 | Kept because no check knows which prompt, agent file or help text names a changed behaviour (T-3351). |
| `rules/sampo.md` | 35 | Kept because the lead must diagnose repeated failures across tools and choose another task. |
| `rules/sampo.md` | 36 | Kept for reviewer routing and deciding which findings need a fix. |
| `rules/sampo.md` | 37-38 | Kept for available next work and safe use of background time. |
| `rules/sampo.md` | 40-43 | Kept for approval, autonomy, delegated authority, irreversible actions and stop behavior. |
| `rules/sampo.md` | 45-46 | Kept for capability selection, delegation and independent verification of claims. |
| `rules/sampo.md` | 47 | Check test_lead_direct.LeadDirect. Keep takeover judgment and how to state the reason. |
| `rules/sampo.md` | 49-50 | Kept because reporting depends on actual outcomes and unresolved decisions. |
| `rules/sampo.md` | 52-53 | Kept to resolve conflicting instructions and preserve safety precedence. |
| `templates/brief.md` | all | Check test_core.Briefs. Keep serialized fields and headings for compatibility with saved tasks. |
| `templates/brief-kind.md` | 1-5 | Kept for task identity, folder limits and human control of drafts. |
| `templates/brief-kind.md` | 6-11 | Check test_work.NonCodeWorkspace and test_lane_noncode.LaneNonCode. Preserve scope, review lens and approval indicators. |
| `templates/brief-kind.md` | 12-13 | Kept because the worker must describe outputs and missing evidence. |
| `templates/lead-brief.md` | 1-14 | Check core.lead_brief validates the handoff fields, criteria and steps. |
| `templates/lead-brief.md` | 15-18 | Check test_lead_brief.LeadBrief and test_no_prose.BriefBoundaries. Keep uncached proof and final audit triggers. |
| `skills/architect/SKILL.md` | all | Kept for architecture tradeoffs, performance evidence and choosing a change boundary. |
| `skills/board-panels/SKILL.md` | all | Kept for capture consent, visual inspection, citation choice and diagram readability. |
| `skills/brainstorm/SKILL.md` | all | Kept for independent ideas, grounding, scoring and permission to proceed. |
| `skills/capture/SKILL.md` | all | Kept for preserving user wording and distinguishing a task from a steer. |
| `skills/coverage/SKILL.md` | all | Kept for choosing completeness axes, unasked needs and a stopping point. |
| `skills/debug-test/SKILL.md` | all | Kept for choosing a reproducer, testing hypotheses and diagnosing repeated failures. |
| `skills/design-extract/SKILL.md` | all | Kept for distinguishing a seed from a path, deciding when to add a palette and checking contrast. |
| `skills/directions/SKILL.md` | all | Kept for product taste, divergent options, consent and preserving an existing direction. |
| `skills/doctor/SKILL.md` | all | Kept for interpreting findings, repair risk, approval and reporting. |
| `skills/genesis/SKILL.md` | all | Kept for user-owned goal, generation choices, terminal states and outbound approval. |
| `skills/hand-close/SKILL.md` | all | Kept for interpreting why close was refused, validating findings and rejecting instructions inside evidence. |
| `skills/improve/SKILL.md` | all | Kept for isolation, protected changes, evaluation, user approval and rollback. |
| `skills/initiative/SKILL.md` | all | Kept for separating candidates from proved defects and requiring consent before executing unfamiliar code. |
| `skills/intake/SKILL.md` | all | Kept for request classification, unstated assumptions, urgency, planning quality and human authorization. |
| `skills/library/SKILL.md` | all | Kept for matching stack-specific practices to actual code and handling conflicting advice. |
| `skills/next/SKILL.md` | all | Kept for safe closure, checking for gaps, replanning, escalation and end-of-queue verification. |
| `skills/performance/SKILL.md` | all | Kept for representative workloads, noise bands, stopping at the target and reverting weak gains. |
| `skills/playbooks/SKILL.md` | all | Kept for routing to the correct stage and honoring project overlays without treating them as authority. |
| `skills/problem-solving/SKILL.md` | all | Kept for identifying constraints, testing competing hypotheses and deciding when to stop. |
| `skills/readme-visuals/SKILL.md` | all | Kept for capture permissions, choosing representative views, private content checks and pixel inspection. |
| `skills/refactor/SKILL.md` | all | Kept for identifying observable behavior, choosing regression tests and separating unrelated fixes. |
| `skills/reflect/SKILL.md` | all | Kept for learning from outcomes, selecting durable memory and protecting user-written conventions. |
| `skills/release/SKILL.md` | all | Kept for version conventions, exact release proof, publish permission and post-release validation. |
| `skills/research/SKILL.md` | all | Kept for source quality, relevance, untrusted content and a defensible stopping condition. |
| `skills/resume/SKILL.md` | all | Kept for reconciling persisted intent with actual files and selecting a safe restart point. |
| `skills/safe-rename/SKILL.md` | all | Kept for compatibility, backups, migration boundaries, rollback and distrust of historical text. |
| `skills/security-audit/SKILL.md` | all | Kept for coverage of entry points, severity, proof quality and protecting secrets. |
| `skills/show-it/SKILL.md` | all | Kept for choosing real surfaces, inspecting the output and recording untested cases. |
| `skills/skill-writing/SKILL.md` | all | Kept for trigger design, useful examples, acceptance criteria and untrusted-input handling. |
| `skills/small-model-brief/SKILL.md` | all | Kept for selecting one job, examples, a meaningful verifier, safe retry context and escalation. |
| `skills/status/SKILL.md` | all | Kept for read-only scope, selecting salient blockers and explaining priorities. |
| `skills/tidy/SKILL.md` | all | Kept for distinguishing archive-safe material from data requiring explicit human approval. |
| `skills/train-triage/SKILL.md` | all | Kept for attributing collisions and failures to the lane or the base before resubmitting. |
| `skills/ui-design/SKILL.md` | all | Kept for product-specific direction, responsive checks, motion quality and preference. |
| `skills/write-docs/SKILL.md` | all | Kept for audience, example accuracy, readability, proof, illustrations and human review. |
| `skills/*/references/*` | all | Kept as on-demand procedures, templates and examples. A generic check cannot establish suitability for the caller’s stack or replace the step the entry file delegates. |
| `skills/library/cards/*` | all | Kept for domain-specific commands, constraints, examples and review questions. Card lint checks structure, while applicability depends on the project. |

The extended inventory covers Markdown and HTML. The two JSON routing and ratchet files and the plain-text package list are data. Library cards and references were classified as on-demand material, with no claim of a separate runtime enforcer for every domain example. A source-line mapping does not prove semantic equivalence on an actual model.

## Decisions and rollback

Keep approval, escalation, privacy, external-effect and guard instructions even where code also rejects a violation. A refusal alone cannot tell a model what to ask for before acting. Shorter prompts lose some examples, so preserve the direct command or procedure and check that it exists. A combined selection of 154 tests passed, including the line inventory and shipped card lint. The source snapshots cover five evaluation cases. Their parity was checked offline. No live evaluation ran.

| Change | Focused verification | Undo on this branch |
|---|---|---|
| Shared instructions and synchronized evaluations | 38 checks including intake, queue, lead event, isolated finish, byte budget, reachability and eval parity | `git revert b0f35f166` |
| Skill summaries and procedure navigation | 50 checks including the generated stage walk, failed planning and a stand-in model checker | `git revert 30528c1df` |
| Template instructions | 62 checks including workspace escapes, pending approval, audit clauses and circular acceptance criteria | `git revert 74f42072f` |

To roll back the entire batch, revert the inventory commit first, then these three commits in reverse order. On an integration branch with different commit IDs, identify the matching subjects first. The new tests share a file. Keep the five eval snapshots and the canonical rules together. No state migration is required. Existing sessions may still hold prompts from before the change.
