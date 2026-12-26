"""T-10349: the features pages for the multi-machine and team features, kept apart from pages.py so the file stays
small to merge. pages.py appends these to its PAGES; build.py's GROUPS puts them in the "Machines and teams" group."""

import os
import re

from build import ROOT, tiles, verbs_of


def _claim_times():
    """The claim's timings, read from the source that enforces them, so the page can't drift from it (minutes)."""
    with open(os.path.join(ROOT, "plugin", "lib", "sampo", "claims.py"), encoding="utf-8") as f:
        src = f.read()
    got = {k: re.search(rf"^{k} = (\d+) \* 60$", src, re.M) for k in ("TTL", "RENEW_EVERY", "SLACK")}
    if not all(got.values()):
        raise SystemExit("site/pages_machines.py: plugin/lib/sampo/claims.py no longer sets TTL, RENEW_EVERY and SLACK in minutes")
    return {k: int(m.group(1)) for k, m in got.items()}


def _shown(slug):
    """Tiles counted from this page's own terminals: the commands it shows and the verbs they run."""
    page = next(p for p in PAGES if p["slug"] == slug)
    cmds = sum(1 for b in page["blocks"] if b[0] == "term" for ln in b[1].splitlines() if ln.startswith("$ sampo "))
    return tiles([("commands shown", cmds), ("verbs they run", len(verbs_of({"blocks": [b for b in page["blocks"] if b[0] == "term"]}).split()))])


def _claims(_stats):
    t = _claim_times()
    return tiles([("claim lasts, minutes", t["TTL"]), ("renewed every, minutes", t["RENEW_EVERY"]),
                  ("takeover slack, minutes", t["SLACK"])]) + _shown("fleet")


PAGES = [
    {"slug": "fleet", "nav": "Fleet and sync", "title": "It knows which machine it is on, and who else is working",
     "desc": "A stable machine id, a claims board on a shared git remote, and an opt-in mirror of briefs and decisions "
             "in the repo.",
     "lede": "Work that spans more than one computer needs three answers: which machine this is, who already holds a "
             "task, and where the record lives. Sampo answers each with a plain command, and each is opt-in.",
     "blocks": [
         ("chart", _claims),
         ("text", "Which machine is this", "<p>Every machine gets a stable id and, once you name it, a name. "
          "<code>sampo machine</code> prints them and <code>sampo machine --name NAME</code> sets the name. The name "
          "shows in <code>sampo projects</code>, so you can tell where a step ran.</p>"),
         ("term", "$ sampo machine\n$ sampo machine --name laptop\n$ sampo projects --next"),
         ("text", "Claims on the shared remote", "<p>Two machines on one repo must not build the same task twice. A claim "
          "is a git ref on the shared remote, written with one atomic push, so the remote picks exactly one winner and no "
          "server or leader is needed. <code>sampo fleet</code> lists who holds what, until when, and whether their "
          "setup fingerprint matches yours.</p><p>Claims are off until you name the remote in each machine's environment, "
          "for example <code>SAMPO_CLAIMS_REMOTE=origin</code>. A sensitive project never sends any.</p>"),
         ("term", "$ export SAMPO_CLAIMS_REMOTE=origin\n$ sampo fleet\n$ sampo fleet --json"),
         ("text", "The record in the repo", "<p>By default Sampo's state stays outside the repo. <code>sampo sync on</code> "
          "mirrors this project's briefs, decisions and research into <code>.sampo/</code>, so another machine or a "
          "teammate reads them from git. <code>sampo sync export</code> and <code>sampo sync import</code> move them by "
          "hand, and <code>sampo sync off --remove</code> turns the mirror off and deletes the folder. Terms you list "
          "with <code>sampo private</code> show as a placeholder in the mirror.</p>"),
         ("term", "$ sampo sync status\n$ sampo sync on\n$ sampo sync export"),
         ("text", "What it does not do", "<ul><li>Claims need a git remote every machine can reach. When it can't be "
          "reached, <code>sampo fleet</code> says so and claims nothing.</li><li>A claim whose holder can't be read is "
          "never taken over, and neither is one written by a clock far ahead of yours.</li><li>The mirror is off until "
          "you turn it on, and a claim only reserves work: it doesn't run it on another machine.</li></ul>")]},
    {"slug": "sharing", "nav": "Sharing and shipping", "title": "It shares what it learned, and ships what it built",
     "desc": "Opt-in lesson sharing across your projects, and a ship command that tests in a scratch tree before it pushes.",
     "lede": "Two things leave a project: what it learned and what it built. Both are opt-in, both are checked first, "
             "and neither happens without you.",
     "blocks": [
         ("chart", lambda s: _shown("sharing")),
         ("text", "Lessons across your projects", "<p><code>sampo share on</code> lets this project's lessons be "
          "recalled by your other projects on this machine, and lets it recall theirs. Before a lesson leaves, paths, "
          "URLs, emails, file names, task ids and the project name are removed. Other names inside the prose are not, so "
          "read what you share. <code>sampo share off</code> stops it. To ask every other project about one fix, "
          "<code>sampo projects --sweep FIX</code> leaves a brief in each inbox and edits nothing there.</p>"),
         ("term", "$ sampo share on\n$ sampo share off\n$ sampo projects --sweep FIX --dry-run"),
         ("text", "Shipping", "<p><code>sampo ship</code> cherry-picks HEAD's unpushed commits onto the fetched main in "
          "a scratch worktree, runs the tests there, and pushes only if main didn't move. It needs the task's publish "
          "grant, so the agent can't push on its own. <code>sampo ship --check</code> pushes nothing and says whether the "
          "remote's main already has those changes; <code>sampo ship --watch</code> then watches CI on the pushed "
          "commit.</p>"),
         ("term", "$ sampo ship --check\n$ sampo ship --watch\n$ sampo ship auto status"),
         ("text", "What it does not do", "<ul><li>Sharing is across projects on one machine. To carry the record "
          "between machines, use <a href=\"fleet.html\">sync</a>.</li><li>The filter removes the kinds of text "
          "listed, not every name.</li><li>Ship pushes to one remote: <code>origin</code>, or the one you name with "
          "<code>--remote URL</code>.</li><li>A standing ship, <code>sampo ship auto on</code>, needs your own words "
          "asking to keep main pushed, quoted with <code>--why</code>.</li></ul>")]},
    {"slug": "sessions", "nav": "Sessions and remote", "title": "It lists, steers and serves sessions on any agent",
     "desc": "Every session on this device, notes between them, an MCP server and a language server, and Remote Control "
             "kept running.",
     "lede": "Work doesn't only happen in one terminal. Sampo lists the agent sessions on this device, lets them message "
             "each other, plugs into other agent hosts, and keeps Claude Code Remote Control running in the background.",
     "blocks": [
         ("chart", lambda s: _shown("sessions")),
         ("text", "Every session on this device", "<p><code>sampo claude list</code> shows each Claude Code session here: "
          "terminal, remote and, with <code>--all</code>, headless. <code>sampo claude show ID</code> reads one. "
          "<code>sampo session start</code> runs an agent CLI detached, with <code>--agent</code> choosing which, and "
          "lists, tails, steers and stops it.</p>"),
         ("term", "$ sampo claude list\n$ sampo claude show ID\n$ sampo session start \"fix the flaky test\" --agent codex\n"
                  "$ sampo session tail ID --follow\n$ sampo session stop ID"),
         ("text", "Refresh one idle session", "<p><code>sampo sessions refresh</code> previews the next command for "
          "each local Claude Code session in this project. After an idle stop with no background work, use "
          "<code>sampo sessions refresh --session ID --apply</code> to send one command. Verify the response in tmux "
          "before continuing. A confirmed native update takes priority over selecting Opus 5.5 and setting effort.</p>"),
         ("text", "Choose a backend", "<p>Run <code>sampo roles</code> to see which roles require the Claude Code CLI "
          "and which support another backend. Use <code>sampo roles --json</code> in scripts. "
          "Check availability and approvals separately before assigning work.</p>"),
         ("text", "Hand off a task", "<p>Use <code>sampo hand give</code> with a task ID and recipient. "
          "The recipient accepts with <code>sampo hand take</code> and the hand-off ID. "
          "Use <code>sampo hand list</code> to follow a chain of assignments from delivery to closure.</p>"),
         ("text", "Sessions that talk", "<p><code>sampo bus send</code> leaves a note, a steer or a stop for one session "
          "or all of them on this machine. <code>sampo bus read</code> reads yours, and <code>sampo bus receipt</code> "
          "says whether the notes you sent were shown. <code>--wake</code> wakes an idle session.</p>"
          "<p>Use <code>sampo say --to T-1234 \"Check the failing test first\"</code> to queue a request for a task. "
          "You can also target a live session or use <code>--to all</code> for active builders in this project. "
          "Delivery waits for the next check and uses no model call. A stop request grants no new permissions "
          "and sends no process signal.</p>"),
         ("term", "$ sampo bus send all \"rebase before you push\" --type steer\n$ sampo bus read\n$ sampo bus receipt"),
         ("text", "Other hosts, and away from the desk", "<p><code>sampo agents install codex</code> puts Sampo's guard, "
          "context, MCP server and rules into Codex, Gemini CLI or opencode, and <code>sampo guard try</code> asks that "
          "guard about a command before you run it. <code>sampo mcp serve</code> offers Sampo's state, next action, "
          "recall, research and briefs as read-only MCP tools, and <code>sampo mcp register</code> prints the "
          "harness's add line. <code>sampo lsp</code> is a language server that publishes a brief's proof gaps: "
          "criteria with no verify command or evidence, steps with no test run.</p><p><code>sampo serve start</code> "
          "runs Claude Code Remote Control here as a background service, and <code>sampo triage --serve</code> opens the "
          "deferred pile as a page to swipe through.</p>"),
         ("term", "$ sampo agents install codex\n$ sampo guard try \"rm -rf build\"\n$ sampo mcp register claude\n"
                  "$ sampo serve status\n$ sampo triage --serve"),
         ("text", "What it does not do", "<ul><li>The bus and the session lists cover this machine only.</li>"
          "<li><code>sampo lsp</code> speaks over stdio and never opens a port, and it reads only the document.</li>"
          "<li><code>sampo serve</code> needs the <code>remote</code> grant and a systemd user service.</li>"
          "<li>The MCP tools only read: nothing in them edits a project.</li></ul>")]},
]
