# T-2983 world model kill test (exam tool results)

Script research/models/world_model.py; output research/models/T-2983-world-model.txt. Units: every exam action event (tool call) in 934 Smith runs; label = result is refused/error. Features known before the call (kind, previous call, last verify exit, counts). Held out: a third of runs by hash.

Data source differs from criterion 1: it names Louhi journals; this run used Smith exam events under exam/. No Louhi journal dataset was found on this machine.

```
WORLD MODEL (kill test): tool-result prediction from exam events (Smith runs under exam/)
  units: 21028 actions in 934 runs; train 13910, held-out 7118 (a third of runs by hash); failures (refused/error) 4.8% of held-out
  majority-class (predict ok): accuracy 0.952, balanced accuracy 0.500
  model: accuracy 0.832, balanced accuracy 0.849
  literal bar (plain accuracy >= majority + 15 points): -12.0 points -> NOT-YET
  diagnostic only (balanced accuracy gap, not the criterion): +34.9 points
  top weights: k_done=-1.02, k_edit=0.93, vz_nonzero=-0.72, k_search=-0.68, vz_zero=-0.60, seen_target=-0.57
```

Verdict (criterion 1): NOT-YET on this dataset only. Criterion 1 is not tested as written: it names Louhi journals, and this run read Smith exam events. Against the literal bar the model is 12 points below the 95.2% majority class on plain accuracy (0.832 vs 0.952), so it does not beat the majority by 15 points. The balanced-accuracy gap (+34.9 points, 0.849 vs 0.500) is a diagnostic that shows the features carry signal about refusals and errors; it is not the criterion. Caveat: this predicts whether a tool call fails; it does not simulate tool output, so it does not yet support rehearsing a plan. Next: rerun on Louhi journals as criterion 1 names, and decide whether a balanced-accuracy bar should replace the plain one.
