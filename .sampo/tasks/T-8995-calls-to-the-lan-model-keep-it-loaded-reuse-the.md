---
id: T-8995
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-03T07:35:56Z
asked: verbatim
inferred_deps: [T-6735]
inferred_why: T-6735: named in its request
---
# Calls to the LAN model keep it loaded, reuse the prompt prefix, constrain JSON output…
## Raw request
> FEATURE: Calls to the LAN model keep it loaded, reuse the prompt prefix, constrain JSON output and pause cleanly when the box is down
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: models.py (about line 1556) calls local servers with no keep-alive and no JSON format; smith.py slot() (1718) repairs malformed output after the fact; budget.degrade only paces; an unreachable LAN box makes each call wait out its timeout. Missing: (1) a keep-alive on every call so the 27B is not reloaded between shadow runs; (2) prompts built stable part first so the server's prefix cache hits (the shape T-6127 asks for); (3) JSON-schema-constrained output where the server supports it, falling back to today's repair path; (4) one reachability probe a minute, and while the box is down shadow work waits instead of timing out call by call. Local models stay off the critical path (T-8197's duty cap; the local flag stays off until it lands). Related: T-6735, T-6120, T-6127.
> MUST: no host names, addresses or secrets in code, tests or commits; tests use a fake server on loopback.
> DONE-WHEN: every local call sends a keep-alive and a stable prompt prefix :: python3 plugin/tests/run.py test_models -k keep_alive
> DONE-WHEN: a schema-bearing call sends the JSON schema and still repairs a server that ignores it :: python3 plugin/tests/run.py test_models -k json_schema
> DONE-WHEN: with the box unreachable, shadow work waits on one probe instead of timing out per call :: python3 plugin/tests/run.py test_models -k lan_down
## Interpretation
Reading 1 (chosen): in plugin/lib/sampo/models.py, calls to an own openai-kind server (profile own=true) send keep_alive and cache_prompt (and reach Ollama's native /api/chat as keep_alive) with the messages left in caller order (stable part first); a schema call keeps today's response_format path (_reasoned, line ~1615) and still repairs a server that ignores it; an own server that fails a cached one-minute GET /models probe raises ModelError at once instead of waiting out each call's timeout. Reading 2 (ruled out): rewrite shadow.pick or smith.slot so shadow runs queue and resume; that is a cross-module scheduler change (L) and shadow.pick already probes once per start. Also ruled out: a prompt re-orderer that rewrites callers' prompts, because stable-first is the callers' shape (T-6127) and complete() must not reorder messages.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an own server's chat call carries keep_alive and cache_prompt, messages stay in caller order, a non-own profile's body is unchanged — verify with `python3 plugin/tests/run.py test_models -k keep_alive`
- [ ] a schema-bearing call sends response_format json_schema to the fake server and a reply that ignores it (prose around JSON) is still repaired by extract_json — verify with `python3 plugin/tests/run.py test_models -k json_schema`
- [ ] with an own server down, the second call fails at once with no request and the probe ran once within 60 s; it is probed again after the TTL — verify with `python3 plugin/tests/run.py test_models -k lan_down`
- [ ] no host name, non-loopback address or secret appears in the new code or tests (a test greps the keep-alive, gate and test sources for them) — verify with `python3 plugin/tests/run.py test_models -k no_host_in_lan`
## Non-goals
## Approach (options → choice → why)
Option 1: add _own_extras(profile) used by complete() (openai kind, own=true only): body gets keep_alive (profile body wins; default '30m') and cache_prompt true, _native() maps keep_alive to the top level; add a module LAN_DOWN {url: (ts, up)} with a 60 s TTL and lan_gate(profile) called after refuse_here: a probe GET base_url/models via _LOCAL_OPENER-style short timeout, down raises ModelError('server down, probe repeats in N s') with no request; schema path is covered by the existing _reasoned, add a test that a 200 reply with prose and no JSON is still handed to extract_json repair. likely outcome: all three criteria green, about 60 lines, cloud and plain local bodies unchanged. Option 2: use-what-exists: reuse shadow.probe_state (1 call) as the gate; likely outcome: models.py would import shadow (a layering inversion: shadow imports models) and the gate would not cover non-shadow callers. Option 3: do-less: only keep_alive plus the schema test, skip the probe; fails if: the lan_down criterion (box down, one probe not a timeout per call) stays red. Option 4: send keep_alive and cache_prompt to every openai profile; fails if: OpenAI-compatible clouds answer 400 on unknown fields, which _reasoned would then misread as a refused extra. Choice 1 (80%): smallest change that meets all three criteria, own-server-only so cloud bodies stay byte-identical.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the three failing tests in plugin/tests/test_models.py (names contain keep_alive, json_schema, lan_down); fake server on loopback with own=True in the profile, a closed loopback port for the down case, m.LAN_DOWN.clear() in setUp; no host names or addresses beyond 127.0.0.1; add test_no_host_in_lan_code that scans the new tests and the lan_gate/_own_extras source for anything but 127.0.0.1  <- CURRENT
2. [ ] In plugin/lib/sampo/models.py add _own_extras(profile) and merge it into the openai body in complete() (profile body wins over the defaults, only own=true profiles); map keep_alive in _native(); run -k keep_alive
3. [ ] Add LAN_DOWN, LAN_TTL=60 and lan_gate(profile) (cached GET /models probe, own openai profiles only), call it right after refuse_here in complete(); run -k lan_down and -k json_schema
4. [ ] Run python3 plugin/tests/run.py test_models then test_model_probe and test_shadow if present to check nothing else moved; note the new knobs in the module docstring
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_models -k keep_alive` → ✗ exit 1 · run.py: no test matches test_models with -k keep_alive [ran] [world c30dcdb9a4] (2026-12-03T07:35:56Z)
- (ac 2) `python3 plugin/tests/run.py test_models -k json_schema` → ✗ exit 1 · run.py: no test matches test_models with -k json_schema [ran] [world c30dcdb9a4] (2026-12-03T07:35:56Z)
- (ac 3) `python3 plugin/tests/run.py test_models -k lan_down` → ✗ exit 1 · run.py: no test matches test_models with -k lan_down [ran] [world c30dcdb9a4] (2026-12-03T07:35:56Z)
- (ac 4) `python3 plugin/tests/run.py test_models -k no_host_in_lan` → ✗ exit 1 · run.py: no test matches test_models with -k no_host_in_lan [ran] [world c30dcdb9a4] (2026-12-03T07:35:56Z)
## Log
- 2026-11-30T18:41:19Z created
## Follow-ups captured
