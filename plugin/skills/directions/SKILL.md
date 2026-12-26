---
name: directions
description: Use whenever a new UI needs a look: six style directions, the pick saved as DESIGN.md.
---

# Sampo: style directions

One sentence about a product in; six distinct style directions out, each a card on one screen; one is picked and saved as `DESIGN.md` with an audacity level. Start it with `/sampo:directions <sentence>`. Web and app screens only.

Read `references/procedure.md` before starting. Find `## Procedure` with `grep -n '^## ' references/procedure.md` and after a compaction, resume at your numbered step. It widens `../playbooks/references/ui/design-direction.md` from one direction to six; the card format and the set's rules are in `references/cards.md`; sound for a look is in `references/sonic.md` (off by default).

`sampo looks` ranks twenty styles by the user's taste. Honor a named choice. Otherwise offer the top matches at or above zero. Run `sampo looks keep` or `sampo looks revert` yourself when the user keeps, reverts or replaces a look.

## Procedure

1. **A brief, and an existing direction.** A repo's own direction (a `DESIGN.md` with a `## Direction` section, a brand guide) wins: name it and stop, unless the user asks for a new look.
2. **Read the sentence.** Take the product, audience and taste words; answer interview questions 1 and 3, marked *assumed*; never ask question 2.
3. **Gather references.** Two to four real references for the product and audience (named by the user, the repo's own screens, or the looks `sampo looks` ranks highest); one line each on what it contributes.
4. **Draft six cards** in `references/cards.md`'s format: at least four from the bank or the looks, at most two own, each text pair at 4.5:1.
5. **Show them.** All six, the comparison table, your recommendation and runner-up. Diverge when torn with the idioms in `references/idioms.md`.
6. **The pick.** In standard mode use one AskUserQuestion for "Which direction?" and "How bold?". Log a user rejection with `sampo looks not`. In full auto, take the recommendation, log it with `sampo decide` and name the runner-up. Record nothing in `sampo looks`: it holds the user's choices only.
7. **Save DESIGN.md** at the repo root with the playbook's template headings; an existing Tokens section stays, and `sampo design extract` writes one when there is none.
8. **Hand on.** Build the playbook's step 7 and its Checks; a rerun finds the saved DESIGN.md and stops at step 1 unless asked.
