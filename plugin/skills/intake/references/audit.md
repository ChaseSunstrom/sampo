# Audits (reference)

Before a task is done, independent audits look at the finished change through different lenses, each with its own
prompt and a deliberately different slice of context, so no single framing (least of all the implementer's) decides
what counts as correct. `sampo task done` refuses until the tier's audits are recorded after the last change.

| Tier | Required (recorded after the last step evidence and the last file edit) |
|---|---|
| S | `self`: run the checklist below yourself, all five lenses, in the main thread |
| M | `intent` + one of `adversary` / `edge` / `operator` / `maintainer` (pick the riskiest), via `sampo:reviewer` |
| L | all five: `intent`, `adversary`, `edge`, `operator`, `maintainer`, in one `sampo:reviewer` pass |
| XL, HUGE, GIANT | the same five as L (T-4220: a big task is reviewed like L) |

**Review depth (T-5841).** What `sampo audit prep` and `sampo audit run` put in the brief, and the reviewer model, follow the diff's process tier, not the table above; the table is the claimed tier's groups, which the close gate requires only at process tier normal or risky. T-5715: a trivial change (docs or prose only) owes the self audit alone, a small one a single combined group for a claimed M; a sensitive change keeps the adversary lens at every tier; a stamped process tier is only ever raised. Models advise, proof decides: depth never gates a close.

| Depth | Lenses in the brief | Reviewer model |
|---|---|---|
| light (trivial, small) | `intent` + `adversary`, read as one brief | haiku |
| normal | + `edge` | sonnet |
| risky, or a protected path (guard, hook, secret, auth, exec, land) or a SECURITY task | all five | sonnet |

A light lane whose deterministic checks are clean (an empty pre-audit, a green linked test per code file, at most 80 changed lines) keeps `adversary` alone in `audit prep` (T-10461); adversary runs at every depth. A file a finding on a light lane named floors its next review at normal. `SAMPO_REVIEW_DEPTH=full` reviews every change with all five lenses on sonnet (the header then reads "review depth full"). `--lens` and `--model` override the map.

A conflict-resolution task ("Resolve merge conflict T-N ...") shares its host's lane (`lane_branch` foreman/T-N): `sampo audit prep` and the lane pilot review only its own change, the newest merge commit naming it against the merge tree of that commit's parents, with every commit after it, never the host's whole branch; with no such commit, a merge of something the trunk lacks, or a merge after it, the lane is read whole as before.

`design` is advisory, never required: `sampo audit prep` adds it at any tier when the diff touches UI (markup, styles, components, the foreman-ui pane's hooks, TUI screens; not tests), and `sampo audit run` runs it only then, so a backend diff costs nothing extra. Record it like any lens: `sampo task audit ID design …`.

## Threat model for a diff on a security surface

`sampo audit prep` names this section, with the adversary and edge templates below, in the brief of a diff that adds subprocess, env, path, hook or auth code (T-5972), so the first review applies it; a builder reads the same brief with `sampo audit prep ID --rehearse` before it returns. What must never happen: a guard bypassed, a task authorizing itself, a credential exposed, data lost, untrusted content run. Per surface, answer from the code:
- **subprocess**: an argument or program name from untrusted text (a flag spelled `--x=y`, a leading `-`, a path as an option); `shell=True` or a string command; a missing timeout; a stubbed `Popen` or `os.kill` in a test that lets a Mock pid (1, 0, -1) reach `os.kill` or `os.killpg`; a child that outlives its parent.
- **env**: a variable the child inherits that changes behaviour (PATH, GIT_*, PYTHONPATH, HOME); a variable read from a place a repo or a pasted text controls; a secret passed down.
- **paths**: `..`, symlinks, case, an absolute path where a relative one is meant; a path built from untrusted text and then deleted, moved or opened; a check and the use of its path apart (TOCTOU); what it writes and where.
- **hooks**: a verdict that fails open on an error, a parse failure or a timeout; a refusal that a rephrasing passes; a hook that blocks its own repair.
- **auth**: a credential in a log, a brief, a ledger line or an argument; a check that trusts a field the caller sets; a token or lease that outlives its task.
For each finding, name every sibling instance: grep the pattern repo-wide and list the lines, so one fix closes the class.

## Protocol
1. **Freeze the change.** All steps done with evidence, tests green (`sampo check`). `sampo audit prep ID` saves the diff since the task was focused (untracked files included) and prints step 2's briefs, each with this project's past findings for its lens (so save reviews as `<task>-<lens>`).
2. **Build the review brief** from the templates below (`sampo audit prep ID` does this): one section per lens, each with its prompt and context slice and nothing else. Leave out your plan, rationale and conversation; the point is a fresh view.
3. **Run** it as one `sampo:reviewer` subagent (read-only) whose prompt just points at the brief file `sampo audit prep` wrote (`audits/ID.review.md`); it reads the diff once and reports per lens. Save the reply with `sampo research add ID-review --from-agent <its output file>`. For a big or risky L change, `sampo audit prep ID --split` writes up to three briefs (adversary+edge, intent+operator, maintainer): run one reviewer per brief in parallel, each with a fresh context, and save each reply. When a finding is disputed or costly to fix, `sampo second debate ID --review <saved review>` writes a rebuttal brief: a second reviewer confirms or refutes each finding from the code, and only CONFIRMED findings count. `sampo audit prep` also names installed review skills that fit a lens (e.g. a security-review skill for adversary); one run on the diff counts as that lens: `sampo task audit ID <lens> "/skill" "<result>"`.
4. **Verify every finding yourself**: reproduce it (run the input, read the line, write the failing test). Auditors can be wrong; unverified findings are neither fixed nor dismissed silently.
5. **Resolve**: real finding in scope → fix it test-first (regression test), re-run the full suite. Real but out of scope → `sampo capture --source discovered`. False positive → say why in one line.
6. **Record** each lens: `sampo task audit ID <lens> "<how: agent/lens/diff>" "<N findings: F fixed (tests), C captured (ids), X false positive>"`. A reviewer's saved report needs no re-typing: `sampo task audit ID --from-review FILE` records one audit per `## lens:` section (how = its "What I tried", result = its findings or clean) and prints each row; a report with no lens section is refused. A finding may be `- SEV — where — issue`, `- SEV path:line: issue`, `- SEV: issue` or `SEV: issue`; `*SEV*` emphasis and a nonzero count (`- CRITICAL: 1`) also parse as findings; a severity bullet that parses as none, or a "changes needed" verdict with no finding named, keeps its lens out and quotes the line (T-8232).
7. If a fix changed code after an audit, re-run that lens (sampo rejects audits older than the last edit).

8. **Implicit decisions** (T-0637): every lens also lists the defaults the change took without saying so — a library, a name, a schema or file format, a behaviour at the edges — one line each, so a default the user would have chosen differently is visible; real ones go in the brief's Log or `sampo decide`.

## Lens templates (paste into the reviewer brief)

**intent** — context: the user's raw request(s) verbatim, the acceptance criteria, the diff. Nothing else.
> You are checking whether this change does what the user asked. Read the request as the user meant it, not as the implementer interpreted it. Report: anything asked for that is missing or only partly done; anything done that the user didn't ask for and wouldn't expect; acceptance criteria that don't actually capture the request, or that check an internal state instead of the observable the user will see; places where the user would be surprised by the result (defaults, naming, behaviour changes).

**adversary** — context: the diff, the threat model (what must never happen: guard bypass, self-authorization, credential exposure, data loss, running untrusted content), the files the diff calls into.
> You are trying to break or get around this change. Look for alternate spellings and abbreviations of flags, encodings, quoting and shell tricks, environment variables that change behaviour, path tricks (symlinks, `..`, case), races and TOCTOU, input from untrusted places (pasted text, files, web), failure modes that fail open. Follow each untrusted input (a web page, a registry's answer, a cloned repo's files, another model's or session's output) to every sink it reaches: the terminal (escape sequences), a model prompt (instructions, fake fences), a URL or network request (scheme, private addresses, redirects), a shell or interpreter, a file path, git config or hooks. When the brief lists Destructive sinks (a kill, rm -rf, rmtree or git reset --hard with a computed target), clear each line: say what happens when its target is a stub or Mock, None, 0, 1, -1, an empty string, / (a Mock's pid reaches killpg as 1, every process the user owns), and what the code does before it; a line you can't clear is a finding. Give the exact input that breaks it.

**edge** — context: the diff and this environment matrix: no TTY / CI / piped install; missing tools (jq, git, gh, node, a given python); empty, corrupt or concurrent state; two sessions at once; resumed or compacted sessions; non-default git branch or detached HEAD; different HOME / XDG dirs; slow or no network; large inputs; clock and timezone.
> For each environment above that the change touches, say what happens. Report only cases where the behaviour is wrong or unclear, with the path:line that decides it.

**operator** — context: the diff, the install/uninstall/setup scripts it touches, the docs it touches (README, MASTER.md, CHANGELOG), the user's machine facts (enabled plugins, settings changes, git branch and remote), and cost at scale: multiply out tokens or calls per use × uses per session × parallel sessions × days for every default, loop or hook it adds.
> You run this on a real machine. Check: install and uninstall still round-trip; defaults are what the docs say; always-on context and startup cost don't grow unnoticed; nothing is installed, enabled or disabled that the user didn't approve; git operations land on the intended branch; versions, file maps and docs match the code.

**maintainer** — context: the diff, the neighbouring code it should match, the tests it adds or changes.
> You will own this code next year. Check: every behaviour change has a test that fails without it; tests assert behaviour, not mocks; no duplication of an existing helper; no dead code or speculative options; naming and error handling match the surroundings; the simplest adequate design was used.

**design** — context: the diff's UI files, the screenshots the task names (listed in the brief; Read each image), the acceptance criteria. Added only for a UI diff.
> Read the change as three people, findings under the one who saw them. The art director: does it have a point of view (a typeface, palette, spacing and motion chosen for this product), or the generic tells of generated design that `sampo design lint` names: Inter or the system face everywhere, a purple-to-blue gradient, one radius and one grey shadow on every card, motion with no reduced-motion path? The accessibility reviewer: text contrast (4.5:1 body, 3:1 large text and controls), focus order and a visible focus ring on every control, keyboard reach, prefers-reduced-motion honoured and nothing flashing over 3 times a second, targets at least 24×24 px (44 on touch), alt text and labels. The first-time user, with no instructions: what can I do here, which control is the main one, and after I act, what happened (feedback, a changed state, an error with a way out)? Cite file:line or the screenshot for each finding; what only a screenshot would show, with none named, goes under Not checked.

**self** (S tier, main thread) — answer each in one line before `sampo task audit ID self …`:
intent: does it do exactly what was asked? · adversary: what input or spelling gets around it? · edge: no TTY, resumed session, missing tool, corrupt state? · operator: branch, install/uninstall, docs, defaults, cost at scale (per call × calls per session × sessions × days)? · maintainer: test that fails without the change, no duplication?

## Session audit (FINAL VERIFY)
When the queue empties, run `operator` and `adversary` over the whole session's diff (`git diff <session base>..HEAD`), because cross-task problems (a branch changed underneath you, docs that drifted over several tasks) are invisible per task. Record with `sampo log final_audit '{"lenses":"operator,adversary","result":"…"}'`.
