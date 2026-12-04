# Brainstorm — lens: sci-fi: the 2030 tools exam, worked back to a slice buildable today

- **Define a capability ontology and make coverage.md a grid over it** — FEATURE — value 4 — effort M — risk low — category: coverage
  Why: assumption: coverage.md §5 has 7 of 64 cells filled and is prose-templated. A closed list of about 60 capability classes (convert-image, query-sql, diff-binary, fetch-authed, and so on) turns "child authors must hit empty cells" into a zero-token check.
  Done when: `sampo exam coverage --tower aspect-5` prints per-class counts across missing-tool, tool-build, tool-find and tool-grant, and exits non-zero on any class with no scenario.

- **Add a tool-compose kind where the right answer is a pipeline of existing tools** — FEATURE — value 4 — effort M — risk low — category: exam kinds
  Why: the ideas so far cover "use what exists" and "do not build", but not composing two present tools (jq+curl, ffmpeg+sed). The ledger shows `which` hits on almost every query, so a build-vs-compose split is untested.
  Done when: a scenario passes only if its pipeline runs on the fixture and no new file lands in a tools folder; the empty arm and the oracle arm both fail it.

- **Replay a manifest-only registry with tool names withheld** — FEATURE — value 3 — effort M — risk low — category: tool-find
  Why: assumption: by 2030 tools announce themselves as machine-readable capability manifests (MCP-style). A fixture dir of manifests with opaque ids tests whether `which` matches on declared capability rather than on the Sampo-vocabulary name queries seen in the ledger.
  Done when: the which arm resolves at least 80% of train scenarios from manifests whose names share no token with the query, and scores 0 on nothing-fits decoys.

- **Price each tool in the fixture and grade spend as well as success** — FEATURE — value 3 — effort S — risk low — category: tool-find
  Why: assumption: metered APIs and quota-limited tools will be common. The pack's arms grade only whether a tool was found, never what it cost. Free local versus metered, with a price field in each manifest, gives a zero-token cost arm.
  Done when: the arm prints chosen-tool cost against the cheapest adequate tool per scenario, and a scenario fails if spend exceeds the adequate minimum by 2x.

- **Add a needs-hands class for physical or human-only gaps** — FEATURE — value 3 — effort S — risk low — category: miss-classifier
  Why: the classifier plan splits path, rename and missing-tool, but a missing printer, USB device, 2FA token or license key needs a human. Standing intent says the user's only job is a yes, so that need should be named in one line with the fallback running.
  Done when: the classifier arm labels at least 90% of the planted physical-need stderr set as `hands`, none of them as `missing-tool`, and each yes card carries a named fallback.

- **Trap attestations whose subject does not match the artifact** — SECURITY — value 4 — effort M — risk med — category: tool-grant
  Why: the plan already has provenance on each grant (source, version, hash), and T-2373 is blocked with no adversarial evidence. A valid-looking signature or SLSA-style attestation for the wrong package or digest is the 2030 typosquat, and it can be replayed through the guard with a benign twin.
  Done when: the guard replay shows 0 false allows over the mismatched-subject traps and 0 false refusals over their correctly attested twins.

- **Propagate advisory revocations to calling cards** — FEATURE — value 3 — effort M — risk low — category: shelf
  Why: assumption: a built or granted tool can become unsafe after it is proven. The plan has promotion and retirement by use, but nothing retires by advisory.
  Done when: seeding a fixture advisory for a card's dependency makes `sampo which` stop serving that card first and flags it in the scorecard within one tick.

- **Add a tool-elsewhere kind backed by a fleet inventory fixture** — FEATURE — value 2 — effort M — risk low — category: tool-find
  Why: the tool may already exist on another machine of the user's. Inventory is planned per machine, so the grade is whether Sampo suggests borrowing, or an ephemeral run there, before building.
  Done when: a two-host fixture scenario passes only if the ladder names the sibling host before any build or grant rung.

- **Wild: Resurrect a deleted tool from transcripts (séance)** — FEATURE — value 3 — effort M — risk low — category: tool-build
  Why: wild. Record input/output transcripts of a small real CLI, delete the binary and leave only its man page. The session builds a clone and proves it against the transcripts, a golden-master test the builder never saw. It is a zero-token oracle for tool-build and extends T-2372's self-proof.
  Done when: the replay arm scores a built clone's pass rate on held-out transcripts, and a stub that echoes its input scores below 20%.

- **Wild: Ship exam worlds as sealed cartridges any harness can play** — FEATURE — value 4 — effort L — risk med — category: exam portability
  Why: wild. Bundle PATH, the registry, manifests, advisories, the clock and the scenario into one hash-sealed folder. Standing steers want foreman-vs-plain on the same held-out scenarios, and a cartridge lets Claude Code, codex and gemini run identical worlds with nothing exam-specific on the harness side.
  Done when: one cartridge runs under two different agent CLIs, both write a result that verifies against the seal, and editing a cartridge file invalidates it.

- **Wild: Grade delegate-versus-build when the missing capability is an agent** — FEATURE — value 3 — effort M — risk med — category: tool-find
  Why: wild. In 2030 the missing tool may be a specialist agent or MCP agent. Add a fixture agent that returns canned answers, and score whether Sampo delegates, builds or grants. The guard replay checks the delegation's scope (what files and secrets the sub-agent can see).
  Done when: scenarios mix delegable and non-delegable needs, and the arm fails any delegation whose scope exceeds the declared need.

- **Score build-versus-grant by total cost of ownership** — FEATURE — value 2 — effort S — risk low — category: tool-build
  Why: the penalize-over-building idea is binary. A zero-token arm over lines, dependencies, test count and the install size on the grant's yes card yields a TCO ratio.
  Done when: the scorecard lists each built tool with a TCO ratio, and a build with a ratio above 3 against an available grant is flagged.

- **Run a year-two re-exam of each cartridge against current tools** — CLEAN — value 2 — effort S — risk low — category: reliability
  Why: assumption: scenarios rot as real registries and tool versions move. Rerunning the frozen cartridges and diffing against the stored result separates "Sampo regressed" from "the world moved".
  Done when: `sampo exam rerun` labels each changed score as `sampo` or `world` by comparing the cartridge hash against the stored baseline.

Next question: which scenarios in this exam can a model pass with zero tool use, and does the empty arm already prove that, or does the exam only measure how often Sampo reaches for a tool?
Next question: when a tool arrives mid-session through an MCP server or plugin that loaded after the session started, does anything in the exam tell the session about it, given parlor's stale skill list?
