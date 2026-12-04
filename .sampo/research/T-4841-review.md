**Verdict: changes needed.** One MEDIUM (uninstall leaves the new link behind) and two LOWs. The README corrections I checked are all true, and no private detail was added. I did not run any tests, since I was read-only.

## lens: adversary / operator

- MEDIUM — plugin/lib/sampo/setup.py:457-459 (uninstall-user) — Uninstall removes only the `fm` link, so `~/.local/bin/sampo` is left behind after `plugin/uninstall.sh` or `sampo uninstall-user`. The diff adds the link at setup.py:74-84 and README.md:198-201 then says "every change … can be undone exactly." Install → uninstall leaves `~/.local/bin/sampo` → `<checkout>/plugin/bin/sampo`. That is a round-trip break, and the manifest records neither link. Fix: in cmd_uninstall, also unlink `dirname(fm_link)/sampo` when `realpath` equals `realpath(dirname(fm_target)/sampo)`, with the same "ours only" test. Add it to `plan_install`'s action list (setup.py:229-232, which names only fm) and to the uninstall dry-run. Add a round-trip test. Confidence: high.
- LOW — plugin/lib/sampo/doctor.py:1249-1272 — `check_fm_link` and `_login_fm` look only at `fm`. README.md:160 says `sampo doctor` fails when a new terminal can't find sampo. When a foreign `sampo` is kept (the design), or the link is missing or points at another checkout, doctor still says PASS. Fix: check `sampo` the same way, with a WARN when a different one wins in a login shell. Confidence: medium-high.
- LOW — plugin/lib/sampo/setup.py:62 — the repair regex `(foreman|sampo).*/plugin/bin/(fm|sampo)$` is unanchored. Question (a) asked whether it is enough: for ordinary foreign tools, yes. A foreign `sampo` needs a dangling target that ends in `/plugin/bin/(fm|sampo)` and has "foreman" or "sampo" anywhere before it. Failing input: `~/.local/bin/sampo -> ~/sampo-other/plugin/bin/sampo` (removed). It would be repointed, though only ever a dangling link and never a file or a working link. The old rule needed "foreman", and adding "sampo" widens it to any path component like `~/x/plugin/bin/fm`. Fix: require a whole path component, e.g. `(^|/)(foreman|sampo)(/|[^/]*/)`. Add a test for `~/x/plugin/bin/fm`. Confidence: medium.

## lens: maintainer

- LOW — plugin/lib/sampo/hooks.py:808-810 — `ensure_fm_link()` now returns the sampo link when only sampo was made, but the `fm_link` event still logs `target` as `bin/fm`. smithtui.py:3665-3667 says "a new terminal finds fm" and "~/.local/bin/fm is there already" for a sampo-only link. Fix: log the made link's own target, or use `ensure_fm_links` and log each. Confidence: high.

## Acceptance criteria

- **Verdict list appended to the research note:** not verifiable from the diff, since the note is outside it.
- **Clean install puts both fm and sampo on PATH, pinned by a test:** met. `ensure_fm_links` plus the `install.sh:200-204` branch cover both install paths, and `test_install.py` pins it. The Claude branch now calls the link step too. Not run here.
- **Doc checks green:** not verifiable here.

## README spot-checks (all true against the code)

- Young-package window is 14 days: deps.py:18 `YOUNG_DAYS = 14`.
- Motion setting takes `reduced`, with `calm` as the old word: plugin.json:39-44 and register.tsx:668.
- `freshTokens` defaults to 200000, whichever threshold comes first, 0 turns each off: register.tsx:477-482 and :664.
- Sandbox default domains: sandbox.py:423-449 (GitHub, the project's hosts, non-local model endpoints).
- Ward never-grantable list is `state-direct`, `self-authorize`, `confine`, `brief`: fmguard.py:36.
- Also true: the `foreman-lessons` folder (recall.py:1211), the `rules/foreman.md` link (setup.py:50), the mascot default `sampo`, and the `classic` and `classic_paper` themes.
- No private detail in README or the SVGs: the only hits are public GitHub URLs. The new SVG line 2 is about 101 characters at 13px, which fits the 816px box.

## Implicit decisions

- The sampo link follows fm's target folder, and no `plugin/bin/sampo` means no link.
- `ensure_fm_link` keeps its old name and now returns the first link made.
- `install.sh` links in the Claude branch too, even if `install-user` failed.

## Not checked

- Test runs, the README's other findings, the SVG renders, and `install.sh` under shellcheck.

**Noticed:**
- plugin/lib/sampo/setup.py:266-268 — `cmd_install` makes the fm link without recording it in the manifest, so uninstall relies on a `realpath` match.
- plugin/tests/test_install.py:289-297 — the install-script test greps source text and does not run the script.
