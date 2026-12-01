---
name: directions
description: Use whenever a new UI needs a look: six style directions, the pick saved as DESIGN.md.
---

# Sampo: style directions

One sentence about a product in; six distinct style directions out, each a card on one screen; one is picked and saved as `DESIGN.md` with an audacity level. Start it with `/sampo:directions <sentence>`, or when the user asks for looks before a UI exists. Web and app screens only; a terminal UI takes the playbooks' `terminal-ui.md`.

The full procedure is in `references/procedure.md`: read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them). It widens `../playbooks/references/ui/design-direction.md` from one direction to six; the card format and the set's rules are in `references/cards.md`; sound for a look is in `references/sonic.md` (off by default).

The looks: `sampo looks` ranks the twenty by the user's taste. Offer from its top, never one below 0 unless the user names it or none at 0 or above fits, then the least negative; run `sampo looks keep` or `sampo looks revert` yourself when the user keeps or reverts one.

## Procedure

1. **A brief, and an existing direction.** A repo's own direction (a `DESIGN.md` with a `## Direction` section, a brand guide) wins: name it and stop, unless the user asks for a new look. Otherwise work in a focused task.
2. **Read the sentence.** Take the product, audience and taste words; answer interview questions 1 and 3, marked *assumed*; never ask question 2.
3. **Draft six cards** in `references/cards.md`'s format: at least four from the bank or the looks, at most two own, each text pair at 4.5:1.
4. **Show them.** All six, the comparison table, your recommendation and runner-up. Diverge when torn: `sampo design diverge 3`, `/sampo:looks tournament`, `sampo looks opposite LOOK`, `sampo looks book`, or the idioms in `references/idioms.md`.
5. **The pick.** Standard autonomy: one AskUserQuestion, "Which direction?" then "How bold?". Full autonomy: take the recommendation, record it with `sampo decide` and name the runner-up. A look the user turns down goes to `sampo looks not`; a saved one the user replaces goes to `sampo looks revert`. Record nothing in `sampo looks`: it holds the user's choices only.
6. **Save DESIGN.md** at the repo root with the playbook's template headings; an existing Tokens section stays, and `sampo design extract` writes one when there is none.
7. **Hand on.** Build the playbook's step 7 and its Checks; a rerun finds the saved DESIGN.md and stops at step 1 unless asked.
