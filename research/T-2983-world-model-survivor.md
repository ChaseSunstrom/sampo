# T-2983 world model survivor (T-8220, step 3 of T-2983)

Script research/models/survivor_lib.py (run: `python3 research/models/survivor_lib.py`); output research/models/T-2983-world-model-survivor.txt. Library tests: plugin/tests/test_world_model_survivor.py (`-k rehearsal`). The earlier kill test is research/T-2983-world-model.md.

Criteria (T-8220): a rehearsal kill test on held-out runs; +15 points over majority in balanced accuracy; a use that acts before a call.

```
WORLD MODEL SURVIVOR (T-8220 rehearsal kill test): exam tool-call results, held-out runs
  units: 21028 actions; train 13910, held-out 7118 (a third of runs by hash); held-out failures 342 (4.8%)
  majority-class (predict ok): balanced accuracy 0.500
  model (threshold 0.53 chosen on train): balanced accuracy 0.853, accuracy 0.850
  bar: balanced accuracy gap +35.3 points (needs +15) -> PASS
  use before a call (flag at the threshold, held-out): flagged 1312, failures caught 293, precision 0.223, recall 0.857, base 0.048, lift 4.65x
VERDICT: SURVIVES
```

Reading of each criterion:
- Held-out: the runs are split by hash before any fitting; the threshold is chosen on training runs only.
- Balanced accuracy: +35.3 points over majority. The plain-accuracy bar from the first run (T-2983 step 1) is still not met, and it is no longer the criterion.
- Use before a call: the model flags a call before it runs. On held-out runs the flag catches 293 of the 342 failures (recall 0.857), with precision 0.223, which is 4.65x the base failure rate. The cost: 1312 calls flagged (18% of calls), of which 1019 do not fail.

Caveats, which decide what "survives" means here:
- The use is a gate (a warning before a call), not a rehearsal. The model predicts whether a call is refused or errors; it does not simulate the tool's output, so it does not rehearse a plan's results. The brief asked whether it gates or rehearses: it gates.
- Data is Smith exam events under exam/, not Louhi journals (criterion 1 of T-2983 named Louhi; no Louhi journal set exists on this machine). The same dataset caveat holds as in the first run.
- Failures are 4.8% of calls. The flag rate (18% of calls) is a real cost; a gate that blocks instead of warning would need the false-alarm cost measured first. Not done here.
- Labels are refused or error results from exam runs. Results of "none" are counted as not failed.

Decision (recorded): the use-case bar is a lift of at least 2x the base failure rate, and a verdict needs at least 30 held-out failures. Both are chosen before the run, not tuned to it.
