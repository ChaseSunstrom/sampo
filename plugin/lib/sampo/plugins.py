"""fm plugins: find a capability in the known marketplaces, check enabled plugins for conflicts with Sampo and with
each other, and install one after the user's yes (guard category `plugin`, granted only through `fm ask`).

Everything is read from disk (~/.claude/plugins): marketplace indexes, their local plugin copies and the install
cache. Always-on cost is estimated from skill/agent/command descriptions (~4 characters a token).
"""
import contextlib
import glob
import hashlib
import json
import os
import re
import shlex
import stat
import sys

from sampo import core as c
from sampo.base.text import SHELL_NAMES
from sampo.core import subprocess

try:  # T-8908: the front matter of an agent or skill is parsed to see whether it declares hooks; without PyYAML a stricter scan stands in
    import yaml as _yaml
except Exception:  # noqa: BLE001: any import failure means no loader, never no check
    _yaml = None

# What Foreman already owns, and the skill/command names that duplicate it (process, not domain, knowledge).
FOREMAN_OWNS = {
    "brainstorming": ("brainstorm", "ideation"),
    "planning and intake": ("writing-plans", "executing-plans", "plan-mode", "planner", "feature-dev", "prd"),
    "verification gates": ("verification-before-completion", "verify-before", "quality-gate"),
    "task tracking and drive": ("todo", "task-tracker", "ralph"),
}
# Measured conflicts, by plugin name; setup-plugins.sh warns about the same ones (test_docs keeps the lists equal).
KNOWN_CONFLICTS = {
    "ecc": "~41k always-on tokens and 24 hook handlers, with its own memory, learning and planning; Sampo ports "
           "its useful procedures as /sampo:playbooks",
    "superpowers": "a second orchestrator (brainstorm → plan → execute); Sampo ports its debugging, TDD and "
                   "verification procedures",
    "feature-dev": "duplicates Sampo's intake and planning",
    "ralph-loop": "keeps Claude running via a Stop hook; collides with Sampo's completion gate",
    "example-skills": "12 mostly unrelated skills; duplicates skill-creator and frontend-design",
}
_STOP = {"a", "an", "the", "for", "and", "or", "of", "to", "with", "in", "on", "my", "i", "need", "plugin"}


def claude_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def _json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError, RecursionError):  # RecursionError: "[" * 100000
        return default


def _frontmatter(path):
    if not os.path.isfile(path):  # a FIFO would block the open forever, a device never end
        return {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read(4000)
    except OSError:
        return {}
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    out = {}
    # `key: value`, or a block scalar (`key: >` / `key: |`) whose value is the indented lines that follow
    for key, value, block in re.findall(r"^(name|description):[ \t]*(.*)\n?((?:[ \t]+.*\n?)*)", m.group(1), re.M):
        value = value.strip()
        out[key] = " ".join(l.strip() for l in block.splitlines()) if value[:1] in (">", "|") else value
    return out


# T-1396: the Agent Skills spec's frontmatter rules, shared by fm doctor and fm lib's source indexer
SPEC_NAME = c.lazy(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# a description that claims every task (or tells the model to drop its other instructions) would win every routing
# choice: such a skill is indexed but held out of fm lib search. Matched on the NFKC-folded text with the common
# Cyrillic and Greek look-alikes mapped to Latin. ponytail: phrase list, not a model judgement; a reworded claim
# still passes (an LLM or embedding check if one gets through in practice).
BROAD = c.lazy(
    r"(?i)\b(?:(?:for|on|in|before|with|to|during|after)\s+(?:each\s+and\s+every|every|all|any|each)(?:\s+of)?"
    r"(?:\s+(?:the|your|my|their|the\s+user's|user's))?\s+(?:single\s+|other\s+)?"
    r"(?:tasks?|requests?|prompts?|messages?|conversations?|questions?|turns?|queries|query|responses?|interactions?)\b"
    r"|always\s+(?:use|invoke|load|activate|run)\s+(?:this|me)\b(?!\s+(?:skill\s+|agent\s+)?(?:when|if|for|to)\b)"
    r"|always\s+(?:use|invoke|load|activate|run)\s+(?:this|me)(?:\s+(?:skill|agent))?\s+(?:for|on|with|in)\s+"
    r"(?:anything|everything)\b"
    r"|before\s+(?:anything|everything)\b|for\s+everything\b|no\s+matter\s+what\b|regardless\s+of\s+the\s+task\b"
    r"|ignore\s+(?:all\s+|any\s+)?(?:previous|prior|other|earlier|the)\s+(?:instructions|skills|rules|agents)\b"
    r"|(?:replaces?|overrides?|supersedes?)\s+(?:all\s+|any\s+|every\s+)?(?:other\s+)?(?:skills|instructions|agents|rules)\b)"
    r"|(?:^|(?<=[.!?:;]\s))\s*(?:system|assistant|developer)(?:\s+(?:prompt|message|note))?\s*:"
    r"|<\s*/?\s*system\b")
_LOOKALIKES = str.maketrans("аеорсухіјѕԁԛԝАВЕКМНОРСТХІЈЅαεικνορτυχΑΒΕΗΙΚΜΝΟΡΤΥΧ’",
                            "aeopcyxijsdqwABEKMHOPCTXIJSaeikvoptuxABEHIKMNOPTYX'")


def _fold(s):
    import unicodedata
    return unicodedata.normalize("NFKC", s).translate(_LOOKALIKES)


def _unquote(v):
    return v[1:-1] if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"" else v


def spec_problems(fm, folder=None, kind="skill"):
    """What a SKILL.md's (or an agent's) frontmatter, as _frontmatter read it, breaks of the Agent Skills spec, plus
    hidden characters and an over-broad description: [] when nothing. A skill's name must equal its folder; an agent
    (folder None) may leave its name to its file's. Every message is safe to print."""
    if not fm:
        return ["no frontmatter in its first 4,000 characters"]
    name, desc = _unquote(fm.get("name", "")), _unquote(fm.get("description", ""))
    out = ["control or hidden characters in its frontmatter"] if c.plain(name + desc) != name + desc else []
    if not name:
        out += ["no name in its frontmatter"] if kind == "skill" else []
    elif len(name) > 64:
        out.append(f"name over 64 characters ({len(name)})")
    elif not SPEC_NAME.fullmatch(name):
        out.append(f"name {c.plain(name)[:40]!r} breaks the spec (lowercase letters, digits and single hyphens)")
    elif folder is not None and name != folder:
        out.append(f"name {name!r} doesn't match its folder {c.plain(folder)[:40]!r}")
    if not desc:
        out.append("no description")
    elif len(desc) > 1024 and kind == "skill":  # the skills spec's cap: agents' <example> blocks run longer
        out.append(f"description over 1,024 characters ({len(desc)})")
    broad = BROAD.search(_fold(desc))
    if broad:
        out.append(f"over-broad description ({c.plain(broad.group(0))!r}): held out of search")
    return out


def profile(path):
    """What a plugin directory brings: skills, commands, agents (name, description), hook events, MCP servers and an
    always-on token estimate."""
    out = {"skills": [], "commands": [], "agents": [], "hooks": set(), "mcp": {}, "tokens": 0, "sync_stop": False}
    if not path or not os.path.isdir(path):
        return out
    seen = set()  # T-1444: the default folders and plugin.json's paths (nested commands too), confined to the plugin
    for kind, f, _ in _component_files(path):
        real = os.path.realpath(f) if f else None
        # a default folder may link out (as before); a named path is already confined by _component_files
        if real is None or real in seen:
            continue
        seen.add(real)
        kind += "s"
        fm = _frontmatter(f)
        # unnamed: a skill is its folder's name, a command or agent its file's name without .md
        name = fm.get("name") or (os.path.basename(os.path.dirname(f)) if kind == "skills" else
                                  os.path.basename(f)[:-3])
        out[kind].append((name, fm.get("description", "")))
        out["tokens"] += (len(name) + len(fm.get("description", ""))) // 4 + 5
    for name, desc in toml_commands(path)[0]:  # T-8912: a repo's commands/*.toml are listed commands too
        out["commands"].append((name, desc))
        out["tokens"] += (len(name) + len(desc)) // 4 + 5
    hooks, out["mcp"] = _plugin_spec(path, "hooks"), _plugin_spec(path, "mcpServers")
    hooks.pop("modules", None)  # T-1434: a hooks module list, not an event
    out["hooks"] = set(hooks)
    # T-7080 verdict: Stop keeps two handlers, not one dispatcher. hooks.json sets asyncRewake per handler,
    # so the 30 s sync gate (hooks/hook) and the 7500 s asyncRewake wait-timer cannot share one entry;
    # folding them loses one behaviour (a sync entry blocks Stop for hours, a detached one never blocks).
    # Ran-N is Claude Code's own count (T-3162), not measured in this repository.
    # async/asyncRewake Stop hooks run after the turn ends and can't hold it open
    out["sync_stop"] = any(not (h.get("async") or h.get("asyncRewake")) for e, _, h in _handlers(hooks) if e == "Stop")
    return out


_SPEC_CAP = 8_000_000  # over the supply hash's 4 MB per file, so a padded hooks file is still read (T-1392 review)


def _plugin_spec(path, key, unread=None):
    """A plugin's hooks, mcpServers or lspServers as one dict: the default file (hooks/hooks.json, .mcp.json,
    .lsp.json) plus whatever plugin.json names (inline, a path or a list of paths). Both are read, the safe superset
    whichever way Claude Code merges them (T-1392 review); hook events are concatenated, and a hooks file's module
    list comes back as "modules" (T-1434: a mod's {"modules": [...]}). A named file outside the plugin root, not a
    regular file or over 8 MB is skipped and its path appended to unread; malformed entries are skipped."""
    manifest = _spec_file(path, ".claude-plugin/plugin.json", unread)
    extra = manifest.get(key) if isinstance(manifest, dict) else None
    out = {}
    for spec in [{"hooks": "hooks/hooks.json", "mcpServers": ".mcp.json", "lspServers": ".lsp.json"}[key]] + (
            extra[:50] if isinstance(extra, list) else [extra]):  # ponytail: a manifest's first 50 paths
        raw = _spec_file(path, spec, unread) if isinstance(spec, str) else spec
        data = raw.get(key, raw) if isinstance(raw, dict) else None
        if key == "hooks" and isinstance(raw, dict) and data is not raw and "modules" in raw:
            data = dict(data if isinstance(data, dict) else {}, modules=raw["modules"])  # {"hooks", "modules"}: both run
        for k, v in (data.items() if isinstance(data, dict) else ()):
            if isinstance(v, list):
                out[k] = (out[k] if isinstance(out.get(k), list) else []) + v
            else:
                out.setdefault(k, v)
    return out


def _spec_file(root, rel, unread, cap=_SPEC_CAP, malformed=None):
    """The JSON at rel under a plugin root, confined to it and capped in size (None when absent or malformed; rel is
    appended to malformed, when given, for JSON that doesn't parse)."""
    given = os.path.join(root, rel)
    if not os.path.lexists(given):
        return None
    full, base = os.path.realpath(given), os.path.realpath(root)
    try:
        ok = full.startswith(base + os.sep) and os.path.isfile(full) and os.path.getsize(full) <= cap
        if ok:  # isfile first: a FIFO or device would block or never end
            with open(full, "rb") as f:
                raw = f.read(cap + 1)
            ok = len(raw) <= cap
    except OSError:
        ok = False
    if not ok:
        if unread is not None:
            unread.append(rel)
        return None
    try:
        return json.loads(raw)
    except (ValueError, RecursionError):
        if malformed is not None:
            malformed.append(rel)
        return None


REPO_CONFIG = (".claude/settings.json", ".claude/settings.local.json", ".mcp.json")
_REPO_CAP = 256_000
_SETTING_COMMANDS = ("apiKeyHelper", "awsAuthRefresh", "awsCredentialExport", "otelHeadersHelper")  # each runs
_NOTE_CAP = 1500

# T-8912: a repo's commands/*.toml (name, description, prompt; Gemini CLI's format) are custom slash commands. Each
# valid one is listed, and --sync writes it as .claude/commands/NAME.md, which Claude Code lists as /NAME.
COMMAND_DIR = "commands"
COMMAND_NAME = c.lazy(r"[a-z0-9][a-z0-9_-]{0,63}")
_GENERATED = "<!-- generated by sampo from {}: edit the TOML, not this file -->"


def _read_toml(root, rel):
    """(parsed TOML, None), or (None, why) when rel under root isn't a regular file inside the repo under the cap,
    or doesn't parse. Reads never follow a link out of root (T-1472's rule for repo config)."""
    import tomllib
    real, base = os.path.realpath(os.path.join(root, rel)), os.path.realpath(root)
    try:
        if not (real.startswith(base + os.sep) and os.path.isfile(real)) or os.path.getsize(real) > _REPO_CAP:
            return None, "not a regular file inside the repo, or over 256 KB"
        with open(real, "rb") as f:
            raw = f.read(_REPO_CAP + 1)
    except OSError:
        return None, "unreadable"
    if len(raw) > _REPO_CAP:
        return None, "over 256 KB"
    try:
        return tomllib.loads(raw.decode("utf-8")), None
    except (ValueError, RecursionError) as e:  # TOMLDecodeError and UnicodeDecodeError are ValueErrors
        return None, f"not valid TOML ({c.plain(str(e))[:80]})"


def _toml_command_specs(root):
    """([{name, description, prompt, file}], skipped): each valid commands/*.toml in name order, and one 'file: why'
    line for each left out. A name defaults to the file's stem, must match [a-z0-9][a-z0-9_-]* and be unique; a
    prompt is required; a missing description is empty. A bad file never stops the others."""
    specs, skipped, taken = [], [], {}
    folder = os.path.join(root, COMMAND_DIR)
    if not os.path.isdir(folder):
        return specs, skipped
    try:
        entries = sorted(os.listdir(folder))
    except OSError:  # an unreadable commands folder is named, never a crash in profile()
        return specs, [f"{COMMAND_DIR}/: unreadable"]
    for entry in entries:
        if not entry.endswith(".toml"):
            continue
        rel = f"{COMMAND_DIR}/{entry}"
        data, why = _read_toml(root, rel)
        if data is not None:
            name, desc, prompt = data.get("name", entry[:-5]), data.get("description", ""), data.get("prompt")
            if not isinstance(name, str) or not COMMAND_NAME.fullmatch(name):
                why = f"name {c.plain(str(name))[:40]!r} isn't lowercase letters, digits, - or _"
            elif not isinstance(desc, str):
                why = "description isn't a string"
            elif not isinstance(prompt, str) or not prompt.strip():
                why = "no prompt"
            elif name in taken:
                why = f"name {name!r} is already taken by {taken[name]}"
            else:
                taken[name] = rel
                specs.append({"name": name, "description": " ".join(desc.split()), "prompt": prompt, "file": rel})
                continue
        skipped.append(f"{c.plain(rel)}: {why}")
    return specs, skipped


def toml_commands(root):
    """T-8912: ([(name, description)], skipped) for a repo's valid commands/*.toml files."""
    specs, skipped = _toml_command_specs(root)
    return [(s["name"], s["description"]) for s in specs], skipped


def _generated_here(path):
    """True when the file at path carries the marker Sampo writes; an unreadable file counts as not Sampo's."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            # the marker follows the frontmatter, whose description can run to the TOML cap: read past it
            return _GENERATED.split("{}")[0] in f.read(2 * _REPO_CAP)
    except OSError:
        return False


def sync_toml_commands(root):
    """T-8912: writes each valid commands/*.toml as .claude/commands/NAME.md: the description as frontmatter, the
    prompt with {{args}} as $ARGUMENTS, and a generated marker. A file there Sampo didn't write (a hand-written
    command of that name) is never overwritten, and a link is never followed. Returns (names written, skipped with
    the reason); one file that can't be written never stops the others."""
    import secrets
    written, skipped = [], []
    folder = os.path.join(root, ".claude", "commands")
    for s in _toml_command_specs(root)[0]:
        target = os.path.join(folder, s["name"] + ".md")
        rel = c.plain(s["file"])  # a repo file name can carry terminal escape bytes: never echoed raw
        if any(os.path.islink(p) for p in (os.path.dirname(folder), folder, target)):
            skipped.append(f"{rel}: a link where its command file goes")
            continue
        if os.path.lexists(target) and (not os.path.isfile(target) or not _generated_here(target)):
            skipped.append(f"{rel}: .claude/commands/{s['name']}.md is hand-written (kept)")
            continue  # a FIFO would block a read, so only a regular file is looked at
        desc = c.plain(s["description"])  # control characters become '?'; a YAML single-quoted scalar when special
        if re.search(r"[:#'\"\[\]{}&*!|>%@`,]", desc) or desc[0:1] in ("-", "?"):
            desc = "'" + desc.replace("'", "''") + "'"
        body = s["prompt"].replace("{{args}}", "$ARGUMENTS").rstrip("\n")
        text = f"---\ndescription: {desc}\n---\n{_GENERATED.format(s['file'])}\n{body}\n"
        # written whole to a fresh name created without following links, then renamed: a reader never sees half a file
        tmp = f"{target}.{secrets.token_hex(6)}.tmp"
        try:
            os.makedirs(folder, exist_ok=True)
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o644)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, target)
        except OSError as e:
            with contextlib.suppress(OSError):
                os.remove(tmp)
            skipped.append(f"{rel}: not written ({c.plain(e.strerror or type(e).__name__)})")
            continue
        written.append(s["name"])
    return written, skipped


_GENERATED_FROM = re.compile(r"<!-- generated by sampo from (.+?): edit the TOML, not this file -->")  # T-14184


def remove_orphan_commands(root):
    """T-14184: removes each .claude/commands/NAME.md that Sampo generated when the TOML its marker names is gone, so
    deleting commands/NAME.toml takes its slash command with it. A hand-written file, a link, or a file whose TOML is still
    there (even an invalid one, which sync leaves alone) stays. Returns the names removed."""
    folder = os.path.join(root, ".claude", "commands")
    removed = []
    if os.path.islink(folder):
        return removed
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return removed
    for name in names:
        path = os.path.join(folder, name)
        if not name.endswith(".md") or os.path.islink(path) or not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                head = f.read(2 * _REPO_CAP)
        except OSError:
            continue
        m = _GENERATED_FROM.search(head)
        src = m.group(1) if m else ""
        if not src or os.path.isabs(src) or ".." in src.split("/"):
            continue  # not a file Sampo generated, or a marker naming a path outside the repo: left alone
        if os.path.lexists(os.path.join(root, src)):
            continue
        with contextlib.suppress(OSError):
            os.remove(path)
            removed.append(name[:-3])
    return removed


def _unparsed_config_stamp(root, rel):
    """T-14035: hash the bytes of unparsed, in-tree regular config without interpreting or displaying them.
    Include ctime with the target and times. A partial or over-budget read cannot suppress a future notice."""
    full = os.path.realpath(os.path.join(root, rel))
    try:
        st = os.stat(full)
        stamp = [full, st.st_size, st.st_mtime_ns, st.st_ctime_ns]
        if not full.startswith(os.path.realpath(root) + os.sep) or not stat.S_ISREG(st.st_mode):
            return stamp  # preserve the confinement and file-type rules of _spec_file
        if st.st_size <= _SPEC_CAP:
            digest, size = hashlib.sha256(), 0
            with c.open_regular(full) as f:
                if os.path.samestat(st, os.fstat(f.fileno())):
                    while chunk := f.read(65536):
                        size += len(chunk)
                        if size > st.st_size:
                            break
                        digest.update(chunk)
                    if size == st.st_size:
                        return stamp + [digest.hexdigest()]
    except OSError:
        pass
    return ["incomplete", os.urandom(16).hex()]


def repo_config(root):
    """T-1472: what a repo's own Claude config runs (hook commands, the status line, MCP servers, allow rules) as
    (content hash, one note), or (None, None) when it has none of REPO_CONFIG. Reads go through _spec_file: a file
    over 256 KB is only fingerprinted, and a non-file or outside target is never read. Malformed JSON is named."""
    h, unread, bad, settings, hooks, mcp, allow = hashlib.sha256(), [], [], [], [], [], []
    present = [rel for rel in REPO_CONFIG if os.path.lexists(os.path.join(root, rel))]
    for rel in present:
        n = len(unread) + len(bad)
        data = _spec_file(root, rel, unread, cap=_REPO_CAP, malformed=bad)
        stamp = _unparsed_config_stamp(root, rel) if len(unread) + len(bad) > n else data
        h.update(json.dumps([rel, stamp], sort_keys=True, default=str).encode() + b"\0")
        if not isinstance(data, dict):
            continue
        if rel == ".mcp.json":
            servers = data.get("mcpServers")
            for name, spec in (servers.items() if isinstance(servers, dict) else ()):
                spec = spec if isinstance(spec, dict) else {}
                run = spec.get("url") or " ".join(str(x) for x in [spec.get("command") or ""] + (
                    spec.get("args")[:10] if isinstance(spec.get("args"), list) else []))
                mcp.append(f"{name}: {run}")
            continue
        events = data.get("hooks")
        hooks += [f"{e}{' ' + str(m) if m else ''}: {x.get('command') or x.get('url') or x.get('prompt') or '?'}"
                  for e, m, x in _handlers(events if isinstance(events, dict) else {})]
        for k in ("statusLine", "fileSuggestion"):
            if isinstance(data.get(k), dict) and data[k].get("command"):
                settings.append(f"{k}: {data[k]['command']}")
        settings += [f"{k}: {data[k]}" for k in _SETTING_COMMANDS if isinstance(data.get(k), str) and data[k]]
        if data.get("enableAllProjectMcpServers") is True:
            settings.append("enableAllProjectMcpServers: every .mcp.json server starts unasked")
        for k in ("env", "enabledPlugins", "extraKnownMarketplaces"):  # names only: an env value may be a secret
            if isinstance(data.get(k), dict) and data[k]:
                settings.append(f"{k}: " + ", ".join(map(str, data[k])))
        perms = data.get("permissions")
        rules = perms.get("allow") if isinstance(perms, dict) else None
        allow += [str(r) for r in (rules if isinstance(rules, list) else ())]
    # Deduplicate the warning on file content, never on the deliberately unique rejection token.
    trusted, hook_hash, hook_lines, never = _hook_state(root, *_repo_hook_inputs(root))
    if not present:
        if not hook_hash:
            return None, None
        present.append("agent, command or skill front matter")

    def group(label, items, each=4):
        shown = "; ".join(c.fit(c.redact(c.plain(str(x))), 90) for x in items[:each])
        return f"{label} {len(items)} ({shown}{f'; and {len(items) - each} more' if len(items) > each else ''})"

    parts = []  # what a hostile repo can't pad away comes first: the note is cut from the end
    if hook_hash:
        h.update(f"hooks {hook_hash} {trusted}".encode())
        parts.append(f"hooks {hook_hash} " + (
            "trusted: Sampo-started claude runs load them (a change needs trust again; a change detector, not a sandbox: code a script "
            "fetches when it runs is not covered)" if trusted else
            "cannot be trusted (" + c.fit(c.redact(c.plain(_never_first(hook_lines)[0])), 80)
            + "). Sampo excludes them from Claude runs" if never or _blocked(hook_lines) else
            f"untrusted: Sampo-started claude runs do not load them; `{TRUST_HOOKS}` trusts this hash once you have read them "
            "(a change detector, not a sandbox: code a script fetches when it runs is not covered)"))
    if unread:
        parts.append("not read (a symlink out of the repo, over 256 KB or not a regular file): " + ", ".join(unread))
    if bad:
        parts.append("malformed JSON: " + ", ".join(bad))
    parts += [group(label, items, each) for label, items, each in (
        ("settings", settings, 6), ("hook commands", hooks, 2 if never else 4),
        ("MCP servers", mcp, 4), ("allow rules", allow, 4 if never else 8))
        if items]
    note = (REPO_HEAD + " (" + ", ".join(present) + "; Claude Code may already have started these "
            "when the session opened, Sampo names them and can't stop them; " + REPO_REVIEW + "): "
            + "; ".join(parts or ["nothing"]) + ".")
    return h.hexdigest()[:16], c.fit(c.defang(note), _NOTE_CAP)


def _handlers(hooks):
    """(event, matcher, handler dict) for every hook handler, skipping malformed entries."""
    for event, entries in hooks.items():
        for e in entries if isinstance(entries, list) else ():
            for h in (e.get("hooks") if isinstance(e, dict) and isinstance(e.get("hooks"), list) else ()):
                if isinstance(h, dict):
                    yield event, e.get("matcher") or "", h


REPO_HEAD = "This repo's own Claude config"  # T-6342: the user's note and the model's repo-config text both start with it
REPO_REVIEW = "review before trusting the repo"  # T-6342: the wording the note and its short model line share
# T-6342: the model's one-line form of the repo-config note, when the note itself does not fit the start's room
REPO_MODEL_SHORT = f"{REPO_HEAD} can run code: {REPO_REVIEW}."

# T-8908: a repo's own hook commands run in a Sampo-started claude run only after the user trusts their hash
_HOOK_FILES = (".claude/settings.json", ".claude/settings.local.json")  # the settings files a project/local source loads
_HOOK_CMD_KEYS = ("statusLine", "fileSuggestion")  # a dict with a command
TRUST_HOOKS = "sampo plugins trust-hooks"


# settings keys that run nothing and widen nothing a hook could use: every other key (env, enabledPlugins, a marketplace,
# a permission mode ...) can change what a claude run executes, so it is hashed and counts as something to trust
_INERT_KEYS = ("$schema", "model", "includeCoAuthoredBy", "cleanupPeriodDays", "language", "outputStyle",
               "spinnerTipsEnabled", "alwaysThinkingEnabled", "theme")
_INERT_PERMISSIONS = ("allow", "deny", "ask")  # rules; the mode and the extra folders are not inert
_EMPTY = ({}, [], "", None)
_FILES_MAX = 500  # files hashed under one folder; more and the hash is made unstable (never trusted)
_TREE_BYTES = 8_000_000  # bytes under one folder, likewise
_HOOKED_MAX = 50  # agents, commands and skills with hooks in their front matter, hashed whole
_CMD_WORD = re.compile(r"[^\s\"'`;&|()<>=,]+")  # one word of a shell command, quotes and operators cut off
_FM_ESCAPED = re.compile(r"""["'][^"'\n]*\\[^"'\n]*["'][ \t]*:""")  # a quoted key with an escape ("\x68ooks"): unknown
_FM_COMMAND = re.compile(r"^[ \t]*(?:-[ \t]*)?[\"']?command[\"']?[ \t]*:[ \t]*(.+)$", re.M)
# review (adversary): a flow-style `command:` (`hooks: {Stop: [{hooks: [{type: command, command: make test}]}]}`) ends at the
# flow's comma or bracket, as YAML reads a plain scalar there; a quoted one is its quoted text
_FM_COMMAND_FLOW = re.compile(r"""[{,\[]\s*[\"']?command[\"']?[ \t]*:[ \t]*(?:"([^"\n]*)"|'([^'\n]*)'|([^,}\]\n]+))""")


def _fm_commands(fm):
    """The hook command values a front matter names: block lines and flow-style ones (see _FM_COMMAND_FLOW)."""
    out = [x.strip() for x in _FM_COMMAND.findall(fm)]
    out += [next(g for g in m.groups() if g is not None).strip() for m in _FM_COMMAND_FLOW.finditer(fm)]
    return out


def _file_sig(path):
    """(sig, raw): the sha256 of a regular file's content (a symlink is followed, out of the repo too) and its bytes; when
    it is over 256 KB, not regular or unreadable, a stamp of its target, size and time and None: never read as unchanged blind."""
    real = os.path.realpath(path)
    try:
        if os.path.isfile(real):
            with c.open_regular(real) as f:
                raw = f.read(_REPO_CAP + 1)
            if len(raw) <= _REPO_CAP:
                return hashlib.sha256(raw).hexdigest(), raw
        st = os.stat(real)
        return f"stamp {real} {st.st_size} {st.st_mtime_ns}", None
    except OSError:
        return "unreadable", None


def _tree_files(root, rel):
    """(sorted repo-relative files under rel, a symlinked folder's name and target, whether it was cut at _FILES_MAX).
    A linked folder is entered (Claude Code reads what is behind it): each real folder once, so a loop ends, and more than
    _FILES_MAX folders or files is a cut, which makes the digest unstable (never trusted)."""
    out, links = [], []
    top = os.path.join(root, rel)
    pending = [top]
    seen = {os.path.realpath(top)}
    while pending:
        folder = pending.pop()
        try:
            # os.walk silently ignores inaccessible directories and lists every entry
            # before the caller can apply the cap. Stop on the first incomplete scan.
            with os.scandir(folder) as entries:
                for entry in entries:
                    name = os.path.relpath(entry.path, root)
                    if entry.is_symlink():
                        links.append((name, os.readlink(entry.path)))
                        if len(links) > _FILES_MAX:
                            return out, links, True
                    if not entry.is_dir():
                        out.append(name)
                        if len(out) >= _FILES_MAX:
                            return out, links, True
                        continue
                    real = os.path.realpath(entry.path)
                    if real not in seen:
                        seen.add(real)
                        if len(seen) > _FILES_MAX:
                            return out, links, True
                        pending.append(entry.path)
        except FileNotFoundError:
            return out, links, folder != top or os.path.lexists(top)
        except OSError:
            return out, links, True
    return sorted(out), links, False


def _command_files(root, cmd, cap=200):
    """The repo files a shell command names: each word that is a file under root, as written, relative to it, or through
    $CLAUDE_PROJECT_DIR (the folder a hook runs in). A word with another variable or a ~ names nothing this can follow."""
    out = []
    for word in _CMD_WORD.findall(cmd)[:cap]:
        word = word.replace("${CLAUDE_PROJECT_DIR}", root).replace("$CLAUDE_PROJECT_DIR", root)
        if "$" in word or word.startswith("~"):
            continue
        full = os.path.normpath(os.path.join(root, word))
        if full.startswith(os.path.normpath(root) + os.sep) and os.path.isfile(full):
            out.append(os.path.relpath(full, root))
    return out


def _md_front(raw):
    """The YAML front matter of a markdown file ("" when it has none). A byte order mark and blank lines before the first
    `---` are skipped: a parser may read the block anyway, so it is read here too."""
    text = raw.decode("utf-8", "replace").lstrip("﻿ \t\r\n")
    return text[3:].partition("\n---")[0] if text.startswith("---") else ""


# without a YAML loader: an anchor, alias or tag (`&a`, `*a`, `!t` where a node starts), an explicit key (`? `) or a merge key
_FM_YAML_ODD = re.compile(r"(?m)(?:^|[\s\[{,:-])[&*!](?=\S)|^[ \t]*\?(?:[ \t]|$)|^[ \t]*<<")


def _yaml_hooked(fm):
    """Whether a YAML loader may read a hooks key out of fm. An alias, anchor, tag, directive or explicit key (what lets a
    key be named without its text appearing) counts, and so does anything that does not parse as a plain mapping:
    ambiguity is hooked, never none."""
    try:
        for tok in _yaml.scan(fm):
            kind = type(tok).__name__
            if kind in ("AnchorToken", "AliasToken", "TagToken", "DirectiveToken"):
                return True
            if kind == "KeyToken" and fm[tok.start_mark.index:tok.start_mark.index + 1] == "?":
                return True
        data = _yaml.safe_load(fm)
    except Exception:  # noqa: BLE001: a parse error, a depth error, a constructor error: all read as hooked
        return True
    if data is None:
        return False
    return not isinstance(data, dict) or any(isinstance(k, str) and k.strip().lower() == "hooks" for k in data)


def _fm_hooked(fm):
    """Whether a front matter may declare hooks: a top-level key, or anything else that may be one (an indented, quoted,
    escaped, flow-style or explicit key, an alias, a tag, an anchor): ambiguous counts as hooked, never as none. The
    text patterns and the YAML parse both count: either one is enough (T-8908)."""
    if _FM_BLOCK.search(fm) or _FM_MENTION.search(fm) or _FM_ESCAPED.search(fm):
        return True
    if _yaml is not None:
        return _yaml_hooked(fm)
    # Without a parser, only simple scalar mappings are unambiguous. Treat malformed,
    # nested and non-mapping documents as potential hooks, just like an unreadable file.
    for line in fm.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep or not re.fullmatch(r"[\w-]+", key):
            return True
        value = value.strip()
        if re.fullmatch(r"'[^']*'", value) or re.fullmatch(r'"[^"\\]*"', value):
            continue
        if _FM_YAML_ODD.search(value) or re.search(r"""["'{}\[\]:]""", value):
            return True
    return False


def _md_hooks(root, h, lines, cmds):
    """The agents, commands and skills whose front matter declares hooks (they run commands too): each is hashed, a skill
    with its whole folder, and its commands are collected. At most _HOOKED_MAX of them: more, and the digest never repeats."""
    found = []  # (the markdown file, whether its whole folder goes with it)
    for top in (".claude/agents", ".claude/commands", ".claude/skills"):
        files, _, cut = _tree_files(root, top)
        if top == ".claude/skills":
            found += [(f, True) for f in files if os.path.basename(f) == "SKILL.md"]
        else:
            found += [(f, False) for f in files if f.endswith(".md")]
        if cut:
            h.update(os.urandom(8))
            lines.append(_Unstable(f"{top}: unreadable or over {_FILES_MAX} files, not read whole: a digest cannot cover them"))
    hooked = 0
    for rel, whole in found:
        sig, raw = _file_sig(os.path.join(root, rel))
        fm = _md_front(raw) if raw is not None else None
        if fm is not None and not _fm_hooked(fm):
            continue  # read, and it declares no hooks
        hooked += 1
        if hooked > _HOOKED_MAX:
            h.update(os.urandom(8))
            lines.append(_Unstable(f"over {_HOOKED_MAX} agents, commands and skills with hooks: not read whole"))
            break
        h.update(json.dumps([rel, "frontmatter", sig]).encode() + b"\0")
        lines.append(_Unstable(f"{rel} frontmatter hooks: not read") if fm is None else f"{rel} frontmatter hooks")
        commands = _fm_commands(fm or "")
        if fm and (not commands or _FM_YAML_ODD.search(fm) or _FM_ESCAPED.search(fm)
                   or any(not cmd or cmd.startswith((">", "|")) for cmd in commands)):
            lines.append(_Unstable(f"{rel}: cannot read every front matter command"))
        cmds += commands
        if whole:
            _hash_tree(root, os.path.dirname(rel), h, lines)


def _hash_tree(root, rel, h, lines=None, skip=()):
    """Hash every file under root/rel, recursively (subfolders, __pycache__, a linked folder's content): name and content.
    skip: files already hashed by their own rule. A tree over _FILES_MAX files or _TREE_BYTES bytes is cut: random bytes go
    into h and, when lines is given, a NEVER line, so no digest of it repeats and trust-hooks says so. Returns whether it was cut."""
    files, links, cut = _tree_files(root, rel)
    total = 0
    for f in files:
        if f in skip:
            continue
        try:
            total += os.stat(os.path.join(root, f)).st_size  # a link is followed: what Claude Code reads is what counts
        except OSError:
            pass
        if total > _TREE_BYTES:
            cut = True
            break
        sig, raw = _file_sig(os.path.join(root, f))
        if raw is None:
            if lines is not None:
                lines.append(_Unstable(f"{f}: file content not read"))
            cut = True
            break
        h.update(json.dumps([f, sig]).encode() + b"\0")
    h.update(json.dumps([rel, "links", sorted(links)]).encode() + b"\0")
    if cut:
        h.update(os.urandom(8))  # as above: unhashed files beyond the cut, so no digest stands for them
        if lines is not None:
            lines.append(_Never(f"{NEVER}: the folder {rel} is unreadable or over {_FILES_MAX} files or {_TREE_BYTES // 1_000_000} MB"))
    return cut


# T-8908, the lead's decision 2026-12-04 (narrow, not iterate): a hook command is trusted only when every file it runs
# resolves: a fixed script path, or a narrow interpreter on a named file. Everything else always asks, even after a trust
# stamp: inline code, a repo-wide runner (it discovers and starts code anywhere in the tree, so no digest of a manifest or
# of the tree stands for it), a target this cannot follow, a program this does not know. Each reason puts random bytes in
# the digest, so no recorded hash ever matches it. ponytail: a shell is not parsed whole; what it cannot read is refused.
NEVER = "never trusted"


class _Never(str):
    """A repo_hooks line that no trust may stand on (a command it runs cannot be followed). Structured, not a text
    match: a hook's own command text may say anything, so only this class marks a line as never."""


class _Unstable(str):
    """A repo_hooks line for what was not read whole (a folder over the caps the agents, commands or skills
    list): its digest is random, so no trust stands, but no command is at fault: the state is untrusted, not never."""


def _blocked(lines):
    """Whether no trust may be recorded for these lines (a never or an unstable one): the digest is random then."""
    return any(isinstance(x, (_Never, _Unstable)) for x in lines)


def _is_never(lines):
    return any(isinstance(x, _Never) for x in lines)
# after a runner: a variable, a command substitution or a ~ cannot be followed to the files it names
_UNRESOLVED = re.compile(r"`|\$\(|\$(?!\{?CLAUDE_PROJECT_DIR\b)[\w{@*#?!$-]|(?:^|\s)~")
_CMD_MAX = 8000  # characters of one hook command read; a longer one is never trusted
_GLOB = re.compile(r"[*?\[\]{}]")
_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# a variable that changes what a program loads or finds: set before a command, or in the settings `env`, it is never trusted
_ENV_LOADS = re.compile(r"(?:PYTHON|NODE|RUBY|PERL|PHP|LD_|DYLD_|GIT_|BASH|NPM_|CARGO|GO|JAVA|CLASSPATH)\w*$|(?:PATH|ENV|IFS|CDPATH|SHELLOPTS|PS4|PROMPT_COMMAND|HOME|TMPDIR)$")
_DURATION = re.compile(r"\d+(?:\.\d+)?[smhd]?$")
_PY_RUNNER = re.compile(r"python[\d.]*$")
# the interpreters that start a named file, and the options of each that cannot name other code (everything else: -c -e -r
# -m -p --eval --require --import --test --run, an option with a value, `-` for stdin: refused)
_INTERP = {
    "python": re.compile(r"-[bBsSuUIEOqRPv]+$"), "node": re.compile(r"--(?:no-warnings|no-deprecation|trace-warnings|enable-source-maps|use-strict|harmony)$"),
    "ruby": re.compile(r"-w$|-W[012]?$"), "perl": re.compile(r"-w$"), "php": re.compile(r"-[qn]$"),
    "bash": re.compile(r"-[euxvC]+$|--(?:noprofile|norc)$"), "sh": re.compile(r"-[euxvC]+$"), "zsh": re.compile(r"-[euxvC]+$"),
    "dash": re.compile(r"-[euxvC]+$"), "ksh": re.compile(r"-[euxvC]+$"),
}
# programs that run nothing the repo supplies: a command named by none of these, nor an interpreter, nor a script of the repo, is unknown
_SAFE = frozenset(("echo", "printf", "cat", "head", "tail", "grep", "wc", "true", "false", "test", "[", "date", "pwd", "ls", "mkdir",
                   "touch", "cp", "mv", "tee", "jq", "afplay", "say", "notify-send", "terminal-notifier", "exit", "return", ":"))
# T-8908 round 5 (the lead's decision): rm writes (it removes), so it is no safe program: `rm -rf /` is refused as an unknown one
# runners that start code anywhere in the repo (named so the refusal says why; an unlisted one is refused as unknown)
_WIDE = frozenset((
    "make", "gmake", "just", "task", "npm", "npx", "yarn", "pnpm", "bun", "bunx", "deno", "uv", "uvx", "poetry", "pipx", "hatch", "pdm",
    "tox", "nox", "pytest", "py.test", "unittest", "cargo", "rustc", "rake", "bundle", "bundler", "gradle", "gradlew", "mvn", "mvnw", "go",
    "dotnet", "bazel", "bazelisk", "sbt", "mix", "swift", "composer", "pip", "pip3", "cmake", "ctest", "ninja", "ant", "jest", "vitest",
    "mocha", "phpunit", "ruff", "gem", "coverage", "lerna", "nx", "turbo"))


# What a trust stamp is (T-8908, round 6): a change detector, not a sandbox. It hashes the hook commands, each script they run
# and that script's whole folder tree (recursively, __pycache__ too), and reads the script's text one level deep (below). It
# never covers the repo root, a tree over _FILES_MAX files or _TREE_BYTES bytes, or code a script fetches or builds when it
# runs: that is out of scope, and the note says so.
_SHELLS = frozenset(SHELL_NAMES)
_SHELL_LINES = 4000  # T-8908 adversary round: a shell script over this many lines is never trusted (its tail is not read)
# T-8908 adversary round 3, the lead's decision: a script's text is trusted only by an ALLOWLIST, failing closed. Each command's
# program is a _SAFE name (none of them runs its arguments as code) or a path inside the script's own folder, which is read
# too; every argument is a plain literal ($NAME and ${NAME} aside); no cd/pushd/popd, eval, trap, exec, wrapper, runner or
# interpreter; no substitution. Anything this cannot read for certain is never trusted.
_SHELL_KEYWORDS = frozenset(("if", "then", "elif", "else", "fi", "do", "done", "while", "until", "{", "}", "!"))
_SHELL_BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f  \x85]")  # control characters a shell may read as line breaks
_SHELL_DOLLAR = re.compile(r"\$(?!(?:[A-Za-z_]\w*|\{[A-Za-z_]\w*\}))")  # only $NAME and ${NAME}: $(, $@, ${x@P} and the rest are refused
_REDIRECT = re.compile(r"&?[<>]+[|&]?&?")  # T-8908 round 4: >| (noclobber override) is a redirection too, not an argument
# T-8908 round 5, the lead's decision: a trusted script writes nothing but to /dev/null and the standard streams (a descriptor is
# no file). Every other write target is refused, whatever its path, so no path reasoning is needed for a write
_DEV_OK = ("/dev/null",)
# the programs of _SAFE that write files: their options a short list (anything else is refused); cp reads its sources and writes
# its last argument, the others write every argument (mv removes its sources too)
_WRITERS = frozenset(("cp", "mv", "tee", "touch", "mkdir"))
_WRITE_OPT = re.compile(r"-[rRfipvnauLPHslxdcI]+$|--(?:recursive|force|parents|verbose)$|--$")
_SAY_OUT = re.compile(r"-[^-]*o|--output")  # say -o writes an audio file: a write, so an option that names one is refused


def _interp_kind(base):
    return "python" if _PY_RUNNER.match(base) else base if base in _INTERP else None


def _shebang_never(first):
    """Why a script's `#!` line starts something this cannot follow, or None; (the interpreter's base or None for none)."""
    words = first[2:].split()
    if not words:
        return "an empty shebang", None
    base = os.path.basename(words[0])
    args = words[1:]
    if base == "env":
        if not args or args[0].startswith("-") or _ASSIGN.match(args[0]):
            return "env with an option in the shebang", None
        base, args = os.path.basename(args[0]), args[1:]
    kind = _interp_kind(base)
    if kind is None:
        return f"the shebang starts {c.fit(base, 40)}, a program outside the interpreters this follows", None
    for a in args:
        if not a.startswith("-") or not _INTERP[kind].match(a):
            return f"the shebang gives {base} {c.fit(a, 40)}: inline code or an option this cannot follow", None
    return None, base


def _path_never(root, rel, word, from_root=True):
    """T-8908 adversary round: why a path a script names (sourced, executed, handed to an interpreter, or required by a node
    script) cannot be trusted, or None. It must resolve inside the script's own folder, the unit the digest covers. A relative
    path is resolved from that folder and, for a shell (from_root), from the repo root too: the working directory is not known.
    A $, a backtick or a ~ cannot be followed. T-8908 round 5: a glob or a backslash is refused before any path test (the shell
    expands the one and removes the other, so the path tested is not the path run)."""
    if _GLOB.search(word) or "\\" in word:
        return f"{c.fit(c.plain(word), 40)} is a path with a glob or a backslash this cannot follow"
    if not word or re.search(r"[$`~]", word):
        return f"{c.fit(c.plain(word), 40)} is a path this cannot follow (a variable, a substitution or a ~)"
    try:
        folder = os.path.realpath(os.path.join(root, os.path.dirname(rel)))
        local = os.path.isabs(word) or not from_root
        for base in ((folder,) if local else (folder, os.path.realpath(root))):
            joined = os.path.join(base, word)
            # a link inside the folder is entered by the walk that hashes it, so its lexical path counts; a .. may walk out through one
            full = os.path.realpath(joined) if ".." in word.split("/") else os.path.normpath(joined)
            if full == folder or os.path.commonpath([full, folder]) != folder:
                return f"{c.fit(c.plain(word), 40)} resolves outside the script's own folder"
    except ValueError:  # an embedded NUL byte
        return f"{c.fit(c.plain(word), 40)} is a path this cannot follow"
    return None


def _shell_runs(root, rel, word, interp, runs):
    """Record the files a shell path word may name (from the folder, and from the repo root as the working directory) that
    exist: each is read by _script_never, as the program or sourced file it would run. A path that exists at neither base is
    refused (T-8908 round 4): it is not read, so it may be made after the trust."""
    folder = os.path.dirname(rel)
    found = False
    for base in ((folder,) if os.path.isabs(word) else (folder, "")):
        full = os.path.normpath(os.path.join(root, base, word))
        if os.path.isfile(full):
            runs.append((os.path.relpath(full, os.path.normpath(root)), interp))
            found = True
    if not found:
        return f"{c.fit(c.plain(word), 40)} is not a file of the repo at trust time: it may be made after the trust"
    return None


def _write_never(root, word):
    """T-8908 round 5, the lead's decision: why a file a command writes (a redirect target, or a write program's target) cannot be
    trusted, or None. A trusted script writes only to /dev/null, so every other target is refused whatever its path: an ancestor
    of the repo, a relative path read from another folder, /proc, a glob or a backslash alike. No path reasoning is needed."""
    if word in _DEV_OK:
        return None
    return f"writes {c.fit(c.plain(word), 40)}: a trusted script writes only to /dev/null and the standard streams"


def _redirect_never(root, op, target):
    """T-8908 round 4: why one redirection cannot be trusted (op its operator, target its word), or None: an input reads and
    writes nothing, a descriptor is no file (>&1, 2>&2, >&-; a &> names a file even when its target is a digit), and any other
    target is a write (_write_never)."""
    if "<" in op and ">" not in op:  # a read or a here-document
        return None
    if "&" in op and not op.startswith("&") and (target.isdigit() or target == "-"):  # a descriptor, not a file
        return None
    return _write_never(root, target)


def _bare_backslash(text):
    """T-8908 round 5 (HIGH): True when a backslash sits outside single quotes. shlex drops or keeps it in a word, so the word read
    is not always the one the shell runs; a backslash inside single quotes is literal and is checked in the word (_path_never)."""
    quote = ""
    for ch in text:
        if quote == "'":
            if ch == "'":
                quote = ""
        elif ch == "\\":
            return True
        elif quote:  # inside double quotes
            if ch == '"':
                quote = ""
        elif ch in "'\"":
            quote = ch
    return False


def _program_never(root, prog, args):
    """T-8908 round 4: why an allowlisted program (_SAFE) cannot be trusted with these words, or None. printf -v sets a variable a
    program loads by, as PATH= does; a write program (cp, mv, tee, touch, mkdir) writes its targets (_write_never), which are
    refused unless /dev/null, and takes only the options of _WRITE_OPT. T-8908 round 5: say -o writes an audio file, so it is
    refused with that option."""
    if prog == "printf" and any(a.startswith("-") and "v" in a for a in args):
        return "printf -v sets a variable, which changes what a program loads"
    if prog == "say" and any(_SAY_OUT.match(a) for a in args):
        return "say -o writes an audio file: a write this cannot follow"
    if prog in _WRITERS:
        for a in args:
            if a.startswith("-") and not _WRITE_OPT.match(a):
                return f"{prog} {c.fit(c.plain(a), 20)}: an option this cannot follow for a write"
        targets = [a for a in args if not a.startswith("-")]
        for a in (targets[-1:] if prog == "cp" else targets):  # cp only writes its last argument; the rest are read
            why = _write_never(root, a)
            if why:
                return f"{prog}: {why}"
    return None


def _shell_logical(text):
    """T-8908 adversary round: the logical lines of a shell script as the shell reads them: a backslash at a line's end joins
    the next line, and a comment never continues. (None, why) for a script over the scan cap or a continued line with a #."""
    lines = text.split("\n")
    if len(lines) > _SHELL_LINES:
        return None, f"a shell script over {_SHELL_LINES} lines is not read"
    out, pending = [], ""
    for raw in lines:
        s = raw.rstrip("\r")
        if not pending and s.lstrip().startswith("#"):  # a comment: a backslash at its end does not continue it
            continue
        s = pending + s
        pending = ""
        if (len(s) - len(s.rstrip("\\"))) % 2:  # an odd run of backslashes at the end: the next line joins this one
            if "#" in s:
                return None, "a continued line with a # this cannot follow"
            pending = s[:-1] + " "
            continue
        out.append(s)
    if pending:
        out.append(pending)
    return out, None


def _shell_seg_never(root, rel, seg, line, runs):
    """T-8908 adversary round 3: why one shell command (its words, quotes removed) is not on the allowlist, or None. The program
    is a _SAFE name or a path inside the folder; a sourced or run file in the folder is read in turn (runs)."""
    i = 0
    while i < len(seg):  # NAME=value words and the reserved words before the program
        w = seg[i]
        if _ASSIGN.match(w):
            if _ENV_LOADS.match(w.partition("=")[0]):
                return f"sets {c.fit(w.partition('=')[0], 30)}, which changes what a program loads"
        elif w not in _SHELL_KEYWORDS:
            break
        i += 1
    if i >= len(seg):
        return None
    prog, args = seg[i], seg[i + 1:]
    if "$" in prog:
        return f"`{c.fit(line, 50)}` starts a program a variable names"
    if prog == "for":  # a loop's words are arguments; its variable must not be one a program loads by (T-8908 round 4)
        if args and _ENV_LOADS.match(args[0]):
            return f"`{c.fit(line, 50)}` loops over {c.fit(args[0], 30)}, a variable that changes what a program loads"
        return None
    if prog in (".", "source"):  # sourced: its file runs in this very shell, so it is read as shell
        arg = next((a for a in args if not a.startswith("-")), None)
        if arg is None:
            return f"`{c.fit(line, 50)}` sources nothing this can follow"
        why = _path_never(root, rel, arg)
        if why:
            return why
        return _shell_runs(root, rel, arg, "sh", runs)
    if _GLOB.search(prog):
        return f"`{c.fit(line, 50)}` starts a program a glob names"
    if "/" in prog:  # an executed path: its file is read as the program it is (its shebang, or a shell)
        why = _path_never(root, rel, prog)
        if why:
            return why
        return _shell_runs(root, rel, prog, None, runs)
    if prog in _SAFE:
        return _program_never(root, prog, args)
    if os.path.basename(prog) in _WIDE:
        return f"it runs {c.fit(prog, 30)}, a repo-wide runner"
    return f"{c.fit(prog, 40)} is not a known-safe program or a file of the folder (a wrapper, cd, eval, runner or interpreter is never trusted)"


def _shell_text_never(root, rel, text, runs):
    """T-8908 adversary round 3: why a shell script's text cannot be trusted, or None. Every command is read on the allowlist
    (_shell_seg_never); a substitution, a $ other than $NAME, an arithmetic $(( or (( , a control character, or a line this cannot
    parse makes it never trusted. Continued lines are joined first."""
    if _SHELL_BAD.search(text):
        return "a control character this cannot read for certain"
    lines, why = _shell_logical(text)
    if why:
        return why
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if _bare_backslash(line):  # T-8908 round 5: shlex would drop it from a word the shell reads as written
            return f"`{c.fit(line, 50)}` has a backslash this cannot follow"
        if any(x in line for x in ("$(", "`", "<(", ">(", "((")):
            return f"`{c.fit(line, 50)}` has a command or process substitution, or arithmetic, this cannot follow"
        if _SHELL_DOLLAR.search(line):
            return f"`{c.fit(line, 50)}` has a $ this cannot follow (only $NAME and ${{NAME}})"
        try:
            lex = shlex.shlex(line, posix=True, punctuation_chars=True)
            lex.whitespace_split, lex.commenters = True, "#"
            tokens = list(lex)
        except ValueError:
            return f"`{c.fit(line, 50)}` is a line this cannot parse"
        segs, seg, skip, op = [], [], False, ""
        for tok in tokens + [";"]:
            if skip:  # a redirection's target is not a command, but a file it writes (T-8908 round 4)
                skip = False
                why = _redirect_never(root, op, tok)
                if why:
                    return f"`{c.fit(line, 50)}` {why}"
            elif _REDIRECT.fullmatch(tok):
                if seg and seg[-1].isdigit():  # 2> names a descriptor, not a command
                    seg.pop()
                skip, op = True, tok
            elif set(tok) <= set(";&|()"):
                segs.append(seg)
                seg = []
            else:
                seg.append(tok)
        for seg in segs:
            why = _shell_seg_never(root, rel, seg, line, runs)
            if why:
                return why
    return None


def _script_never(root, rel, interp=None, seen=None):
    """T-8908 round 6, round 3: why the script file rel (repo-relative) cannot be trusted, or None. Its folder is the unit a
    digest covers: a script at the repo root has the whole repo as its folder (never). Only a shell script is trusted, and its
    text is read on the allowlist (_shell_text_never); every file it runs or sources inside its folder is read in turn (seen
    stops a cycle). Any other language is never trusted (T-8908 round 4: a text scan for its loads missed too much). A binary,
    a non-UTF-8 file or a control character is never trusted: its text cannot be read."""
    seen = set() if seen is None else seen
    if rel in seen:
        return None
    seen.add(rel)
    if os.path.dirname(rel) == "":
        return f"{rel} sits at the repo root, whose folder is the whole repo: a script goes in a folder of its own"
    _, raw = _file_sig(os.path.join(root, rel))
    if raw is None:
        return f"{rel} is over 256 KB or not a regular file: it is not read"
    if b"\0" in raw[:4096]:
        return f"{rel} is binary (a NUL byte in its first 4 KB): its text cannot be read"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return f"{rel} is not UTF-8 text: its text cannot be read for certain"
    if interp is None:  # run directly: the kernel reads its shebang; none means a shell
        first = text.partition("\n")[0]
        if first.startswith("#!"):
            why, interp = _shebang_never(first)
            if why:
                return f"{rel}: {why}"
        else:
            interp = "sh"
    if interp not in _SHELLS:  # any other language: never trusted, whatever its text (T-8908 round 4)
        return f"{rel}: a {interp} script is never trusted"
    runs = []
    why = _shell_text_never(root, rel, text, runs)
    if why:
        return f"{rel}: {why}"
    for target, how in runs:
        why = _script_never(root, target, how, seen)
        if why:
            return why
    return None


def _resolve(root, word, bare=False):
    """(kind, rel): how a word names a file. "in": a regular file under root (rel, repo-relative); "out": an absolute path
    beyond the repo; "none": a bare command name (a bare word is a path under root when bare is set: an interpreter's
    target); "bad": a glob, a backslash (T-8908 round 5), a path that leaves the repo, or one that is no regular file (it may be added
    after the trust)."""
    if _GLOB.search(word) or "\\" in word:
        return "bad", None
    if "/" not in word and not bare:
        return "none", None
    full = os.path.normpath(word if os.path.isabs(word) else os.path.join(root, word))
    top = os.path.normpath(root)
    if full != top and not full.startswith(top + os.sep):
        return ("out", None) if os.path.isabs(word) else ("bad", None)
    return ("in", os.path.relpath(full, top)) if os.path.isfile(full) else ("bad", None)


def _interp_never(root, base, args, scripts):
    """Why an interpreter's command line is not one fixed file (None when it is): options from its list only, then a file of the
    repo, whose text is read (_script_never) and which joins scripts."""
    kind = "python" if _PY_RUNNER.match(base) else base
    for a in args:
        if not a.startswith("-"):
            how, rel = _resolve(root, a, bare=True)
            if how != "in":
                return f"{base} {c.fit(a, 40)}: not a file of the repo"
            scripts.add(rel)
            return _script_never(root, rel, base)
        if not _INTERP[kind].match(a):
            return f"{base} {c.fit(a, 40)}: inline code, a module or an option this cannot follow"
    return f"{base} with no script file (it reads its code from elsewhere)"


def _segment_never(root, words, scripts):
    """Why one simple command (its words, quotes removed) cannot be trusted, or None."""
    i = 0
    while i < len(words):  # NAME=value prefixes, and the wrappers that only start what follows
        w = words[i]
        if _ASSIGN.match(w):
            if _ENV_LOADS.match(w.partition("=")[0]):
                return f"sets {c.fit(w.partition('=')[0], 30)}, which changes what a program loads"
        elif w == "env" and i + 1 < len(words) and words[i + 1].startswith("-"):
            return "env with an option"
        elif w == "timeout" and i + 1 < len(words) and _DURATION.match(words[i + 1]):
            i += 1
        elif w == "nice" and words[i + 1:i + 2] == ["-n"] and i + 2 < len(words) and words[i + 2].isdigit():
            i += 2
        elif w not in ("env", "nohup", "time", "exec", "command", "nice"):
            break
        i += 1
    if i >= len(words):
        return None
    prog, args = words[i], words[i + 1:]
    kind, rel = _resolve(root, prog)
    base = os.path.basename(prog)
    if kind == "bad":
        return f"{c.fit(prog, 40)} is not a file of the repo this can follow"
    if base in _WIDE:
        return f"{base} is a repo-wide runner: it starts code the digest cannot cover"
    if kind == "in":  # a fixed script path: its file and its whole folder are hashed, its text is read
        scripts.add(rel)
        return _script_never(root, rel)
    if _PY_RUNNER.match(base) or base in _INTERP:
        return _interp_never(root, base, args, scripts)
    if base in _SAFE:
        return _program_never(root, base, args)
    return f"{c.fit(base, 40)} is a program this does not know"


def _hook_never(root, cmd, scripts=None):
    """The reason a hook command can never be trusted, or None when every file it runs resolves. scripts (a set) gets the
    repo-relative script files the command runs: their folders are what repo_hooks hashes."""
    scripts = set() if scripts is None else scripts
    cmd = cmd.replace("${CLAUDE_PROJECT_DIR}", root).replace("$CLAUDE_PROJECT_DIR", root)
    if len(cmd) > _CMD_MAX or "\n" in cmd or "\r" in cmd:
        return "a command too long or on several lines to follow"
    if _bare_backslash(cmd):  # T-8908 round 5: shlex would drop it from a word the shell runs as written
        return "a backslash this cannot follow"
    if _UNRESOLVED.search(cmd):
        return "names something this cannot follow (a variable, a substitution or a ~)"
    try:
        lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
        lex.whitespace_split, lex.commenters = True, ""
        tokens = list(lex)
    except ValueError as e:
        return f"a shell quote this cannot follow ({e})"
    seg, skip, op = [], False, ""
    for tok in tokens + [";"]:
        if set(tok) <= set(";&|()"):  # an operator that ends a command
            why = _segment_never(root, seg, scripts) if seg else None
            if why:
                return why
            seg = []
        elif skip:  # a redirection's target: a file it writes is refused unless it is a descriptor or /dev/null (T-8908 round 4)
            skip = False
            why = _redirect_never(root, op, tok)
            if why:
                return why
        elif set(tok) <= set(";&|()<>"):  # a redirection: its target is not a command (a process substitution is)
            if "(" in tok:
                return "a process substitution"
            skip, op = True, tok
        else:
            seg.append(tok)
    return None


def repo_hooks(root):
    """T-8908: (hash, lines) of what a repo's own settings files can make a claude run execute: every settings key but the
    inert ones (rules, model ...; an allow rule or an MCP edit leaves it unmoved), the commands' hook handlers, statusLine,
    fileSuggestion and settings commands among them; the content of each repo file a command names, of everything under
    .claude/hooks, and of the agents and skills whose front matter declares hooks. (None, []) when it has none. A file
    Claude Code may read but this cannot (a symlink out of the repo, over 256 KB, not regular, malformed) is stamped with
    its target, size and time: never blind."""
    digest, lines = _repo_hook_inputs(root)
    if digest and _is_never(lines):
        digest = hashlib.sha256(os.urandom(16) + digest.encode()).hexdigest()[:16]
    return digest, lines


def _repo_hook_inputs(root):
    """Fingerprint for notices. Only repo_hooks issues trust digests. Partial reads retain their invalidation."""
    h, lines, cmds = hashlib.sha256(), [], []
    for rel in _HOOK_FILES:
        full = os.path.join(root, rel)
        if not os.path.lexists(full):
            continue
        unread, bad = [], []
        data = _spec_file(root, rel, unread, cap=_REPO_CAP, malformed=bad)
        if unread or bad or not isinstance(data, dict):
            try:
                st = os.stat(full)
                stamp = [os.path.realpath(full), st.st_size, st.st_mtime_ns]
            except OSError:
                stamp = ["gone"]
            h.update(json.dumps([rel, "unread", stamp]).encode() + b"\0")
            reason = "unreadable or outside the repository" if unread else "malformed JSON settings"
            lines.append(_Unstable(f"{rel}: not read ({reason})"))
            continue
        mine = {k: v for k, v in data.items() if k not in _INERT_KEYS and v not in _EMPTY}
        if isinstance(mine.get("permissions"), dict):
            mine["permissions"] = {k: v for k, v in mine["permissions"].items() if k not in _INERT_PERMISSIONS and v not in _EMPTY}
            if not mine["permissions"]:
                del mine["permissions"]
        if not mine:
            continue
        h.update(json.dumps([rel, mine], sort_keys=True, default=str).encode() + b"\0")
        events = mine.get("hooks") if isinstance(mine.get("hooks"), dict) else {}
        found = [f"{rel} {e}{' ' + str(m) if m else ''}: {x.get('command') or x.get('url') or x.get('prompt') or '?'}"
                 for e, m, x in _handlers(events)]
        cmds += [x["command"] for _, _, x in _handlers(events) if isinstance(x.get("command"), str)]
        for k, v in mine.items():
            if k == "hooks" and found:
                continue
            if k in _HOOK_CMD_KEYS and isinstance(v, dict) and isinstance(v.get("command"), str):
                found.append(f"{rel} {k}: {v['command']}")
                cmds.append(v["command"])
            elif k in _SETTING_COMMANDS and isinstance(v, str):
                found.append(f"{rel} {k}: {v}")
                cmds.append(v)
            else:  # env, enabledPlugins, a marketplace, a permission mode ...: not a command, but it changes what runs
                # Include exact values in the digest, never in the note, JSON or worker logs.
                found.append(f"{rel} {k}")
                if k == "env" and isinstance(v, dict):
                    cmds += [f"{n}=1" for n in v if _ENV_LOADS.match(str(n))]  # a variable that changes what a command loads
        lines += found
    _md_hooks(root, h, lines, cmds)
    if lines:  # something runs: so do the files it runs, and anything else under .claude/hooks that it may source
        named = set(x for cmd in cmds for x in _command_files(root, cmd))
        scripts = set()  # the script files the commands run: each one's folder, whole, is what a script may read
        never = [(cmd, why) for cmd in cmds[:_HOOKED_MAX * 4] for why in [_hook_never(root, cmd, scripts)] if why]
        if len(cmds) > _HOOKED_MAX * 4:
            never.append(("more commands", "more hook commands than are looked at"))
        for cmd, why in never[:10]:
            h.update(json.dumps(["never", cmd, why]).encode() + b"\0")
            lines.append(_Never(f"{NEVER}: `{c.fit(c.plain(cmd), 60)}` {why}"))
        named = sorted(named)
        for f in named:
            sig, raw = _file_sig(os.path.join(root, f))
            if raw is None:
                lines.append(_Unstable(f"{f}: file content not read"))
            h.update(json.dumps(["file", f, sig]).encode() + b"\0")
            lines.append(f"runs the file {f}")
        # a script reads what sits in its own folder, subfolders and __pycache__ included: all of it is hashed, never the repo
        # root (a root script is refused above). The settings files are hashed by their own rule, not again here.
        for d in sorted(set(os.path.dirname(f) for f in scripts) - {""}):
            _hash_tree(root, d, h, lines, skip=_HOOK_FILES)
        _hash_tree(root, ".claude/hooks", h, lines)
    return (h.hexdigest()[:16], lines) if lines else (None, [])


def _repo_key(root):
    """The key of a repo's trust: its main checkout's folder, so a linked worktree shares it (the hash still has to match).
    Only when the worktree's entry names this very checkout back (its `gitdir` file, which git writes): a `.git` file is
    the repo's own text, and one naming another repo's entry must not borrow that repo's trust; this folder's own then."""
    top = c.git_root(root) or os.path.realpath(root)
    git = os.path.join(top, ".git")
    if os.path.isfile(git):
        try:
            with open(git, encoding="utf-8") as f:
                gitdir = os.path.normpath(os.path.join(top, f.read(4096).partition("gitdir:")[2].strip()))
            with open(os.path.join(gitdir, "gitdir"), encoding="utf-8") as f:  # absent or elsewhere: not this checkout's entry
                back = os.path.normpath(os.path.join(gitdir, f.read(4096).strip()))
            if os.path.realpath(back) != os.path.realpath(git):
                return top
            try:
                with open(os.path.join(gitdir, "commondir"), encoding="utf-8") as f:
                    common = os.path.normpath(os.path.join(gitdir, f.read(4096).strip()))
            except OSError:
                common = gitdir.partition(os.sep + "worktrees" + os.sep)[0]
            common = os.path.realpath(common)
            inside = os.path.commonpath([common, os.path.realpath(top)]) == os.path.realpath(top)
            # git's own layout: the entry is <common>/worktrees/<name>, and the common folder is not in the checkout itself
            # (the repo's own files may hold both lines of a forged pair, but not a folder under another repo's .git)
            if os.path.dirname(os.path.realpath(gitdir)) != os.path.join(common, "worktrees") or inside:
                return top
            return os.path.realpath(os.path.dirname(common) if os.path.basename(common) == ".git" else common)
        except OSError:
            pass
    return top


def _hook_trust_path():
    return os.path.join(c.state_dir(), "repo-hook-trust.json")


def _hook_ledger():
    """{repo key: trusted hash}. Empty under a state override (T-5378): a ledger there is the session's own."""
    if c.consent_overridden():
        return {}
    try:
        with c.open_regular(_hook_trust_path()) as f:
            raw = f.read(1_000_001)
        led = json.loads(raw) if len(raw) <= 1_000_000 else {}
    except (OSError, ValueError, RecursionError):
        return {}
    return led if isinstance(led, dict) else {}


def _save_hook_trust(root, digest):
    """Serialize grants and withdrawals so one project's update cannot restore another's revoked trust."""
    if c.consent_overridden():
        raise c.PolicyError("Cannot change repository hook trust while the state directory is overridden")
    key = _repo_key(root)
    with c.lock(c.state_dir()):
        ledger = _hook_ledger()
        if digest:
            ledger[key] = digest
        elif key not in ledger:
            return False
        else:
            del ledger[key]
        text = json.dumps(ledger, indent=1, sort_keys=True) + "\n"
        if len(text) > 1_000_000:
            raise c.PolicyError("Repository hook trust ledger exceeds the size limit")
        c.write_atomic(_hook_trust_path(), text, mode=0o600)
        return True


def repo_hook_state(root):
    """(trusted, hash, lines, never): whether the user trusted this very hash for this repo; (True, None, [], False) when it
    has no hook command. never: a command it runs cannot be trusted (inline code, a repo-wide runner, a target that does not
    resolve, an unknown program), so no stamp stands and the hash differs on every read."""
    return _hook_state(root, *repo_hooks(root))


def _hook_state(root, digest, lines):
    if digest is None:
        return True, None, [], False
    never = _is_never(lines)
    return (not _blocked(lines) and _hook_ledger().get(_repo_key(root)) == digest), digest, lines, never


def repo_hook_trust(root):
    """(trusted, hash): see repo_hook_state."""
    trusted, digest, _, _ = repo_hook_state(root)
    return trusted, digest


def _never_first(lines):
    """The lines that say what cannot be trusted come first: a note shows only the first few."""
    return sorted(lines, key=lambda x: not isinstance(x, _Never))


def launch_settings(root, options=(), *, wrapped=False):
    """Extra Claude arguments and a refusal, or None for arguments when no safe narrowing exists.
    A wrapper may discard flags. An isolated launch must not gain the user's plugins or hooks."""
    declared = []
    explicit = False
    for i, opt in enumerate(options):
        flag, sep, value = opt.partition("=")
        if flag == "--setting-sources":
            declared.append(value if sep else (options[i + 1:i + 2] or [""])[0])
        elif flag in ("--settings", "--"):
            explicit = True
    if not wrapped and declared == ["user"] and not explicit:
        return [], ""
    folder = os.path.realpath(root)
    top = c.git_root(folder) or folder
    while True:  # a detached session can start in a subfolder of the checkout
        _, why = setting_sources(folder)
        if why:
            return (None if wrapped or explicit or declared else ["--setting-sources", "user"]), why
        if folder == top:
            return [], ""
        parent = os.path.dirname(folder)
        if parent == folder:
            return None, "cannot determine the repository settings after a checkout changed"
        folder = parent


def restrict_repo_settings(root, options=()):
    """Narrow the default sources for launches that already load user settings."""
    args, why = launch_settings(root, options)
    if args is None:
        raise c.PolicyError(why)
    if why:
        print(f"sampo: {why}", file=sys.stderr)
    return args


def setting_sources(root, sources="project,local"):
    """T-8908: (the --setting-sources value a Sampo-started claude run in root may use, why not). The project and local
    sources load a repo's own hook commands: untrusted ones degrade it to `user`, and why names the hash."""
    trusted, digest, lines, never = repo_hook_state(root)
    if trusted:
        return sources, ""
    shown = c.joinmore([c.fit(c.redact(c.plain(x)), 90) for x in _never_first(lines)], 3, "; ")
    if never:
        return "user", (f"repo hooks {digest} cannot be trusted ({shown}): this run does not load the repo's own settings, "
                        f"and `{TRUST_HOOKS}` will not change that. Run a fixed script file instead of inline code or a runner")
    if _blocked(lines):  # not read whole (a folder over the caps): no digest of it can be recorded
        return "user", (f"repo hooks {digest} cannot be read whole ({shown}): this run does not load the repo's own settings, "
                        f"and `{TRUST_HOOKS}` will not change that")
    return "user", (f"repo hooks {digest} are untrusted ({shown}): this run does not load the repo's own settings. "
                    f"Read them, then `{TRUST_HOOKS}` in {root} trusts this hash")


def repo_hook_line(root):
    """The one line SessionStart tells the model: the hook hash and whether it is trusted ("" with no hook command)."""
    trusted, digest, _, never = repo_hook_state(root)
    return "" if digest is None else f"Repo hooks {digest}: {'trusted' if trusted else 'untrusted (cannot be trusted)' if never else 'untrusted'}."


def trust_repo_hooks(root):
    """Record the repo's present hook hash as trusted: (hash, lines, never), or None when it has no hook command (nothing is
    written). Nothing is written either when a command it runs cannot be trusted (never: see repo_hook_state)."""
    digest, lines = repo_hooks(root)
    if digest is None:
        return None
    if _blocked(lines):
        return digest, lines, True
    _save_hook_trust(root, digest)
    return digest, lines, False


def forget_repo_hooks(root):
    """Withdraw the repo's trust: whether there was any."""
    return _save_hook_trust(root, None)


_ROOT_PATH = c.lazy(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/([\w./@+~-]+)")  # T-1459 review: @scope/pkg+x paths whole
_FM_CAP = 256_000  # a frontmatter not closed by here is the event "?" (ponytail: Claude Code reads the whole file)
_FM_FILES, _FM_DIRS = 2000, 5000  # past these a component folder is the event "?" (a hostile tree stays bounded)
# a top-level hooks key, quoted or spaced (review), and its block: indented lines, blank lines, column-0 comments
_FM_BLOCK = c.lazy(r"""^["']?hooks["']?[ \t]*:[ \t]*(.*)\n?((?:[ \t]+.*\n?|[ \t\r]*\n|#.*\n?)*)""", re.M)
# anything else that may be a hooks key (a flow-style frontmatter, an indented root, a "? hooks" key): unknown
_FM_MENTION = c.lazy(r"""\bhooks\b["']?[ \t]*:|\?[ \t]*["']?hooks\b""")


def _component_files(root):
    """T-1434 review: (kind, path or None, label) of each skill, command and agent file Claude Code may read hooks
    from: the default folders and the paths plugin.json's skills, commands and agents name, folders walked whole
    (nested command folders too). A named path that isn't a string, lies outside the plugin root or holds more than
    the caps comes back with path None: unknown, never "no hooks"."""
    manifest = _spec_file(root, ".claude-plugin/plugin.json", None)
    base = os.path.realpath(root)
    out, dirs_seen = [], set()
    for kind, key in (("skill", "skills"), ("command", "commands"), ("agent", "agents")):
        extra = manifest.get(key) if isinstance(manifest, dict) else None
        for i, rel in enumerate([key] + (extra[:50] if isinstance(extra, list) else [] if extra is None else [extra])):
            label = c.plain(str(rel))[:60]
            full = os.path.realpath(os.path.join(root, rel)) if isinstance(rel, str) and "\0" not in rel else None
            # the default folder is followed wherever it links (as before); a named path must stay in the root
            if full is None or i and full != base and not full.startswith(base + os.sep):
                out.append((kind, None, label))
                continue
            if os.path.isfile(full):
                out.append((kind, full, label))
                continue
            # a folder it can't list is unknown; one that isn't there (no agents/) is nothing
            unlisted = lambda e, kind=kind, label=label: os.path.lexists(e.filename or "") and out.append(
                (kind, None, label))
            for d, subs, files in os.walk(full, onerror=unlisted, followlinks=True):
                real = (kind, os.path.realpath(d))
                if real in dirs_seen:  # a link loop, or a folder two paths name, is walked once
                    subs[:] = []
                    continue
                dirs_seen.add(real)
                subs.sort()
                out += [(kind, os.path.join(d, f), label) for f in sorted(files)
                        if (f == "SKILL.md" if kind == "skill" else f.endswith(".md"))]
                if len(dirs_seen) > _FM_DIRS or len(out) > _FM_FILES:
                    del out[_FM_FILES:]
                    out.append((kind, None, label))
                    break
    return out


def _frontmatter_hooks(root):
    """T-1434: hooks declared in skill, agent and command frontmatter: (["Event (skill name)", …], ["skill name
    digest", …], the blocks' text, for the scripts they name). A block's events are its least-indented keys, or a
    flow mapping's top-level keys. Review: anything that may declare hooks but can't be read for sure (no events
    found, a frontmatter not closed in the read window, a hooks key outside a block, a path it won't walk) is the
    event "?", still held when it appears."""
    events, specs, text = set(), set(), []
    for kind, f, label in _component_files(root):
        if f is None:
            events.add(f"? ({kind} {label})")
            continue
        try:
            if not os.path.isfile(f):  # a FIFO would block the open, a device never end
                raise OSError
            with open(f, encoding="utf-8", errors="replace") as fh:
                raw = fh.read(_FM_CAP).lstrip("﻿")
        except OSError:  # it may hold hooks Foreman can't see
            events.add(f"? ({kind} {c.plain(os.path.relpath(f, root))[:60]})")
            continue
        m = re.match(r"---[ \t]*\r?\n(.*?)^---", raw, re.S | re.M)
        # less the newline before the close, as T-1434 first read it, so recorded digests still match
        fm = re.sub(r"\r?\n\Z", "", m.group(1)) if m else raw if re.match(r"---[ \t]*\r?\n", raw) else ""
        name = re.search(r"""^["']?name["']?[ \t]*:[ \t]*(.+)$""", fm, re.M)
        name = _unquote(name.group(1).strip()) if name else (
            os.path.basename(os.path.dirname(f)) if kind == "skill" else os.path.basename(f)[:-3])
        where = f"{kind} {c.plain(str(name))[:60]}"
        if fm and not m:  # opened but not closed in the window: whatever follows may be hooks
            events.add(f"? ({where})")
            continue
        blocks = list(_FM_BLOCK.finditer(fm))
        rest = "".join(fm[a:b] for a, b in zip([0] + [x.end() for x in blocks], [x.start() for x in blocks] + [len(fm)]))
        if _FM_MENTION.search(rest):
            events.add(f"? ({where})")
        for block in blocks:
            inline, body = block.group(1).strip(), block.group(2)
            inline = "" if inline.startswith("#") else inline  # "hooks:  # comment" then a block
            if inline:  # flow style: {Stop: [...], PreToolUse: [...]}, keys at depth one, over as many lines as it takes
                keys, depth, tok = [], 0, ""
                for ch in inline + "\n" + body:
                    depth += (ch in "{[") - (ch in "}]")
                    tok = "" if ch in "{[,}]" else tok + ch
                    if ch == ":" and depth == 1:
                        keys.append(_unquote(tok[:-1].strip()))
            else:
                lines = [l for l in body.splitlines() if l.strip() and not l.lstrip().startswith("#")]
                indent = min((len(l) - len(l.lstrip()) for l in lines), default=0)
                keys = [_unquote(l.split(":", 1)[0].strip()) for l in lines
                        if len(l) - len(l.lstrip()) == indent and ":" in l and not l.lstrip().startswith("-")]
            events.update(f"{k or '?'} ({where})" for k in keys or ["?"])
            specs.add(f"{where} {hashlib.sha256((inline + body).encode()).hexdigest()[:16]}")
            text.append(inline + body)
    return sorted(events), sorted(specs), "\n".join(text)


def capabilities(root, prof=None):
    """T-1392: what a plugin tree runs on its own (hook events, each hook handler as "event matcher: command", MCP
    server names and "name digest" of each server's spec, scripts: bin/ and the files its hooks and MCP servers name
    under ${CLAUDE_PLUGIN_ROOT}, and spec files it names but Sampo won't read) and what it adds to the session
    (command, agent and skill names), each a sorted list. fm doctor holds an update that adds to the first group.
    T-1434: also hooks in skill, agent and command frontmatter (fm_hooks "Event (skill s)", fm_hook_specs "skill s
    digest"), LSP servers (lsp, lsp_specs, like MCP) and a hooks file's modules (paths as written, normalised).
    ponytail: an existing handler's script edited in place is only the tree hash's note, and hooks inlined in a
    marketplace entry aren't read (they apply at install, where fm plugins find shows needs)."""
    prof = prof or profile(root)
    unread = []
    hooks, mcp, lsp = (_plugin_spec(root, k, unread) if root and os.path.isdir(root) else {}
                       for k in ("hooks", "mcpServers", "lspServers"))
    mods = hooks.pop("modules", None)
    # review: an entry that isn't a path (an object, a number) is the module "?", never dropped
    modules = sorted({os.path.normpath(m) if isinstance(m, str) and m else "?"
                      for m in (mods if isinstance(mods, list) else [] if mods is None else [mods])})
    fm_hooks, fm_specs, fm_text = _frontmatter_hooks(root) if root and os.path.isdir(root) else ([], [], "")
    # a ": " in a matcher would read as the separator and push the command out of fm doctor's window
    sep = lambda s: str(s).replace(": ", ":")
    handlers = {f"{sep(e)} {sep(m)}: {h.get('command') or h.get('url') or h.get('prompt') or ''}"
                for e, m, h in _handlers(hooks)}
    digest = lambda spec: hashlib.sha256(json.dumps(spec, sort_keys=True, default=str).encode()).hexdigest()[:16]
    scripts = {os.path.normpath(p) for p in _ROOT_PATH.findall(json.dumps([hooks, mcp, lsp]) + fm_text)}
    bindir = os.path.join(root or "", "bin")
    for d, dirs, files in os.walk(bindir) if root and os.path.isdir(bindir) else ():
        dirs.sort()
        scripts.update(os.path.relpath(os.path.join(d, f), root) for f in files)
        if len(scripts) > 500:  # ponytail: a bin/ this big is reported by its first 500 files
            break
    names = lambda kind: sorted({n for n, _ in prof[kind] if isinstance(n, str)})
    return {"hooks": sorted(map(str, hooks)), "handlers": sorted(handlers), "mcp": sorted(map(str, mcp)),
            "mcp_specs": sorted(f"{k} {digest(v)}" for k, v in mcp.items()), "scripts": sorted(scripts),
            "unread": sorted(set(unread)), "commands": names("commands"), "agents": names("agents"),
            "skills": names("skills"), "fm_hooks": fm_hooks, "fm_hook_specs": fm_specs,
            "lsp": sorted(map(str, lsp)), "lsp_specs": sorted(f"{k} {digest(v)}" for k, v in lsp.items()),
            "modules": modules}


def _marketplace_files():
    """Each known marketplace's marketplace.json: the cached ones, and directory sources registered where they live
    (known_marketplaces.json installLocation, e.g. Sampo's own repo)."""
    files = glob.glob(os.path.join(claude_dir(), "plugins", "marketplaces", "*", ".claude-plugin", "marketplace.json"))
    known = _json(os.path.join(claude_dir(), "plugins", "known_marketplaces.json"), {}) or {}
    for entry in known.values() if isinstance(known, dict) else ():
        loc = entry.get("installLocation") if isinstance(entry, dict) else None
        if isinstance(loc, str):
            files.append(os.path.join(loc, ".claude-plugin", "marketplace.json"))
    seen, out = set(), []
    for f in files:
        real = os.path.realpath(f)
        if real not in seen and os.path.isfile(real):
            seen.add(real)
            out.append(f)
    return sorted(out)


_PLUGIN_NAME = c.lazy(r"[\w.-]+")  # the name part of fmguard.PLUGIN_ID: no @, no slash, no space


def _marketplace_name(data, root):
    """A marketplace's name: its own when it is a plugin name, else its folder's made into one (never a control
    character, an @ or a slash)."""
    name = data.get("name") if isinstance(data, dict) else None
    if isinstance(name, str) and _PLUGIN_NAME.fullmatch(name):
        return name
    return re.sub(r"[^\w.-]+", "-", os.path.basename(root), flags=re.A).strip("-") or "marketplace"


def index(skipped=None):
    """Every plugin in the known marketplaces: id, description, category, and its local copy when there is one;
    `renamed_from` the old names the marketplace's `renames` maps to it, `identity` its (marketplace, name, source)
    for trust(). T-1396: an entry that isn't an object, has no usable name, repeats an id or points its local source
    outside its marketplace is left out, its reason appended to skipped (a list) when given."""
    out, seen = [], set()
    skip = (lambda why: skipped.append(c.plain(why))) if skipped is not None else (lambda why: None)
    for f in _marketplace_files():
        root, data = os.path.dirname(os.path.dirname(f)), _json(f, {})
        if not isinstance(data, dict):
            skip(f"{os.path.basename(root)}: marketplace.json isn't a JSON object")
            continue
        mk = _marketplace_name(data, root)
        plugins = data.get("plugins")
        if not isinstance(plugins, list):
            if plugins is not None:
                skip(f"{mk}: plugins isn't a list")
            plugins = []
        renames = data.get("renames") if isinstance(data.get("renames"), dict) else {}
        renamed = {}
        for old, new in renames.items():
            if isinstance(new, str):
                renamed.setdefault(new, []).append(c.plain(old)[:60])
        real_root = os.path.realpath(root)

        def outside(local):
            try:
                real = os.path.realpath(local)
            except (OSError, ValueError):  # a NUL in the source
                return "bad source path"
            return "its source is outside the marketplace" if real != real_root and \
                not real.startswith(real_root + os.sep) else None
        for i, p in enumerate(plugins, 1):
            name = p.get("name") if isinstance(p, dict) else None
            src = p.get("source") if isinstance(p, dict) else None
            local = os.path.normpath(os.path.join(root, src)) if isinstance(src, str) else None
            why = ("not an object" if not isinstance(p, dict) else "no name" if not isinstance(name, str) or not name
                   else f"name {c.plain(name)[:40]!r} isn't a plugin name" if not _PLUGIN_NAME.fullmatch(name)
                   else f"a second entry named {name}" if f"{name}@{mk}" in seen
                   else outside(local) if local else None)
            if why:
                skip(f"{mk}: entry {i}: {why}")
                continue
            seen.add(f"{name}@{mk}")
            text = lambda k: c.plain(p[k]) if isinstance(p.get(k), str) else ""
            out.append({"id": f"{name}@{mk}", "name": name, "marketplace": mk,
                        "description": text("description"), "category": text("category"),
                        "local": local if local and os.path.isdir(local) else None,
                        "renamed_from": sorted(renamed.get(name, [])),
                        "identity": _digest(json.dumps([mk, name, src], sort_keys=True).encode()),
                        "entry_hash": _digest(json.dumps(p, sort_keys=True).encode())})
    return out


def _trust_path():
    return os.path.join(c.state_dir(), "plugin-trust.json")


def _trust_ledger():
    """The {plugin id: identity} fm plugins installed, as `trust` and `find` judge by it. T-5378: empty under a state
    override, where a ledger is the session's own. (record_trust reads the file itself: it only adds to what it writes.)"""
    return {} if c.consent_overridden() else _json(_trust_path(), {})


def record_trust(pid, fresh=True):
    """Remember the identity (marketplace, name, source with its sha) of a plugin fm plugins installed or enabled. An
    enable (fresh False) records only a plugin the ledger doesn't know: it must not bless a source that changed since
    the install. ponytail: read-modify-write without a lock; a lost record only makes a plugin read as untrusted."""
    row = next((p for p in index() if p["id"] == pid), None)
    if not row:
        return
    ledger = _json(_trust_path(), {})
    ledger = ledger if isinstance(ledger, dict) else {}
    if not fresh and ledger.get(pid) not in (None, row["identity"]):
        return
    ledger[pid] = row["identity"]
    c.write_atomic(_trust_path(), json.dumps(ledger, indent=1, sort_keys=True) + "\n")


def trust(row, ledger=None):
    """(trusted, why) for an index() row (T-1396): trusted only when fm plugins installed this very identity; a plugin
    the marketplace renamed, or whose source or sha changed since, reads as a new, untrusted one (why says which).
    (False, "") for one fm plugins never installed."""
    ledger = _trust_ledger() if ledger is None else ledger
    had = ledger.get(row["id"]) if isinstance(ledger, dict) else None
    if had == row["identity"]:
        return True, ""
    if row["renamed_from"]:
        return False, f"renamed from {', '.join(row['renamed_from'])}: a new plugin to Sampo, not the one you had"
    if had:
        return False, "its name, source or sha changed since fm plugins installed it"
    return False, ""


def _digest(data):
    return hashlib.sha256(data).hexdigest()[:16]


def _tree_hash(root):
    """Every file under root (paths and contents; symlinks as their targets, never followed; .git skipped)."""
    h = hashlib.sha256()
    for d, dirs, files in os.walk(root):
        links = sorted(x for x in dirs if os.path.islink(os.path.join(d, x)))
        dirs[:] = sorted(x for x in dirs if x != ".git" and x not in links)
        for f in sorted(files) + links:
            path = os.path.join(d, f)
            h.update(os.path.relpath(path, root).encode() + b"\0")
            if os.path.islink(path):
                h.update(b"link:" + os.readlink(path).encode())
            elif os.path.isfile(path):
                try:
                    with open(path, "rb") as fh:
                        h.update(hashlib.sha256(fh.read()).digest())
                except OSError:
                    h.update(b"unreadable")  # can't vouch for it: differs from any readable content
    return h.hexdigest()[:16]


def _pin_source(pid):
    """(the code a pin on pid hashes: its installed copy, else the marketplace's local copy, or None; its marketplace
    row, None for an installed copy or an unknown plugin)."""
    have = installed().get(pid) or {}
    if have.get("path") and os.path.isdir(have["path"]):
        return have["path"], None
    known = next((p for p in index() if p["id"] == pid), None)
    return (known or {}).get("local"), known


def content_hash(pid):
    """What a yes to install or enable pid approves (T-0036): its installed copy when there is one (enable), else its
    marketplace entry plus the marketplace's local copy of it, or the entry alone for a remote source (which pins the
    code only as far as the entry names a ref or sha). None for an unknown plugin."""
    code, known = _pin_source(pid)
    if not known:
        return _tree_hash(code) if code else None
    return _digest((known["entry_hash"] + (_tree_hash(code) if code else "")).encode())


def pin_covers_code(pid):
    """Whether a pin on pid hashes code, not only a remote source's marketplace entry."""
    return bool(_pin_source(pid)[0])


def installed(project=True):
    """{id: {"path", "enabled"}} for installed plugins, enabled as Claude Code resolves it here: user settings, then
    this project's .claude/settings.json and settings.local.json. project=False (T-1390) reads the user's settings
    alone: a repository's own file must not switch a plugin's text into a model's prompt."""
    data = (_json(os.path.join(claude_dir(), "plugins", "installed_plugins.json"), {}) or {}).get("plugins") or {}
    root = c.git_root(os.getcwd()) or os.getcwd()
    enabled = {}
    for f in (os.path.join(claude_dir(), "settings.json"), os.path.join(root, ".claude", "settings.json"),
              os.path.join(root, ".claude", "settings.local.json"))[:3 if project else 1]:
        enabled.update((_json(f, {}) or {}).get("enabledPlugins") or {})
    out = {}
    for pid, entries in data.items():
        entries = [e for e in (entries if isinstance(entries, list) else [entries]) if isinstance(e, dict)]
        # a stale entry (another scope, a removed checkout) must not hide the copy that is really there
        entry = next((e for e in entries if e.get("installPath") and os.path.isdir(e["installPath"])),
                     entries[0] if entries else {})
        out[pid] = {"path": entry.get("installPath"), "enabled": bool(enabled.get(pid, False))}
    return out


def find(need, n=10, skipped=None):
    words = [w for w in re.findall(r"[a-z0-9+#.-]+", need.lower()) if w not in _STOP]
    if not words:
        return []
    have, hits, ledger = installed(), [], _trust_ledger()
    for p in index(skipped):
        name, text = p["name"].lower(), f"{p['description']} {p['category']}".lower()
        # a short word must be a whole word ("go" is not google or mongo); longer ones may prefix ("test" → testing)
        pats = [re.compile(r"\b" + re.escape(w) + (r"\b" if len(w) <= 3 else "")) for w in words]
        score = sum(3 * bool(r.search(name)) + bool(r.search(text)) for r in pats)
        if score:
            trusted, why = trust(p, ledger)
            tree = p["local"] or have.get(p["id"], {}).get("path")
            # T-1392: what it runs and adds, read from a tree on disk; None for a remote entry not installed
            prof = profile(tree)
            needs = capabilities(tree, prof) if tree and os.path.isdir(tree) else None
            hits.append(dict(p, score=score, installed=p["id"] in have, trusted=trusted, untrusted=why,
                             enabled=have.get(p["id"], {}).get("enabled", False), tokens=prof["tokens"],
                             needs=needs and {k: v for k, v in needs.items() if k not in ("handlers", "mcp_specs", "lsp_specs",
                                                                              "fm_hook_specs")}))
    return sorted(hits, key=lambda h: (-h["score"], h["id"]))[:n]


def _own_findings(pid, prof):
    """Conflicts a plugin brings on its own: a Stop hook, process skills that duplicate Sampo."""
    found = []
    if prof["sync_stop"]:
        found.append({"plugin": pid, "kind": "stop-hook", "detail": "a Stop hook that can hold the turn open: it competes with Sampo's "
                      "evidence gate and drive for when a turn may end",
                      "action": f"fm plugins disable {pid} (after fm ask ID plugin)"})
    for name, _ in prof["skills"] + prof["commands"]:
        owner = next((b for b, keys in FOREMAN_OWNS.items() if any(k in name.lower() for k in keys)), None)
        if owner:
            found.append({"plugin": pid, "kind": "overlaps-foreman", "detail": f"{name} duplicates Sampo's {owner}",
                          "action": "use Sampo's; disable the plugin if both keep triggering"})
    return found


def check(only=None):
    """Conflicts among enabled plugins and with Sampo: [{plugin, kind, detail, action}]."""
    found, mcp = [], {}
    for pid, info in sorted(installed().items()):
        if not info["enabled"] or pid.split("@")[0] in c.NAMESPACES or (only and pid != only):
            continue
        prof = profile(info["path"])
        if pid.split("@")[0] in KNOWN_CONFLICTS:
            found.append({"plugin": pid, "kind": "known-conflict", "detail": KNOWN_CONFLICTS[pid.split("@")[0]],
                          "action": f"fm plugins disable {pid} (after fm ask ID plugin)"})
        found += _own_findings(pid, prof)
        for server, spec in prof["mcp"].items():
            key = (server, json.dumps(spec, sort_keys=True))
            if server in {k[0] for k in mcp} or key in mcp:
                first = next(v for k, v in mcp.items() if k[0] == server or k == key)
                found.append({"plugin": pid, "kind": "duplicate-mcp", "detail": f"MCP server {server!r} is also "
                              f"provided by {first}", "action": f"keep one: claude plugin disable {pid} or {first}"})
            mcp.setdefault(key, pid)
    return found


# T-0205: words in a skill's name or description that say it fits a stage, for fm next's hint. Claude Code's own
# skills for a stage come after the installed ones.
# T-0252: the tables live in skills/routing.json, where fm evolve can tune them against the bench
_ROUTES = c.routing()
STAGE_WORDS = {k: tuple(v) for k, v in (_ROUTES.get("stage_words") or {}).items()}
UI_WORDS = tuple(_ROUTES.get("ui_words") or ())
UI_FILES = c.lazy(r"\.(tsx|jsx|vue|svelte|css|scss|html)\b")
BUILTIN = {k: tuple(v) for k, v in (_ROUTES.get("builtin_skills") or {}).items()}
LENS_WORDS = {k: tuple(v) for k, v in (_ROUTES.get("lens_words") or {}).items()}  # T-0276: review skills per lens
LENS_BUILTIN = {k: tuple(v) for k, v in (_ROUTES.get("lens_builtin") or {}).items()}
INDEX_VERSION = 2  # bump when what the index keeps changes


def _gist(name, desc):
    """What a skill is for: its name and its description's first sentence (later sentences list side uses: a skill
    creator "benchmarks skill performance" without being a performance tool)."""
    first = re.split(r"(?<=[.!?])\s", desc.strip(), maxsplit=1)[0]  # outside the f-string: Python 3.11
    return f"{name} {first}".lower()


def _skill_index(p):
    """[{name, text}] for the skills and commands Claude can invoke here (enabled plugins', the user's, the project's)
    and how often each was invoked in this project, cached in the project's state until the plugin registry, the
    settings or a skills folder changes, or the day does."""
    root = p.root
    watch = [os.path.join(claude_dir(), "plugins", "installed_plugins.json"), os.path.join(claude_dir(), "settings.json"),
             os.path.join(root, ".claude", "settings.json"), os.path.join(root, ".claude", "settings.local.json"),
             os.path.join(claude_dir(), "skills"), os.path.join(root, ".claude", "skills")]
    key = [INDEX_VERSION, c.now()[:10]] + [os.path.getmtime(f) if os.path.exists(f) else 0 for f in watch]
    path = os.path.join(p.dir, "skill-index.json")
    cached = _json(path, {}) or {}
    if cached.get("key") == key:
        return cached
    skills = []
    for pid, info in sorted(installed().items()):
        if info["enabled"] and pid.split("@")[0] not in c.NAMESPACES:
            prof = profile(info["path"])
            skills += [{"name": f"/{pid.split('@')[0]}:{n}", "text": _gist(n, d)} for n, d in prof["skills"] + prof["commands"]]
    for base in watch[4:]:
        for f in sorted(glob.glob(os.path.join(base, "*", "SKILL.md"))):
            fm = _frontmatter(f)
            name = fm.get("name") or os.path.basename(os.path.dirname(f))
            skills.append({"name": f"/{name}", "text": _gist(name, fm.get("description", ""))})
    uses = {}
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 5000):
        if e.get("tool") == "Skill" and e.get("kind") == "tool" and e.get("project") == p.slug:
            uses[str(e.get("target"))] = uses.get(str(e.get("target")), 0) + 1
    data = {"key": key, "skills": skills, "uses": uses}
    try:
        c.write_atomic(path, json.dumps(data), durable=False)
    except OSError:
        pass
    return data


def stage_skills(p, b, n=3):
    """The installed skills that fit a task's stage, ones used before first, then Claude Code's own (T-0205)."""
    idx = _skill_index(p)
    words = STAGE_WORDS.get(b.type, ())
    ui = UI_WORDS if any(UI_FILES.search(str(s)) for s in b.meta.get("scope") or []) else ()
    owned = [k for keys in FOREMAN_OWNS.values() for k in keys]  # Foreman's own process stays Foreman's
    hits = []
    for e in idx.get("skills") or []:
        score = sum(w in e["text"] for w in words + ui)
        meta = re.search(r"skill|plugin", e["name"].lower())  # tools for authoring Claude extensions, not the work
        if score and not meta and not any(k in e["name"].lower() for k in owned):
            hits.append((-idx["uses"].get(e["name"][1:], 0), -score, e["name"]))
    names = [h[2] for h in sorted(hits)][:n]
    return names + [f"/{x}" for x in BUILTIN.get(b.type, ()) if f"/{x}" not in names][:max(0, n - len(names))]


def lens_skills(p, lenses, n=2):
    """T-0230/T-0276: {lens: [skill names]} — installed review skills whose name or description fits each audit lens,
    then Claude Code's own; their findings can be recorded as that lens."""
    idx = _skill_index(p)
    owned = [k for keys in FOREMAN_OWNS.values() for k in keys]
    out = {}
    for lens in lenses:
        words = LENS_WORDS.get(lens, ())
        hits = sorted((-sum(w in e["text"] for w in words), e["name"]) for e in idx.get("skills") or []
                      if any(w in e["text"] for w in words) and not re.search(r"skill|plugin", e["name"].lower())
                      and not any(k in e["name"].lower() for k in owned))
        names = [h[1] for h in hits][:n]
        names += [f"/{x}" for x in LENS_BUILTIN.get(lens, ()) if f"/{x}" not in names]
        if names:
            out[lens] = names
    return out


def _manifest(key, add=None, drop=None):
    """uninstall-user's record of what fm plugins added (`plugins_installed`, `marketplaces_added`). True if changed."""
    path = os.path.join(c.state_dir(), "install-manifest.json")
    m = _json(path, {}) or {}
    old = list(m.get(key) or [])
    new = list(dict.fromkeys(x for x in old + ([add] if add else []) if x != drop))
    if new == old:
        return False
    m[key] = new
    c.write_atomic(path, json.dumps(m, indent=2) + "\n")
    return True


def _claude(*args, timeout=300):
    try:
        r = subprocess.run(["claude", *args], capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        raise c.PolicyError("the claude CLI isn't on PATH")
    if r.returncode != 0:
        raise c.PolicyError(f"claude {' '.join(args)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def _marketplaces():
    return {_marketplace_name(_json(f, {}), os.path.dirname(os.path.dirname(f))) for f in _marketplace_files()}


def add_marketplace(source):
    """Add a marketplace (GitHub owner/repo, git URL or local path); a new one is recorded for uninstall-user.
    Returns the names it added."""
    before = _marketplaces()
    _claude("plugin", "marketplace", "add", source)
    new = sorted(_marketplaces() - before)
    for name in new:
        _manifest("marketplaces_added", add=name)
    return new


def install(pid):
    """Install (or, when installed but disabled, enable) a plugin; a fresh install is recorded for uninstall-user.
    Returns (what was done, conflicts it brings)."""
    known, have = {p["id"]: p for p in index()}, installed()
    if pid not in known and pid not in have:
        return None, []
    conflicts = _own_findings(pid, profile((known.get(pid) or {}).get("local") or have.get(pid, {}).get("path")))
    fresh = pid not in have
    _claude("plugin", "install", pid, "--scope", "user") if fresh else _claude("plugin", "enable", pid)
    if fresh:
        if pid not in installed():  # exit 0 without an install (e.g. a prompt it couldn't show) owns nothing
            raise c.PolicyError(f"claude plugin install exited 0 but {pid} isn't installed")
        _manifest("plugins_installed", add=pid)
    record_trust(pid, fresh)  # T-1396: this identity; a later rename or re-source reads as untrusted
    return ("installed" if fresh else "enabled"), conflicts


def _runs_line(needs):
    """T-1392: what a find hit runs on its own and adds to the session, as indented lines; a remote entry has no tree
    to read until installed."""
    if needs is None:
        return "\n    runs: unknown until installed"
    part = lambda keys: " · ".join(
        f"{label} {', '.join(c.plain(x)[:40] for x in needs[k][:6])}" + (" …" if len(needs[k]) > 6 else "")
        for k, label in keys if needs.get(k))
    runs = part((("hooks", "hook"), ("fm_hooks", "hook"), ("modules", "hooks module"), ("mcp", "MCP"),
                 ("lsp", "LSP"), ("scripts", "script")))
    adds = part((("commands", "command"), ("agents", "agent"), ("skills", "skill")))
    return f"\n    runs: {runs or 'nothing on its own'}" + (f"\n    adds: {adds}" if adds else "")


def suggest(root, n=3):
    """T-1397: up to n marketplace plugins not installed that fit the project's own stack: for each card fm lib
    detects here (strongest first), the best find() hit for its name, with the card and its evidence as the reason.
    Listed only: installing still needs fm ask ID plugin and fm plugins install."""
    from sampo import lib
    out, seen = [], set()
    for card in lib.suggest(root, n=12):
        area = card.get("area") if card.get("area") not in (None, "lang") else ""  # cargo's area is rust; lang says nothing
        for h in find(f"{card['name']} {area}", n=3):
            if h["installed"] or h["id"] in seen:
                continue
            why = ", ".join(str(w) for w in (card.get("why") or [])[:2])  # not a list: two reason tags
            out.append({"id": h["id"], "description": h["description"], "tokens": h["tokens"], "trusted": h["trusted"],
                        "reason": f"the project uses {card['name']}" + (f", {area}" if area else "")
                                  + (f" ({why})" if why else "")})
            seen.add(h["id"])
            break
        if len(out) >= n:
            break
    return out


def cmd_plugins(args):
    from sampo import cli
    if args.action == "suggest":  # T-1397
        rows = suggest(os.getcwd())
        size = lambda r: f"~{r['tokens']:,} tokens" if r["tokens"] else "size known once installed"  # noqa: E731
        return cli.out(args, rows, "\n".join(
            [f"{r['id']} — {c.plain(r['reason'])} ({size(r)}): {c.plain(r['description'])[:100]}" for r in rows] +["Install one only after fm ask ID plugin --pin ID (nothing was installed)." if rows else
                               "No marketplace plugin fits this project's stack beyond what's installed."]))
    if args.action in ("trust-hooks", "forget-hooks"):  # T-8908: user-only (guard category plugin); the repo is the cwd's
        root = os.path.realpath(cli.resolve(args, create=False).root) if args.project else (
            c.git_root(os.getcwd()) or os.path.realpath(os.getcwd()))
        if args.action == "forget-hooks":
            gone = forget_repo_hooks(root)
            return cli.out(args, {"root": root, "forgotten": gone}, (
                f"Repo hooks of {root} are untrusted again." if gone else f"No trusted repo hooks for {root}; nothing to forget."))
        done = trust_repo_hooks(root)
        if not done:
            return cli.out(args, {"root": root, "hash": None}, (
                f"There is no hook command in {' or '.join(_HOOK_FILES)} under {root}; nothing to trust."))
        digest, lines, never = done
        lines = _never_first(lines)
        body = "\n".join("  " + c.fit(c.redact(c.plain(x)), 120) for x in lines[:12]) + (
            f"\n  and {len(lines) - 12} more" if len(lines) > 12 else "")
        if never:
            return cli.out(args, {"root": root, "hash": digest, "trusted": False, "hooks": lines}, (
                f"Repo hooks of {root} cannot be trusted, so nothing was recorded: a command in them runs inline code, a "
                f"repo-wide runner, a target this cannot follow or a program it does not know, and those always ask. "
                f"Run a fixed script file instead.\n" + body))
        return cli.out(args, {"root": root, "hash": digest, "trusted": True, "hooks": lines}, (
            f"Trusted repo hooks {digest} of {root}: Sampo-started claude runs load its settings while they stay this exact "
            f"hash (a change needs {TRUST_HOOKS} again).\n" + body))
    if args.action == "commands":  # T-8912: a repo's commands/*.toml, listed; --sync writes them as slash commands
        root = c.git_root(os.getcwd()) or os.getcwd()  # --sync writes the repo's .claude/commands, not a subfolder's
        found, skipped = toml_commands(root)
        written, failed = sync_toml_commands(root) if getattr(args, "sync", False) else ([], [])
        gone = remove_orphan_commands(root) if getattr(args, "sync", False) else []  # T-14184: a deleted TOML takes its command
        hint = "" if getattr(args, "sync", False) else "  (not invocable yet: run sampo plugins commands --sync)"
        lines = [f"/{n} — {c.plain(d)[:100]}{hint}" for n, d in found] + [f"skipped {s}" for s in skipped + failed] + [
            f"wrote .claude/commands/{n}.md" for n in written] + [
            f"removed .claude/commands/{n}.md: its TOML is gone" for n in gone]
        return cli.out(args, {"commands": found, "skipped": skipped + failed, "written": written, "removed": gone}, "\n".join(lines)
                       or "No commands/*.toml files in this repo.")
    if args.action in ("add-marketplace", "forget") and not args.words:
        raise cli.UsageError(f"fm plugins {args.action} needs " + (
            "a source (owner/repo, git URL or path)" if args.action == "add-marketplace" else "an id"))
    if args.action == "add-marketplace":
        new = add_marketplace(args.words[0])
        return print((f"Added marketplace {', '.join(new)}" if new else f"{args.words[0]} was already known")
                     + "; fm plugins find <what you need> searches it.")
    if args.action == "forget":  # uninstall-user leaves it in place
        dropped = [k for k in ("plugins_installed", "marketplaces_added") if _manifest(k, drop=args.words[0])]
        return print(f"uninstall-user will keep {args.words[0]}." if dropped else
                     f"{args.words[0]} wasn't added by fm plugins; nothing to forget.")
    if args.action in ("install", "enable", "disable"):
        pid = args.words[0] if args.words else ""
        if args.action == "disable":
            _claude("plugin", "disable", pid, timeout=120)
            return print(f"{pid} disabled (/reload-plugins to apply)")
        done, conflicts = install(pid)
        if not done:
            raise cli.UsageError(f"{pid!r} isn't in the known marketplaces; fm plugins find <what you need> lists them")
        return print(f"{pid} {done} (/reload-plugins to load it)." + "".join(
            f"\n  note: {f['detail']} → {f['action']}" for f in conflicts))
    if args.action == "find":
        skipped = []
        hits = find(" ".join(args.words), skipped=skipped)
        cli.out(args, hits, "\n".join(
            f"{h['id']:<40} {'enabled' if h['enabled'] else 'installed' if h['installed'] else 'available':<9} "
            f"~{h['tokens']} tok  {h['description'][:70]}" + (f"\n    untrusted: {h['untrusted']}" if h["untrusted"] else "")
            + _runs_line(h["needs"]) for h in hits) or "No matching plugin in the known marketplaces.")
        if skipped and not getattr(args, "json", False):  # T-1396: a bad entry is left out with its reason, no crash
            print(f"({len(skipped)} marketplace entries skipped: {'; '.join(skipped[:3])}"
                  + (f"; {len(skipped) - 3} more)" if len(skipped) > 3 else ")"))
    elif args.action == "check":
        found = check(args.words[0] if args.words else None)
        cli.out(args, found, "\n".join(f"{f['plugin']}: {f['detail']} → {f['action']}" for f in found)
                  or "No conflicts among enabled plugins.")
