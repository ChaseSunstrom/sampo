# T-14499 · Can a local reader take the adversary audit lens?

**Decision on 2026-12-21 — retain Claude as the deciding reader.** The Sampo ledger contains **zero paired verdicts**. The adversary agreement rate is undefined. Neither a local success rate nor a local failure rate can be estimated. Keep the existing advisory option and preserve every existing restriction. This study changes no role, setting, approval or status.

## Available evidence

The 07:26:44 UTC snapshot covers the first 361,006,418 bytes of this project's retained ledger, 969,303 complete lines. It contains 24,721 audit events and 2,575 review verdicts. Audit events span Nov 2 through Dec 21 UTC. The verdicts all have Claude as the recorded reader and span Dec 10–17 UTC, including the adversary rows. No paired `local_parity` event appeared, either in the latest 5,000 lines or anywhere earlier in this ledger. There were no malformed candidate lines. Archive history, other projects, review text and prompts are outside the sample.

| Lens | Audit events | Claude OK | Claude changes needed | Distinct Claude tasks | Local verdicts | Paired verdicts | Agreements / pairs | Agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Adversary** | **6,316** | **615** | **251** | **355** | **0** | **0** | **0 / 0** | **Undefined** |
| Intent | 5,518 | 183 | 480 | 301 | 0 | 0 | 0 / 0 | Undefined |
| Edge | 6,085 | 288 | 196 | 229 | 0 | 0 | 0 / 0 | Undefined |
| Operator | 3,083 | 148 | 134 | 129 | 0 | 0 | 0 / 0 | Undefined |
| Maintainer | 3,066 | 110 | 169 | 126 | 0 | 0 | 0 / 0 | Undefined |
| Design | 30 | 0 | 1 | 1 | 0 | 0 | 0 / 0 | Undefined |
| Self | 623 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | Undefined |

Audit and review events have different recording paths. Never divide one by the other or add them as distinct observations. Task counts overlap between lenses. The 866 Claude adversary verdicts cover 355 tasks, so at least 511 verdicts revisit a task. An always-OK rule would match 615/866 (71.0%) and miss all 251 requests for changes. That illustrates the weakness of overall agreement as a routing metric.

A separate name-only census of the current replay directory found 50 files, including 14 adversary filenames. No replay was attempted. A filename cannot attest to freshness, a readable prompt, a pinned model, or a paired answer. The directory rotates independently of the ledger.

## Why the original blocker persists

Source references use Sampo commit `4dc0bb4902`.

- `plugin/lib/sampo/auditrun.py` lines 836 and 1162–1169 reserve the deciding adversary review for Claude. Lines 1342–1351 save eligible Claude references and log the reader category, verdict, lens and tier.
- `plugin/lib/sampo/lanepilot.py` lines 1551–1558, 1701–1722 and 5560–5576 permit an extra nondeciding adversary read on selected same-family lanes. `plugin/lib/sampo/lensyield.py` lines 266–283 describe the selection. Availability, sensitivity, input size, sampling and whether both readers answer all affect observability. A zero paired count cannot establish that no local attempt occurred.
- `lanepilot.py` lines 5635–5639 and 1630–1639 record paired answers only for a sampled lane with two verdicts. The core fields include the verdict match, counts of matched and reference findings, and a cache key. The key can be empty. The parity call uses a generic local reviewer label, without both actual model revisions or an explicit pair of immutable tree IDs. No valid pair in this snapshot was available for a same-model, duplicate or stale-input check. The separate one-sided verdicts cannot be joined by task ID or nearby timestamps.
- `lanepilot.parity_rows` and `core.ledger_tail` filter the most recent 5,000 ledger lines. `lanepilot.lens_agreement` flags fewer than 20 rows. Its class window tracks located finding recall across ten samples. The separate replay in `localruns.py` lines 742–745 and 800–845 needs 50 saved verdicts, at least ten reference changes and an 85% change recall threshold. These metrics answer different questions. Running the replay would call a reviewer. The T-14499 tally uses neither replay nor a routing change.

## Reproduce the aggregate without invoking a model

Run this block with the local Sampo account. It reads a fixed-length prefix, verifies the captured SHA-256 and prints only counts and dates. It fails on a rotated or altered prefix. A current replay directory count can change independently. The script does not open a replay file.

```sh
python3 -BI - <<'PY'
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, json, os, re
root = Path.home() / ".claude/foreman/state/projects/foreman-4a056f"
ledger, replay = root / "ledger.jsonl", root / "review-replay"
assert not any(p.is_symlink() for p in (root, ledger, replay))
left = 361006418
sha = hashlib.sha256()
lenses = "adversary intent edge operator maintainer design self".split()
counts, tasks, dates = Counter(), defaultdict(set), defaultdict(list)
events, n = Counter(), 0
with ledger.open("rb") as f:
    while left:
        line = f.readline(left)
        assert line.endswith(b"\n")
        sha.update(line)
        left -= len(line)
        n += 1
        if not any(x in line for x in (b'"audit"', b'"review_verdict"', b'"local_parity"')):
            continue
        row = json.loads(line)
        kind = row.get("event") if isinstance(row, dict) else None
        if kind not in ("audit", "review_verdict", "local_parity"):
            continue
        events[kind] += 1
        dates[kind].append(row["ts"][:10])
        data = row["data"]
        lens = data.get("lens")
        assert lens in lenses
        counts[lens, kind] += 1
        if kind == "review_verdict":
            assert data["by"] == "claude" and data["verdict"] in ("ok", "changes needed")
            counts[lens, data["verdict"]] += 1
            assert re.fullmatch(r"T-[0-9]+", row.get("task") or "")
            tasks[lens].add(row["task"])
assert sha.hexdigest() == "47c876a8a81e721f72d13df0441fef4a385a6075cdc1ca2b74db0ee561c77d95"
assert n == 969303 and events["local_parity"] == 0
print(n, events, {k: (min(v), max(v)) for k, v in dates.items()})
for lens in lenses:
    print(lens, counts[lens, "audit"], counts[lens, "ok"],
          counts[lens, "changes needed"], len(tasks[lens]), counts[lens, "local_parity"])
names = [s for s in os.listdir(replay) if not s.startswith(".")]
print("replay filenames", len(names), "adversary",
      sum(bool(re.fullmatch(r"[0-9]{20}-T-[0-9]+-adversary\.json", s)) for s in names))
PY
```

The task's separate regression check is `python3 plugin/tests/run.py test_localruns` in an isolated scratch test environment. Those fixtures check accounting and replay semantics. They cannot supply the missing measurements.

## What would change the decision?

For a future authorized offline experiment, freeze an eligible Sampo-only sample before scoring. Start with existing approved, independent Claude references and sanitized offline inputs. Require one immutable input, tree, lens, rubric and context revision per pair. Pin actual model revisions and verify the two families differ. Reject missing provenance, stale trees, repeated task IDs and equal-model comparisons. Count attempted, excluded and unanswered cases separately. Keep the production reviewer unchanged and keep sensitive or otherwise excluded work outside the study.

A proposed screening rule is to hold out at least 60 distinct tasks with a reference change request and 60 distinct tasks with a reference OK. Keep the first eligible example per task in chronological order, stratify by class and report observed prevalence separately. Score local answers blind. Require 60/60 change requests caught, at most 6/60 false alarms, zero unanswered cases and zero missed material findings on independent adjudication. With 60 independent successes the exact one-sided 95% lower bound is 0.05 raised to 1/60, about 95.1%. Correlated cases weaken that interpretation. Record CPU, wall time, tokens and cost per checked pair alongside the errors. Insufficient data or any failed threshold retains the current decision. Passing would justify a separate human review of the evidence only. No candidate is automatically promoted.
