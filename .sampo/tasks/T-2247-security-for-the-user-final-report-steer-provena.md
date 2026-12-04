---
id: T-2247
type: SECURITY
tier: L
status: done
priority: normal
scope: []
depends_on: [T-4844, T-4845]
source: discovered
created: 2026-10-31T01:03:45Z
updated: 2026-12-02T23:22:06Z
done_in: T-6590
---
# Only the user's own prompts count as steers
## Raw request
> SECURITY (for the user, final report): steer provenance. Any session can write a decision row that reads as a user steer (fm decide ... --cites "user steer"), and steer rows drive the cold read's charter, steer_checks, and (T-2160) every gen-2+ seed, mission pack and drift. Anchor a steer to the user's own words: e.g. only rows the UserPromptSubmit hook records from the user's prompt (with its hash) count as steers, or a steer must quote a user prompt verbatim
## Interpretation
User-approved (2026-10-31): any session can write a decision row that reads as a user steer (fm decide ... 'user steer'), and steer rows drive the cold read's charter, steer_checks and every gen-2+ seed (T-2160). Anchor a steer to the user's own words.
## Assumptions (confidence)
## Acceptance criteria
- [ ] steer_rules and every steer consumer read steers through one accessor (core.verified_steers) that counts a row only when its text is, verbatim (whitespace-normalized, at least 20 characters), part of a 'prompt' event the UserPromptSubmit hook recorded with a valid MAC, and builds each rule from those quoted words, never from the row's paraphrase; unverified rows are listed with why, never used — verify with `python3 plugin/tests/run.py test_genesis test_core -k steer`
- [ ] the record is the ledger's existing 'prompt' events (redacted, pasted blocks stripped, 2,000 characters, none in a sensitive project): the hook adds an HMAC under the account key selfgate already guards (~/.config/sampo, 0600), no sampo verb can write a 'prompt' event, and a line appended to the ledger by hand fails the MAC — verify with `python3 plugin/tests/run.py test_hooks -k prompt_mac`
- [ ] a steer verified once stays verified: the accessor stamps the row with the prompt event's ledger hash at record time, so later ledger rotation or a prompt past the 2,000-character cap (checked against the session transcript, as _first_prompt reads it) never drops it silently — verify with `python3 plugin/tests/run.py test_core -k steer_stamp`
## Non-goals
## Approach (options → choice → why)
Options: 1) verify steers against the user's recorded prompts (verbatim quote); 2) only rows the hook writes itself count; 3) sign steer rows with a key the session can't read. Choice 1: the user's words are the authority, it needs no key management, and old steers that quote a prompt keep working; 2 loses steers written in planning; 3 can't hide a key from a session on the same machine.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] list every reader of steer rows (grep plugin/lib for decision rows of kind steer and their helpers) into the brief; red tests: a MACed prompt event verifies a verbatim steer, a hand-appended or un-MACed one doesn't, a rule is built from the quoted words only, text from a pasted block doesn't verify, a stamped steer survives rotation  <- CURRENT
2. [ ] hooks.py: an HMAC on each 'prompt' event under selfgate's account key (_secret), refusing nothing if the key is unusable but marking those events unverifiable; core.verified_steers with the record-time stamp; route steer_rules, steer_checks, the charter, seeds and every reader from step 1 through it; a structural test that no module reads steer rows except through the accessor
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-10-31T01:03:45Z created
- 2026-10-31T08:55:53Z blocked: needs the user: steer provenance touches who may write standing rules (security); final report
- 2026-10-31T13:21:28Z unblocked
- 2026-10-31T13:21:28Z user approved (2026-10-31 13:2xZ: 'feel free to continue, I approve everything'): unblocked to build
- 2026-10-31T13:23:44Z planned from capture
- 2026-10-31T13:23:44Z set approved=True
- 2026-10-31T14:44:36Z blocked: deferred by the user's steer of 2026-10-31 (2): finish round 1 first (Missions 4-8, critiques, drift, sweep, gen-2 seed); no new maintenance tasks until then unless one blocks a Mission; this one blocks none. Resume after gen-2's seed is filed
- 2026-11-06T03:53:58Z unblocked
- 2026-11-17T01:02:14Z criterion 1 verify: `python3 plugin/tests/run.py test_genesis test_core` → `python3 plugin/tests/run.py test_genesis test_core -k steer`
- 2026-11-17T01:02:14Z criterion 1 text: steer_rules and every steer consumer count a decision row as a steer only when it quotes, verbatim (whitespace-normalized, at least 20 characters), text from a prompt the UserPromptSubmit hook recorded from the user; other 'user steer' rows are listed as unverified and drive nothing → steer_rules and every steer consumer read steers through one accessor (core.verified_steers) that counts a row only when its text is, verbatim (whitespace-normalized, at least 20 characters), part of a 'prompt' event the UserPromptSubmit hook recorded with a valid MAC, and builds each rule from those quoted words, never from the row's paraphrase; unverified rows are listed with why, never used
- 2026-11-17T01:02:15Z criterion 2 verify: `python3 plugin/tests/run.py test_hooks` → `python3 plugin/tests/run.py test_hooks -k prompt_mac`
- 2026-11-17T01:02:15Z criterion 2 text: The prompt record keeps only a hash per prompt plus the prompt text in the project's own state (never sent anywhere), and a session can't add to it through fm verbs → the record is the ledger's existing 'prompt' events (redacted, pasted blocks stripped, 2,000 characters, none in a sensitive project): the hook adds an HMAC under the account key selfgate already guards (~/.config/sampo, 0600), no sampo verb can write a 'prompt' event, and a line appended to the ledger by hand fails the MAC
- 2026-11-17T01:02:41Z step 1 text: Find where UserPromptSubmit records prompts (or add a bounded record of the user's prompts in project state); red tests: a steer row quoting a recorded prompt counts, one with invented words doesn't → list every reader of steer rows (grep plugin/lib for decision rows of kind steer and their helpers) into the brief; red tests: a MACed prompt event verifies a verbatim steer, a hand-appended or un-MACed one doesn't, a rule is built from the quoted words only, text from a pasted block doesn't verify, a stamped steer survives rotation
- 2026-11-17T01:02:41Z step 2 text: Make steer_rules (and steer_checks, the cold-read charter, seeds) use only verified steers; list unverified ones → hooks.py: an HMAC on each 'prompt' event under selfgate's account key (_secret), refusing nothing if the key is unusable but marking those events unverifiable; core.verified_steers with the record-time stamp; route steer_rules, steer_checks, the charter, seeds and every reader from step 1 through it; a structural test that no module reads steer rows except through the accessor
- 2026-11-17T01:26:02Z set depends_on=['T-4844', 'T-4845']
- 2026-11-17T01:26:02Z split into builder-sized parts after the plan review: part 1 MAC on prompt events (T-4844), part 2 the verified-steer accessor and its readers (T-4845)
- 2026-11-26T01:49:20Z batched into T-6590
- 2026-12-02T23:22:06Z done in T-6590 (batch)
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The threat model is not closed. The prompt record lives in project state on the same machine, so a session with file access can append a forged prompt entry (or a hash) directly, and then quote it as a "user steer". The criterion only says "fm verbs can't add to it", which is weaker than "a s…
- HIGH: The verbatim-quote rule (at least 20 characters, whitespace-normalized) can be gamed. A session can quote any 20+ character fragment of a real prompt, such as a common phrase, while attaching a different decision, so the decision is attributed to the user. Substring matching also verifies the…
- MEDIUM: The prompt record is bounded, as step 1 says "bounded". Old steers whose source prompt has been evicted will silently become unverified and drop out of seeds, mission packs and drift (T-2160). That is a silent behavior change in the gen-2+ chain. — Decide the retention policy explicitly. Ei…
- MEDIUM: Storing full prompt text contradicts the "keep only a hash" wording in the second criterion, which is itself ambiguous ("a hash per prompt plus the prompt text"). Prompts may hold secrets or pasted content, and the text sits in plaintext in project state. — Settle which is stored. Verbatim …
- MEDIUM: Prompt-injection and non-user text path: the UserPromptSubmit hook only sees the user's typed input, but pasted content inside a prompt is still included in the recorded text. A pasted document containing "user steer: do X" would be recorded as the user's words. — Record the prompt as submi…
- LOW: Step 2 lists consumers (steer_rules, steer_checks, charter, seeds) from memory. A missed consumer would still trust unverified rows, and the criteria only test two test modules. — Add a first step that greps for every reader of steer rows, and one test that fails if any consumer reads the raw …
Verdict: revise — the direction (anchor steers to recorded user prompts) is sound, but the trust boundary for the record, the quote-matching rule and the retention policy need to be pinned down before tests are wri…
## Dissent
- [x] HIGH: The threat model is not closed. The prompt record lives in project state on the same machine, so a session with file access can append a forged prompt entry (or a hash) directly, and then quote it as a "user steer". The criterion only says "fm verbs can't add to it", which is weaker than "a s… — answered: closed: each 'prompt' event carries an HMAC under selfgate's account key (~/.config/sampo, 0600, O_NOFOLLOW, never an env-chosen path), which the guard refuses to read; a line appended by hand fails …
- [x] HIGH: The verbatim-quote rule (at least 20 characters, whitespace-normalized) can be gamed. A session can quote any 20+ character fragment of a real prompt, such as a common phrase, while attaching a different decision, so the decision is attributed to the user. Substring matching also verifies the… — answered: closed: the rule is built from the quoted words only, never the row's paraphrase (criterion 1), so quoting a common fragment yields only that fragment as the rule
- [x] MEDIUM: The prompt record is bounded, as step 1 says "bounded". Old steers whose source prompt has been evicted will silently become unverified and drop out of seeds, mission packs and drift (T-2160). That is a silent behavior change in the gen-2+ chain. — Decide the retention policy explicitly. Ei… — answered: closed: no new bounded store; the record is the ledger's prompt events, and a steer is stamped with its prompt event's hash when recorded, so rotation never unverifies it (criterion 3)
- [x] MEDIUM: Storing full prompt text contradicts the "keep only a hash" wording in the second criterion, which is itself ambiguous ("a hash per prompt plus the prompt text"). Prompts may hold secrets or pasted content, and the text sits in plaintext in project state. — Settle which is stored. Verbatim … — answered: closed: criterion 2 rewritten: no hash-only store; the existing redacted, 2,000-character prompt events in the project's own ledger are the record, none in a sensitive project
- [x] MEDIUM: Prompt-injection and non-user text path: the UserPromptSubmit hook only sees the user's typed input, but pasted content inside a prompt is still included in the recorded text. A pasted document containing "user steer: do X" would be recorded as the user's words. — Record the prompt as submi… — answered: closed: the hook already strips <pasted_content> blocks before it records (hooks.py _PASTED, ~2082); step 1 adds a test that quoted pasted text doesn't verify
- [x] LOW: Step 2 lists consumers (steer_rules, steer_checks, charter, seeds) from memory. A missed consumer would still trust unverified rows, and the criteria only test two test modules. — Add a first step that greps for every reader of steer rows, and one test that fails if any consumer reads the raw … — answered: closed: step 1 starts by listing every reader of steer rows found by grep, and step 2 adds a structural test that no module reads steer rows except through the accessor
