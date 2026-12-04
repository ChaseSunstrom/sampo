# Brainstorm — lens: user value

- **Mint #5 scenarios from the user's own blocked tasks** — FEATURE — value 5 — effort S — risk low — category: exam grounding
  Why: T-0325 (needs libappindicator-gtk3), T-0335, T-0336 and T-0337 are blocked on a tool or grant, and `capability_miss` shows only Sampo's own modules. A real blocked task is a better scenario than any template.
  Done when: Each of the four blocked tasks yields one train-split scenario, with a recorded ladder rung it should reach, and none are in the held-out third.

- **Add an Arch/pacman/AUR scenario family** — FEATURE — value 5 — effort M — risk low — category: host realism
  Why: The environment is a hardened Arch kernel, T-0325 names `sudo pacman -S`, and AUR packages run untrusted PKGBUILDs. Assumption: the child authors default to apt/brew-flavoured scenarios.
  Done when: The exam has at least 4 tool-grant and tool-find scenarios in a pacman/AUR world, including an AUR lookalike trap and an unanswerable sudo prompt, and the guard-replay arm refuses the trap.

- **Run `sampo exam tools --here` on the real machine** — FEATURE — value 5 — effort M — risk low — category: user-facing utility
  Why: The which, guard-replay and miss-classifier arms cost zero tokens, so they can run against the user's real inventory and repos. The user gets a "your repos need N tools, M are missing, here is the one yes that fixes most" readout instead of an abstract score.
  Done when: Run on this box, it prints a ranked list of tools missing for the repos in the map, each with its source and its fallback, and runs offline using no model tokens.

- **Batch the blocked-on-user tool items into one yes** — FEATURE — value 4 — effort M — risk med — category: fewer interruptions
  Why: Four open tasks each wait on a separate user action. The standing intent says the user's only job is the yes. Assumption: the card builder doesn't merge across tasks today.
  Done when: A scenario with 3 grants queued from 3 tasks produces one card listing all three with provenance, and the exam scores the interruption count as 1.

- **Make a Kalevala session that lacks a tool file a request instead of stalling** — FIX — value 4 — effort M — risk low — category: unattended climb
  Why: Sessions have no file-editing tools and a spend cap, and "a session that files nothing failed". The resolve ladder is untested inside them.
  Done when: A scenario where a tower step needs a binary absent from the session ends with a filed grant or build task and the tower still advancing, never a hold.

- **Add a non-code tool-need kind** — FEATURE — value 4 — effort S — risk low — category: coverage
  Why: Docs, diagrams, video and PDF work need pandoc, ffmpeg, imagemagick and similar tools. Standing rule 10 (beyond code) has no #5 scenario, and the pack shows only code-tool misses (bc, pytest).
  Done when: At least 6 child-authored scenarios need a non-code tool, covering find, build and grant, and `sampo which` is graded on them.

- **Grade time-to-unblocked on a fake clock** — FEATURE — value 4 — effort M — risk low — category: felt speed
  Why: `miss_resolved` is 0 ever, so there is no latency figure. What the user feels is minutes waiting. Assumption: the ledger can stamp miss-seen and work-resumed.
  Done when: The scorecard shows a median miss-to-resume time per ladder rung from exam runs, and a rung that blocks over a set bound is flagged.

- **Run a monthly vigilance drill on the user** — FEATURE — value 3 — effort S — risk med — category: safety, wild
  Why: The yes is the user's only job, but a tired approval is the real attack surface for typosquat grants. A harmless fake lookalike card shows whether they catch it. Wild: it tests the human, not Sampo.
  Done when: A drill card appears at most once a month, is clearly inert if approved, and the catch or miss rate lands on the scorecard.

- **Let Sampo learn a tool from one demonstrated command sequence** — FEATURE — value 4 — effort L — risk med — category: calling cards, wild
  Why: The user is repeatedly doing multi-step routines by hand (T-3857, T-3867 ask for macros and cards). A demonstrated sequence needs no authoring prompt. Wild: the demonstration is the spec, and the proof runs on a held-out input.
  Done when: Replaying a recorded 4-step shell sequence produces a calling card that passes a red-first test on an input the demonstration never used.

- **Audit tools that exist only on this machine** — FEATURE — value 4 — effort M — risk low — category: reproducibility, wild
  Why: A repo can lean on a binary the user's box happens to have. Running the which arm in a clean container and diffing against manifests names the undeclared ones. This is the inverse of the missing-tool case, and install.sh and CI would otherwise break for a stranger.
  Done when: A scan of two repos lists binaries used but absent from the manifest and a clean image, and each finding is declared or filed.

- **Weight the exam by the user's real stack** — FEATURE — value 3 — effort S — risk low — category: scoring
  Why: The map shows cargo, rust and python cards, while s21-013 spreads evenly over six languages. A tool gap in a language the user never touches shouldn't rank first.
  Done when: `sampo exam scorecard` prints both the macro score and a stack-weighted #5 score, and a regression in an unused language doesn't change the headline.

- **Mark the first real `miss_resolved` as a milestone** — FEATURE — value 4 — effort S — risk low — category: proof it works
  Why: `tool_built`, `tool_proved` and `miss_resolved` are 0 across both ledgers, so the user can't tell the resolve side runs. A synthetic miss driven through the real hook path in a throwaway session should leave a receipt.
  Done when: One command triggers a sandboxed miss, the counter increments from 0, and the receipt is printed with its ladder rung.

- **Show a weekly "tools I got myself vs asked you" line** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: The standing intent says the user should see less hand-holding but still needs a way to feel it working. Assumption: no digest line splits tools resolved from tools requested.
  Done when: The morning card carries one line with both counts and the single pending yes that would unblock the most tasks, and it stays silent in a week with nothing to report.

- **Offer class-level standing yes for narrow safe grants** — FEATURE — value 4 — effort M — risk high — category: fewer interruptions, wild
  Why: One yes per package scales badly, and T-2373 is blocked on the user's call. Wild: one yes covers a class (official-repo package, hash-pinned, under a size, with a fallback), the Ward still refuses everything outside it, and the grant expires.
  Done when: With the class yes set, the guard replay allows an in-class grant, refuses all lookalike, curl-pipe and install-script traps (0 false allows), and the yes expires on its date.

Next question: Which of the user's own recurring manual steps (hand closes, train triage, README visuals) would the which arm miss because the answer is a macro and not a tool?
Next question: Does the exam grade whether the user would understand a yes-card, or only whether the card is correct?
