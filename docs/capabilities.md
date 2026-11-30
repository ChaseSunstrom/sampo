# Capabilities: what a Kalevala gen is held to

- Held-out scorecard: each gen is graded on rune's held-out rows. `kalevala._weakest` keeps the `CARD_WEAK` (3) rows
  that are graded, not pass or unmeasurable, and below a rate of 1, lowest rate first (T-5037).
- Those weakest rows are written into the tower's `capabilities.md` by `kalevala._caps_text`, so the tower's next seed
  works on them before the others.
- `select` reads the scorecard; a row with nothing graded is left out, never ranked first at 0.
