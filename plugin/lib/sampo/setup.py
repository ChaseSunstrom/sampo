"""fm install-user / uninstall-user: wire Sampo into ~/.claude and undo it exactly.

Every change is recorded with its original value in state/install-manifest.json; uninstall reverses only what
Sampo added and still owns (a value the user changed afterwards is left alone). Writes are atomic, and
~/.claude/settings.json is backed up to FOREMAN_HOME/backups before each change.
"""
import contextlib
import copy
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time

from sampo import core as c

# T-3704: no rm rule. "*" in a Claude Code rule is a wildcard ("rm -rf /*" denied every rm -rf of an absolute path), and a
# deny rule's text found in a command CC can't parse simply makes it ask, bypass-immune. The Ward and CC's own
# dangerousRemoval check still stop a catastrophic delete. A backstop rule must never name a common command prefix.
DENY_RULES = [
    "Bash(mkfs *)", "Bash(mkfs.* *)", "Bash(dd * of=/dev/*)",
    "Bash(git push --force * main)", "Bash(git push -f * main)", "Bash(git push --force * master)", "Bash(git push -f * master)",
    "Edit(~/.ssh/**)", "Edit(~/.gnupg/**)", "Edit(~/.aws/credentials)", "Edit(~/.claude/.credentials.json)",
]
STOP_CAP = "60"  # drive mode: allow long queues past Claude Code's default 8 consecutive Stop-hook continuations
COMPACT_PCT = "75"  # T-12650: Claude Code compacts at this percent of the window (docs: env-vars); 1M x 75 = the lead's 750K
COMPACT_WINDOW = "1M"  # T-12650: the window; the env var beats autoCompactWindow (docs: model-config), so both are 1M
ENV = {"CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": STOP_CAP, "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": COMPACT_PCT,
       "CLAUDE_CODE_AUTO_COMPACT_WINDOW": COMPACT_WINDOW,
       # T-15700: one `cd` into a nested worktree used to stay: Claude Code then forbids going back to the checkout, Sampo refuses
       # edits and lead verbs there, and the lead stands still. Tried live 2026-12-30: with it the next command is in the checkout.
       c.SHELL_RETURNS_ENV: "1"}
OUTPUT_STYLE = "sampo:Sampo"  # plugin/output-styles/sampo.md; plugin styles are selected as <plugin>:<name>
OUTPUT_STYLES = (OUTPUT_STYLE, "foreman:Sampo", "foreman:Foreman")  # T-2946, T-2879: ids installs stored before still count
WHY = {"CLAUDE_CODE_STOP_HOOK_BLOCK_CAP": "drive mode: long queues aren't cut at 8 continuations",
       "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "compact before long contexts degrade; Sampo state survives compaction",
       "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "the window; x the percent below is the lead's 750k compact point",
       c.SHELL_RETURNS_ENV: "a step into a worktree can't lock the lead out of its own checkout"}
WINDOW_KEY = "autoCompactWindow"  # T-6125: the lead's compaction window, a settings key (plugin agents set it too)
LEAD_WINDOW = 750000  # T-10931: the lead's chosen 750K compaction point (the user's call, 2026-12-02); a task boundary past it checkpoints (PreCompact) and the compact resumes from sampo next
LEAD_WINDOW_SET = 1000000  # T-12650: the window Sampo writes; x COMPACT_PCT (75) = LEAD_WINDOW, the point Claude Code compacts at
# the values earlier Sampo installs wrote: Sampo's own, so an update raises them (T-6125/T-10931 windows and T-1796 env window;
# T-12650's 750k window at the old 70% compacted at 525k, so its 70 is Sampo's own too)
LEGACY_WINDOWS = {WINDOW_KEY: (120000, 750000), "CLAUDE_CODE_AUTO_COMPACT_WINDOW": ("200k", "750k"),
                  "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": ("70",)}
BEGIN, END = "<!-- foreman:begin -->", "<!-- foreman:end -->"


def _block():
    """T-5297: install-user may run with a selected checkout, including one outside ~/.claude."""
    home, user = c.foreman_home(), os.path.expanduser("~")
    if home.startswith(user + os.sep):
        home = "~" + home[len(user):]
    return (f"{BEGIN}\n# Sampo\nSampo is installed. Operating rules: ~/.claude/rules/{c.RULES_FILE}. "
            f"System map: {home}/MASTER.md.\n{END}\n")


BLOCK = _block()  # compatibility for readers of the default text; plan_install resolves its home at call time
STATUSLINE_KEEP = ("padding", "refreshInterval", "hideVimModeIndicator")


class SetupError(Exception):
    pass


def paths():
    claude = os.path.join(os.path.expanduser("~"), ".claude")
    fh = c.foreman_home()
    return {"settings": os.path.join(claude, "settings.json"), "claude_md": os.path.join(claude, "CLAUDE.md"),
            "rules_link": os.path.join(claude, "rules", c.RULES_FILE),
            "rules_old": os.path.join(claude, "rules", c.RULES_OLD),
            "rules_target": c.rules_path(os.path.join(fh, "plugin")),
            "fm_link": os.path.join(os.path.expanduser("~"), ".local", "bin", "fm"),  # T-0853: fm in any shell
            "fm_target": os.path.join(fh, "plugin", "bin", "fm"),
            "sampo_link": os.path.join(os.path.expanduser("~"), ".local", "bin", "sampo"),  # T-4841: sampo beside fm
            "sampo_target": os.path.join(fh, "plugin", "bin", "sampo"),
            "wrapper": os.path.join(fh, "plugin", "hooks", "statusline"),
            "manifest": os.path.join(c.state_dir(), "install-manifest.json"), "backups": os.path.join(fh, "backups")}


# T-4841: a dangling link is Sampo's when its target is a checkout shaped path: a folder named exactly foreman or sampo
# (a whole component: a user called sampo, or sampo-other, is not one), at most one version folder under it (a checkout's
# own version folder), then plugin/bin/fm or sampo.
_CHECKOUT = re.compile(r"(^|/)(foreman|sampo)(/v?\d[^/]*)?/plugin/bin/(fm|sampo)$")
# T-4867: the plugin cache's shape: <cache>/<marketplace>/<plugin>/<version>/bin/fm, the plugin's files at the version
# level (no plugin/ folder). The marketplace and the plugin were both named foreman before the rename to sampo: either
# name, for either folder; another marketplace's foreman, or another plugin of ours (sampo-ui), is not this one.
_CACHE = re.compile(r"(^|/)plugins/cache/(foreman|sampo)/(foreman|sampo)/[^/]+/bin/(fm|sampo)$")
_OURS = re.compile(_CHECKOUT.pattern + "|" + _CACHE.pattern)


def _replace_link(link, before, target):
    """Keep the original until a replacement is ready. A destination changed during preparation stays put."""
    with tempfile.TemporaryDirectory(dir=os.path.dirname(link), prefix=".sampo-link-") as tmp:
        ready = os.path.join(tmp, "link")
        os.symlink(target, ready)
        if os.readlink(link) != before:
            raise OSError("link changed during repair")
        os.replace(ready, link)


def _moved_bin(link, target):
    """Only a live command through the standard old alias to this very checkout can be shortened."""
    base = os.path.join(os.path.expanduser("~"), ".claude")
    old, new = os.path.join(base, "foreman"), os.path.join(base, "sampo")
    tail = os.path.join("plugin", "bin", os.path.basename(link))
    return (target == os.path.join(new, tail) and os.path.islink(old)
            and os.path.abspath(os.path.join(os.path.dirname(link), os.readlink(link))) == os.path.join(old, tail)
            and os.path.realpath(old) == os.path.realpath(new) and os.path.isfile(target)
            and os.path.realpath(link) == os.path.realpath(target))


def _link_one(link, target, home_target=None):
    """Repair a missing command or a moved alias. Keep foreign links and other working checkouts."""
    try:
        if os.path.islink(link):
            before = os.readlink(link)
            if os.path.exists(link):
                if not _moved_bin(link, home_target or target):
                    return None
                target = home_target or target
            elif not _OURS.search(before):
                return None
            _replace_link(link, before, target)
        elif os.path.lexists(link):
            return None
        else:
            os.makedirs(os.path.dirname(link), exist_ok=True)
            os.symlink(target, link)
    except OSError:  # a race, or a home this user can't write: the doctor says what's missing
        return None
    return link


def ensure_fm_links(link=None, target=None):
    """T-1333, T-4841, T-5297: return only changed command links, for the manifest and PATH notice.
    SessionStart also moves an already installed rules link. A bare plugin install stays unwired."""
    P = paths() if link is None or target is None else None
    session = link is None and target is None
    link = link or P["fm_link"]
    target = target or os.path.join(c.PLUGIN_ROOT, "bin", "fm")
    sampo = os.path.join(os.path.dirname(target), "sampo")
    pairs = [("fm", link, target)]
    if os.path.isfile(sampo):
        pairs.append(("sampo", os.path.join(os.path.dirname(link), "sampo"), sampo))
    changed = [made for name, path, dest in pairs
               if (made := _link_one(path, dest, P[name + "_target"] if session else None))]
    if session and os.path.isfile(P["rules_target"]):
        try:
            _sync_rules(P, install=False)
        except OSError:  # a racing session or a read-only folder must not lose the changed command links
            pass
    return changed


def ensure_fm_link(link=None, target=None):
    """The first link ensure_fm_links made (fm's, else sampo's), or None: the callers that say "linked X"."""
    return next(iter(ensure_fm_links(link, target)), None)


def _load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


@contextlib.contextmanager
def _manifest_lock(P):
    """T-14171: one exclusive lock beside the install manifest, held across each read-modify-write of it: SessionStart's
    record, --record-disabled and install, which used to load, merge and write it with nothing between them."""
    os.makedirs(os.path.dirname(P["manifest"]), exist_ok=True)
    held = c.lock_hold(P["manifest"] + ".lock")
    if held is None:
        raise OSError("the install manifest is locked and can't be written now")
    with held:
        yield


def _read(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:  # T-3506: CRLF stays CRLF, a rewrite touches only our block
            return f.read()
    except FileNotFoundError:
        return None


def _backup(P):
    if os.path.exists(P["settings"]):
        os.makedirs(P["backups"], exist_ok=True)
        shutil.copy2(P["settings"], os.path.join(P["backups"], f"settings.json.{time.strftime('%Y%m%d-%H%M%S')}"))


def _link_state(P, key="rules_link"):
    link = P[key]
    if os.path.islink(link):
        real = os.path.realpath(link)
        if real == os.path.realpath(P["rules_target"]):
            return "ours"
        # T-5048: a checkout without symlink support holds the old-name rules file as a text stub; a link made before the
        # move that reads it is still Sampo's, and setup repoints it at the real file ("stale"). Any other file is foreign.
        stub = os.path.join(os.path.dirname(P["rules_target"]), c.RULES_OLD)
        if os.path.isfile(stub) and not os.path.islink(stub) and real == os.path.realpath(stub):
            return "stale"
        return "foreign"
    return "foreign" if os.path.exists(link) else "absent"


def _our_rules(P):
    return [P[k] for k in ("rules_link", "rules_old") if _link_state(P, k) in ("ours", "stale")]


def _rules_change(P, install):
    """New links use sampo.md. Never take a name occupied by an unrelated file or link."""
    here, old = _link_state(P), _link_state(P, "rules_old")
    if "foreign" in (here, old):
        if install:
            path = P["rules_link" if here == "foreign" else "rules_old"]
            raise SetupError(f"{path} exists and isn't Sampo's symlink; move it aside and re-run")
        return False
    if here == "absent" and old == "absent":
        return install
    return old != "absent" or here != "ours" or os.readlink(P["rules_link"]) != P["rules_target"]


def _sync_rules(P, install):
    if not _rules_change(P, install):
        return
    link, target = P["rules_link"], P["rules_target"]
    if not os.path.lexists(link):
        os.makedirs(os.path.dirname(link), exist_ok=True)
        os.symlink(target, link)
    else:
        before = os.readlink(link)
        if before != target and _link_state(P) in ("ours", "stale"):
            _replace_link(link, before, target)
    # Publish before retiring the legacy alias. If interrupted, a second run finishes the move.
    if _link_state(P) == "ours" and _link_state(P, "rules_old") in ("ours", "stale"):
        os.unlink(P["rules_old"])


# ---------------------------------------------------------------- install

def _model_step(new_s, new_m, actions):
    """T-3742: models.newest keeps `model` an alias and switchModelsOnFlag true; the manifest remembers what was there."""
    from sampo import modelup
    want = modelup.apply_newest(new_s)
    for key, tag in (("model", "model"), ("switchModelsOnFlag", "flag")):
        if want.get(key) != new_s.get(key):
            new_m.setdefault(tag + "_original", {"had": key in new_s, "value": new_s.get(key)})
            new_m[tag + "_set"] = want[key]
            actions.append(f"{key} = {want[key]!r} (was {new_s[key]!r})" if key in new_s else f"{key} = {want[key]!r}")
            new_s[key] = want[key]


def fix_model():
    """Re-apply models.newest to settings.json (and Codex) now; what it did, or ''. Used by `sampo models` and doctor."""
    from sampo import modelup
    P = paths()
    s = _load(P["settings"], None)
    out = []
    if s is not None:
        new_s, new_m, actions = copy.deepcopy(s), _load(P["manifest"], {}), []
        _model_step(new_s, new_m, actions)
        if new_s != s:
            c.write_atomic(P["settings"], json.dumps(new_s, indent=2) + "\n")
            if os.path.exists(P["manifest"]):
                c.write_atomic(P["manifest"], json.dumps(new_m, indent=2) + "\n")
            out += actions
    cx = modelup.codex_newest()
    if cx:
        out.append(f"codex model {cx}")
    return "; ".join(out)


def cc_knows(key, binary=None):
    """T-6125: whether the installed Claude Code knows a settings key: its bundle carries the name. The binary is read in
    chunks (it is large) and no key is written when it is absent or unreadable."""
    path = binary or shutil.which("claude")
    if not path:
        return False
    needle = key.encode()
    try:
        with open(os.path.realpath(path), "rb") as f:
            tail = b""
            while chunk := f.read(1 << 20):
                if needle in tail + chunk:
                    return True
                tail = chunk[-(len(needle) - 1):] if len(needle) > 1 else b""  # a name cut at a chunk's edge still counts
    except OSError:
        return False
    return False


def lead_window(settings, knows):
    """T-6125: {WINDOW_KEY: LEAD_WINDOW_SET} when the installed Claude Code knows the key and the settings have none; an
    earlier install's 120k (Sampo's own value, written by T-6125) is raised whether or not this Claude Code knows the
    key. Any other value the user set is never replaced. An exact 120k is indistinguishable from the earlier install's,
    so a user who set it by hand is raised too (accepted, residual: uninstall drops the key, it does not restore 120k).
    A key this Claude Code does not know is never added fresh."""
    if WINDOW_KEY in settings:
        return {WINDOW_KEY: LEAD_WINDOW_SET} if settings[WINDOW_KEY] in LEGACY_WINDOWS[WINDOW_KEY] else {}
    return {WINDOW_KEY: LEAD_WINDOW_SET} if knows else {}


def plan_install(P):
    s = _load(P["settings"], None)
    m = _load(P["manifest"], {})
    settings_created = s is None
    s = {} if s is None else s
    new_s, new_m, actions = copy.deepcopy(s), copy.deepcopy(m), []
    new_m.setdefault("settings_created", settings_created)

    sl = new_s.get("statusLine") or {}
    if sl.get("command") != P["wrapper"]:
        new_m.setdefault("statusLine_original", sl or None)
        new_s["statusLine"] = dict({k: sl[k] for k in STATUSLINE_KEEP if k in sl}, type="command", command=P["wrapper"])
        actions.append(f"statusLine → {P['wrapper']} (original saved; it still renders above the Sampo line)")
    new_m.setdefault("statusline_hud", True)

    perms_existed = "permissions" in new_s
    perms = new_s.setdefault("permissions", {})
    new_m.setdefault("permissions_created", not perms_existed)
    new_m.setdefault("defaultMode_original", perms.get("defaultMode"))
    deny_existed = "deny" in perms
    deny = perms.setdefault("deny", [])
    new_m.setdefault("deny_created", not deny_existed)
    stale = [r for r in new_m.get("deny_added", []) if r not in DENY_RULES]  # T-3704: a rule we no longer install
    if stale:
        deny[:] = [r for r in deny if r not in stale]
        new_m["deny_added"] = [r for r in new_m["deny_added"] if r not in stale]
        actions.append(f"permissions.deny -= {len(stale)} retired Sampo rules")
    added = [r for r in DENY_RULES if r not in deny]
    if added:
        deny.extend(added)
        new_m["deny_added"] = list(dict.fromkeys(new_m.get("deny_added", []) + added))
        actions.append(f"permissions.deny += {len(added)} catastrophic-command rules")
    elif not deny_existed:
        perms.pop("deny")

    env_existed = "env" in new_s
    env = new_s.setdefault("env", {})
    new_m.setdefault("env_created", not env_existed)
    for k, v in ENV.items():
        if k not in env or (k in LEGACY_WINDOWS and env[k] in LEGACY_WINDOWS[k]):  # an earlier install's 200k is raised
            env[k] = v
            new_m.setdefault("env_added", {})[k] = v
            actions.append(f"env.{k}={v} ({WHY[k]})")
    if not env and not env_existed:
        new_s.pop("env")
    win = lead_window(new_s, cc_knows(WINDOW_KEY))  # T-6125: a key this Claude Code doesn't know is never written
    if win:
        new_s.update(win)
        new_m.setdefault("window_added", {}).update(win)
        actions.append(f"{WINDOW_KEY}={LEAD_WINDOW_SET} (the lead compacts at {LEAD_WINDOW_SET * int(COMPACT_PCT) // 100}: "
                       "a task boundary past it checkpoints and resumes)")
    wt = new_s.get("worktree") if isinstance(new_s.get("worktree"), dict) else None
    if not (wt or {}).get("baseRef"):  # T-0803: builder lanes start from the branch being worked, not origin's default
        new_m.setdefault("worktree_created", wt is None)
        new_s["worktree"] = dict(wt or {}, baseRef="head")
        new_m["worktree_baseRef_set"] = True
        actions.append("worktree.baseRef = head (builder lanes start from your current branch, not the remote's)")
    _model_step(new_s, new_m, actions)
    if new_m.get("outputStyle_set"):  # T-1279: older installs chose the style; the rules carry the format now
        new_m.pop("outputStyle_set")
        if new_s.get("outputStyle") in OUTPUT_STYLES:  # a style the user changed to since is left alone
            new_s.pop("outputStyle")
            actions.append("outputStyle removed (the reply format now comes from the rules; saves Claude Code's per-turn style reminder)")

    md = _read(P["claude_md"])
    new_md = md
    if md is not None and BEGIN in md and END in md.split(BEGIN, 1)[1]:
        # T-3506: our own block, in any older wording ('# Foreman' included), is rewritten to the current text; only the
        # span from the begin marker to the end marker changes, every other byte of the file stays
        new_md = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _: _block().rstrip("\n"), md, count=1, flags=re.S)
        if new_md != md:
            actions.append("~/.claude/CLAUDE.md: Sampo block rewritten to the current text (nothing outside it touched)")
    elif md is None or BEGIN not in md:
        sep = "" if not md or md.endswith("\n") else "\n"
        new_md = (md or "") + sep + _block()
        new_m["claude_md_block"] = True
        new_m["claude_md_sep"] = sep
        new_m.setdefault("claude_md_created", md is None)
        actions.append("~/.claude/CLAUDE.md += Sampo block (between foreman:begin/end markers)")

    link = _rules_change(P, install=True)
    if link:
        new_m["rules_symlink"] = P["rules_link"]
        actions.append(f"{P['rules_link']} → {P['rules_target']} (symlink)")
    for what, (lk, tg) in _new_links(P):
        on_path = os.path.dirname(lk) in os.environ.get("PATH", "").split(os.pathsep)
        actions.append(f"{lk} → {tg} ({what} in any shell"
                       + ("" if on_path else "; add ~/.local/bin to your PATH to use it outside Claude Code") + ")")
    return s, new_s, m, new_m, md, new_md, link, actions


def _new_links(P):
    """T-0853, T-4841: [(command, (link, target))] still to make: fm's, and sampo's when this Sampo has a bin/sampo.
    Someone else's fm or sampo stays where it is."""
    out = [("fm", (P["fm_link"], P["fm_target"]))]
    if os.path.isfile(P["sampo_target"]):
        out.append(("sampo", (P["sampo_link"], P["sampo_target"])))
    return [(what, pair) for what, pair in out if not os.path.lexists(pair[0])
            or (os.path.islink(pair[0]) and _moved_bin(*pair))]


def wired(m):
    """T-4867: Sampo is wired into ~/.claude when the manifest holds more than the links SessionStart recorded: those
    links alone are no install-user (doctor and uninstall both read it so)."""
    return m is not None and set(m) != {"fm_links"}


def record_links(made):
    """T-4867: the links SessionStart made, each with the target it points at, into the install manifest. Uninstall then
    takes them away whatever their target's shape (a fork's checkout, not only the plugin cache). Nothing when none made;
    a link gone again before this reads it (removed by hand, or a caller that only names paths) is left out, not raised."""
    links = {lk: os.readlink(lk) for lk in made or () if os.path.islink(lk)}
    if not links:
        return
    P = paths()
    with _manifest_lock(P):
        m = _load(P["manifest"], {})
        m["fm_links"] = {**(m.get("fm_links") or {}), **links}
        c.write_atomic(P["manifest"], json.dumps(m, indent=2, sort_keys=True) + "\n")


def backfill_links():
    """T-14171: once the links this Sampo owns (_our_links) that the manifest doesn't record yet, with their current targets:
    an install from before record_links existed left them out, and uninstall takes away only what is recorded or ours by
    shape. A missing manifest is nothing to backfill; a manifest already holding them is left as it is."""
    P = paths()
    if not os.path.exists(P["manifest"]):
        return
    with _manifest_lock(P):
        m = _load(P["manifest"], {})
        recorded = m.get("fm_links") if isinstance(m.get("fm_links"), dict) else {}
        missing = {lk: os.readlink(lk) for lk in _our_links(P, m) if recorded.get(lk) != os.readlink(lk)}
        if missing:
            m["fm_links"] = {**recorded, **missing}
            c.write_atomic(P["manifest"], json.dumps(m, indent=2, sort_keys=True) + "\n")


def _our_links(P, m=None):
    """The links uninstall takes away, fm's and sampo's own paths only, each while it is still ours: pointing at this
    Sampo's own file (a checkout), at this plugin's cache (any version, dangling or not: a plugin update removes the old
    one, T-4867), or at the target record_links saved for it and not re-pointed since."""
    recorded = (m or {}).get("fm_links")
    recorded = recorded if isinstance(recorded, dict) else {}
    out = []
    for lk, tg in ((P["fm_link"], P["fm_target"]), (P["sampo_link"], P["sampo_target"])):
        if not os.path.islink(lk):
            continue
        pointed = os.readlink(lk)
        if os.path.realpath(lk) == os.path.realpath(tg) or _CACHE.search(pointed) or recorded.get(lk) == pointed:
            out.append(lk)
    return out


def cmd_install(args):
    P = paths()
    if getattr(args, "record_disabled", None):
        with _manifest_lock(P):
            m = _load(P["manifest"], {})
            m["plugins_disabled"] = list(dict.fromkeys(m.get("plugins_disabled", []) + args.record_disabled))
            c.write_atomic(P["manifest"], json.dumps(m, indent=2, sort_keys=True) + "\n")
        print("Recorded disabled plugins: " + ", ".join(m["plugins_disabled"]))
        return
    try:
        s, new_s, m, new_m, md, new_md, link, actions = plan_install(P)
    except SetupError as e:
        raise _usage(str(e))
    if not args.dry_run:  # T-3727: a crash must not leave empty git objects in Sampo's own repo
        from sampo import py
        py.ensure_fsync(c.foreman_home())
    if not actions:
        print("Sampo is already wired into ~/.claude; nothing to do.")
        return
    if args.dry_run:
        print("Would change:\n  - " + "\n  - ".join(actions))
        return
    _backup(P)
    os.makedirs(os.path.dirname(P["settings"]), exist_ok=True)
    if new_s != s or new_m.get("settings_created"):
        c.write_atomic(P["settings"], json.dumps(new_s, indent=2) + "\n")
    if new_md != md:
        c.write_atomic(P["claude_md"], new_md)
    if link:
        _sync_rules(P, install=True)
    made = [(name, pair) for name, pair in _new_links(P) if _link_one(*pair)]
    # T-4964: the links install made go in the manifest with their targets, as record_links does for SessionStart's,
    # so uninstall and _our_links can take them away later (a plain install left them unrecorded).
    if made:
        new_m["fm_links"] = {**(new_m.get("fm_links") or {}), **dict(pair for _what, pair in made)}
    new_m.setdefault("installed", c.now())
    with _manifest_lock(P):  # T-14171: merge what another writer recorded since plan_install read the manifest
        cur = _load(P["manifest"], {})
        if cur.get("fm_links"):
            new_m["fm_links"] = {**cur["fm_links"], **(new_m.get("fm_links") or {})}
        if cur.get("plugins_disabled"):
            new_m["plugins_disabled"] = list(dict.fromkeys(cur["plugins_disabled"] + new_m.get("plugins_disabled", [])))
        c.write_atomic(P["manifest"], json.dumps(new_m, indent=2, sort_keys=True) + "\n")
    print("Wired Sampo into ~/.claude:\n  - " + "\n  - ".join(actions) +
          f"\nBackup of settings.json in {P['backups']}. Undo with: fm uninstall-user")


# ---------------------------------------------------------------- uninstall

def _compact_cmd():
    return os.path.join(c.PLUGIN_ROOT, "hooks", "compact")  # the running plugin's copy, wherever it lives


COMPACT_TOOLS = "Bash|Grep|mcp__.*"  # T-6945: the results the hook shortens


def _compact_mode(h):
    """"on", "shadow" (T-0963) or None for one hook entry of settings.json."""
    cmd = h.get("command") if isinstance(h, dict) else None
    # T-14961: on is written quoted like shadow; an unquoted on entry (written before) still counts as on
    return "on" if cmd in (shlex.quote(_compact_cmd()), _compact_cmd()) else \
        "shadow" if cmd == shlex.quote(_compact_cmd()) + " --shadow" else None


def _shadow_total():
    """T-0963: what shadow mode's records add up to, by command family."""
    fams, potential = {}, {}
    env = os.environ.get("SAMPO_STATE") or os.environ.get("FOREMAN_STATE")  # T-14961: the hook's own state rule
    state = os.path.abspath(os.path.expanduser(env)) if env else c.state_dir()
    for r in c.tail_jsonl(os.path.join(state, "outputs", "shadow.jsonl"), 100000):
        if not isinstance(r, dict):
            continue
        cls, saved = r.get("shrinker"), r.get("candidate_chars")
        if cls in ("log", "json") and type(saved) is int and 0 < saved <= 2_000_000:
            potential[cls] = potential.get(cls, 0) + saved
        n = r.get("saved_chars") if isinstance(r.get("saved_chars"), int) else 0
        fams[str(r.get("cmd_family"))] = fams.get(str(r.get("cmd_family")), 0) + n
    top = sorted(fams.items(), key=lambda kv: -kv[1])[:3]
    return (f"would have cut {sum(fams.values()):,} characters so far" +
            (" — " + ", ".join(f"{k} {v:,}" for k, v in top) if top else "")
            + "".join(f"\n{k} could save {v:,} characters" for k, v in sorted(potential.items())))


def _without_compact(settings):
    """settings without Sampo's compact-output hook (and any hooks objects it leaves empty); True when it was there."""
    hooks = settings.get("hooks") if isinstance(settings.get("hooks"), dict) else {}
    groups = hooks.get("PostToolUse") or []
    keep = [g for g in groups if not any(_compact_mode(h) for h in (g.get("hooks") or []))]
    if len(keep) == len(groups):
        return False
    if keep:
        hooks["PostToolUse"] = keep
    else:
        hooks.pop("PostToolUse", None)
    if not hooks:
        settings.pop("hooks", None)
    return True


def cmd_compact_output(args):
    """fm compact-output [on|off] (T-0783): a PostToolUse hook in ~/.claude/settings.json that hands big Bash, Grep and MCP outputs
    to the model as head, failure lines and tail with the full text in a file. Off is no hook at all (no cost)."""
    P = paths()
    s = _load(P["settings"], {})
    mode, tools = next(((m, g.get("matcher")) for g in ((s.get("hooks") or {}).get("PostToolUse") or [])
                        for h in (g.get("hooks") or []) for m in [_compact_mode(h)] if m), ("off", None))
    old = mode == "on" and tools != COMPACT_TOOLS  # T-6945: turned on when it was a hook for Bash only
    if args.state in (None, "status"):
        print(f"compact output: {mode}" + {
            "on": " (new sessions shorten Bash outputs over 6,000 characters"
                  + (": sampo compact-output on adds Grep and MCP)" if old else ", Grep and MCP results over 12,000)"),
            "shadow": " (outputs pass untouched; " + _shadow_total() + ")",
            "off": " (fm compact-output on to shorten big outputs, shadow to measure first)"}[mode])
        if mode == "on" and c.session_id():
            from sampo import outfetch
            for line in outfetch.status():
                print(line)
        return 0
    if args.state == mode and not old:
        print(f"compact output: already {args.state}")
        return 0
    _backup(P)
    _without_compact(s)  # one mode at a time
    if args.state != "off":
        cmd = shlex.quote(_compact_cmd()) if args.state == "on" else shlex.quote(_compact_cmd()) + " --shadow"
        s.setdefault("hooks", {}).setdefault("PostToolUse", []).append(
            {"matcher": COMPACT_TOOLS if args.state == "on" else "Bash", "hooks": [{"type": "command", "command": cmd, "timeout": 10}]})
    c.write_atomic(P["settings"], json.dumps(s, indent=2) + "\n")
    print(f"compact output: {args.state} in {P['settings']} (backup in {P['backups']}); new sessions pick it up")
    return 0


def _undo_links(P, m, dry_run):
    """T-4867: with no install-user there are no settings to undo, but the links are ours: fm's and sampo's into the
    plugin cache, or the target SessionStart recorded. The manifest that names them goes too."""
    links = _our_links(P, m) + _our_rules(P)
    gone = [f"{lk} removed" for lk in links] + (["manifest removed"] if m is not None else [])
    if not gone:
        print("No Sampo install manifest; nothing to undo.")
        return
    if dry_run:
        print("Would change:\n  - " + "\n  - ".join(gone))
        return
    for lk in links:
        os.unlink(lk)
    if m is not None:
        os.remove(P["manifest"])
    print("Removed Sampo's links (no install-user to undo):\n  - " + "\n  - ".join(gone))


def cmd_uninstall(args):
    from sampo import sentinel, serve
    if args.dry_run:
        watchers = sentinel.service_units()
        if watchers:
            print("Would stop and remove sentinel watcher units: " + ", ".join(map(sentinel.service_name, watchers)))
        units = list(serve.units(ask_systemd=True))
        if units:
            print("Would stop and remove fm serve units (their Remote Control sessions end): " + ", ".join(units))
        runs = list(serve.run_units(ask_systemd=True))
        if runs:
            print("Would stop and remove fm run --service units (their queues stop): " + ", ".join(serve.run_unit_name(s) for s in runs))
        from sampo.factory import serve as fserve
        funits = list(fserve.factory_units(ask_systemd=True))
        if funits:
            print("Would stop and remove the Factory hub and agent units (the agent stops reporting): " + ", ".join(funits))
    else:  # fm serve and fm run units live outside the manifest: found by their marker
        for line in sentinel.stop_all():  # watchers otherwise outlive uninstall and may restart the runner
            print(line)
        runs = serve.run_units(ask_systemd=True)  # run units (fm run --service) too: enabled, so they outlive this
        for line in serve._remove_run_units(runs):  # first: a failure in stop_all below must not leave them enabled
            print(line)
        from sampo.factory import serve as fserve  # T-12236: `sampo factory install`'s hub and agent units, found by their mark
        funits = fserve.factory_units(ask_systemd=True)
        for line in fserve.remove_factory_units(funits):
            print(line)
        for note in fserve.restore_live_page():  # the live page that factory install retired comes back (T-12236 review)
            print(note)
        for line in serve.stop_all(ask_systemd=True):
            print(line)
    P = paths()
    m = _load(P["manifest"], None)
    if not wired(m):  # T-4867: no install-user ran (none, or only the links SessionStart recorded)
        return _undo_links(P, m, args.dry_run)
    # added by `fm plugins install` / `add-marketplace` after the user's yes; plugins go before their marketplaces
    removals = [("plugin", "plugins_installed", pid, ["uninstall", pid, "--scope", "user"])
                for pid in m.get("plugins_installed") or []] + \
               [("marketplace", "marketplaces_added", mk, ["marketplace", "remove", mk])
                for mk in m.get("marketplaces_added") or []]
    kept = {}  # what couldn't be removed stays in the manifest, so a later uninstall-user retries it
    for what, key, name, cmd in removals:
        if args.dry_run:
            print(f"Would remove {what} {name}")
            continue
        try:
            r = subprocess.run(["claude", "plugin", *cmd], capture_output=True, text=True, timeout=300)
            err = "" if r.returncode == 0 else (r.stderr or r.stdout).strip()[:200] or f"exit {r.returncode}"
        except (OSError, subprocess.TimeoutExpired) as e:
            err = str(e)
        if err:
            kept.setdefault(key, []).append(name)
        print(f"Could not remove {what} {name}: {err}" if err else f"Removed {what} {name}")
    s = _load(P["settings"], {})
    new_s, actions = copy.deepcopy(s), []
    if (new_s.get("statusLine") or {}).get("command") == P["wrapper"]:
        if m.get("statusLine_original"):
            new_s["statusLine"] = m["statusLine_original"]
        else:
            new_s.pop("statusLine")
        actions.append("statusLine restored")
    perms = new_s.get("permissions")
    if isinstance(perms, dict):
        if "deny" in perms:
            ours = set(m.get("deny_added", []))
            perms["deny"] = [r for r in perms["deny"] if r not in ours]
            if not perms["deny"] and m.get("deny_created"):
                perms.pop("deny")
            actions.append("deny rules removed")
        if "defaultMode_original" in m:
            if m["defaultMode_original"] is None:
                perms.pop("defaultMode", None)
            else:
                perms["defaultMode"] = m["defaultMode_original"]
            was = m["defaultMode_original"]
            actions.append(f"permissions.defaultMode = {was}" if was is not None
                           else "permissions.defaultMode unset (as before)")  # T-0851: not "= None"
        if not perms and m.get("permissions_created"):
            new_s.pop("permissions")
    env = new_s.get("env")
    if isinstance(env, dict):
        for k, v in (m.get("env_added") or {}).items():
            if env.get(k) == v:
                env.pop(k)
        if not env and m.get("env_created"):
            new_s.pop("env")
    for k, v in (m.get("window_added") or {}).items():  # T-6125: the lead's window, only while it is still ours
        if new_s.get(k) == v:
            new_s.pop(k)
    wt = new_s.get("worktree")
    if m.get("worktree_baseRef_set") and isinstance(wt, dict) and wt.get("baseRef") == "head":
        wt.pop("baseRef")
        if not wt and m.get("worktree_created"):
            new_s.pop("worktree")
        actions.append("worktree.baseRef removed")
    for key, tag in (("model", "model"), ("switchModelsOnFlag", "flag")):  # T-3742: only what is still ours
        was = m.get(tag + "_original")
        if was and new_s.get(key) == m.get(tag + "_set"):
            if was.get("had"):
                new_s[key] = was.get("value")
            else:
                new_s.pop(key, None)
            actions.append(f"{key} restored")
    if m.get("outputStyle_set") and new_s.get("outputStyle") in OUTPUT_STYLES:
        new_s.pop("outputStyle")
        actions.append("outputStyle removed")
    if _without_compact(new_s):  # T-0783: fm compact-output on's hook goes with the rest
        actions.append("compact-output hook removed")
    for k in ("enabledPlugins", "extraKnownMarketplaces"):  # emptied by `claude plugin uninstall`/`marketplace remove`
        if new_s.get(k) == {}:
            new_s.pop(k)
    md = _read(P["claude_md"])
    new_md = md
    if md is not None and BEGIN in md:
        new_md = re.sub(re.escape(m.get("claude_md_sep", "")) + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "", md,
                        count=1, flags=re.S)
        actions.append("CLAUDE.md block removed")
    if args.dry_run:
        print("Would change:\n  - " + "\n  - ".join(actions + [f"{lk} removed" for lk in _our_rules(P)]
                                                    + [f"{lk} removed" for lk in _our_links(P, m)] + ["manifest removed"]))
        return
    _backup(P)
    if not new_s:  # T-0851: nothing left; `claude plugin install` may have made it as {} before the wiring ran
        if os.path.exists(P["settings"]):
            os.remove(P["settings"])
    elif new_s != s:
        c.write_atomic(P["settings"], json.dumps(new_s, indent=2) + "\n")
    if new_md != md:
        if not new_md and m.get("claude_md_created"):
            os.remove(P["claude_md"])
        else:
            c.write_atomic(P["claude_md"], new_md)
    for rule in _our_rules(P):
        os.unlink(rule)
        actions.append(f"rules symlink removed: {rule}")
        try:
            os.rmdir(os.path.dirname(P["rules_link"]))  # T-0851: only when empty
        except OSError:
            pass
    for lk in _our_links(P, m):  # T-0853, T-4841, T-4867: ours only
        os.unlink(lk)
        actions.append(f"{lk} removed")
    with _manifest_lock(P):  # T-14171: the final write takes the same lock as install's read-modify-write
        if kept:
            c.write_atomic(P["manifest"], json.dumps(kept, indent=2) + "\n")
            actions.append("manifest kept for what couldn't be removed: fm uninstall-user retries it, "
                           "fm plugins forget ID leaves one in place")
        else:
            os.remove(P["manifest"])
    print("Removed Sampo's wiring from ~/.claude:\n  - " + "\n  - ".join(actions))


def _usage(msg):
    from sampo import cli
    return cli.UsageError(msg)
