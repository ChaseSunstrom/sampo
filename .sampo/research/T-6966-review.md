T-6966 review pass (sampo:fm-reviewer, one pass, lenses intent / adversary / edge)

Verdict: approve with nits. No HIGH or MEDIUM finding survived verification.

intent: LOW — lanepilot.py gate comment said "no return check here" while a 30-min return check follows. Fixed (comment rewritten to match the code).
adversary: nothing found. All destructive sinks cleared (os.remove guarded by T-\d+, realpath, same-folder checks; kill refuses non-int and pid<=1; rmtree targets are mkdtemp dirs).
edge: LOW — the new no-return wait reason lacks GATE_REFUSED, so the sweep counts it as an exception try and a 45-min cooldown at the tip. Decided, not changed: a time-based wait cannot be a gate key (that key moves only with brief or tip, so the lane would strand); the 30-min window is shorter than the 45-min cooldown, so the wait cannot reach the 3-try cap. Cost: up to 15 min more delay at that tip. Recorded with sampo decide.
Not checked by the reviewer: pilot-gate performance (one extra awaiting scan per no-return gate call; the gate runs only in pilot runs).
