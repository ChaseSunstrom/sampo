# Superpowers SessionStart text: measured, left as is

Recorded 2026-12-22T01:32:55Z (B-80, T-14139).

## Decision

Sampo does not trim the Superpowers SessionStart text. Sampo cannot gate another plugin's hook: the
injection comes from `hooks/hooks.json` in the superpowers plugin, which runs its `session-start` script on
startup, clear and compact. Sampo's CTX_BUDGET (hooks.py) counts only Sampo's own additionalContext.

## Measurement

- Installed plugin: superpowers 7.0.2 (`~/.claude/plugins/cache/claude-plugins-official/superpowers/7.0.2`).
- `bash hooks/session-start` prints 3,547 bytes of JSON; its payload is `skills/using-superpowers/SKILL.md`
  (3,192 bytes) plus a short wrapper.
- The earlier figure of about 5.4 KB (T-5752) is from an older release. Measure again after any upgrade.

## What Sampo does about the rest

- A recovered-interrupted (reboot) note is placed first in Sampo's post group, so the cap cuts the healed-file
  note before it (hooks.py, session start). Test: CompactNoteBudget in plugin/tests/test_hooks.py.
- Upstream trimming is the superpowers plugin's own change; Sampo would need to propose it there.
