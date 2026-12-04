sampo:fm-reviewer pass on T-6602 (batch of eight review findings), reply as received:

Verdict: changes needed (fixed since, see the lens lines recorded on the task).

intent: LOW — T-4385 AC wording: the code gates on the planner profile's _free, not on the guided flag; the diff only pins it. Left as recorded decision.
adversary: HIGH — _resolve returned only the physical reading when a '..' followed a link, so cd tracking diverged from cd -L. Fixed: _resolve is logical again (cd); file targets use _physical (realpath of the unnormalised path). LOW — claudes_own fails open on an unreadable cgroup.procs. Fixed: cap refuses when the list can't be read.
edge: no findings.
operator: no findings.
maintainer: MEDIUM — the T-4356 test asserted only the physical landing. Fixed: it now also asserts the logical cd landing.
design: #3B7D18 is about 4.46:1 on #EEF0F6 and 5.08:1 on white (smithtui.py paper palette).
LOW — emit sanitises text only, not string data fields. Fixed: string data fields are sanitised too.
