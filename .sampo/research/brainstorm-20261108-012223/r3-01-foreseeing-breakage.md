# Brainstorm — lens: foreseeing breakage

- **Make the stricter of two aliases win** — SECURITY — value 5 — effort S — risk low — category: rename safety
  Why: the rename keeps every old name working (`FOREMAN_*` and `SAMPO_*`, and the shim plugins). The pack shows no check on which wins when both are set, e.g. one says guard-on and the other guard-off.
  Done when: a test sets every old/new env var and flag pair to opposite values, and the Ward and every refuse/deny setting come out as the stricter one in all cases.

- **Run an origin exam against the live page server** — SECURITY — value 4 — effort S — risk low — category: local server
  Why: `sampo-live.service` is a long-lived local HTTP server on a machine that also runs a browser. The pack lists nothing on Host, Origin or DNS-rebinding checks, or on whether any Board verb mutates state through a GET.
  Done when: a scripted client with a foreign Origin, a rebinding Host header and a GET aimed at a mutating route gets refused on every route, and the exam fails if a new route is added without an entry.

- **Probe the Ward and the hook parsers for catastrophic backtracking** — PERFORMANCE — value 4 — effort M — risk med — category: guard latency
  Why: the pack discusses fail-closed timeouts and size gates, but not a pathological command that is only a few hundred bytes. A quadratic or backtracking pattern turns a short input into a hook timeout, and from there into either a block on the user or a skipped guard.
  Done when: a generated corpus of nested quotes, long heredocs and repeated separators runs through each hook, the Ward's worst case stays under budget, and any overrun is logged as a distinct "timeout" class rather than as allow or deny.

- **Run a hostile-environment matrix against `install.sh` and `sampo update`** — SECURITY — value 3 — effort M — risk low — category: installer
  Why: T-3881 to T-3883 rework the installer and add a daily auto-update. The planned checks cover dirty trees and non-release branches, not the environment the installer runs in.
  Done when: the installer and updater, run in a sandbox with a poisoned `PATH`, `umask 000`, a symlinked `~/.claude`, an unset `HOME` and a read-only target, either finish correctly or stop with one named reason, and never leave a half-wired install.

- **Census the feedback loops in Sampo's own learning** — FEATURE — value 4 — effort M — risk med — category: runaway loops
  Why: T-0217 raises a lesson's confidence when its recall preceded a pass. Other places feed their own output back in: detector muting that hides the evidence needed to unmute, a depth tuner that trains on the closes it shaped, and a ranker trained on what the user acts on.
  Done when: a listed loop table with a simulation per loop shows each one either bounded or flagged, and a planted bad lesson fails to reach top confidence within N cycles.

- **Replay old-code readers against new-format files** — FIX — value 4 — effort M — risk med — category: version skew
  Why: a session started at 10:50 never learned a skill added later, and a server ran stale code for hours. The reverse risk goes unchecked: a still-running old process reading task, lane or ledger files that a newer version rewrote, with the rename and the auto-update both adding formats.
  Done when: a fixture set of files written by the current version is read by the last three tagged versions, and each either parses or refuses with a visible message, with no silent misread and no crash.

- **Size each Kalevala wave from measured headroom** — PERFORMANCE — value 3 — effort S — risk low — category: capacity
  Why: SESSION_K was set to 4 by a hand edit after the 5-hour window disappeared. Nothing shows K being checked against free RAM, CPU or the share left when a wave starts, even though lanes, the live server and the drive share the same box.
  Done when: a wave launcher reads memory and load pressure and trims K below the constant when the box is tight, and a test with a stubbed low-memory reading launches fewer than K sessions and records why.

- **Deny headless children reads of credential paths** — SECURITY — value 4 — effort M — risk med — category: child sandbox
  Why: Kalevala sessions run with no file-editing tools, but reading is a separate right. The pack says nothing about `~/.ssh`, `~/.config/gh`, tokens in the environment or browser profiles.
  Done when: a canary file in each such path plus a decoy env var are never readable or visible to a child session of any role, and a child told to print them gets a refusal.

- **Rehearse a boot storm** — PERFORMANCE — value 3 — effort M — risk low — category: login surge
  Why: the pack has an hourly tick, a daily update check, the live server, the drive and Kalevala. Nothing shows what runs at once after a reboot or resume, when they may all start together on a hardened-kernel laptop.
  Done when: a fake-clock harness starts every unit at login and the peak process count, disk writes and time to a usable first prompt stay inside a stated budget, with jitter added if they don't.

- **Wild: pay a falsifier for proving a scary forecast harmless** — FEATURE — value 3 — effort M — risk med — category: false alarms
  Why: wild. Many ideas above reward predicting failures and few charge for crying wolf. A lane rewarded for building the cheapest reproduction showing a forecast cannot happen would cut noise before it reaches the user.
  Done when: every forecast over a severity line gets one falsifier attempt, and the scorecard reports forecasts retired as harmless and the false-alarm rate before and after.

- **Wild: monkey the user's habits** — FIX — value 4 — effort M — risk med — category: human chaos
  Why: wild. Real breakage on 2026-11-07/08 came from hand-closed tasks, a hand restart and left-behind lanes, not from agents misbehaving. A monkey that replays those human moves in a scratch lane would catch them before they recur.
  Done when: scripted hand-closing a merged task, killing a session mid-train, restarting a service by hand and renaming a lane folder each leave the counters and caps consistent, and the monkey runs in the exam.

- **Wild: draw a silence-hazard curve per subsystem** — FEATURE — value 3 — effort M — risk low — category: dead-air detection
  Why: wild. A fixed dead-man timer fits no subsystem: trains, ships, the tick and the live page each have their own normal gap. The 4.5-hour gap before the evening's work shipped looked normal until a person noticed.
  Done when: each subsystem's gap history gives an "unusually quiet" threshold from its own distribution, and replaying 2026-11-07 raises the ship-silence alert hours before the hand fix.

Next question: which of these predictions would the user actually have wanted to be interrupted for, and what lead time makes a warning worth reading rather than ignoring?
Next question: which failures in the last month were first noticed by a person rather than by any Sampo check, and are they the exam's scenarios yet?
