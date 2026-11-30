---- MODULE lanes ----
(*
Abstract model of Sampo's lane, lease and train state machines (T-8207).

Maps to the code (plugin/lib/sampo/):
  lane states      lanes.py  (launch, return, stop/park, resume, accept, recover)
  leases           bus.py    (_claim takes a lease, release drops the lane's leases)
  train lock       lanes.py  train_lock / train_lock_closing; train.py _train_run_lock
  land order       train.py  _run: lane_merge mark BEFORE the ff, undo on ff failure
  fast-forward     train.py  _fast_forward (git merge --ff-only tip)
  crash recovery   sampo recover (the lane's mark is undone when no ff happened)
  cleanup          a landed lane's branch and worktree are removed after the land

Abstractions (what the model does NOT cover):
  - time: the 20 min lease lapse (LEASE_S) is modelled only for a parked lane (Expire); a building lane's
    lease is never expired, and a landed lane's lease ends by Release.
  - file-level overlap: leases are per lane, not per file/symbol.
  - the bus lock and its timeouts; a refused second train is modelled as "the lock is busy".
  - a person's git commits on main (outside Sampo's lock) are out of scope.
  - the release of a builder's leases on return (bus.release_return) is folded into Release.
*)
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  L1, L2,          \* the two lane ids (named so the fairness below can be written per lane)
  Mutant,         \* "none" = the code as written; or a seeded defect the checker must catch
  Recovery        \* "on": the model's sampo recover undoes a half-finished land (the fix; the code as written
                  \* lacks it, see README Findings); "off": it never does

Lanes == {L1, L2}

VARIABLES
  state,    \* [Lanes -> LaneStates]
  leased,   \* [Lanes -> BOOLEAN]: the lane's file lease is held
  branch,   \* [Lanes -> BOOLEAN]: the lane's branch (its work) still exists
  trunk,    \* SUBSET Lanes: lanes whose commits are on trunk
  lock,     \* Holders: the train lock's holder
  inCommit, \* Holders: the role whose trunk write is in flight
  pending,  \* Lanes \cup {"none"}: the lane of that in-flight write
  writes    \* Seq(Lanes): the trunk writes, in order

vars == <<state, leased, branch, trunk, lock, inCommit, pending, writes>>

Roles == {"train", "closer"}           \* a train run, or a hand close's commit
Holders == {"none"} \cup Roles
LaneStates == {"idle", "building", "returned", "accepted", "stopped", "landed"}

TypeOK ==
  /\ state \in [Lanes -> LaneStates]
  /\ leased \in [Lanes -> BOOLEAN]
  /\ branch \in [Lanes -> BOOLEAN]
  /\ trunk \subseteq Lanes
  /\ lock \in Holders
  /\ inCommit \in Holders
  /\ pending \in Lanes \cup {"none"}
  /\ writes \in Seq(Lanes)

Init ==
  /\ state = [l \in Lanes |-> "idle"]
  /\ leased = [l \in Lanes |-> FALSE]
  /\ branch = [l \in Lanes |-> FALSE]
  /\ trunk = {}
  /\ lock = "none"
  /\ inCommit = "none"
  /\ pending = "none"
  /\ writes = <<>>

\* ---- lane lifecycle -------------------------------------------------------

Launch(l) ==
  /\ state[l] = "idle"
  /\ state' = [state EXCEPT ![l] = "building"]
  /\ leased' = [leased EXCEPT ![l] = TRUE]
  /\ branch' = [branch EXCEPT ![l] = TRUE]
  /\ UNCHANGED <<trunk, lock, inCommit, pending, writes>>

Return(l) ==
  /\ state[l] = "building"
  /\ state' = [state EXCEPT ![l] = "returned"]
  /\ UNCHANGED <<leased, branch, trunk, lock, inCommit, pending, writes>>

Accept(l) ==
  /\ state[l] = "returned"
  /\ state' = [state EXCEPT ![l] = "accepted"]
  /\ UNCHANGED <<leased, branch, trunk, lock, inCommit, pending, writes>>

\* a builder dies, a red gate or a merge conflict parks the lane; its branch and lease stay
Stop(l) ==
  /\ state[l] \in {"building", "returned", "accepted"}
  /\ state' = [state EXCEPT ![l] = "stopped"]
  /\ UNCHANGED <<leased, branch, trunk, lock, inCommit, pending, writes>>

\* sampo lane resume: the parked lane builds again from its kept branch, retaking its lease
Resume(l) ==
  /\ state[l] = "stopped"
  /\ branch[l]
  /\ state' = [state EXCEPT ![l] = "building"]
  /\ leased' = [leased EXCEPT ![l] = TRUE]
  /\ UNCHANGED <<branch, trunk, lock, inCommit, pending, writes>>

\* the lane's file leases end once it has landed (bus.release)
Release(l) ==
  /\ state[l] = "landed"
  /\ leased[l]
  /\ leased' = [leased EXCEPT ![l] = FALSE]
  /\ UNCHANGED <<state, branch, trunk, lock, inCommit, pending, writes>>

\* the 20 min lease lapse of a parked lane (bus.LEASE_S, unless an edit renews it): an environment step
Expire(l) ==
  /\ state[l] = "stopped"
  /\ leased[l]
  /\ leased' = [leased EXCEPT ![l] = FALSE]
  /\ UNCHANGED <<state, branch, trunk, lock, inCommit, pending, writes>>

\* a landed lane's branch and worktree go once its commits are on trunk
Cleanup(l) ==
  /\ state[l] = "landed"
  /\ l \in trunk
  /\ branch[l]
  /\ branch' = [branch EXCEPT ![l] = FALSE]
  /\ UNCHANGED <<state, leased, trunk, lock, inCommit, pending, writes>>

\* seeded defect: a parked lane's branch is removed (the lane can no longer resume)
CleanupStopped(l) ==
  /\ Mutant = "cleanStopped"
  /\ state[l] = "stopped"
  /\ branch[l]
  /\ branch' = [branch EXCEPT ![l] = FALSE]
  /\ UNCHANGED <<state, leased, trunk, lock, inCommit, pending, writes>>

\* ---- train lock -----------------------------------------------------------

StartLock(r) ==
  /\ r \in Roles
  /\ lock = "none"
  /\ inCommit = "none"
  /\ lock' = r
  /\ UNCHANGED <<state, leased, branch, trunk, inCommit, pending, writes>>

EndLock ==
  /\ lock \in Roles
  /\ inCommit = "none"
  /\ lock' = "none"
  /\ UNCHANGED <<state, leased, branch, trunk, inCommit, pending, writes>>

\* ---- land: mark the lane landed, then fast-forward trunk (train.py _run) --

\* the lane is marked landed before the fast-forward; the trunk write is then in flight
Begin(l, r) ==
  /\ state[l] = "accepted"
  /\ inCommit = "none"
  /\ pending = "none"
  /\ (lock = r \/ Mutant = "unlockedBegin")
  /\ state' = [state EXCEPT ![l] = "landed"]
  /\ inCommit' = r
  /\ pending' = l
  /\ UNCHANGED <<leased, branch, trunk, lock, writes>>

\* the fast-forward succeeds: trunk has the lane
Finish ==
  /\ inCommit \in Roles
  /\ pending \in Lanes
  /\ trunk' = trunk \cup {pending}
  /\ writes' = Append(writes, pending)
  /\ inCommit' = "none"
  /\ pending' = "none"
  /\ UNCHANGED <<state, leased, branch, lock>>

\* the fast-forward is refused: the mark is undone and the lane is accepted again (train.py)
FFFail ==
  /\ inCommit \in Roles
  /\ pending \in Lanes
  /\ state' = [state EXCEPT ![pending] = "accepted"]
  /\ inCommit' = "none"
  /\ pending' = "none"
  /\ UNCHANGED <<leased, branch, trunk, lock, writes>>

\* a process dies: its flock is released and its in-flight write is abandoned
Crash ==
  /\ lock # "none" \/ inCommit # "none"
  /\ lock' = "none"
  /\ inCommit' = "none"
  /\ pending' = "none"
  /\ UNCHANGED <<state, leased, branch, trunk, writes>>

\* sampo recover: a landed lane whose fast-forward never happened is accepted again.
\* It takes its own lock (recover-apply.lock, lanes.py), not the train lock, so only this lane's
\* in-flight write blocks it: a guard on any write would let other lanes' commits starve it.
Undo(l) ==
  /\ Recovery = "on"
  /\ state[l] = "landed"
  /\ l \notin trunk
  /\ pending # l
  /\ state' = [state EXCEPT ![l] = "accepted"]
  /\ UNCHANGED <<leased, branch, trunk, lock, inCommit, pending, writes>>

\* ---- the whole system ----------------------------------------------------

Next ==
  \/ \E l \in Lanes :
       Launch(l) \/ Return(l) \/ Accept(l) \/ Stop(l) \/ Resume(l) \/ Release(l) \/ Expire(l)
       \/ Cleanup(l) \/ CleanupStopped(l) \/ Undo(l)
       \/ \E r \in Roles : Begin(l, r)
  \/ \E r \in Roles : StartLock(r)
  \/ EndLock \/ Finish \/ FFFail \/ Crash

\* weak fairness per lane. Written per lane, not as \A l: an existential WF over the lanes is met by
\* one lane's steps while another lane's Release stays enabled forever (found by TLC, 2026-11-29).
FairLane(l) == WF_vars(Release(l)) /\ WF_vars(Cleanup(l)) /\ WF_vars(Undo(l))

Fairness ==
  /\ WF_vars(Finish)
  /\ WF_vars(EndLock)
  /\ FairLane(L1) /\ FairLane(L2)

Spec == Init /\ [][Next]_vars /\ Fairness

\* ---- safety invariants ----------------------------------------------------

\* no double land: each lane is written to trunk at most once
NoDoubleLand ==
  \A i, j \in 1..Len(writes) : i # j => writes[i] # writes[j]

\* a trunk write is in flight only under the lock that its role holds:
\* no closer commit while a train runs, no commit at all without the lock
CommitUnderTrainLock == inCommit \in {"none", lock}

\* a lane that is not landed keeps its branch, so it can still resume or land
NoLaneLost ==
  \A l \in Lanes :
    state[l] \in {"building", "returned", "accepted", "stopped"} => branch[l]

\* a building lane holds its lease
LeaseWhileBuilding ==
  \A l \in Lanes : state[l] = "building" => leased[l]

\* trunk only has lanes that were accepted and landed
TrunkFromLanes ==
  \A l \in trunk : state[l] = "landed" \/ branch[l] = FALSE

\* ---- liveness -------------------------------------------------------------

\* every landed lane's lease is released (unless the land is undone meanwhile)
LeaseReleased ==
  \A l \in Lanes :
    (state[l] = "landed") ~> (leased[l] = FALSE \/ state[l] # "landed")

\* no landed lane is left off trunk for good (a crash mid-land is recovered)
NoLandedLost ==
  \A l \in Lanes :
    (state[l] = "landed" /\ l \notin trunk) ~> (l \in trunk \/ state[l] # "landed")

====
