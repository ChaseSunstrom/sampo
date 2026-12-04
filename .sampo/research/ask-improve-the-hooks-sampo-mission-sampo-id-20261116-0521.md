# Research: Improve the hooks: sampo mission + sampo ideas from the user's friction

Asked 2026-11-16 · 3 sub-question(s) · 21 claims: 12 quote found, 2 quote not found, 7 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.

## Already known (fm recall)
- [recalled] T-1332 [FEATURE M, done, 2 steps] Foreman notices on its own when a feature area needs a brainstorm and an improvement round — lesson: Friction is a signal to act on, not only to answer: a complaint about a feature should queue an improvement round on it without being asked
- [recalled] research ask-improve-the-hooks-sampo-mission-sampo-id-20261114-0557: Asked 2026-11-14 · 3 sub-question(s) · 19 claims: 13 quote found, 1 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] research ask-improve-the-hooks-sampo-mission-sampo-id-20261112-0620: Asked 2026-11-12 · 3 sub-question(s) · 24 claims: 16 quote found, 3 quote not found, 5 unchecked. ✓ means the quoted words are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come from word overlap between claims, not from reading them.
- [recalled] T-3155 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction
- [recalled] T-3085 [RESEARCH M, dropped, 0 steps] Improve fm code: sampo mission + sampo ideas from the user's friction

## What are "sampo" hooks and the "sampo mission" and "sampo ideas" features (e.g., in Claude Code or the Sampo tool/framework), and how are they currently configured and used?
- ✗ [read] The public "Sampo" tool is a Changesets-style release tool, and its README lists only three commands: add, release and publish. No hooks, mission or ideas command appears. — https://github.com/bruits/sampo "sampo add describes your changes in a changeset, sampo release bumps versions and writes changelogs, and sampo publish publishes packages" (primary, unknown; not found: the quoted words aren't on the page) · single source

Against:
- ✗ [read] Searches for the exact phrases "sampo mission" and "sampo ideas" alongside Claude Code hooks returned nothing relevant. Those searches surfaced only unrelated things called Sampo, such as an insurer, a matchbrand, a game character, the Kalevala myth and an ESO data-reduction project. This suggests the terms are private, such as a user-defined slash command, skill or hook script, rather than a documented feature. — https://github.com/bruits/sampo "sampo add describes your changes in a changeset" (primary, unknown; not found: the quoted words aren't on the page)

Open:
- Where are the user's "sampo" hooks defined? Likely places are `~/.claude/settings.json`, project `.claude/settings.json`, `.claude/commands/` or skills directories, or a plugin. Only local file access can answer this, and this sub-question has no local file tools.
- What do "sampo mission" and "sampo ideas" actually do? Possibilities include slash commands, skills, hook-invoked scripts, or a CLI the user wrote. The definitions and any hook scripts need reading locally.
- Does the public Sampo release tool (bruits/sampo) have hooks? I did not read `crates/sampo/README.md` or its docs, so this is unchecked.
- What "friction" data exists, such as logs, transcripts or notes, that "ideas" is meant to be derived from?

## What are common user friction points and pain points with hook systems like these (e.g., unclear triggers, noisy output, poor configurability, debugging difficulty), and what do users typically report?
- ? [read] A Claude Code hook that silently does nothing is indistinguishable from an unconfigured one, so users struggle to tell whether hooks ran. — https://dev.to/rulestack/claude-code-hooks-not-firing-how-to-verify-what-actually-ran-44f "A hook that silently does nothing and a hook that isn't configured look identical from inside a session." (community, Jul 28 (edited Oct 7; year not shown); unchecked: HTTP 403) · single source
- ? [read] Common causes of "not firing" are trigger and semantics traps. Matchers are case-sensitive, PermissionRequest hooks are skipped in non-interactive `-p` mode, and exit code 1 does not block (only exit 2 does). — https://dev.to/rulestack/claude-code-hooks-not-firing-how-to-verify-what-actually-ran-44f "`PermissionRequest` hooks don't fire in non-interactive mode." (community, Jul 28 (edited Oct 7; year not shown); unchecked: HTTP 403) · single source
- ? [read] Shell-profile output can corrupt the JSON a hook returns, which causes a "JSON validation failed" error. Debugging relies on `/hooks`, Ctrl+O summaries, `--debug-file`, and piping sample JSON by hand. — https://dev.to/rulestack/claude-code-hooks-not-firing-how-to-verify-what-actually-ran-44f "Pipe sample JSON into the script by hand to separate script bugs from wiring bugs." (community, Jul 28 (edited Oct 7; year not shown); unchecked: HTTP 403) · single source
- ? [read] In git hooks, slow hooks drive bypassing with `--no-verify`. The mechanism is blamed, not the people, and this also applies when AI agents bypass hooks. — https://dev.to/singebob/git-hooks-not-everything-is-worth-blocking-for-361f "the mechanism is the problem, not the people" (community, Apr 30 (year not shown); unchecked: HTTP 403) · single source
- ? [read] Blocking hooks can stop legitimate intermediate work, such as a red test in TDD, and make commits "slow and frustrating". — https://dev.to/singebob/git-hooks-not-everything-is-worth-blocking-for-361f "Making a commit becomes slow and frustrating." (community, Apr 30 (year not shown); unchecked: HTTP 403) · single source
- ✓ [read] Git pre-commit hooks are criticized for running on the working tree instead of the index, for firing during rebases, and for blocking users from saving their work. — https://jyn.dev/pre-commit-hooks-are-fundamentally-broken "Our pre-commit hook ran on a branch we were rebasing." (community, 2025-12-26; quote found) · single source
- ? [read] Claude Code users have filed bug reports about hooks failing silently or only partly. The reports cover Windows 11, the VS Code extension, subdirectories, and hooks running only under `--debug`. I could not fetch these pages, so this claim comes only from search-result titles. — https://claudeissues.com/issue/14219-bug-windows-11-all-hooks-fail-silently-sessionstart-precompact-userpromptsubmit "All hooks fail silently - SessionStart, PreCompact, UserPromptSubmit never execute" (community, unknown; unchecked: not a public https URL) · single source

Against:
- ? [read] Much of the friction is user error or version-specific bugs, not design flaws. The causes include case-sensitive matchers, exit-code semantics, and PostToolUse running after the tool. Keeping successful hooks quiet is deliberate. — https://dev.to/rulestack/claude-code-hooks-not-firing-how-to-verify-what-actually-ran-44f "A guard wired to `PostToolUse` runs after the tool has already executed, so it can't stop anything." (community, Jul 28 (edited Oct 7; year not shown); unchecked: HTTP 403)
- ✓ [read] The git-hook criticism may not carry over to agent hooks. The jyn.dev post argues for moving checks to pre-push, which is a git-specific remedy. — https://jyn.dev/pre-commit-hooks-are-fundamentally-broken "Please just don't use pre-commit hooks." (community, 2025-12-26; quote found)

Open:
- What exactly does "sampo" hooks mean here? I found nothing on it, so I could not look for its own friction reports (no sources found).
- Which of the Claude Code bugs (v2.0.27, Windows, VS Code) are fixed in current versions? I could not fetch the issue pages.
- Is there any quantitative data, such as a survey, on hook-related friction? I found only anecdotes.

## What best practices and design patterns exist for improving hook systems and idea/mission-capture workflows to reduce user friction (e.g., better defaults, feedback, error handling, opt-in/out controls)?
- ✓ [read] Make hook failures visible and non-blocking by default. An exit code other than 0 or 2, with no valid JSON, lets the action proceed on most events. — https://code.claude.com/docs/en/hooks-guide "With an exit code besides 0 and 2 and no valid JSON output, the action proceeds on most events" (primary, unknown; quote found) · single source
- ✓ [read] Block with a reason the agent can act on. Exit 2 with a stderr message becomes Claude's feedback, so the model can adjust. A hook should pick one mechanism, either exit 2 with stderr or exit 0 with JSON. — https://code.claude.com/docs/en/hooks-guide "Choose one approach per hook." (primary, unknown; quote found) · single source
- ✓ [read] Silent failures are a main friction source. Misplaced JSON fields and shell-profile output on stdout are ignored with no error. The debug log is the diagnostic, so a hook system should surface these warnings itself. — https://code.claude.com/docs/en/hooks-guide "the JSON still parses, and Claude Code ignores the misplaced fields without reporting an error" (primary, unknown; quote found) · single source
- ✓ [read] Scope hooks narrowly so they don't fire needlessly. Use matchers, and the `if` field so the process only spawns when the tool call matches. — https://code.claude.com/docs/en/hooks-guide "so the hook process only spawns when the tool call matches" (primary, unknown; quote found) · single source
- ✓ [read] Guard against loops. Stop hooks can re-trigger. Claude Code overrides a Stop hook after 8 consecutive blocks, and scripts should check `stop_hook_active` and exit early. This matters for a "capture ideas on Stop" hook. — https://code.claude.com/docs/en/hooks-guide "Claude Code overrides a Stop hook after it blocks eight times in a row with no tool call from Claude in between." (primary, unknown; quote found) · single source
- ✓ [read] Opt-out controls can be layered. Hooks live at user, project, local-gitignored, managed and plugin scopes, and a global `disableAllHooks` switch exists. A per-hook opt-out is not described in the guide. — https://code.claude.com/docs/en/hooks-guide "To disable hooks, set `"disableAllHooks": true` in your settings file." (primary, unknown; quote found) · single source
- ✓ [read] Time limits are a design lever. UserPromptSubmit hooks default to 30 seconds, against 10 minutes for most other command hooks. Prompt-capture hooks should therefore be fast. — https://code.claude.com/docs/en/hooks-guide "Claude Code lowers this default to 30 seconds for `UserPromptSubmit`" (primary, unknown; quote found) · single source
- ✓ [read] The pre-commit framework gives a precedent for granular opt-out. A `SKIP` env var takes comma-separated hook IDs, so one hook is skipped without disabling the rest. — https://pre-commit.com/ "The `SKIP` environment variable is a comma separated list of hook ids." (primary, unknown; quote found) · single source
- ✓ [read] The pre-commit framework also has a `manual` stage for opt-in-only hooks. Heavy or noisy checks can be made explicit, not automatic. — https://pre-commit.com/ "is a special stage which will not be automatically triggered by any `git` hook" (primary, unknown; quote found) · single source

Against:
- ✓ [read] Hook filtering is best-effort and shouldn't be relied on for hard enforcement. Over-narrowing a capture hook can silently miss events. — https://code.claude.com/docs/en/hooks-guide "Because the filter is best-effort, use the permission system rather than a hook to enforce a hard allow or deny." (primary, unknown; quote found)

Open:
- What "sampo mission" and "sampo ideas" are. I found no public docs for them, so this answer is generic and not specific to those hooks. I'd need their code or the friction logs.
- Whether any research or UX evidence supports idea-capture patterns such as inbox-first capture and deferred triage. I fetched no source on it, so none of the claims above cover idea or mission capture itself.
- How the Claude Code hooks reference (hooks.md) documents per-event exit-code behavior and async hooks. I read only the guide, not the full reference.

## Decision
- Recommendation: (what to do, decided from the claims above)
- Would change if: (the fact that would flip it)
- Record it: fm task set T-3162 --section Decision --text "Recommendation: …; would change if: …" (a RESEARCH task closing without one warns)
