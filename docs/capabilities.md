# Capabilities: what a Kalevala gen is held to

- Held-out scorecard: each gen is graded on rune's held-out rows. `kalevala._weakest` keeps the `CARD_WEAK` (3) rows
  that are graded, not pass or unmeasurable, and below a rate of 1, lowest rate first (T-5037).
- Those weakest rows are written into the tower's `capabilities.md` by `kalevala._caps_text`, so the tower's next seed
  works on them before the others.
- `select` reads the scorecard; a row with nothing graded is left out, never ranked first at 0.

# Capabilities: pictures Sampo draws do not repeat (T-6518)

- No-repeat memory: every picture a card draws goes through the visual-variety layer (`plugin/cards/_lib/variety.py`).
  The repo keeps its last 24 picks (kind, style, density) in `.sampo/state/variety.jsonl`; the next picture is drawn
  away from them, so two calls for the same subject differ, and a repo with no memory draws as before.
- Through the layer: the art cards (art-abstract, art-landscape) and the panel cards (every `panel-*` card), the ones
  whose card.json carries `"picture": true`. The card runner reads the memory outside the jail, passes it to the card,
  and remembers the pick the card reports.
- Outside the layer: model-written producers (pages, decks and logos a model writes whole) are not drawn from kinds, so
  they have no pick to avoid and nothing remembers them; each is a follow-up of its own.
