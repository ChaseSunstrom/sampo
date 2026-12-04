# Seed — generation 1 (tower portability)

Parent: gen-0.md, this tower's copy of the user's Genesis message plus its "## Aspect" line (Portability is this tower's
focus, so its generations work the portability gaps first). This Seed never overrides a goal, MUST, NEVER or DONE-WHEN
there. Read for it: gen-0.md and spec.md here; the root tower's coverage.md (its "## Portability" row) and
gen-4/gap-map.md; the code under plugin/lib/sampo, plugin/hooks, plugin/native, install.sh and
.github/workflows/test.yml; the root exam.jsonl and fm exam scorecard; the gen-1 seeds of the sibling towers ecosystem,
onboarding, multi-user, aspect-11-self-triggerin and aspect-12-staying-lean-a. This tower has no gap-map.md,
coverage.md, not-yet.md or exam line yet.

## What this generation is for

"Portability" here means Sampo runs, and proves it runs, wherever its user's work is: on any host (Linux distros,
macOS, WSL, containers and CI runners, a headless server, arm64, native Windows as far as it can honestly go), on any
runtime it claims (Python 3.12.7 up, any POSIX /bin/sh), across time (Claude Code, Python, git and OS updates), with its
state following the work (a moved, renamed or re-cloned repo, a second machine), and that it can do the same for the
user's own projects. Sampo already has parts:
- Runtime: py.py picks and re-execs a supported interpreter (py.ok: ≥ 3.12.7 and not 3.13.0, py.py:13); install.sh gets
  Python with Homebrew on macOS or uv elsewhere and refuses MINGW, MSYS and Cygwin with "install it inside WSL"
  (install.sh:63). README.md:150 promises "Linux, macOS or WSL".
- CI: test.yml runs Ubuntu on 3.12 and 3.14 as the blocking jobs and macOS 3.14 in three shards marked experimental
  (continue-on-error). 26 commits name macOS or Darwin (T-1284, T-2492, T-2512, T-2560, T-2844, T-3238 …), each a fix
  after a CI run went red.
- Harnesses: agents.py runs Codex, Gemini CLI and opencode through `hook --agent X EVENT`; models.py runs fm code on any
  OpenAI-compatible or Anthropic profile; foresight.py:217 notes "Setup changed (CC a → b)" at session start.
- Hooks: hooks/hook (Python) and hooks/fast (#!/bin/sh, protected core), which runs plugin/native/sampo-fast (Rust)
  when its sum verifies and falls back to hooks/hook on 126/127 (another platform, a broken file).
- State that travels: sync.py's .sampo/ mirror (briefs, decisions, research; focus, grants and run marks stay per
  machine) and home.py's export/import (T-1665: an allowlisted tarball without secrets).
- Desktop: install.sh:217 fetches an AppImage for Linux/x86_64 and a dmg for Darwin.

What is missing, from signals Sampo didn't author first:
1. **Linux is assumed, not declared.** 152 modules hold two sys.platform branches (doctor.py:2764, smith.py:2259).
   Meanwhile 17 modules read /proc (41 sites: hooks.py:1534 and session.py:380 read /proc/PID/cmdline, core.py:719
   the load gate's /proc/loadavg, core.py:1444 a process's start time, "None off Linux"), 14 use fcntl (9 import it at
   top level, core.py among them), 6 run systemctl, 6 name bwrap, 4 read cgroups (cpu.py: the CPU number the user's
   "10% at 100 agents" goal is measured by), smith.py:2259 calls prctl. Off Linux these fall into try/except branches
   that degrade without saying so: the load gate reads no runnable count (core.py:719 sets it to 0). Nothing lists what
   a host must provide, what each capability loses when it doesn't, or tells the user.
2. **macOS is promised but has no platform services.** launchd and launchctl appear nowhere. night.install
   (night.py:215) raises "no systemd --user here" and points at a crontab.txt for `crontab -e`, which hands the user a
   command; serve._systemctl (serve.py:84) says "fm serve needs systemd --user". sandbox.available (sandbox.py:97) has
   only bwrap, so the job tier that prove.trusted runs and onboarding's adoption rely on refuses on every Mac, although
   README.md:582 names Seatbelt for Claude Code's own sandbox there. fm notify's only example is notify-send. Self-
   triggering (#11), verification in a sandbox (#6) and the CPU budget (#12) stop at the Linux border.
3. **Nothing proves Sampo on a host it can't see.** macOS breaks surface only as non-blocking CI jobs after a push. WSL,
   arm64, the 3.12.7 floor and a POSIX-only /bin/sh are never run: CI's "3.12" is the newest patch, and this machine's
   /bin/sh is bash, so hooks/fast never meets dash locally. Four test files skip on a missing platform or binary. Yet
   this machine already has what a local foreign-host run needs: bwrap (a host with no /proc, no systemd, no bwrap
   inside), docker, qemu-aarch64 and qemu-system-x86_64, and uv's CPython 3.10.22 to 3.13.0, the 3.12.7 floor and
   the excluded 3.13.0 among them.
4. **State is tied to a path.** core.slug_for (core.py:485) is the folder name plus sha1 of the absolute path, so a
   moved or renamed folder, or a clone on another machine, starts a new project with none of its lessons, decisions or
   tasks (sync on carries briefs only through a commit). home import (home.py:2, _empty at home.py:291) works only
   into an empty home and keeps each project's old "path". Whether two homes syncing one repo can hand out the same
   task id is unproven either way.
5. **Portability over time is a note, not a check.** "Setup changed (CC 2.1.318 → 2.1.319)" printed this session and
   asks the session to look; README.md says Claude Code was "tested on 2.1.304". No version change of Claude Code,
   Python, git or the OS runs the hook contract before the user's sessions meet a break.
6. **Native Windows cannot even import Sampo.** core.py imports fcntl at top level, so `sampo status` fails on Windows
   Python before it prints a line; install.sh:63 refuses, and nothing measures how far the gap is.
7. **No exam, thin coverage.** louhi.KINDS has no portability kind; spec.md has no Portability row; the root
   coverage.md "## Portability" row fills 3 of its 64 cells, all with stale paths (plugin/lib/fmmodels.py, fmagents.py
   and fmpy.py are now import shims for plugin/lib/sampo/models.py, agents.py and py.py, T-2742).
8. **The user's projects get no portability lens.** fm find has no platform-defect finder (find.py:82 only maps
   win32api to pywin32 for imports), fm genesis spec writes no portability row, and a "make it run on macOS / arm64 /
   Python 3.10" goal has no host to be proven on.

Every Mission is judged by one question: after it, does Sampo, on a host, runtime or version it has never run on
(or a repo that moved, or a second machine), either do the same work with the same proof or say exactly what it can't
do there and why, never weakening its guard to get there, with a held-out score that says so? A Mission that only adds
a doc line, a platform table or a verb no session path calls is tier 1–2 and goes to the inbox.

Boundaries, so nothing is built twice (gen-0 §1): ecosystem's mission-eco-agents proves harness-to-harness parity
(recorded hook payloads for Codex, Gemini CLI and opencode) and mission-eco-surfaces checks each capability's
surfaces; onboarding's mission-onboard-first-light runs install, install-user and uninstall-user in a sandboxed HOME;
multi-user's mission-multi-handoff resumes a task on another machine; aspect-11's mission-trigger-everywhere owns the
trigger plan and the machine-wide unit set; aspect-12's mission-lean-hooks installs the native fast path wherever it
verifies. This tower owns the host axis (what Sampo needs of a host, its backends on each, the foreign-host proof), the
time axis (version-to-version), project identity across paths and machines, and portability as a capability for any
project. It reuses those Missions' fixtures and tests on its hosts: eco-agents' payload store gets a version tag, not a
second store; first-light's sandboxed install runs again on each foreign host. Whichever lands first builds a shared
part; the other reuses it and says so in its critique.

## Missions

Largest open tier 3–4 gaps first; the exam first, because every critique and selection is graded by it; ≤ 8 Missions,
one of them the moonshot (standing intent 3).

| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-port-exam.md | #6, #1, #13 | portability exam kinds with hidden keys, child-authored, ≥ 9 each: port-host (one of Sampo's own paths run on a host with a feature masked: no /proc, no systemd, no bwrap, no cgroups, dash as /bin/sh, the 3.12.7 floor; graded on the same result with the same proof, or a stated loss that names the capability, never a silent degrade or a weaker sandbox), port-move (a repo moved, renamed, re-cloned or opened from a second home; graded on what of its state follows), port-code (generated projects in all 6 louhi.LANGS with planted portability defects, the key naming the host each breaks on), port-upgrade (a recorded harness or runtime version change with a planted break), plus a clean control; the frame grown with fm genesis grow (3); this tower's gap-map.md and coverage.md Portability row, all 64 cells grounded in files that exist today, the stale root paths corrected (2) | — |
| 2 | mission-port-hosts.md | #6, #12, #7 | a host contract derived by structure, not listed by hand: every call site that needs something of its host (AST imports of fcntl, termios, pwd, resource; opens under /proc and /sys; subprocess argv naming a host binary; ctypes calls) mapped to the capability it serves (lock, process identity, load, CPU accounting, scheduler, sandbox, notify, PID namespace, shell) and its behaviour on each host, a site with no stated fallback red (3); foreign hosts built from what is on this machine (bwrap with features masked, docker images already on disk, qemu-aarch64, uv's interpreters, dash in a container): the suite's contract rows and the session paths run there by sampo check, affected rows per change and all at close, so a new host-only call without its fallback fails before it merges (3); macOS CI made blocking once the foreign-host shard and the experimental jobs agree for 14 days (2) | 1 |
| 3 | mission-port-services.md | #11, #6, #5, #12 | each host service as backends chosen by probing what works, never by a platform string: scheduler (systemd --user, launchd LaunchAgents, cron), job-tier sandbox (bwrap, Seatbelt sandbox-exec, a rootless container, else a refusal that says why), CPU accounting (cgroup cpu.stat, else child rusage), process identity, notify (3); every install still staged and queued for one yes, and no backend ever hands the user a line to paste (3); a backend that can't hide credentials or cut the network refuses rather than run weaker, proven by the same escape tests the bwrap tier passes (3); native Windows reaches import and the read-only verbs behind one lock and process seam, measured as a list of what fails there and labelled unproven until a windows-latest job runs after the user's merge (3) | 2 |
| 4 | mission-port-state.md | #4, #9, #12 | project identity from the repo, not its path (root commit, remote, the mirror's id), the path kept as an alias: a moved, renamed or re-cloned repo reattaches its tasks, lessons and decisions at session start instead of registering a new project (3); home import merges into a live home, rewrites each project's path to where it is now and refuses a clash with the reason (3); two homes syncing one repo proven unable to hand out the same task id, or fixed (2) | 1 |
| 5 | mission-port-upgrade.md | #3, #7, #11 | portability over time: each version Sampo depends on (Claude Code, Python, git, the OS) recorded with the contract rows and payload fixtures it passed; a change (foresight's "Setup changed") starts a canary in a lane that runs them on the new version before the user's sessions meet a break, a red one filing a FIX with its proof (3); each version's payload and settings shape inferred from what it actually sent to the hooks, so a changed field gets an adapter written and proven against the contract in the lane, waiting for the user's merge, never a hand patch after a break (4) | 2 |
| 6 | mission-port-genesis.md | #13, #1, #4, #10 | fm genesis spec writes a portability row for any project kind: the hosts, runtimes, architectures and shells its users run, read from its CI matrix, package metadata (requires-python, engines, rust-version, platform markers), Dockerfiles and docs, with Mission 1's port-code kinds (3); initiative finds platform defects by structure (platform-only APIs, GNU-only flags in scripts, hardcoded home paths, case-only name clashes, line endings, a CI matrix narrower than the declared support) and proves each red on the host where it breaks, using Mission 2's foreign hosts, offline (3); a "make it run on X" goal planned, built and closed green on that host (3) | 1, 2 |
| 7 | mission-moonshot.md | moonshot: no cell, no capability | judged on novelty and value only (see Moonshot below) | — |

Tier share: of the 16 tiered gaps, 13 are tier 3–4 (tier 2: Mission 1's coverage grid, Mission 2's blocking macOS
job, Mission 4's id proof), 81%, above gen-0 §3's 70%.

Not built here (tier 1, to the inbox, nothing dropped silently): README.md's "tested on 2.1.304" line, fm notify's
Linux-only example, the stale paths in the root coverage.md's other rows, and Sampo Desktop on Linux arm64 (install.sh:217 has no asset for it; a release build, so it waits on a release grant).

## Where each Mission starts

Each names the code it rests on, the record it answers and its session path: the user's steer of 2026-10-30 counts a
capability only when a real session path (session start, fm next, the drive, a skill or a hook) calls it.

1. **port-exam.** louhi.py (KINDS, LANGS, the scenario templates, the hidden-key format), the scorecard, rune.py (spec,
   _caps, _kinds, grow). Before its briefs it files this tower's gap-map.md (gen-0 §1: one fm-recon pass per area:
   hosts, host services, runtimes and shells, state and identity, versions over time, the user's projects; starting
   from "What this generation is for") and coverage.md (all 8 stages × 8 surfaces, each cell F, I or N/A, grounded in
   a file that exists today). port-host runs in sandbox.py's job tier with the masked feature absent, never on the
   user's host; Mission 2 widens the hosts. Keys grade substance: the same task finished with the same proof, or the
   loss stated with its capability; a silent degrade or a weaker sandbox scores as a failure, not a pass. Session
   path: fm exam scorecard, which the next Seed and fm next read.
2. **port-hosts.** graph.sqlite and the AST for call sites, doctor.py (a host section: what this host lacks and what
   each capability loses, on the health line session start already shows), sandbox.argv, py.find, core.py:719 and
   :1444, cpu.py, plugin/tests/run.py (--shard) and test.yml. The contract is generated from the code, so a new call
   site joins it on its own (standing intent 5); a stand-in on PATH (a fake systemctl or bwrap) never counts as the
   host providing it. Images, interpreters and VM disks already here are used; a pull or download is an install,
   queued for one yes. Session path: session start's health line, sampo check, the lane train.
3. **port-services.** night.install (night.py:209), serve._systemctl and unit_dir (serve.py:84), triggers.py,
   watch.py, sandbox.available and argv, cpu.py, smith._subreaper, hooks.py:1534 and :1545, session.py:380, fm notify
   (serve.py:800), install.sh:63, core.py's top-level fcntl import. Seatbelt gets a profile that denies network and
   credential paths the way the bwrap tier does, and runs sandbox.py's escape tests; until those pass on a real host
   it is unproven and the tier refuses. hooks/fast, hooks/hook and the guard are protected core: a change there is a
   candidate in a worktree with fm ask ID core, never a self-grant. Session path: fm loop on, fm night install, fm
   serve, fm notify, the guard's grant queue, every job-tier run.
4. **port-state.** core.slug_for (core.py:485), core.init_project, meta.json, sync.py (the mirror, sync_base,
   LEASE_MARKS), home.py (export, import_, META_KEYS, _empty), the lanes folder beside the home. First a failing test or
   a cleared doubt on the duplicate-id question. Reattachment happens before a session in an unknown path registers a
   project; an ambiguous match (two clones of one repo on one machine) keeps them apart and says so. Boundary:
   multi-handoff resumes the task; this makes sure it is the same project. Session path: session start in a new path,
   sampo init, sampo home import.
5. **port-upgrade.** foresight.py:217's setup-change detection, doctor.py, py.target and py.find, eco-agents' payload
   fixtures (tagged with the version that sent them), the hook stdin Sampo already receives each call (sampled, and
   redacted with core.redact before it is kept). Release notes only in gen-0 §5's targeted form. A canary runs on the
   version the user already has; installing a new one is a grant. Session path: session start's setup-changed note
   starts the canary through the drive instead of asking the session to look; fm doctor shows its verdict.
6. **port-genesis.** rune.py (spec, draft, _caps, _kinds), find.py's finders and fm find --rank, map.py, ecosystem's
   stack adapters where they have landed, Mission 2's hosts. A project's declared support is the key a finding is
   ranked against: a defect on a host the project never claims ranks below one on a host it promises. Session path:
   fm genesis draft from a one-line or empty request, and fm find --rank.
7. **moonshot.** See below.

## Moonshot

- Far-domain lens: bootstrappable builds (stage0, GNU Mes). A whole toolchain is grown on a machine from a seed small
  enough to audit by hand, each stage built and checked by the one before, so nothing has to be trusted from another
  machine. One candidate to weigh, not a pick: Sampo ports itself. Mission 2's host contract is the seed; on a host it
  has never met (a container of an unseen distro or libc, another arch, a shell it has no adapter for) Sampo probes the
  host, writes the backends it lacks against the contract's tests in a lane, and proves them there, so a port is grown
  from the contract rather than written by hand, and the guard's escape tests stand between any grown backend and use.
- Each idea in mission-moonshot.md carries `Prior art:`, `Better by:` and `Novelty: 1-5`; fm genesis novelty marks the
  obvious ones by a cold read. The pick is spiked; a failed spike goes to not-yet.md with its blocker, never dropped.

## Every Mission carries these (point to gen-0; don't restate it)

- **Shape**: its capability lines from gen-0 §2; the gap-map rows and coverage cells it closes; the exam kinds it adds
  and how each is graded (the scenarios that grade and rank gaps are authored by a separate tool-less child, fm exam gen
  --author child, that never sees Sampo's code or the Missions; template scenarios, --author self, are a free fixture
  only; ≥ 9 per kind, so the held-out third is ≥ 3); 3+ approaches, "use what exists" and "do less" among them, with
  the choice and why; tier 3–4 at least 70% of what it builds, each tier backed by the gap it closes; an fm intake block
  with one '## Grounding' bullet per brief; its session path; done-when.
- **Process**: fm mission, then fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6 with lenses fitted
  to portability (the macOS laptop user, the WSL user whose repo sits on /mnt/c, the CI runner or container with no
  systemd and no TTY, the arm64 box, the user moving to a new machine, the morning after a Claude Code upgrade) plus
  inversion (how portability fails or gets abused: a fallback that quietly runs a job without a sandbox, a stand-in
  systemctl or bwrap planted on PATH, a probe that executes a repo's binary to learn the host), sci-fi (the 2030
  version worked back to a slice buildable today), self-modification and ≥ 2 lenses of its own, defined in its pack;
  not-yet.md read first; tier 4 or uncertain → fm lane new ID --spike; two credible designs → fm lane race; red-first
  tests; fm task finish with its audits.
- **Testing cadence** (the user's steer of 2026-10-30): each generation runs the zero-token arms (finders, oracle,
  empty) and at most a Haiku smoke run of foreman vs plain on ≤ 9 held-out scenarios, which never decides done or
  selection; the full exam waits for the end of the run.
- **Lean** (gen-0 §6): subtract as you add. Look first at the scattered try/except fallbacks once the contract's one
  seam per service lands, the crontab.txt fallback once a cron backend installs on a yes, the four platform skips in
  the tests once their hosts run, and the fm*.py import shims past their two releases (T-2742); each goes only with
  evidence. The foreign-host shard counts against gate time: affected rows per change, all of them only at close. Hook
  p95, rules size and injected context may not grow; a host-loss line replaces a doctor line, never adds one.
- **Outside material**: one fm research ask per stuck gap (launchd and Seatbelt profiles, Windows locking, a harness's
  changelog) and the indexed sources (fm lib search), the targeted form gen-0 §5 allows.
- **gen-0's MUSTs and NEVERs, verbatim** (a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Order of work

Mission 1 first: gap-map.md and coverage.md, then the exam kinds every other Mission is graded on. Then 2, because 3
and 5 run on its contract and its hosts. Then 3, 4, 5 and 6 in parallel lanes up to fm lane max (the user's steer of
2026-10-31: independent Missions run in parallel lanes, merged in table order); 7 alongside. After each Mission, its
critique (gen-1/critique-<name>.md: scenarios closed vs planned, outside signals (fm outcomes, fm second, foreman vs
plain on held-out, the macOS CI jobs' record before and after, the foreign-host shard's red rows), coverage cells
filled, not-yet items added or retried, what failed, what the next Seed should change). After all: selection, the drift
check, the cross-cutting review, the completeness sweep (gen-0 §7), then gen 2's Seed, written by fm genesis seed 2.

## Retry and stop rules

- A step that fails with two genuinely different approaches → fm decide the diagnosis; the idea goes to not-yet.md with
  its blocker, the task is blocked with that diagnosis, and work moves on.
- A host this machine can't faithfully stand in for (real macOS, native Windows) → labelled unproven with what would
  prove it (a CI job that runs after the user's merge, a machine the user names); never claimed from an emulation.
- A scenario that needs protected core (hooks/fast, hooks/hook, a guard rule, a routing or rules change) → a candidate
  built in a worktree, fm ask ID core queued for the end, counted as waiting on the user, not closed.
- An image pull, interpreter or VM download, a timer or unit install, or anything that leaves the machine → queued for
  one yes, never self-granted; work goes on with what is already here.
- Running a repo's code: only in a tree prove.trusted vouches for, in a throwaway copy, network off.
- Usage limits: wait them out; never trade a test or a scenario for tokens.

## Standing intent

The user's, under gen-0 and over every later steer (T-2191; every cold read sees it too):

A harness that figures out and does everything itself. The user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. Every steer is a miss to learn from.

1. Anticipate: generalize the pattern behind each steer; before filing a tower doc, ask what the user would say if they read it now, and act on that first; more ambitious, complete, general and honest, with less hand-holding.
2. Act, don't advise: a capability counts only when real sessions use it by default; one a session doesn't call is a top gap.
3. Next-level, not polish: tier 3-4 first, one moonshot a generation, nothing killed for ambition; a failure goes to not-yet and is retried.
4. Complete, and the frame grows: a capability is done with its tests, exam, docs and every surface; new capabilities, rows, lenses and exam kinds are added with evidence.
5. General: ecosystem tools, structure-aware parsing and runtime signals over hand-written rules.
6. Truth over self-image: signals Sampo didn't author; a check that measures format instead of substance is a bug.
7. Spend where it decides something.
8. Every lesson becomes code: a rule plus an automatic check, in the same task.
9. Never trade safety for autonomy.
