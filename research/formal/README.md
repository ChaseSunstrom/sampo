# Formal model: lanes, leases and the train (T-8207)

`lanes.tla` is an abstract TLA+ model of Sampo's lane lifecycle, file leases, train lock and land order. TLC
explores it exhaustively. `run.sh` runs the checks.

## Run

    sh research/formal/run.sh        # needs Java and tla2tools.jar (TLA_JAR overrides the default path)

Each line is one TLC run: the real model must report no error, and each seeded mutant must fail on the invariant it
targets. The script exits non-zero if any run differs from its expectation.

## Results

| Config | Model | Expected | Result |
|---|---|---|---|
| `lanes.cfg` | the model with recovery (`Mutant="none"`, `Recovery="on"`): the behaviour a fix needs. The code as written does not have it (see Findings) | no error | ✓ 3155 generated, 659 distinct, depth 17 (counts predate the `Expire` action: re-run to refresh); all invariants and both liveness properties hold |
| `lanes-nocrashrecovery.cfg` | `Recovery="off"`: no undo of a half-finished land | `NoLandedLost` fails | ✓ violated (counterexample below) |
| `lanes-mut-unlocked.cfg` | `Mutant="unlockedBegin"`: the land mark is written without the train lock | `CommitUnderTrainLock` fails | ✓ violated |
| `lanes-mut-cleanstopped.cfg` | `Mutant="cleanStopped"`: a parked lane's branch is removed | `NoLaneLost` fails | ✓ violated |

The two mutants are seeded defects. They show the invariants can catch those defects; they are not defects in the code.

### Counterexample: a crash between the land mark and the fast-forward (`lanes-nocrashrecovery`)

1. `l1` and `l2` are launched, returned and accepted. The train lock is held by `closer`.
2. `Begin(l2, closer)`: `l2` is marked landed, and its trunk write is in flight (`pending = l2`).
3. `Crash`: the lock and the in-flight write are dropped. `l2` stays `landed`, its commits are not on trunk, and no
   action can ever add it (`Finish` needs `pending`).

`NoLandedLost` fails on this lasso. In the modelled code, only an undo (`Undo`) would repair it.

## Model to code

| Model | Code (plugin/lib/sampo/) |
|---|---|
| lane states, `Launch`, `Return`, `Accept`, `Stop`, `Resume` | `lanes.py`: launch, return, park (`parked`), resume, accept |
| `leased`, `Release` | `bus.py`: `_claim` takes a lease, `release` drops the lane's leases |
| `lock`, `StartLock`, `EndLock` | `lanes.py` `train_lock`; `train.py` `_train_run_lock` |
| `inCommit`, `Begin(l, closer)` | `lanes.py` `train_lock_closing` (hand close's commit) |
| `Begin`, `FFFail`, `Finish` | `train.py` `_run`: lane_merge mark before the fast-forward, undone on ff failure; `_fast_forward` |
| `Undo` | `lanes.py` `recover` / `recover_apply` (`recover-apply.lock`) |
| `Cleanup` | `lanes.py` `remove`: the lane's worktree and branch after the land |
| `Expire` | `bus.py` `LEASE_S`: a parked lane's claims lapse |

## Abstractions (not modelled)

- Time: the 20-minute lease lapse (`bus.LEASE_S`) is modelled only for a parked lane, as the `Expire` step (its lease
  ends unless a `Resume` retakes it). A building lane's lease is never expired. A landed lane's lease ends by `Release`.
  Renewal by an edit is not modelled, so `Expire` may fire where the code would renew.
- File level: leases are per lane, not per file or function.
- The bus lock and its timeouts. A refused second train is modelled as "the lock is busy".
- A person's git commits on main, outside Sampo's lock.
- `bus.release_return` is folded into `Release`.
- Deadlock checking is off (`-deadlock`): the model is allowed to stop once every lane is finished.

## Fairness

Fairness is per lane (`FairLane(l)`), not an existential or quantified `WF` over lanes. An existential `WF` was met by
one lane's steps while another lane's `Release` stayed enabled forever, which produced a false `LeaseReleased`
counterexample.

## Findings

- A crash between the land mark and the fast-forward leaves a landed-marked lane off trunk. The model's `Undo` is the
  behaviour a fix should have. Fixed in T-8355: `recover_apply` checks `landed()` before it removes a lane stamped
  `merged`; when the commits are not on trunk it undoes the stamp (a `lane_merge` undone event) and leaves the lane
  for review, so it is no longer removed.
