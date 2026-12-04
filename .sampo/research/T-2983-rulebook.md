# T-2983 rulebook kill test (triage decider)

Scripts: research/models/rulebook.py (kill test, run as step 4 evidence) and research/models/rulebook_triage_base.py (decider vs truth). Output: research/models/T-2983-rulebook.txt. Decider: Smith's triage find_fix on 72 goal runs. Truth: the answer key has defects (true for all 72 goal runs).

Decider substitution: criterion 3 says "the best decider". The best decider from the backtest is gpu-qwen4 or jarvis-nothink (T-2983-elo-backtest), not Smith triage. This run distilled Smith triage instead, so the criterion is not met as written.

```
RULEBOOK distilled from decider (train 46, held 26): 1 rules (cap 40), default 1
  if "a" -> 1
held-out: decider accuracy vs truth 0.885; rulebook agreement with decider 0.885; rulebook accuracy vs truth 1.000
kill bar: rulebook within 5 points of the decider accuracy (0.885 -> >= 0.835) and under 40 rules -> NOT-YET
triviality check: truth constant or every rule repeats the default -> TRIVIAL (no readable rule learned)
```

Verdict (criterion 3): NOT-YET. Two reasons. (1) The decider is Smith triage, not the best decider from the backtest. (2) The literal numbers pass only trivially: the one rule is the constant default, the truth is 1 in all 72 runs, and no request word predicts the decider's 'no' answers. A real test needs the backtest's best decider and scenarios where the truth varies.
