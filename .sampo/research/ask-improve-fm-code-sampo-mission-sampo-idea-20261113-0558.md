# Research: Improve fm code: sampo mission + sampo ideas from the user's friction

Asked 2026-11-13 · 3 sub-question(s) · 31 claims: 27 quote found, 2 quote not found, 2 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.

## Already known (fm recall)
- [recalled] T-3155 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] T-3085 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] research ask-improve-the-hooks-sampo-mission-sampo-id-20261112-0620: Asked 2026-11-12 · 3 sub-question(s) · 24 claims: 16 quote found, 3 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] T-1332 [FEATURE M, done, 2 steps] Foreman notices on its own when a feature area needs a brainstorm and an improvement round — lesson: Friction is a signal to act on, not only to answer: a complaint about a feature should queue an improvement round on it without being asked
- [recalled] research mission-20261110-232409: Request: we will want massive improvements in all areas, such as your ability to think, reason, find issues/problems before I do, speed, effeciency, cost, etc. and not just simple things, but genuinely good, groundbreaking, keep improving on them, and again, this is something I shouldn't even need to say [stale: plugin/tests/bench_hooks.py changed since it was written]

## What is the "sampo" mission/framework (e.g., the Sampo changesets/versioning tool or related project) and what are its core concepts, conventions, and typical workflows that a code-improvement effort should align with?
- ✗ [read] Sampo is an open-source Rust tool that automates changelogs, versioning and publishing for monorepos, and it is inspired by Changesets and Lerna. — https://github.com/bruits/sampo "automates changelogs, versioning, and publishing for monorepos" (primary, unknown; not found: the quoted words aren't on the page) · single source
- ? [read] The core workflow is three commands: `sampo add` records a changeset, `sampo release` bumps versions and writes changelogs, and `sampo publish` publishes and tags. — https://github.com/bruits/sampo "sampo add" (primary, unknown; unchecked: quote too short to check (under 4 words)) · single source
- ✓ [read] Pending changesets are stored in `.sampo/changesets`, and the CLI README says to run commands from the repo root. — https://github.com/bruits/sampo/blob/main/crates/sampo/README.md "Pending changesets are stored in the `.sampo/changesets` directory." (primary, unknown; quote found) · single source
- ✓ [read] A changeset references a package by its canonical `<ecosystem>/<name>` identifier. — https://github.com/bruits/sampo/blob/main/crates/sampo/README.md "Packages are referenced by their canonical identifier (`<ecosystem>/<name>`)." (primary, unknown; quote found) · single source
- ✓ [read] Behavior is configured in `.sampo/config.toml`, which `sampo init` creates inside the `.sampo` directory. — https://github.com/bruits/sampo/blob/main/crates/sampo/README.md "The `.sampo/config.toml` file allows you to customize Sampo's behavior." (primary, unknown; quote found) · single source
- ✓ [read] Versions follow strict SemVer, with three bump levels (major, minor, patch). — https://github.com/bruits/sampo/blob/main/crates/sampo/README.md "Versions follow the `MAJOR.MINOR.PATCH` format with three bump levels:" (primary, unknown; quote found) · single source
- ✓ [read] Pre-releases are managed with `sampo pre`. Packages can be grouped as "fixed" (shared version level) or "linked" (highest bump in the group), and a package can't be in both. — https://github.com/bruits/sampo/blob/main/crates/sampo/README.md "Packages cannot appear in both `fixed` and `linked` configurations." (primary, unknown; quote found) · single source
- ? [read] A GitHub Action runs release and publish in CI through a release PR that is published when merged. It supports multiple ecosystems, including Rust, npm, Hex, PyPI, Packagist, Maven and RubyGems. — https://github.com/bruits/sampo "Rust (Crates.io)" (primary, unknown; unchecked: quote too short to check (under 4 words)) · single source

Against:
- ✗ [read] I did not find a "Sampo mission" or "Sampo ideas" framework tied to the user's `fm` code. This answer assumes "sampo" means the bruits/sampo changeset tool. The name could instead refer to something in the user's own project, such as the Finnish mythological Sampo, or an internal mission document. The page I fetched also doesn't say that `fm` uses Sampo. — https://github.com/bruits/sampo "automates changelogs, versioning, and publishing for monorepos" (primary, unknown; not found: the quoted words aren't on the page)

Open:
- Does the user's `fm` repo contain a `.sampo/` directory or a "sampo mission" doc? Checking the local files would settle what "sampo" means.
- What is the exact changeset markdown front-matter syntax? The fetched summary did not show it.
- What are the publication or update dates of the pages? GitHub did not show them, and I did not check the repo's recent releases.
- What does "ideas from the user's friction" mean in practice? I did not find a source for it.

## What are common sources of user friction in CLI/agent-style developer tools (like "fm" code), and what established methods exist for capturing, categorizing, and turning that friction into concrete improvement ideas?
- ✓ [read] Silence or unresponsiveness is a documented friction source in CLIs, and the guide sets a responsiveness expectation. — https://clig.dev/ "A command is saying too little when it hangs for several minutes and the user starts to wonder if it's broken." (primary, unknown; quote found) · single source
- ✓ [read] Unhelpful or raw error output is another friction source. The recommended fix is to catch expected errors and rewrite them for humans. — https://clig.dev/ "Catch errors and rewrite them for humans." (primary, unknown; quote found) · single source
- ✓ [read] Poor discoverability is a friction source. Help text should lead with examples and suggest next commands. — https://clig.dev/ "Users tend to use examples over other forms of documentation, so show them first in the help page," (primary, unknown; quote found) · single source
- ✓ [read] The CLI guidelines name discoverability traits that can serve as a checklist when auditing friction. — https://clig.dev/ "Discoverable CLIs have comprehensive help texts, provide lots of examples, suggest what command to run next," (primary, unknown; quote found) · single source
- ✓ [read] The CLI guidelines recommend capturing friction from newcomers and outsiders, who see problems that maintainers no longer notice. — https://clig.dev/ "Invite usability feedback from outsiders and people who are new to your project." (primary, unknown; quote found) · single source
- ✓ [read] A friction log is the established capture method. It is a narrative of one task, not a list of isolated bugs. — https://developerrelations.com/guides/an-introduction-to-friction-logging "A friction log is a document that lists all the little stuff that makes the tool hard to use" (secondary, unknown; quote found) · single source
- ✓ [read] The Google-style template has a header (logger, platform, date, products) and a short scenario. The body logs each step, command and reaction. — https://developerrelations.com/guides/an-introduction-to-friction-logging "The rest of the document is a log of what you did and any reactions you have while you work through the use case." (secondary, unknown; quote found) · single source
- ✓ [read] Categorization in friction logs uses a three-colour severity scheme. Green is delightful, yellow is frustrating, and red is a would-have-given-up blocker. — https://developerrelations.com/guides/an-introduction-to-friction-logging "Places where you would have given up if this wasn't your job." (secondary, unknown; quote found) · single source
- ✓ [read] Logs only produce improvements if routed to people who can act. They can be linked to existing bugs or filed as new ones. — https://developerrelations.com/guides/an-introduction-to-friction-logging "Friction logs do no good unless you share them with people empowered and motivated to make a change." (secondary, unknown; quote found) · single source
- ✓ [read] Resend runs friction logs on new hires' first days and has them present findings at a demo day, then help build the fixes. — https://resend.com/blog/how-we-use-friction-logs-to-improve-the-product "During the next demo day, the new hire presents their findings for the team." (secondary, 2025-02-05 (updated 2026-07-09); quote found) · single source

Against:
- ✓ [read] Friction logs have no single standard and often no categorization scheme. Resend's write-up describes capture and presentation but no tagging, grouping or ranking, so templates and triage vary by team. — https://resend.com/blog/how-we-use-friction-logs-to-improve-the-product "Each new employee conducts a "Friction Log" in the first few days." (secondary, 2025-02-05 (updated 2026-07-09); quote found)
- ✓ [read] Friction logs are one person's, often an insider's, experience. The guidelines themselves call for outsiders and newcomers, so a log written by the maintainer may miss real users' problems. — https://clig.dev/ "Invite usability feedback from outsiders and people who are new to your project." (primary, unknown; quote found)

Open:
- Whether "fm" has telemetry, session transcripts or issue data that could serve as automatic friction signals such as retries, aborts, repeated commands and errors. I did not research this.
- Friction sources specific to LLM agent CLIs, such as permission prompts, context loss, hallucinated tool calls and latency. I found no authoritative source.
- The NN/g affinity-diagramming article itself. Search returned only secondary summaries, so I made no claim from it.
- Publication dates for clig.dev and the developerrelations.com guide. Neither fetch showed one.

## What best practices exist for refactoring and improving a CLI codebase based on user feedback, including prioritizing ideas, measuring improvement, and validating changes without regressions?
- ✓ [read] Design the CLI for humans first when people are its main users, and invite usability feedback from newcomers. — https://clig.dev/ "Invite usability feedback from outsiders and people who are new to your project." (primary, unknown; quote found) · single source
- ✓ [read] When a user's mistake is guessable, the CLI should suggest the fix. This turns recurring friction into a concrete improvement. — https://clig.dev/ "If the user did something wrong and you can guess what they meant, suggest it." (primary, unknown; quote found) · single source
- ✓ [read] Keep CLI changes additive where possible, and warn before any non-additive change. This protects existing scripts while you refactor. — https://clig.dev/ "Keep changes additive where you can." (primary, unknown; quote found) · single source
- ✓ [read] Human-facing output can usually change. Machine-facing output (flags, exit codes, parseable formats) is the contract to protect. — https://clig.dev/ "Changing output for humans is usually OK." (primary, unknown; quote found) · single source
- ✓ [read] Robustness often comes from simplicity, so refactoring toward simpler behavior is itself an improvement. — https://clig.dev/ "As a general rule, robustness can also come from keeping it simple." (primary, unknown; quote found) · single source
- ✓ [read] Characterization tests record what the code actually does, not what is correct. They suit a pre-refactor safety net, and bug fixes should be kept separate from the refactor. — https://en.wikipedia.org/wiki/Characterization_test "verify the behavior that was observed when they were written." (secondary, 2026-09-10; quote found) · single source
- ✓ [read] RICE (Intercom, 2018) ranks ideas by Reach, Impact, Confidence and Effort. Impact is scored 3/2/1/0.5/0.25, and Confidence is 100%, 80% or 50%. — https://intercom.com/blog/rice-simple-prioritization-for-product-managers/ "100% is “high confidence”, 80% is “medium”, 50% is “low”." (primary, 2018-01-05 (older than a year); quote found) · single source
- ✓ [read] RICE's score is meant to compare projects at a glance, as impact per unit of work. For a CLI, Reach can be how many users or sessions hit a given friction point. — https://intercom.com/blog/rice-simple-prioritization-for-product-managers/ "combine them into a single score so you can compare projects at a glance." (primary, 2018-01-05 (older than a year); quote found) · single source

Against:
- ✓ [read] Characterization tests lock in current bugs and don't prove correctness, so a green suite doesn't mean the behavior is right. — https://en.wikipedia.org/wiki/Characterization_test "do not verify the correct behavior of the code." (secondary, 2026-09-10; quote found)
- ✓ [read] Per the search summaries, RICE is a poor fit for technical debt, strategic bets and compliance work. A refactor-heavy backlog may need a different ranking. I could not fetch that source myself to verify the wording. — https://intercom.com/blog/rice-simple-prioritization-for-product-managers/ "combine them into a single score so you can compare projects at a glance." (secondary, 2018-01-05; quote found)

Open:
- How to measure CLI improvement quantitatively, such as task time, error rate or repeated-command friction from logs. I found no authoritative source for this, and I didn't fetch the DORA or SRE material.
- Whether golden or snapshot testing has tool-specific best practices for this stack. I haven't seen the fm code's language or framework.
- What "sampo mission" and "sampo ideas" mean in this project. The sub-question doesn't define them, and I didn't search for them.
- The clig.dev page has no visible date. I also did not fetch the sources the search summaries cited for determinism and snapshot brittleness, so those points are unverified.

## Decision
- Recommendation: (what to do, decided from the claims above)
- Would change if: (the fact that would flip it)
- Record it: fm task set T-3301 --section Decision --text "Recommendation: …; would change if: …" (a RESEARCH task closing without one warns)
