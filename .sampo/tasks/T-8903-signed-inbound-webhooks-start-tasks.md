---
id: T-8903
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:25:16Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Signed inbound webhooks start tasks
## Raw request
> FEATURE: Signed inbound webhooks start tasks
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Devin and Codex take Slack and Linear triggers. No inbound handler exists (eco.py:721 parses URLs only). A local endpoint verifies an HMAC secret and turns the payload into an inbox capture, never into a command; the text is untrusted data. @plugin/lib/sampo/triggers.py
> DONE-WHEN: a correctly signed payload becomes one inbox capture and a badly signed one is refused :: python3 plugin/tests/run.py test_triggers -k webhook_signed
## Interpretation
Reading 1 (chosen): a local, localhost-only endpoint plus a pure library path in plugin/lib/sampo/triggers.py that verifies an HMAC-SHA256 signature (secret from models.secret('SAMPO_WEBHOOK_SECRET')) over the raw body and, only if it matches in constant time, files ONE inbox capture via eco.capture_once (trigger/source 'webhook', payload text defanged and quoted as untrusted data, never parsed as a command or tag line); a bad or missing signature or missing secret is refused and files nothing. Reading 2 (ruled out): full Slack/Linear/GitHub adapters with per-vendor signature schemes and a public tunnel, because the DONE-WHEN asks only for signed-in becomes one capture, bad signature refused, and a tunnel/vendor adapters are a separate outward-facing decision.
## Assumptions (confidence)
## Acceptance criteria
- [ ] signed inbound webhooks start tasks: a correctly signed payload becomes one inbox capture and a badly signed one is refused — verify with `python3 plugin/tests/run.py test_triggers -k webhook_signed`
- [ ] unsigned or no-secret is refused, the same delivery twice stays one capture, and the payload text is untrusted data: tag/command lines in it (e.g. 'NOW:', 'FIX!:', 'DONE-WHEN:') do not become the capture's own tags or priority, and the local endpoint answers 202 for good, 401 for bad signature, 413 for an oversize body — verify with `python3 plugin/tests/run.py test_triggers -k webhook_untrusted`
## Non-goals
## Approach (options → choice → why)
Option 1: pure function webhook_capture(p, body, signature, secret=[REDACTED] in triggers.py (hmac.compare_digest over sha256 of raw bytes, accepts 'sha256=<hex>' or bare hex) calling eco.capture_once with key=delivery id or body hash for dedupe; likely outcome: testable without sockets, smallest, satisfies DONE-WHEN. Option 2: use-what-exists: reuse eco.capture_once, models.secret, triggers.row budgets/mute (so a webhook trigger gets the same budget and noisy-demotion as every other trigger) and settingsserve.py's http.server pattern for a thin 127.0.0.1 Handler (POST /webhook, 202 on ok, 401 on bad signature, 413 over 64 KB); likely outcome: little new code, endpoint inherits existing routing. Option 3: do-less: only the pure function and no server; fails if: nothing can then receive a POST, so the feature never fires from Devin/Linear-style senders. Option 4: accept an unsigned payload when the secret is unset; fails if: any local process could inject tasks, so an unset secret must refuse. Choice 2 (75%): ship the pure function (option 1) plus the thin handler reusing existing pieces, refusing when no secret is set.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_triggers.py (new class WebhookSigned, tests named test_webhook_signed_*): sign a body with hmac sha256 using a SAMPO_WEBHOOK_SECRET set via env, call triggers.webhook_capture, assert one inbox capture with trigger 'webhook'; a wrong, missing or bare-garbage signature and an unset secret raise/return refused and add no capture; the same delivery twice stays one capture. Run it red.  <- CURRENT
2. [ ] Implement in plugin/lib/sampo/triggers.py: webhook_verify(secret, body, signature) using hmac.compare_digest, and webhook_capture(p, body, signature, delivery=None): refuse when the secret is empty, build the capture text as a fixed first line plus the payload quoted via c.defang(c.plain(...)) and clipped, then eco.capture_once(p, text, 'FIX' or the like, 'webhook', key=delivery or body hash). Run WebhookSigned green.
3. [ ] Test first (WebhookUntrusted, test_webhook_untrusted_*): payload lines starting NOW:/FIX!:/DONE-WHEN: do not change the capture's tier, priority or criteria; start a real server on port 0 and POST good (202), bad signature (401), oversize (413). Then add serve(p, port) in triggers.py: http.server.ThreadingHTTPServer bound to 127.0.0.1 only, POST only, Content-Length cap 65536, reads the raw body once, header X-Sampo-Signature; and wire it as `sampo triggers serve` in cmd_triggers (cli.py parser) with a line in the help/docs. Run test_triggers whole and `sampo check --affected`.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_triggers -k webhook_signed` → ✗ exit 1 · run.py: no test matches test_triggers with -k webhook_signed [ran] [world c30dcdb9a4] (2026-12-03T06:25:16Z)
- (ac 2) `python3 plugin/tests/run.py test_triggers -k webhook_untrusted` → ✗ exit 1 · run.py: no test matches test_triggers with -k webhook_untrusted [ran] [world c30dcdb9a4] (2026-12-03T06:25:16Z)
## Log
- 2026-11-30T16:44:22Z created
## Follow-ups captured
