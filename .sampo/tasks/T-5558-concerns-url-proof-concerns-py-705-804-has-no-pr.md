---
id: T-5558
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T04:34:51Z
updated: 2026-12-03T08:19:55Z
---
# Concerns url proof (concerns.py:705, :804) has no private or loopback address block and…
## Raw request
> concerns url proof (concerns.py:705, :804) has no private or loopback address block and allowed curl and wget take any arguments, so a concern can probe internal hosts (T-4200 close review)
## Interpretation
Reading 1 (chosen): the url:<address> concern proof (check_proof kind == "url", plugin/lib/sampo/concerns.py ~l.943, _url_answers ~l.975) must refuse a host that is private (RFC1918, ULA), link-local or metadata, unspecified, multicast or reserved, by literal in any spelling or by any resolved address, and refuse loopback unless the url's host:port is the project's own smoke target (meta smoke web/http.url), so a concern cannot probe internal hosts. Reading 2 (ruled out): also restricting curl/wget in SURFACE_CMDS (l.63): that tuple only recognises a command as a surface look and never runs it, so there is nothing to restrict there; the user's own Bash guard owns running curl.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a url proof to 169.254.169.254, <host>, <host>, 0.0.0.0, [::1], 2130706433 and 127.0.0.1 is refused without any request being made, while a public address and the project's own smoke url still reach _url_answers — verify with `python3 plugin/tests/run.py test_concerns -k UrlProofBlocks`
- [ ] the existing url proof tests still pass — verify with `python3 plugin/tests/run.py test_concerns -k Proof`
## Non-goals
## Approach (options → choice → why)
Option 1: new _url_blocked(p, url) in concerns.py using ipaddress plus models._loopback/_link_local for the odd spellings, getaddrinfo for names; check_proof calls it before _url_answers and returns (False, 'url: ... is not a public address', {}); loopback allowed only when host:port matches a smoke url from c.read_meta(p)['smoke']; likely outcome: closes the probe, existing mocked tests stay green. Option 2: use-what-exists: reuse models._link_local alone; likely outcome: blocks metadata only, leaves 10.x/192.168.x and loopback open, so the task is not met. Option 3: do-less: document that proofs may probe; fails if a concern names http://169.254.169.254/ or http://<host>/ and the proof says answers. Option 4: allowlist only the smoke host and refuse everything else; fails if a legit public https proof (a pushed page) is refused. Choice 1 (80%): blocks every non-public range yet keeps public pages and the project's own local page working.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add class UrlProofBlocks(Ledger) in plugin/tests/test_concerns.py: with _url_answers mocked (assert not called) each private, link-local, loopback, unspecified and numeric-spelling url returns (False, ...) from cn.check_proof; a literal public ip and a mocked-resolving public name reach _url_answers; a loopback url equal to meta smoke web is allowed; a name resolving to 10.x (mock socket.getaddrinfo) is refused; run it red  <- CURRENT
2. [ ] Implement _url_blocked(p, url) in plugin/lib/sampo/concerns.py (urlsplit host, ipaddress, models._loopback and models._link_local, getaddrinfo with is_private/is_link_local/is_multicast/is_reserved/is_unspecified/ipv4_mapped, smoke-target exemption for loopback) and call it in check_proof before _url_answers
3. [ ] Run the new class and -k Proof green, then python3 plugin/tests/run.py test_concerns; update proof_help or the url hint to say a url proof must be a public address or the project's own page; note in the commit that curl/wget in SURFACE_CMDS only name a surface look and are not run here
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns -k UrlProofBlocks` → ✗ exit 1 · run.py: no test matches test_concerns with -k UrlProofBlocks [ran] [world c30dcdb9a4] (2026-12-03T08:19:55Z)
## Log
- 2026-11-22T04:34:51Z created
## Follow-ups captured
