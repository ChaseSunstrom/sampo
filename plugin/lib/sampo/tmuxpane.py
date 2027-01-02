"""T-5769: the one place Sampo reads a tmux pane and types into one. Three callers had their own copy (bus.wake, the model
switch-back in modelup, the context keeper); they share this.

  valid(pane)           a pane id the statusline recorded: %N and nothing else, so no option or target syntax gets in
  state(pane)           "idle" (an empty input box), "typed", "dialog", "busy" or "gone": what is on the screen now
  state(pane, strict)   the same, but a screen with no Claude Code marker is "foreign": a bare prompt glyph is anything
  claude_here(pane, s)  (True, "") when the pane runs the Claude Code the snapshot s names, else (False, why)
  ready(pane, s)        (True, "") when typing is safe: claude_here and state(strict) idle; else (False, why)
  plain(text)           one line of plain words: control characters and shell metacharacters gone, length bounded
  send(pane, text)      the text typed literally, then Enter; False on any failure

Typing into a pane is typing into whatever runs there: a shell would run it. Every caller (the keeper, bus.wake, modelup's
switch-back) therefore asks claude_here and state(strict) first (ready). Nothing here asks a model."""
import os
import re
import subprocess

_PROMPT = re.compile(r"^\s*[│|]?\s*[>❯]\s*(.*?)\s*[│|]?\s*$")
_CHOICE = (re.compile(r"^\s*[❯>]?\s*1\.\s", re.M), re.compile(r"^\s*2\.\s", re.M))
# What only Claude Code's own screen shows in its last lines: the footer hints, the spinner's interrupt hint, a dialog's
# cancel hint, the exit confirmation, Sampo's statusline.
_MARKS = ("? for shortcuts", "shift+tab to cycle", "⏵⏵", "esc to interrupt", "esc to cancel", "ctrl+c again to exit",
          "sampo · ")
_COMMAND = re.compile(r"claude|node|\d+(?:\.\d+)+", re.I)  # Claude Code's process shows as claude, node or its version
# T-14201: the other agent CLIs `sampo panes` lists, by their process name. Read only: nothing is ever typed into one.
_OTHER_CLI = re.compile(r"codex|gemini|opencode|aider|cursor-agent|crush|amp", re.I)
_RUNS_SCRIPTS = re.compile(r"node|bun|python[\d.]*|MainThread")
_OTHER_PROMPT =re.compile(r"^\s*[│|┃▌]?\s*[>❯›]", re.M)
_PLAIN = re.compile(r"[^\w .,:()/'+%=@-]")
DEPTH = 8  # ancestors of the claude process walked to find the pane's first process


def valid(pane):
    return isinstance(pane, str) and re.fullmatch(r"%\d+", pane) is not None


def screen(pane):
    """The pane's last twelve non-blank lines, or None when tmux can't read it."""
    if not valid(pane):
        return None
    try:
        out = subprocess.run(["tmux", "capture-pane", "-p", "-t", pane], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return "\n".join([ln for ln in out.stdout.splitlines() if ln.strip()][-12:])


def state(pane, strict=False):
    """"idle", "typed", "dialog", "busy" (a turn runs, or no prompt in sight), "gone" (tmux can't read it) or, with
    `strict`, "foreign" (no Claude Code marker on the screen: not a Claude Code pane, whatever its prompt looks like)."""
    text = screen(pane)
    if text is None:
        return "gone"
    low = text.lower()
    if strict and not any(m in low for m in _MARKS):
        return "foreign"
    if "esc to cancel" in low or (_CHOICE[0].search(text) and _CHOICE[1].search(text)):
        return "dialog"
    if "esc to interrupt" in low:
        return "busy"
    for ln in reversed(text.splitlines()):
        m = _PROMPT.match(ln)
        if m:
            return "typed" if m.group(1) else "idle"
    return "busy"


def other_state(pane):
    """T-14201: the state of another agent CLI's pane, from what those screens share: "busy" (a turn that a key interrupts),
    "dialog" (numbered choices or a yes/no question), "idle" (its prompt; they print a hint in the box, so typed text can't
    be told from it), "gone", or "unknown" when none of these is on the screen."""
    text = screen(pane)
    if text is None:
        return "gone"
    low = text.lower()
    if "esc to interrupt" in low or re.search(r"\(esc to cancel, \d+", low) or "esc interrupt" in low:  # codex, gemini, opencode
        return "busy"
    if (_CHOICE[0].search(text.replace("›", ">").replace("●", ">")) and _CHOICE[1].search(text)) or re.search(r"\(y/n\)|\[y/n\]", low):
        return "dialog"
    if _OTHER_PROMPT.search(text):
        return "idle"
    return "unknown"


def idle(pane, strict=False):
    return state(pane, strict) == "idle"


def plain(text, limit=300):
    """One line of plain words: anything that is not a word character, a space or one of . , : ( ) / ' + % = @ - is
    dropped (so no control character, quote, backtick, $, ;, |, &, <, >, brace or backslash survives), spaces collapse and
    the length is bounded."""
    return re.sub(r"\s+", " ", _PLAIN.sub(" ", str(text or ""))).strip()[:limit].strip()


def _reserved(pane, snap=None, *, selected=False):
    """T-14233: automatic callers must not type back into their own terminal.
    An explicit sessions refresh may target that pane, but never the designated lead.
    Check the pane too, since another session ID can name the same terminal."""
    def same(other):
        return valid(other) and pane[1:].lstrip("0") == other[1:].lstrip("0")

    if not selected and same(os.environ.get("TMUX_PANE")):
        return True
    lead = os.environ.get("SAMPO_LEAD_SID") or os.environ.get("FOREMAN_LEAD_SID")
    if not lead:
        return False
    if snap and snap.get("session_id") == lead:
        return True
    from sampo import bus
    return same((bus._snapshot(lead) or {}).get("tmux_pane"))


def claude_here(pane, snap, *, selected=False):
    """(True, "") when `pane`'s foreground command is Claude Code (claude, node or its version) and the pane's first
    process is the claude process, or an ancestor of it, that the session's snapshot recorded (its pid and the start time
    that tells a reused pid apart); else (False, why)."""
    from sampo import bus
    if not valid(pane):
        return False, "no pane"
    if _reserved(pane, snap, selected=selected):
        return False, "lead pane reserved for user input"
    pid, start = snap.get("claude_pid"), snap.get("claude_start")
    if not isinstance(pid, int) or isinstance(pid, bool) or not start:
        return False, "no claude pid in the snapshot"
    try:
        out = subprocess.run(["tmux", "display-message", "-p", "-t", pane, "#{pane_current_command}\t#{pane_pid}"],
                             capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return False, "no pane"
    if out.returncode != 0:
        return False, "no pane"
    cmd, _, ppid = out.stdout.strip().partition("\t")
    if not _COMMAND.fullmatch(cmd.strip()):
        return False, f"the pane runs {cmd.strip() or 'nothing known'}, not claude"
    info = bus._proc(pid)
    if not info or info[1] != start:
        return False, "the snapshot's claude pid is gone or reused"
    if not ppid.strip().isdecimal() or int(ppid) not in [p for p, _ in bus._chain(pid, DEPTH)]:
        return False, "the pane's pid is not the snapshot's claude pid or its parent"
    return True, ""


def ready(pane, snap, *, selected=False, seen=None):
    """T-5794: (True, "") when typing a line into `pane` is safe: the pane runs the session's live Claude Code (claude_here)
    and its screen is Claude Code's own with an empty input box (state strict: not a shell, not typed text, not a dialog,
    not a running turn); else (False, why). Every caller that types takes this, not its own lighter look.
    T-14201: a dict passed as `seen` gets {"claude": bool} from this one claude_here look, so a caller that must tell a
    refused Claude Code pane from another pane does not ask tmux and /proc a second time."""
    ok, why = claude_here(pane, snap if isinstance(snap, dict) else {}, selected=selected)
    if isinstance(seen, dict):
        seen["claude"] = ok
    if not ok:
        return False, why
    st = state(pane, strict=True)
    return (True, "") if st == "idle" else (False, {"gone": "no pane", "foreign": "not a Claude Code screen"}.get(st, st))


def send(pane, text, *, selected=False):
    """Type `text` literally into `pane`, then Enter. False when the pane id or the text is not plain (a newline, a
    control character or a leading dash would be read as keys or options) or tmux fails."""
    if not valid(pane) or _reserved(pane, selected=selected) or not isinstance(text, str) or not text or text.startswith("-") \
            or re.search(r"[\x00-\x1f\x7f]", text):
        return False
    try:
        subprocess.run(["tmux", "send-keys", "-t", pane, "-l", text], capture_output=True, timeout=10, check=True)
        subprocess.run(["tmux", "send-keys", "-t", pane, "Enter"], capture_output=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError):
        return False
    return True


def _script(pid):
    """T-14201: the script an interpreter runs in the foreground of the terminal whose first process is `pid` ("gemini" for
    `node /usr/bin/gemini`), "" when /proc does not say. tmux names such a pane after the interpreter alone."""
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
            front = int(f.read().rpartition(")")[2].split()[5])  # tpgid: the terminal's foreground group, -1 with no terminal
        with open(f"/proc/{front if front > 0 else pid}/cmdline", encoding="utf-8", errors="replace") as f:
            argv = f.read().split("\0")
    except (OSError, ValueError, IndexError):
        return ""
    return next((os.path.basename(x) for x in argv[1:] if x and not x.startswith("-")), "")


def _panes_listing():
    """[(pane, command, path)] of every pane tmux lists, or None when there is no tmux server (T-14201). An agent CLI that
    node or python runs is named as the CLI (_script)."""
    try:
        out = subprocess.run(["tmux", "list-panes", "-a", "-F", "#{pane_id}\t#{pane_current_command}\t#{pane_pid}\t#{pane_current_path}"],
                             capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    rows = []
    for ln in out.stdout.splitlines():
        if ln.strip():
            pane, command, pid, where = (ln.split("\t", 3) + ["", "", ""])[:4]
            script = _script(pid) if _RUNS_SCRIPTS.fullmatch(command) else ""
            rows.append((pane, script if _OTHER_CLI.fullmatch(script) else command, where))
    return rows


def cmd_panes(args):
    """`sampo panes`: each agent CLI's pane tmux lists, its state now and since when it has been in that state (T-14201).
    The state file keeps {pane: {state, since}}; since moves only when the state changes. A screen with no Claude Code
    marker is `unknown`, not a guess."""
    import json
    import time
    from sampo import cli, core as c
    listing = _panes_listing()
    if listing is None:
        return cli.out(args, {"panes": [], "tmux": False}, "no tmux server here: sampo panes needs a running tmux")
    path = os.path.join(c.state_dir(), "tmux-panes.json")
    try:
        with open(path, encoding="utf-8") as f:
            prior = json.load(f)
    except (OSError, ValueError):
        prior = {}
    prior = prior if isinstance(prior, dict) else {}
    now, rows, kept = time.time(), [], {}
    for pane, command, where in listing:
        other = _OTHER_CLI.fullmatch((command or "").strip())
        if not other and not _COMMAND.search(command or ""):
            continue
        st = other_state(pane) if other else state(pane, strict=True)
        st = "unknown" if st == "foreign" else st
        old = prior.get(pane) if isinstance(prior.get(pane), dict) else {}
        since = old.get("since") if old.get("state") == st and isinstance(old.get("since"), (int, float)) else now
        kept[pane] = {"state": st, "since": since}
        rows.append({"pane": pane, "state": st, "since": since, "cli": other[0].lower() if other else "claude", "command": command, "path": where})
    c.write_atomic(path, json.dumps(kept, sort_keys=True) + "\n", durable=False)  # a cache: one recount after a cut
    text = "\n".join(f"{r['pane']}  {r['cli']}  {r['state']}  {int(now - r['since'])} s  {r['path']}" for r in rows) \
        or "no agent pane in tmux"
    return cli.out(args, {"panes": rows, "tmux": True}, text)
