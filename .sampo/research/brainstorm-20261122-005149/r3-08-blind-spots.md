# Brainstorm — lens: blind spots

Blind-spot lens: the pack's "what earlier brainstorms missed" is a list of asks the user had to type that no brainstorm predicted. The pattern in every one is the same: the brainstorms optimised a mechanism (cards, lanes, reviewers) but never asked "what is the lead actually re-doing by hand, and what does 'done' mean for *this* user?" So I name the missing question per miss, then ask it of the whole project, and give the ideas the question surfaces.

The misses, and the question each one implies:
- Per-lens pack, resume brief, auto-evidence, short views → "What is the per-call cost of the agent's context, and does each one get the minimum it needs?" (brainstorms sized lanes, not *reads*)
- Risk-scaled ceremony → "Which chores are actually risky, and can I skip the rest?" (brainstorms assumed fixed ceremony)
- Trunk-red block on `select.md` → "What exactly is 'red' and what blocks a close?" (no single definition)
- Zero-tool-lead ask → "What is the one thing only the human does, and how do I prove nothing else is?"
- Lease/same-parent confusion → "How many sessions own a file at once?" (identity model missing)
- Recurring card asks (undo, redact, fence, lease, seal, canary) → "What guarantees does a *hand-applied* change get that an applied card doesn't?" (the card brainstorms never asked about safety of the apply, only about the call)

The class still missing: **the guarantee layer** (undo, seal, lease, fence, redact, atomic-apply) — every one of these was filed by the user, none was predicted, because every brainstorm treated "a card ran" as success and never "a card ran *safely and reversibly*." Second missing class: **the definition of red/done** as one source of truth.

- **Define 'red' and 'done' in one file, consumed by the close gate and the Board** — FIX — value 5 — effort M — risk low — category: definition
  Why: the trunk-red block (T-5718) came from `select.md` lacking one line — a *string match* as a gate. No brainstorm asked "what makes a close blocked?" so the definition is scattered and hand-kept.
  Done when: `sampo why <red-state>` prints the single rule that failed, and a task cannot close until that rule is green.
- **Make the guarantee layer first-class: every applying change gets undo, seal, lease, fence, redact by default** — FEATURE — value 5 — effort L — risk med — category: safety
  Why: undo, seal, lease, fence, redact, canary were each filed by the user (C56, C57, C58, C63, T-seal, T-canary) — six separate asks, none predicted. Brainstorms asked "will the card be called?" never "can I safely revert a card I just applied?"
  Done when: `sampo card apply` fails fast unless all five guarantees are satisfiable, and a two-day-old apply still reverts cleanly.
- **One session-identity model: name every session/lease/parent that owns a file, and a single arbitration rule** — FIX — value 4 — effort M — risk med — category: identity
  Why: T-5720 (same-parent lease advisory) is a patch over an absent identity model; the user had to hand-ask it. Question no brainstorm asked: "how many owners can a file have at once, and who wins?"
  Done when: `sampo why <lock>` names every holder and the one rule that resolved it, with no special-case code per scenario.
- **A "no-lead" conformance exam as the definition of done, not a goal** — FEATURE — value 5 — effort M — risk med — category: exam
  Why: the zero-tool-lead ask (T-5719) was the user's own, made after a run, not predicted. The missing question: "how do I *prove* nothing the lead does is still required?" Brainstorms described the pipeline; none made the proof a gate.
  Done when: a suite runs a full task with the lead's tool calls forbidden and fails loudly on the first chore the lead would have had to do.
- **Treat 'cheap' as a per-call number, and meter every read/launch against it** — FEATURE — value 5 — effort M — risk low — category: cost
  Why: per-lens pack, resume brief, auto-evidence, short views are all the same unasked question: "what's the minimum context this call needs?" Brainstorms sized *lanes*; never a single *read*.
  Done when: the Board shows tokens-per-chore, and a call over its budget is refused with the cheaper equivalent named.
- **Scale ceremony to measured risk, with risk derived from the diff, not a tier** — FEATURE — value 4 — effort M — risk med — category: risk
  Why: T-5704 was the user's own ("why isn't there a faster way?") after paying full process for low-risk work. No brainstorm asked "which of *these* chores are actually risky?"
  Done when: a S task with a 5-line diff skips review rounds and a 200-file migration can't, with the risk line printed at launch.
- **Recover the user's own hand-work as the measured baseline before claiming savings** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: "dropped" asks (evidence ✗, macOS probe, lock refusal) show the user correcting *measurement*, not building. The missing question: "what did I do by hand before, so 'saved' is real?" Brainstorms claimed savings; none baselined them.
  Done when: every close prints "saved N turns vs your recorded hand baseline," and a run with no baseline prints "not measured."
- **An exception inbox as the *only* human surface: one place, every user-only blocker, with the reason** — FEATURE — value 5 — effort M — risk low — category: ui
  Why: the zero-tool ask implies a single place for the only things a human does, but no brainstorm named it or its schema. Question never asked: "what is the one screen that is the user?"
  Done when: the lead shows exactly the exception inbox; there is no other surface that can page the user.
- **wild — A "would a card / hook / MCP have caught this?" tag on every red-trunk, drop, and miss** — FEATURE — value 3 — effort S — risk low — category: meta
  Why: the whole "missed" list *is* this tag, applied retroactively by hand. The missing question: "for each thing I had to ask, which mechanism should have predicted it?" This makes future gaps self-file.
  Done when: `sampo doctor` lists every untagged miss, and a new card/hook that would have caught one auto-files a task.
- **wild — Self-tuning from the miss ledger: Sampo rewrites its own ceremony, budget and model tier from the last N misses** — FEATURE — value 4 — effort L — risk high — category: self-tune
  Why: the misses are structured data (what, which mechanism, what it cost) that no brainstorm said to feed back. Question never asked: "can the loop *learn* its own defaults from its own errors?"
  Done when: after 50 misses, the pipeline's default ceremony and model tier change without a human, and the change is logged with the misses that drove it.
- **wild — "Never again" deck: compile the user's corrections and drops into a checked, replayed guard** — FEATURE — value 3 — effort M — risk med — category: memory
  Why: the "dropped" list is the user teaching Sampo what *not* to do, by hand, repeatedly. The missing question: "do I re-ask the same correction because the fix isn't enforced?" (cf. T-4519 ran an old script.)
  Done when: every drop becomes a standing check in `fm decide --check`, and re-doing it fails a doctor.
- **wild — A "trust receipt": one artifact proving zero-touch, cheap and safe for a run, handable to a colleague** — FEATURE — value 3 — effort S — risk low — category: proof
  Why: the user keeps asking for *proof* (fast, cheap, no tools) rather than trust. No brainstorm produced a single artifact that answers all three at once. The missing question: "what is the one thing I'd show someone to believe it ran clean?"
  Done when: the run ends with one receipt: tool-calls-by-lead, cost-vs-budget, guarantees-met, and the exception-inbox diff.
- **Ask the whole project now: which of these guarantees does the *current* apply path actually provide, and where is it silent?** — FIX — value 4 — effort S — risk low — category: audit
  Why: T-5683–T-5720 are all symptoms of an apply path with un-stated guarantees. The single question the brainstorms skipped: "what happens if this apply is wrong, mid-run, unattended?"
  Done when: an audit lists each guarantee as present/absent/silent on the current path, and "silent" is a red cell.
- **wild — Fault-injection on the guarantee layer: a chaos day that kills a session, poisons a lease and corrupts an apply, then checks recovery** — PERFORMANCE — value 3 — effort M — risk high — category: reliability
  Why: every miss is a *failure* the user hit; none was predicted because nothing exercised the failure path unattended. The missing question: "does the loop survive its own worst moment with no human?"
  Done when: a scripted fault set is injected into a sandboxed run and the loop recovers to green with no tool call from the lead.

Next question: for the apply path, which of the five guarantees (undo, seal, lease, fence, redact) is currently *absent* rather than merely *untested*, so the guarantee layer is built in the order the user will actually break?
Next question: what is the single source of truth the close gate should read for "red," and does `select.md` (the trunk-red blocker) get generated from it or hand-kept?
