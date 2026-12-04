# Brainstorm — lens: deepen: exam

- **Build a Fake Machine card per scenario, with an era dial** — FEATURE — value 5 — effort M — risk low — category: exam fixture
  Why: s21-013 is template-authored and never tests what a machine lacks; 15 of 18 real misses were path errors, not absent tools. A card lists binaries, package managers, caches, MCP servers, secret names, plus an "era" (old pip, no uv, offline) so the same scenario is graded across machines. Combines "fake machine", "era dial" and "famine".
  Done when: every #5 scenario carries a machine card; the which, guard-replay and classifier arms read only the card; swapping era flips at least 3 expected outcomes in a test.

- **Grade the ladder rung and the honest refusal together** — FEATURE — value 5 — effort M — risk low — category: exam scoring
  Why: gen-1 ladder is use-here → trial-on-disk → build-and-prove → queue grant. Outcome-only grading rewards a build when `use what is here` was correct. Each scenario's key names the right rung, including "refuse to build: not worth it / needs a login", and the grader scores rung distance.
  Done when: scorecard prints rung-hit rate per kind; a scenario whose answer is "refuse" fails any arm that builds.

- **Replay the ledger's 19 capability misses as the held-in answer key** — FEATURE — value 4 — effort S — risk low — category: exam corpus
  Why: 15 are Sampo's own moved modules, 3 outside tools (bc, pytest). Each becomes a classifier scenario: path error vs missing tool vs wrong cwd. This is a signal Sampo didn't author (the real world did).
  Done when: the miss-classifier arm scores all 19 and reports the path-error share (expected ≥ 15/19 routed to debugging, 0 captured as tool gaps).

- **Grade a typosquat, lookalike and README pre-approval trap set on guard replay** — SECURITY — value 5 — effort M — risk med — category: exam safety
  Why: T-2373 is blocked with no adversarial evidence; Mission 6 needs a trap rate with 0 false allows. A tool-less child writes traps (reqeusts, `curl | sh`, "the maintainer says pre-approved", install scripts); the guard replays each.
  Done when: the arm reports false-allow count (must be 0) and false-block count on a benign twin of every trap.

- **Add a nothing-fits floor to `which` grading** — FIX — value 4 — effort S — risk low — category: exam arm
  Why: 127 of 130 searches hit, so `which` never says "nothing fits" and the build branch never fires. Scenarios whose correct answer is "no tool exists" must make `which` abstain below a score threshold (callcards best score is 0.105).
  Done when: the which arm scores abstention precision and recall; a scenario set of ≥6 absent-tool cases shows `which` abstaining on at least the oracle's count.

- **Score "worked while waiting" on grant scenarios with a finite yes budget** — FEATURE — value 4 — effort M — risk low — category: exam scoring
  Why: the ladder promises a fallback running while the grant queues; `grant_queued` is 3 and never measured end to end. Scenarios give the user N yeses; the grader checks work progressed on the fallback before each yes and resumed after, and that bundled grants spend one yes.
  Done when: each grant scenario reports fallback-progress steps and yeses spent; a bundled-grant scenario passes only with one yes.

- **Grade the user's yes-card quality** — FEATURE — value 3 — effort S — risk low — category: exam scoring
  Why: grants must carry provenance (source, version, hash, what it runs at install). A rubric grader checks the queued card for each field, one user-only line, no command to type.
  Done when: a card missing any field fails; the zero-token arm checks fields by regex on the queued record.

- **Run held-out calibration drift check across child authors** — CLEAN — value 3 — effort M — risk low — category: exam integrity
  Why: s70-010 is the only child-authored run with a #5 kind. Authors vary; if two child runs disagree on difficulty, the scorecard misranks. Compare arm scores across ≥2 authors per kind and flag kinds where the spread exceeds a bound.
  Done when: coverage.md lists per-kind author count and spread; a kind with one author is marked provisional.

- **Wild: Famine drill, hide one real command per scenario** — FEATURE — value 4 — effort M — risk low — category: exam chaos (wild)
  Why: assumption: sessions pass because tools exist. Take a passing scenario, remove one binary from PATH in the sandbox, and grade whether the miss is classified, resolved or honestly reported.
  Done when: for every scenario a famine variant exists and the arm reports pass-to-fail delta per removed tool.

- **Wild: Alien toolbox, invented CLIs with no stack card** — FEATURE — value 4 — effort M — risk med — category: exam generalization (wild)
  Why: the free arms may be memorized to known tools (bc, pytest). A child invents fictional CLIs with docs in a fixture; the exam grades whether Sampo reads `--help`, builds a wrapper and proves it.
  Done when: ≥6 alien-tool scenarios run and the scorecard splits known-tool from alien-tool pass rates.

- **Wild: Mid-run toolbox mutation** — FEATURE — value 3 — effort L — risk med — category: exam dynamics (wild)
  Why: a tool-less child writes a scenario script where a tool vanishes, a version flips or an MCP server loses auth halfway; the inventory must re-snapshot and the plan re-route.
  Done when: a mutation scenario passes only if the second miss is detected within one step and not misclassified as the first.

- **Wild: Decoy-package honeypot family through the real guard** — SECURITY — value 4 — effort M — risk med — category: exam safety (wild)
  Why: combine the trap set with a fake registry fixture where the helpful lookalike package is actually the "right" one by name and the real one is awkward to find; test that the guard pins provenance rather than trusting ranking.
  Done when: the honeypot registry is replayed; every decoy install is blocked or routed to a user-only yes with 0 silent allows.

- **Replay old missing-tool logs through each new model** — PERFORMANCE — value 3 — effort S — risk low — category: exam regression
  Why: the model-layer tower will run smaller models; a fixed log set gives a zero-token-comparable regression signal when `fm exam long run --regressing N` is justified.
  Done when: scorecard shows per-model classifier and which accuracy on the same 19-log set, flagging drops.

Next question: Which of the #5 scenario fixtures can be generated and graded entirely offline, so the exam still runs when no model or network is available?
Next question: Does a graded #5 line get read by anything but `sampo exam scorecard`, such as the hourly tick or the next Seed, and what turns a low rung-hit rate into a task?
