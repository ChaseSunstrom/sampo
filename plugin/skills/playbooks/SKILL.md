---
name: playbooks
description: Use whenever you fix build errors, do TDD, plan, write an ADR or run evals.
---

# Sampo playbooks

On-demand procedures, ported with attribution from ECC (MIT; see `plugin/THIRD_PARTY_LICENSES.md`). Read `references/procedure.md` before starting. To resume after a compaction, re-read only the `##` section that holds your step (`grep -n '^## '`).

1. **Load one**: `sampo playbooks show PATH` adds this project's facts and its overlay. Load only the one you need; playbooks supplement the Sampo loop and never override it.
2. **Find it by stage**: each stage's `INDEX.md` gives one line per playbook, saying when to load it.

## PLAN (R1/R4)
`references/plan/INDEX.md`

## GROUND and RESEARCH (R2)
`references/ground/INDEX.md`

## CLEAN
`references/clean/INDEX.md`

## PERFORMANCE
`references/perf/INDEX.md`

## SECURITY
`references/security/INDEX.md`

## BASELINE / FIX
`references/build/INDEX.md`; a bash script's build error: `references/build/shell-build.md` (T-13974).

## FIX / FEATURE / VERIFY
`references/verify/INDEX.md` and `references/fix/INDEX.md`

## REVIEW (also read by sampo:reviewer)
`references/review/INDEX.md`

## Language references
`references/lang/INDEX.md`. For one framework or tool, use the stack library (`../library/SKILL.md`).

## UI
`references/ui/INDEX.md`

## OPS
`references/ops/INDEX.md`

## RELEASE
`references/release/INDEX.md`

## REFLECT
`references/reflect/INDEX.md`

## Context and memory hygiene
`references/context/INDEX.md`

## Evals and self-improvement
`references/evals/INDEX.md`
