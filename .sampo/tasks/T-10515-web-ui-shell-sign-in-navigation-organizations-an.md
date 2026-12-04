---
id: T-10515
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/factory/index.html, plugin/web/factory/factory.css, plugin/web/factory/factory.js, plugin/tests/test_factory_ui.py]
depends_on: [T-10508, T-10510]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c12
big_sig: f24f013e
harness_plan: big
---
# Web UI shell: sign-in, navigation, organizations and machines
## Raw request
> Child c12 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Web UI shell: sign-in, navigation, organizations and machines
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- note: companions: the web page is plugin/web/factory/ (index.html, factory.css, factory.js), served by the hub under the same strict CSP as the live page; it reads the live page's color tokens and changes nothing in plugin/web/live. The docker files live in docker/factory/.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the page loads under the strict CSP with no console error at 1280 and 390 wide in both themes, signs in with a token, and shows an org tree and the machine list from a stand-in API — verify with `python3 plugin/tests/run.py test_factory_ui`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing page tests with headless_chrome from helpers, against a stand-in API and the live page's tokens  <- CURRENT
2. [ ] write index.html, factory.css and factory.js (token sign-in, router, orgs and machines views, event stream with reconnect)
3. [ ] check screenshots in both themes at both widths and fix what looks wrong
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
