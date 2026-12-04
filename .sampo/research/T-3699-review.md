**Verdict:** approve with nits. The one finding that matters is an unmeasured cost on an idle Board: it reads every collector every 30 s and redraws each time. I could not run tests or measure CPU, so cost claims below are from reading the code.

## lens: operator
- MEDIUM — `plugin/lib/sampo/smithboard.py:297-348` (with `smithtui.py` `_loop`) — While the Board is on screen in main mode, `fresh()` asks for a new read every 30 s, even with no run live. Each read runs every `live.COLLECTORS` entry. That includes the `nvidia-smi` subprocess (`live.py:82`), the Ollama and Jeff HTTP calls (`live.py:397-406`), the whole-machine `/proc` scan in `part_cpu`, and a 1500-event tail. Every new snapshot bumps `rev`, so `_loop` redraws and writes to the terminal. That contradicts AC (e), "an idle screen writes nothing after its first frame". Cost at scale: 120 reads/hour per TUI, times N open TUIs, times hours. The Feed's own docstring calls a cold read seconds of CPU, and the diff records no warm-read number. `test_a_still_screen_draws_nothing` uses no feed, so it cannot catch this. — Fix: read only while a run is live. Otherwise back off to several minutes, or redraw only when the snapshot differs. Add a test with a real `Feed` plus a measured warm-read cost. — confidence medium (static read, not measured).
- LOW — `plugin/lib/sampo/smithtui.py:4696` — A tui.toml that sets only `widths`, `heights`, `narrow` or `narrow_below` keeps the Board (`grid` is cleared only for `top` or `columns`), so those keys silently do nothing. — Fix: also clear `grid` for those keys, or log "ignored on the Board". — confidence medium.

Operator checks that passed:
- A user's `theme=` still selects its palette.
- A tui.toml containing `[[rule]]` opens on the text view (`self.board = not cfg.get("rules")`).
- A tui.toml with `columns` or `top` falls back to the text panels.
- NO_COLOR uses the mono theme, and `--plain` goes through `run_plain` with no Board code. Tests cover both.
- Motion is capped at 10 fps.

## lens: design
- LOW — `.fm-scratch/img/qa7-board_paper-mid.png`, panel 01 — The red progress bar sits on the bottom bracket line, so the footer looks cut. — Fix: reserve one row above the bracket. — confidence low-medium (screenshot only).
- LOW — `.fm-scratch/img/qa7-board-wide.png`, panel 09 STATE — The right column is mostly empty. — Fix: let the panel's rows span the width or add a second column. — confidence medium.
- LOW — `.fm-scratch/img/qa7-board-narrow.png` — At 80x24 only panel 01 shows plus "↓ 8 more". The header drops `+56 −3` and TOKENS without any marker. — Fix: add a "…" or keep the diff stat. — confidence medium.

The wide and tall layouts are otherwise coherent: chips, UPPERCASE titles and corner brackets are consistent, and no lines overflow. The two issues the main session already noted are not repeated.

## Acceptance criteria
- (a) Met. `DEFAULTS["preset"]="board"`, and the palette comes from `_board()` reading `board-tokens.json`. night, paper and classic stay selectable.
- (b) Not met as worded. The Board has nine panels (01 THE LOOP to 09 STATE), not six named REQUEST to SAMPO. Each panel has a chip, title and footer. Either the criteria or the delivery needs correcting.
- (c) Met per screenshots: 3x3 wide, 2x2 at paper-mid, one column tall, one panel at 80x24. Not run by me.
- (d) Met by the tests I read (`test_every_colour_depth_and_no_colour`, `test_plain_prints_the_run_as_lines`). The SVG snapshot was not verified.
- (e) Partly met. The 10 fps cap and the 10 s still redraw hold. The idle Feed redraw is a gap (see operator).
- (f) Not verifiable: I cannot run tests.

## Implicit decisions
- The Board is the default preset, and `v` toggles it.
- A `[[rule]]` or a `columns`/`top` layout turns the Board off.
- The Feed polls every collector every 30 s, with stats every 600 s.
- `STILL_REDRAW` is 10 s.
- The fps cap is 10.
- The Board has nine panels.
- `rounded` borders draw square.
- sha1 is used only for a cache filename.

## Not checked
- Test execution and CPU measurement (no shell).
- `smithboard.py` diff lines 540–1550, the golden fixtures, `board.js`, the CSS and the docs.
- The SVG snapshot output.

The pre-audit's `console.log` flag is dismissed. `plugin/tests/test_board.py:207` and `:260` sit inside embedded Node scripts that print JSON for Python to parse, so they are not debug leftovers.

**Noticed:** AC says six panels but nine shipped, so the task text needs updating. No test exercises a real `Feed` for idle writes or cost.
