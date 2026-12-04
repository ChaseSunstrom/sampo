## lens: intent
What I tried: read the shadow spec (LAN first, loopback only while local models are on, duty share, dud rule) against pass-2 findings and the diff.
Result: clean after fixes. Watcher re-pick can no longer switch from an idle LAN launch to loopback (shadow.py _watch_build, test_the_watcher_never_switches_the_kind_of_server_launch_picked). Keyed LAN with unset key is skipped unprobed. Lead-only, captured: duty file read-modify-write has no lock (T-7362 follow-up).

## lens: adversary
What I tried: traced the LAN key path (probe, child env, redirects) and the destructive sinks (kill group, rmtree, unlink) in the changed code and tests.
Result: fixed. A keyed LAN server on plain http was probed with its key; pick now calls models._check_url first, so the key never goes where models would refuse it (test_a_keyed_lan_server_on_plain_http_is_never_probed_with_its_key). Destructive sinks cleared (killsafe refuses a stub pid; rmtree targets are mkdtemp). Not run: the /security-review skill, as the adversary lens above covered this.

## lens: edge
What I tried: fork failure paths, future-stamped duty records, loopback spellings, the probe's 401 handling.
Result: fixed. A fork-side failure before _watch now closes the inherited duty record (test_a_child_that_fails_before_its_watcher_closes_the_duty_record_it_inherited). An open record stamped in the future is ignored (test_an_open_record_stamped_in_the_future_is_not_a_live_run). The probe comment now matches its 401 behaviour. Captured: a loopback profile given by a hostname that resolves to 127.0.0.1 counts as LAN (models._loopback does no name resolution); the test stubs use a fixed /tmp path.
