---
name: show-it
description: "Use whenever a visible change is about to close: shoot page, pane, output."
---

# Sampo: show it before you close it

Green tests say the code does what the tests ask. Only the surface the user sees says it looks right: a cut label, an empty box, a pane that overlaps at 40 columns, a README figure of a blank page. Loaded when a user-visible change is about to close, or on "show it", "screenshot the change", "check the page like a designer".

## The core

1. **Name the surface.** A web page or app screen; a terminal pane or status line; a command's CLI output; a README or docs figure. A change that touches none (a refactor, a log line, a config key) needs no proof: say so in one line and close as usual.
2. **Run the real thing.** The app or command as the user runs it, on seeded realistic data, never a mock: an empty screen proves nothing.
3. **Capture it.**
   - Page or screen: `sampo shot URL|FILE --scheme both --width 360,768,1440` writes a PNG per width in light and dark; `--frozen` fixes the clock so a rerun matches.
   - Crawl for what a script can name (errors, overflow, a placeholder that never filled): `sampo smoke`.
   - README figure: `sampo readme shots` (it refuses a page that shows a private string), then `sampo readme check`.
   - Pane or CLI output: run it at 80 and at 40 columns, the empty case and the long one, and keep the real output.
4. **Check it like a designer, by looking.** Open each capture; an image is not read until it is opened. Hunt for empty slots, cut text, overlap, both themes and three widths. The full pass and its receipt line are in `../playbooks/references/ui/visual-qa.md`; a terminal's are in `../playbooks/references/ui/terminal-ui.md`.
5. **Fix what you find, then shoot again.** A capture taken before the last edit is stale.
6. **Put the proof in the close.** `sampo task evidence ID --step N --run "sampo shot URL --scheme both --out DIR"` records the files, and a typed line records the look (`sampo task evidence ID --step N "eyeball DIR" "<views read, what was found>"`). A close with no image or output for a user-visible change says why none was possible.

## What counts as proof

Output of a command that ran, with its exit code, or an image file that exists and was opened. Not proof: "it looks fine", a screenshot of the code, a capture taken before the last edit, one width or one theme only.

## When there is no browser

No Chromium: `sampo shot` says so and installs nothing. Say so in the close, name the surfaces left unseen, and add a follow-up (`sampo capture`).
