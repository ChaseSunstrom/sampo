# Brainstorm — lens: user value

- **Bind the live page to loopback and check Host and Origin** — SECURITY — value 4 — effort S — risk low — category: web-surface
  Why: the pack lists the web UI as the surface, and sampo-live.service serves it on the user's machine. Nothing shown covers DNS rebinding or cross-site requests to a local server. Assumption: it listens on localhost with no per-request check.
  Done when: a request with `Host: evil.example`, or an Origin from another site, gets 403, and a test covers both.

- **Give headless children a role-keyed environment allowlist** — SECURITY — value 4 — effort M — risk med — category: credentials
  Why: Kalevala runs one headless session per tower step, and the push grant is "at any time". Assumption: children inherit the parent's env, including SSH_AUTH_SOCK and GH tokens. Only the `sampo ship` step should hold a push token scoped to the single repo.
  Done when: a test session step prints its env and shows no credential variable the role doesn't name, and a ship step's token fails against any other repo.

- **Add a threat-model milestone to every plan** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: the thin area is security, and a decomposed plan for a "best-in-class" product has no security row today. The row is derived from the surfaces the goal touches: web UI means origin checks and auth, an installer means integrity, a daemon means socket permissions. DONE can't be declared until the row's checks have run. Before DONE, a cold child tries to abuse the finished output.
  Done when: a plan for a web-UI goal contains the row, and the finish-line check fails while any listed check is unrun.

- **Hold new dependencies for an ask during unattended steps** — SECURITY — value 4 — effort M — risk low — category: supply-chain
  Why: unattended climbs add packages while nobody watches. Assumption: no admission rule exists beyond the Ward. A step that wants a package outside the lockfile files one ask with name, age, install-script flag and a typosquat-distance check, and installs nothing.
  Done when: a step that runs `pip install newpkg` ends with a filed ask, no install and no lockfile change.

- **Keep a standing-grant ledger that decays** — SECURITY — value 4 — effort S — risk low — category: permissions
  Why: the user's steers hold a push grant ("at any time"), a publish grant and trust/bypass rules, each spent on use. Nothing shows the user their total standing authority. `sampo grants` lists each grant with its last use and scope. A grant idle 30 days reverts to asking once.
  Done when: a grant idle past 30 days shows as expired and the next push asks exactly once, then the grant is re-armed on a yes.

- **Redact credentials at goal capture** — SECURITY — value 4 — effort M — risk low — category: intake
  Why: the user pastes logs and terminal output into asks, and steers and tower data are published to site/genesis on main. Assumption: capture stores verbatim. At capture, token-shaped strings become handles, with the originals kept only in a local file outside everything that is published.
  Done when: a pasted `ghp_…` string never appears in tasks, memory, the ledger or site/genesis, and a handle resolves locally.

- **Seed a new project's plan from a finished tower's decomposition** — FEATURE — value 4 — effort M — risk med — category: planning
  Why: gen-0 says `fm genesis draft` runs in any repo, and the user has finished towers whose ordering was already paid for. Assumption: nothing reuses a past decomposition. The new plan keeps the old tower's milestone order and per-step costs as priors, labelled as borrowed, and a cold read strips anything specific to the old project.
  Done when: a new tower's plan shows "borrowed from T-xxxx" on at least one milestone, with a cost prior and no old project names.

- **Rewind a plan to an earlier date** — FEATURE — value 3 — effort S — risk low — category: continuity
  Why: the plan carries over days and crashes, and the user steers mid-climb. `sampo goal rewind <date>` shows the plan as it stood then, with a diff and a one-key restore. Assumption: plan versions are in git, not a ledger.
  Done when: after two plan edits, rewinding to yesterday prints the old plan and the diff, and restoring brings it back exactly.

- **Limit how many towers are open at once** — FEATURE — value 3 — effort S — risk low — category: attention
  Why: many towers and Missions compete, and the user's steers say never to drop work for budget. A cap of 3 open towers is chosen by the user. The rest show "waiting" with the one reason, and the spend cap goes to the open three first.
  Done when: opening a fourth tower asks which one sleeps, and the sleeping tower's steps are not launched.

- **Close the user's typed-by-hand gaps after DONE: adoption-gated done** — FEATURE — value 5 — effort M — risk med — category: finish (wild)
  Why: the user's recent hand-work shows "closed" often didn't mean "used": hand-closes, stale servers, unseen skills. A tower stays "provisionally done" until the shipped capability has been invoked N times by a real session path, or one week passes with a note saying why not. Assumption: a usage log of verbs exists.
  Done when: a tower whose new verb nobody has called stays provisional, with a morning-card line, and flips to DONE on the Nth real call.

- **Hand over a caretaker will when the user goes quiet** — FEATURE — value 4 — effort M — risk med — category: unattended (wild)
  Why: the climbs run over days and the user is the single point of failure. After N days with no user message, the drive enters caretaker mode: it finishes only local, proven work, stops using push and publish grants, and writes a one-page will saying what's in flight, what is parked and how to resume.
  Done when: in a fake-clock test, day N+1 shows pushes stopped, the will written and open lanes parked, and the user's next message restores the previous behaviour.

- **Haunt finished towers with hostile input** — SECURITY — value 3 — effort M — risk low — category: regression (wild)
  Why: DONE decays silently when later edits change a surface. Each month, one finished tower's surface gets a read-only hostile pass: oversized inputs, injected text, a bad Host header. Anything found files a FIX against the tower that owns the surface.
  Done when: a planted regression in a finished tower's surface is found by the monthly pass and filed with the owning tower named.

- **Say who a plan step could hurt, in one line** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: the user reviews by exception and has little time. Each step in the morning card carries "could touch: files / network / money / other repos", derived from its capability scope. Assumption: scopes are known per step.
  Done when: the morning card shows that line for each step and flags any step whose real writes exceeded its stated scope.

Next question: what do the user's current hand-closes and hand-restarts say about the gap between "merged" and "live"? That gap is where the adoption-gated done in this round would get its signal.
Next question: which of the user's standing grants would the user be surprised to learn are still active after a month away?
