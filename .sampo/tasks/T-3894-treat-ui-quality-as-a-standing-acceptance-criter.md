---
id: T-3894
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:26:22Z
updated: 2026-11-27T03:39:02Z
steer_method_rate: 0.218
done_in: T-6611
---
# Treat UI quality as a standing acceptance criterion on every task that touches…
## Raw request
> and make sure the UI is remarkable, everything is covered, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat UI quality as a standing acceptance criterion on every task that touches user-facing surfaces: the result must be polished and distinctive, not merely functional, with a coherent visual design, consistent spacing, typography, color and component use, and a deliberate look rather than framewor…
- Cover every UI state, not just the happy path: loading, empty, error, success, disabled, hover, focus, active, long or overflowing content, and first-run or no-data cases.
- Cover every surface the change reaches: all affected pages, components, modals, menus, forms and navigation, plus responsive layouts (mobile, tablet, desktop) and light and dark themes if the project supports them.
- Meet accessibility basics: keyboard navigation and visible focus, semantic markup and labels, sufficient color contrast, screen-reader text for icons and controls, and respect for reduced-motion preferences.
- Include meaningful interaction polish: smooth, restrained transitions and feedback on user actions, with no layout shift or jank.
- Keep copy, icons, labels and error messages clear, consistent and free of placeholder text.
- Verify rather than assume: run the app and exercise each state, view it at multiple viewport sizes, take screenshots where tooling allows, and run the project's existing tests, type checks and linters, adding tests for new UI behavior and fixing any failures.
- Interpret "everything is covered" as completeness across the whole request: implement all of the requested functionality and its edge cases, update related docs, types, tests and configuration, and look for anything adjacent that the change would leave inconsistent or broken.
- Act on this directly instead of advising or asking for permission on in-scope work, but stay within the user's grant: do not push, publish, deploy, delete data, spend money, or take other outward or irreversible actions without explicit approval.
- In the final report, state plainly what was built, what was verified and how, and anything skipped, failing or left uncovered.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T07:26:22Z created
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
