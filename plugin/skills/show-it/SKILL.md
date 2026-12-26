---
name: show-it
description: "Use whenever a visible change is about to close: shoot page, pane, output."
---

# Sampo: show it before you close it

Inspect the result before closing a visible change. A green test can miss a clipped label, a blank figure or a pane that overlaps at 40 columns.
Grounds: the user's most repeated steers, to check each screenshot like a designer (T-3755) and to count work as done once it is visible where they look (T-4188).

## The core

1. **Name the surface.** Identify the screen, pane, CLI output or docs figure. If nothing visible changed, say why and close as usual.
2. **Run the real thing.** Use realistic seeded data and the user's app or command.
3. **Capture it.**
   - Run `sampo shot FILE --scheme both --width 360,768,1440` for light and dark PNGs. Use `--frozen` for repeatable timing. Use a local file or localhost. Off-machine URLs require `--remote`.
   - Crawl for what a script can name (errors, overflow, a placeholder that never filled): `sampo smoke`.
   - README figure: `sampo readme shots` (it refuses a page that shows a private string), then `sampo readme check`.
   - Pane or CLI output: run it at 80 and at 40 columns, the empty case and the long one, and keep the real output.
   - A destructive command (a delete, a reset, a force push) is demoed with `sampo guard try "CMD"`: the real guard's verdict, never run.
4. **Check it like a designer.** Open each capture. Check both themes and three widths for empty slots, cut text and overlap. The full pass and its receipt line are in `../playbooks/references/ui/visual-qa.md`; a terminal's are in `../playbooks/references/ui/terminal-ui.md`.
5. **Fix what you find, then shoot again.** A capture taken before the last edit is stale.
6. **Put the proof in the close.** `sampo task evidence ID --step N --run "sampo shot index.html --scheme both --width 360,768,1440 --out DIR"` records the files, and a typed line records the look (`sampo task evidence ID --step N "eyeball DIR" "<views read, what was found>"`). A close with no image or output for a user-visible change says why none was possible.

## What counts as proof

Output of a command that ran, with its exit code, or an image file that exists and was opened. Not proof: "it looks fine", a screenshot of the code, a capture taken before the last edit, one width or one theme only.

## When there is no browser

No Chromium: `sampo shot` says so and installs nothing. Say so in the close, name the surfaces left unseen, and add a follow-up (`sampo capture`).
