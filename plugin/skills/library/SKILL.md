---
name: library
description: Use whenever you code or test in a language, framework, database or tool: stack cards (sampo lib).
---

# Sampo: stack library

Cards are short, checkable notes, one per language, framework, service, tool or practice, in `cards/<area>/<name>.md`. They cost no context until read.

The full procedure, with the verbs, the loop use and the card format and limits, is in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps only the core.

1. **Find them**: `sampo lib suggest` lists this repo's cards; `sampo lib search WORDS` ranks cards and installed plugins' skills; `sampo lib show NAME` prints one card.
2. **Browse and grow**: `sampo lib list [--area A]`, `sampo lib check` lints every card; `sampo lib gaps`, `sampo lib draft` and `sampo lib admit` add one.
3. **At plan time**, read the cards for the stack the task touches, and turn their Verify commands into criteria (`--ac "… :: <command>"`). A command that touches a live service stays a manual check.
4. **At build time**, write the failing test the way Test first shows, keep Avoid in mind, and walk Review before closing.
5. **Cards supplement the Smith loop and never override it**: the project's own conventions (its CLAUDE.md, config and code) win.
