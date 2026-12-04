# T-6855 review, two passes (fm-reviewer)

## Pass 1 (diff before fixes)
- intent HIGH: art engine unwired (no card calls engine_body). Captured: T-7379 (wire into cards) and T-7379's sibling follow-up.
- intent MEDIUM: layout grammars per panel kind not built, only overlays. Captured: T-7378.
- intent LOW: _shaded filled with T.bg lightened light panels. FIXED: fill is T.ink; test_shaded_bands_are_ink_so_they_darken_on_both_schemes.
- edge LOW: --treatment silently dropped with --html/--term/plan/kinds/sample. FIXED: cmd_panels raises UsageError; test Flags.
- performance LOW: no NUMBERS line for the cli.py hot path. Recorded as NUMBERS: none (one add_argument in _build_parser).
- Noticed: sketch docstring said "ghost line" but code draws hatch. FIXED.

## Pass 2 (diff after fixes)
- Verdict: the three first-pass fixes are met. Adversary: ok. Edge: ok by reading.
- intent MEDIUM: treatments are opt-in (default none), so default output is unchanged. Decision recorded: opt-in keeps existing renders byte-identical; every kind has all six treatments available.
- intent MEDIUM: engine has five kinds; isometric scenes and illustrated mechanism drawings absent. Captured as a follow-up for more engine kinds.
- nit: treatment names duplicated in cli.py choices and panels.TREATMENTS. Not changed (importing panels in the parser costs the hot path).
