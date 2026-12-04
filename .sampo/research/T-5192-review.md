Verdict: changes needed (one MEDIUM, fixed). Fold, allowance and held-list paths correct.

## lens: intent
- MEDIUM triggers.py foldable(): still excluded only SECURITY and urgent, so a discovered PERFORMANCE capture with --parent or a named unlanded lane folded into the lane's round. Fixed: foldable excludes PERFORMANCE; test_lanes urgent/security loop gained a PERFORMANCE --parent case; test_express_fold pins foldable.
- Criteria met on the fold path; lane path met after the fix.

## lens: adversary
- ok. The destructive sink at triggers.py held-list removal is bounded to the constant HELD_FILE basename; source and type are normalized before fold.

## Other observations
- test_express_fold append assertion read the Log section; now reads Follow-ups captured. Fixed.
- test_express_fold capture check passed with --anyway (which skips the fold); replaced with a CLI capture naming an open scope, no --anyway. Fixed.
- lane_only() keeps SECURITY out of lanes but not PERFORMANCE: left as is (routing, not the fold); open question.
- cli.py --parent help still says only SECURITY or --urgent files a task: captured as T-6452.
- PERFORMANCE skips the daily allowance and has no cap (express by design, T-5023).
