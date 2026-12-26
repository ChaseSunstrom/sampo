"""T-3742: models stay newest and best, by default (models.newest, on).

Settings side: ~/.claude/settings.json's `model` stays an alias ('best' unless `sampo models pin` names another), which
Claude Code re-resolves each session from its own served catalogue, so a new release is adopted with no Sampo release;
`switchModelsOnFlag` is true so Claude Code's one-time refusal-fallback question can't stall an unattended run. Codex
gets the same rule from its own model cache.

Session side: Claude Code's refusal fallback moves a session to a lower model for the rest of the session. The
PostModelSwitch hook (source auto) or the transcript's model_refusal_fallback entry records it; the band and pane show
it with the way back; and after the refusal's own turn the session is sent its pinned model or original family alias (tmux, when its prompt is
empty) or an SDK set_model request (headless). One repeat refusal ends the attempts. The user's choices live in
models.json (`newest`, `pin`, `pin_codex`); per-session records in state/models/<session>.json. An API error (T-12984):
a 403 suspension switches that session, and only that session, to its fallback model (or the family below the suspended
one); a usage limit marks the account out for the next start, a credit error for a day; the way back is never sent into
either, and models.json is never written by an error."""
import json
import os
import re
import time

from sampo import accounts, core as c

WAY_BACK = "/model best"
SUSPENDED_RE = re.compile(r'model:?\s+"?([\w.:/\[\]-]+)"?\s+is suspended for this organization', re.I)  # T-12984: quoted or bare
CREDIT_RE = re.compile(r"credit balance is too low|insufficient (?:credits?|balance)|out of credits", re.I)
FAMILY = {"haiku": 1, "sonnet": 2, "opus": 3, "fable": 4}
PENDING_S = 120  # our own /model best is allowed past Claude Code's cache-miss confirm for this long
RECENT_S = 12 * 3600  # a downgrade older than this is no longer shown
KEEP_S = 30 * 86400
SCAN_BYTES = 256 * 1024  # a long turn's transcript growth is read from its end, never whole
API_KINDS = ("suspended", "limit", "credit")  # T-12984: the API errors the way back is not sent into
UNKNOWN = ("unknown", None, "")  # the transcript cannot say what its last turn was: no path, unreadable, or cut
CREDIT_S = 24 * 3600  # a missing credit balance is no reset time: the account stays out a day, not the five-hour guess
LOG_MAX = 256 * 1024  # state/logs/modelup.log is kept near this size: its older half goes when it grows past it
LONG_BYTES = 8 * 1024 * 1024  # a last assistant entry bigger than SCAN_BYTES is read whole up to this tail, no more
_NONE = object()  # _last_assistant: no whole assistant entry in the text
_WIN = {}  # the one transcript window a Stop reads, shared by its refusal scan and its API-error read (_window)


# ---------------------------------------------------------------- the user's setting

def _cfg_path():
    return os.path.join(c.foreman_home(), "models.json")


def _cfg(*, session=False):
    try:
        with open(_cfg_path(), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError):
        pass
    # Never infer permission for a switch from an unreadable preference.
    return {"newest": False} if session else {}


def config_lock():
    return c.lock(os.path.join(c.state_dir(), "models", "config"), timeout=5)


def _put(key, value):
    from sampo import models
    with config_lock():
        path, d = models._settings()
        if os.path.islink(path):
            raise models.ModelError("cannot update a linked models.json")
        if value is None:
            d.pop(key, None)
        else:
            d[key] = value
        c.write_atomic(path, json.dumps(d, indent=2, allow_nan=False) + "\n", mode=0o600)


def newest_on():
    return _cfg().get("newest") is not False


def pinned(codex=False):
    v = _cfg().get("pin_codex" if codex else "pin")
    return v if isinstance(v, str) and v.strip() else None


def set_newest(on):
    _put("newest", None if on else False)


def set_pin(name, codex=False):
    _put("pin_codex" if codex else "pin", name or None)


# ---------------------------------------------------------------- the alias

_FULL = re.compile(r"claude-(fable|opus|sonnet|haiku)-\d[\w.-]*?(\[1m\])?")


_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}(?:\[1m\])?")


def model_name_ok(name):
    """T-13706: one model name, the only shape a session may be sent or a record may keep: no space, no control or shell
    text, so a name that reaches a pane (/model NAME) or an SDK inbox is one word."""
    return isinstance(name, str) and _NAME.fullmatch(name) is not None


def target_model(cur, pin=None):
    """The `model` setting newest-and-best wants: a pin wins; none or a stale alias is 'best'; a full id is its alias;
    anything else (sonnet, haiku, opus[1m], opusplan, a cloud ARN) is a deliberate choice and stays."""
    if pin:
        return pin
    if not cur:
        return "best"
    if not isinstance(cur, str):
        return cur
    low = cur.strip().lower()
    if low in ("best", "opus", "default", "inherit"):
        return "best"
    m = _FULL.fullmatch(low)
    if m:
        fam, one = m.groups()
        return f"{fam}[1m]" if one else "best" if fam in ("fable", "opus") else fam
    return cur


def way_back(down, pin):
    """Only a single model name may reach a session. Never turn arbitrary transcript text into a command."""
    if pin is not None and (not isinstance(pin, str) or not pin):
        return None
    choice = target_model(down.get("from"), pin)
    if pin is None and choice not in ("best", "opus", "fable", "sonnet", "haiku", "opus[1m]", "sonnet[1m]",
                                      "fable[1m]", "haiku[1m]"):
        return None
    if model_name_ok(choice):
        return choice
    return None


def apply_newest(settings):
    """A copy of settings with the alias and the flag set; unchanged (a copy) when models.newest is off."""
    out = dict(settings)
    if not newest_on():
        return out
    out["model"] = target_model(out.get("model"), pinned())
    out["switchModelsOnFlag"] = True
    return out


def model_rank(model):
    """(family, version) for ordering Claude models; None for anything else."""
    low = str(model or "").lower()
    m = re.search(r"(fable|opus|sonnet|haiku)(.*)", low)
    if not m:
        return None
    nums = [int(n) for n in re.findall(r"\d+", m.group(2)) if len(n) <= 2][:2]  # a date suffix is no version
    return FAMILY[m.group(1)], tuple(nums)


def codex_newest(codex_dir=None):
    """Codex when present: its config.toml's top-level model moves to the top listed model of its own family in Codex's
    cache (gpt-5-mini to gpt-6-mini, never to gpt-6), unless pinned or off. T-3741: this runs at every Stop, so a model
    chosen by hand is a choice, as in target_model; only one gone from the cache, family and all, moves to the top model.
    'old -> new' when changed, else None. The cache format is as Codex 0.x writes it; anything odd changes nothing."""
    d = codex_dir or os.environ.get("CODEX_HOME") or os.path.join(os.path.expanduser("~"), ".codex")
    cfg = os.path.join(d, "config.toml")
    if not newest_on() or pinned(codex=True) or not os.path.isfile(cfg):
        return None
    try:
        with open(os.path.join(d, "models_cache.json"), encoding="utf-8") as f:
            known = [r for r in json.load(f)["models"] if isinstance(r, dict) and isinstance(r.get("slug"), str) and r["slug"]]
        rows = [r for r in known if r.get("visibility", "list") == "list" and isinstance(r.get("priority"), (int, float))]
        with open(cfg, encoding="utf-8") as f:
            text = f.read()
    except (OSError, ValueError, KeyError, TypeError):
        return None
    head = re.search(r"(?m)^\[", text)
    top = text[:head.start()] if head else text  # a `model =` inside a [table] is not the top-level one
    m = re.search(r'(?m)^model\s*=\s*"([^"]*)"', top)
    if not m:
        return None
    cur = m.group(1)
    version = lambda slug: [int(n) for n in re.findall(r"\d+", slug) if len(n) <= 3]  # noqa: E731
    family = lambda slug: [w for w in re.split(r"[\d.:/_-]+", slug.lower()) if w]  # noqa: E731
    pool = [r for r in rows if family(r["slug"]) == family(cur) and version(r["slug"]) >= version(cur)]
    if not pool and not any(r["slug"] == cur for r in known):
        pool = rows
    best = min(pool, key=lambda r: r["priority"])["slug"] if pool else cur
    if best == cur or not re.fullmatch(r"[\w.:/-]+", best):
        return None
    c.write_atomic(cfg, text[:m.start(1)] + best + text[m.end(1):])
    return f"{m.group(1)} -> {best}"


# ---------------------------------------------------------------- the verb

def _recent_calls(now):
    """One hour across the two retained note_call logs. Destinations and callers are separate dimensions."""
    from collections import Counter
    from sampo import models
    path = os.environ.get(models.CALLS_ENV) or os.path.join(models.state_dir(), models.CALLS)
    since, until = c.iso(now - 3600), c.iso(now)
    backends, commands, seen = Counter(), Counter(), set()
    partial = False

    def label(word):
        return word if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,31}", word) and c.redact(word) == word else "other"

    for name in (path, path + ".1"):
        try:
            with open(name, "rb") as f:
                st = os.fstat(f.fileno())
                key = st.st_dev, st.st_ino
                if key in seen:  # rotated during the read
                    partial = True
                    continue
                seen.add(key)
                c._seek_since(f, since.encode())
                while f.tell() < st.st_size:
                    raw = f.readline(st.st_size - f.tell())
                    try:
                        row = json.loads(raw)
                    except (ValueError, RecursionError):
                        partial = True
                        continue
                    if not isinstance(row, dict) or not isinstance(row.get("ts"), str):
                        partial = True
                        continue
                    if not since < row["ts"] <= until or not c.parse_ts(row["ts"]):
                        continue
                    if row.get("where") not in ("local", "remote"):
                        partial = True
                        continue
                    dest = label(str(row.get("to") or ""))
                    if row["where"] == "local":
                        dest = "loopback"
                    elif dest == "loopback":
                        dest = "remote-loopback"
                    backends[dest] += 1
                    commands[label(str(row.get("from") or "").partition(" ")[0])] += 1
        except FileNotFoundError:
            pass
        except OSError:
            partial = True

    def top(counts):
        pairs = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        return [f"{k} {n}" for k, n in pairs[:5]] + ([f"others {sum(n for _, n in pairs[5:])}"] if len(pairs) > 5 else [])

    if not seen:
        return "unavailable"
    total = sum(backends.values())
    loopback = backends.pop("loopback", 0)
    parts = top(backends) + [f"loopback {loopback}"]
    origins = " by command " + ", ".join(top(commands)) if commands else ""
    return f"{total} ({', '.join(parts)}){origins}" + (" (partial)" if partial else "")


def _advance_shadow(st, events):
    """Keep only the totals and the day of the latest real build. Never keep the event payload."""
    from sampo import shadow
    changed = False
    for event in events:
        changed = True
        row = event.get("data")
        ran = shadow.ran(row)
        if ran is None:
            st["bad"] = st.get("bad", 0) + 1
            continue
        if not ran:
            st["missed"] = st.get("missed", 0) + 1
            continue
        st["ran"] = st.get("ran", 0) + 1
        stamp = event.get("ts")
        if c.parse_ts(stamp):
            st["last"] = max(st.get("last", ""), stamp[:10])
        if type(row.get("tests_pass")) is bool and type(row.get("claude_pass")) is bool:
            for grade in shadow.rollup([row]).values():
                st["graded"] = st.get("graded", 0) + grade["n"]
                st["matched"] = st.get("matched", 0) + grade["matched"]
    return changed


def _shadow_gauge():
    p = c.find_project(os.getcwd())
    if p is None:
        return "unavailable"
    st = c.ledger_totals(p, "shadow-totals.json", ["local_build_parity"], _advance_shadow)
    line = (f"{st.get('ran', 0)} ran, {st.get('missed', 0)} not run, "
            f"{st.get('matched', 0)} matched of {st.get('graded', 0)} graded")
    if st.get("last"):
        line += f", last ran {st['last']}"
    if st.get("bad"):
        line += f", {st['bad']} invalid"
    return line


def local_gauge(now=None):
    """T-14527: no model probes. The call log is machine-wide and the shadow ledger is the current project's."""
    calls = _recent_calls(time.time() if now is None else now)
    try:
        builds = _shadow_gauge()
    except (OSError, ValueError, c.LockTimeout):
        builds = "unavailable"
    return f"  calls last hour {calls} | project shadow builds {builds}"


def role_backends():
    """T-14500. Supported routes, independent of this machine's settings and availability.
    Keep each Claude command constructor and child_cmd call visible to test_claude_only_sites."""
    from sampo import session, smith
    claude = ("claude",)
    local = ("claude", "local")
    entries = (
        ("audit", ("auditrun._argv",), ("claude", "codex", "local"),
         "Local review excludes the adversary lens. Codex requires an eligible review."),
        ("bench-turn", ("bench._turn",), claude, "Claude replay arm"),
        ("critic", ("critic._argv",), claude, "UI design review"),
        ("ideas", ("ideas.ask",), local, "Use --model local for local routing."),
        ("prompt-child", ("ideas.child_cmd", "ideas.run_child"), claude, "Shared Claude prompt helper"),
        ("tower-session", ("kalevala.session_argv",), claude, "Tower steps without a job"),
        ("fix", ("lanepilot.headless_argv",), local, "roles.fix supports a single scoped Python edit in an ordinary round. "
         "Stopped builder recovery starts with the same Claude command (T-6393), Claude only."),
        ("judge", ("lanepilot.judge_declines",), local, "roles.judge is advisory on declined findings. Claude adjudicates."),
        ("andon", ("lanepilot._andon_read",), claude, "Reads a builder's question once its builder is gone, and picks a default only from the note's own options"),
        ("api-fallback", ("models._cli_fallback",), claude, "Optional CLI fallback for an Anthropic profile"),
        ("node-agent", ("workers.agent_argv",), claude, "sampo workers agent: one headless run on a node the owner opened to agents"),
        ("research", ("research._child",), claude, "Research questions"),
        ("run-worker", ("serve._claude_cmd",), ("claude", "smith"), "Use --runner for a Smith worker."),
        ("run-plan", ("serve._haiku_plan", "serve.plan_worker_argv"), local,
         "Loopback profiles use run-plan and optionally run-plan-strong."),
        ("session", ("session.argv",), session.AGENTS, "Session adapters"),
        ("smith-plan", ("smith.<module>.plan",), tuple(smith.PLANNERS), "Built-in CLI planning templates"),
        ("smith-work", ("smith.<module>.work",), tuple(smith.WORKERS), "Built-in CLI work templates"),
        ("working-set", ("workset._haiku",), local, "Working-set profile or automatic local selection"),
    )
    return [dict(role=role, sites=sites, backends=backends, claude_only=backends == claude, detail=detail)
            for role, sites, backends, detail in entries]


def cmd_roles(args):
    from sampo import cli
    rows = role_backends()
    lines = ["Supported role backends with a Claude CLI path. Availability and approvals are checked separately."]
    for row in rows:
        backends = ", ".join(row["backends"])
        lines.append(f"{row['role']:16} {backends:24} {row['detail']}")
    return cli.out(args, {"roles": rows}, "\n".join(lines))


def cmd_models(args):
    """sampo models [status | newest on|off | pin NAME|off [--codex] | local off|on | default [haiku|route]]: the setting,
    and the settings.json it keeps; local off keeps every model served on this machine unused (T-5504). default (T-6101)
    is the project's model rule: haiku (the default) or route, the history route's pick. parity [uplift ROLE KIND NAME]
    (T-6201) is Haiku and local output against the Opus/Sonnet lanes, role by role, from the ledger; uplift logs one."""
    from sampo import models
    from sampo import setup
    w = list(args.words or [])
    if w[:1] == ["tag"]:
        from sampo import modelcard
        raise SystemExit(modelcard.cmd_tag(w[1:] + (["--cards", args.cards] if getattr(args, "cards", None) else [])))
    if w[:1] == ["default"] and w[1:] in ([], ["haiku"], ["route"]):
        p = c.find_project(os.getcwd())
        if p is None:
            print("sampo models default: no project here (run it in a repo)", file=__import__("sys").stderr)
            raise SystemExit(2)
        if w[1:]:
            c.update_meta(p, models_default=w[1])
        print(f"models.default: {c.models_default(p)} (haiku: every builder, reviewer and spawn runs on haiku, sonnet or opus "
              "only by escalation or an art/UI purpose; route: the history route's pick and its probes)")
        return
    if w[:1] == ["parity"] and (len(w) == 1 or (w[1] == "uplift" and len(w) == 5)):  # T-6201: Haiku and local vs Opus/Sonnet
        from sampo import cli
        p = c.find_project(os.getcwd())
        if p is None:
            print("sampo models parity: no project here (run it in a repo)", file=__import__("sys").stderr)
            raise SystemExit(2)
        if len(w) == 5:  # parity uplift ROLE KIND NAME: the one uplift of a role, measured on its next lanes
            role, kind, name = w[2], w[3], w[4]
            if role not in models.PARITY_ROLES or kind not in ("card", "scaffold", "check", "brief"):
                print(f"sampo models parity uplift: ROLE is one of {', '.join(models.PARITY_ROLES)}; KIND card | scaffold | "
                      "check | brief", file=__import__("sys").stderr)
                raise SystemExit(2)
            rec = {"role": role, "kind": kind, "name": c.redact(name)[:120]}
            c.log_event(p, "parity_uplift", data=rec)
            cli.out(args, {"uplift": rec}, f"uplift logged: {role} {kind} {rec['name']}; its next {models.UPLIFT_LANES} lanes "
                    "measure it (sampo models parity)")
            return
        t = models.parity(p)
        cli.out(args, t, models.parity_text(t))
        return
    if w[:1] == ["local"] and w[1:] in ([], ["on"], ["off"]):  # T-5504: models served on this machine, kept off for good
        flag = models.local_flag()
        if w[1:] == ["off"]:
            os.makedirs(os.path.dirname(flag), exist_ok=True)
            with open(flag, "w", encoding="utf-8") as f:
                f.write(f"off since {time.strftime('%Y-%m-%d %H:%M')} (sampo models local on lifts it)\n")
        elif w[1:] == ["on"] and os.path.exists(flag):
            os.remove(flag)
        print(f"local models here: {'off' if os.path.exists(flag) else 'on'} (Ollama, LM Studio and every loopback "
              "profile; remote own boxes stay)")
        return
    if w[:1] == ["local-first"] and w[1:] in (["on"], ["off"]):  # T-13900: local-first builds and reviews, no restart
        flag = models.local_first_flag()
        if w[1] == "off":
            os.makedirs(os.path.dirname(flag), exist_ok=True)
            with open(flag, "w", encoding="utf-8") as f:
                f.write(f"off since {time.strftime('%Y-%m-%d %H:%M')} (sampo models local-first on lifts it)\n")
        elif os.path.exists(flag):
            os.remove(flag)
        print(f"local-first: {'off' if models.local_first_off() else 'on'} (the next S brief goes to "
              f"{'Claude' if models.local_first_off() else 'the local model when it qualifies'})")
        return
    if w[:1] == ["newest"] and w[1:2] in (["on"], ["off"]):
        set_newest(w[1] == "on")
    elif w[:1] == ["pin"] and len(w) == 2:
        set_pin(None if w[1] == "off" else w[1], codex=args.codex)
    elif w and w != ["status"]:  # T-3612's typo list: 'models list' meant the local profiles; exit 2 as argparse does
        print(f"sampo models: no {w[0]!r} here (status | newest on|off | pin NAME|off [--codex] | local off|on | local-first off|on | tag [NAME FILE] | parity); did you mean "
              "code models (the local model profiles)?", file=__import__("sys").stderr)
        raise SystemExit(2)
    if w and w != ["status"]:
        changed = setup.fix_model()
        if changed:
            print(changed)
    s = setup._load(setup.paths()["settings"], None) or {}
    print(f"models.newest: {'on' if newest_on() else 'off'}; pin: {pinned() or 'none'}"
          f"; codex pin: {pinned(codex=True) or 'none'}; settings.json model: {s.get('model', 'unset')}, "
          f"switchModelsOnFlag: {s.get('switchModelsOnFlag', 'unset')}; local models here: "
          f"{'off' if os.path.exists(models.local_flag()) else 'on'}")
    if not w or w == ["status"]:
        print(local_gauge())
    for r in downgraded():
        print(f"  {summary(r, None)}")


# ---------------------------------------------------------------- a session's downgrade

def _dir():
    return os.path.join(c.state_dir(), "models")


def _file(sid):
    return os.path.join(_dir(), re.sub(r"[^\w.-]", "_", str(sid))[:80] + ".json")


def _load(sid):
    try:
        with open(_file(sid), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(sid, st):
    c.write_atomic(_file(sid), json.dumps(st))


def _prune():
    try:
        for n in os.listdir(_dir()):
            p = os.path.join(_dir(), n)
            if n.endswith(".json") and os.path.isfile(p) and time.time() - os.path.getmtime(p) > KEEP_S:
                os.remove(p)
    except OSError:
        pass


def _down(st, frm, to, source):
    if st.get("restores"):  # it was switched back once and refused again: no ping-pong
        st["gave_up"] = True
    st["down"] = {"from": frm, "to": to, "source": source, "ts": time.time(), "stops": 0, "compacted": False,
                  "sent": None}


def on_switch(pl):
    """PostModelSwitch: a refusal fallback (source auto, to a lower model) is recorded; a switch up, or one the user
    made, clears the record."""
    sid = pl.get("session_id")
    if not sid:
        return None
    to, frm, src = str(pl.get("to_model") or ""), str(pl.get("from_model") or ""), pl.get("source")
    rt, rf = model_rank(to), model_rank(frm)
    with c.lock(_dir(), timeout=5):
        st = _load(sid)
        if src == "auto" and rt and rf and rt < rf:
            if not (model_name_ok(to) and model_name_ok(frm)):  # T-13706: a name with a space or shell text is no fallback
                _note(sid, f"fallback ignored: model name not one word ({c.fit(c.plain(to), 40)!r})")
                return None
            if (st.get("down") or {}).get("to") != to:  # T-12984: a repeated record of the same fallback keeps its stops and sent
                _down(st, frm, to, "auto")
            _prune()
        elif st.get("down"):
            was = model_rank(st["down"].get("from"))
            if src in ("command", "picker", "sdk") or (rt and was and rt >= was):
                st["down"] = None
        _save(sid, st)
    return None


def on_compact(pl):
    sid = pl.get("session_id")
    if sid and os.path.exists(_file(sid)):
        with c.lock(_dir(), timeout=5):
            st = _load(sid)
            if st.get("down"):
                st["down"]["compacted"] = True
                _save(sid, st)
    return None


def pre_switch(pl):
    """Only the requested return model can skip the prompt-cache-miss confirmation."""
    st = _load(pl.get("session_id")) if pl.get("session_id") else {}
    down = st.get("down") or {}
    sent, choice, to = down.get("sent"), down.get("return_model"), pl.get("to_model")
    if not choice or not to or pl.get("source") not in ("command", "sdk"):
        return None
    if to != choice and not (to == down.get("from") and target_model(to) == choice):
        return None
    if sent and 0 <= time.time() - sent < PENDING_S:
        return {"hookSpecificOutput": {"hookEventName": "PreModelSwitch", "permissionDecision": "allow",
                                       "permissionDecisionReason": "Sampo is switching the session back up"}}
    return None


def _window(path):
    """The transcript's last SCAN_BYTES, read once per Stop: the refusal scan and the API-error read share it (the one
    cached window is keyed by path, size and mtime). Returns (size, base, data, cut): data starts at file offset base,
    and cut means the window began inside a line, so that partial first line is dropped, never parsed."""
    st0 = os.stat(path)
    key = (os.path.abspath(path), st0.st_size, st0.st_mtime_ns)
    hit = _WIN.get("last")
    if hit and hit[0] == key:
        return hit[1]
    start = max(0, st0.st_size - SCAN_BYTES - 1)  # one byte before the window tells whether it starts on a line
    with open(path, "rb") as f:
        f.seek(start)
        raw = f.read()
    base, data, cut = start, raw, False
    if start > 0:
        if raw[:1] == b"\n":
            base, data = start + 1, raw[1:]
        else:
            cut = True
            i = raw.find(b"\n")
            base, data = (start + i + 1, raw[i + 1:]) if i >= 0 else (start + len(raw), b"")
    win = (st0.st_size, base, data, cut)
    _WIN["last"] = (key, win)
    return win


def _scan(sid, st, path):
    """The transcript's growth since the last Stop: a model_refusal_fallback entry the session still sits on."""
    try:
        size, base, data, _cut = _window(path)
    except OSError:
        return
    off = st.get("tr_off", 0) if st.get("tr_off", 0) <= size else 0
    st["tr_off"] = size
    if size <= off:
        return
    chunk = data[max(0, off - base):]
    if b"model_refusal_fallback" not in chunk:
        return
    fb, after = None, None
    for ln in chunk.splitlines():
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        if e.get("subtype") == "model_refusal_fallback":
            fb, after = e, None
        elif fb and e.get("type") == "assistant" and isinstance(e.get("message"), dict):
            after = e["message"].get("model") or after
    if not fb or (after and after != fb.get("fallbackModel")):
        return
    to, frm = str(fb.get("fallbackModel") or ""), str(fb.get("originalModel") or "")
    if (st.get("down") or {}).get("to") == to or not (model_rank(to) and model_rank(frm)):
        return
    if not (model_name_ok(to) and model_name_ok(frm)):  # T-13706: a transcript's name reaches a session only as one word
        return
    _down(st, frm, to, "transcript")


def _send(sid, model="best"):
    """Request a switch and return the channel used, or None when none is ready."""
    if not model_name_ok(model):  # T-13706: neither the pane nor the SDK inbox gets anything but one model name
        return None
    if c.headless():  # a host that runs the SDK registers an inbox here and forwards each line to Claude Code's stdin
        inbox = os.path.join(_dir(), "sdk", re.sub(r"[^\w.-]", "_", str(sid))[:80] + ".jsonl")
        if not os.path.isfile(inbox):
            return None
        req = {"type": "control_request", "request_id": f"sampo-{int(time.time())}",
               "request": {"subtype": "set_model", "model": model}}
        with open(inbox, "a", encoding="utf-8") as f:
            f.write(json.dumps(req) + "\n")
        return "sdk"
    try:
        with open(os.path.join(c.state_dir(), "sessions", re.sub(r"[^\w.-]", "_", str(sid)) + ".json"), encoding="utf-8") as f:
            snap = json.load(f)
        pane = snap.get("tmux_pane")
    except (OSError, ValueError, AttributeError):
        return None
    from sampo import tmuxpane  # T-5794: the live Claude Code's idle screen, as the keeper checks it, not a bare prompt glyph
    if not tmuxpane.valid(pane) or not tmuxpane.ready(pane, snap)[0] or not tmuxpane.send(pane, f"/model {model}"):
        return None
    return "tmux"


def _one_line(text):
    """T-13706: text with each control character (a newline included) as a space, so it stays on its own log line."""
    return re.sub(r"[\x00-\x1f\x7f]", " ", str(text))


def _note(sid, msg):
    """A Stop whose switch or way back was not sent, named in state/logs/modelup.log so the cause shows (T-12984). The log
    keeps its newest half once it grows past LOG_MAX, so a Stop loop cannot fill the disk."""
    try:
        d = os.path.join(c.state_dir(), "logs")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "modelup.log")
        if os.path.isfile(p) and os.path.getsize(p) > LOG_MAX:
            with open(p, "rb") as f:
                f.seek(-(LOG_MAX // 2), 2)
                tail = f.read()
            tail = tail.split(b"\n", 1)[1] if b"\n" in tail else b""  # the first line may be cut: dropped
            c.write_atomic(p, tail.decode("utf-8", "replace"))
        with open(p, "a", encoding="utf-8") as f:  # T-13706: one line per note: control characters become spaces
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {_one_line(str(sid)[:80])} {_one_line(msg)}\n")
    except OSError:
        pass


def transcript_api_error(path):
    """T-12984 step 2: the API error the transcript's last assistant turn ended on, as ("suspended", model, text),
    ("limit", None, text) or ("credit", None, text); None when that turn was a normal reply, and UNKNOWN when the
    transcript cannot say (no path, unreadable, or a window cut before any whole assistant entry). Only the last
    assistant entry counts, from the shared window (SCAN_BYTES). A limit or credit line counts only on an API-error
    entry (isApiErrorMessage, or the synthetic model), so a reply that quotes the words is not an error."""
    if not path:
        return UNKNOWN
    try:
        _size, _base, data, cut = _window(path)
    except OSError:
        return UNKNOWN
    got = _last_assistant(data)
    if got is _NONE and cut:  # T-12984: a last entry longer than the window is read whole, from a longer tail
        try:
            data, cut = _tail(path, LONG_BYTES)
        except OSError:
            return UNKNOWN
        got = _last_assistant(data)
    if got is _NONE:
        return UNKNOWN if cut else None  # no whole assistant entry at all: not an older error either
    return got


def _last_assistant(data):
    """The decision on the last whole assistant entry of `data`: an error tuple, None for a normal reply, or _NONE when
    the text holds no whole assistant entry. The first parseable assistant entry from the end decides."""
    for ln in reversed(data.splitlines()):
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        msg = e.get("message") if isinstance(e, dict) else None
        if not isinstance(e, dict) or e.get("type") != "assistant" or not isinstance(msg, dict):
            continue
        body = msg.get("content")
        if isinstance(body, str):
            text = body
        else:
            text = " ".join(str(b.get("text") or "") for b in (body if isinstance(body, list) else []) if isinstance(b, dict))
        if not (e.get("isApiErrorMessage") is True or msg.get("model") == "<synthetic>"):
            return None  # a reply that quotes an error is not one: the API-error marker gates every kind
        m = SUSPENDED_RE.search(text)
        if m:
            return ("suspended", m.group(1), text)
        if accounts.USAGE_LIMIT.search(text):
            return ("limit", None, text)
        if CREDIT_RE.search(text):
            return ("credit", None, text)
        return None
    return _NONE


def _tail(path, nbytes):
    """The transcript's last `nbytes` as bytes, the way _window gives them, and whether it began inside a line (that
    first line is dropped)."""
    size = os.path.getsize(path)
    start = max(0, size - nbytes)
    with open(path, "rb") as f:
        f.seek(start)
        raw = f.read()
    if start > 0:
        raw = raw.split(b"\n", 1)[1] if b"\n" in raw else b""
    return raw, start > 0


def error_kind(sid, path):
    """The API-error kind the session's last turn ended on ("suspended", "limit" or "credit"), None when it was a normal
    reply. When the transcript cannot say, the recorded kind stands. The drive path (hooks._drive_push, through
    drive_blocked) reads it so it does not re-prompt into the same error (T-12984 step 2)."""
    err = transcript_api_error(path)
    if err is None:
        return None
    if err[0] == "unknown":
        rec = _load(sid).get("error")
        return rec.get("kind") if isinstance(rec, dict) else None
    return err[0]


def drive_blocked(sid, path):
    """True when the drive must push nothing into this Stop's last turn: a limit or a credit error (the account is out and
    the same account would fail again), or a suspension whose switch to a working model has not been sent. The Stop
    hook's drive can run before modelup.after_stop records the Stop, so the transcript decides (error_kind)."""
    if not sid and path and path.endswith(".jsonl"):  # a payload without session_id still names <sid>.jsonl
        sid = os.path.basename(path)[:-len(".jsonl")]
    kind = error_kind(sid, path) if sid else None
    if kind is None:
        return False
    if kind == "suspended":
        return not (_load(sid).get("error") or {}).get("sent")
    if kind in API_KINDS:  # T-14059: a limit or credit error holds the drive only until its recorded reset has passed
        home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
        return not accounts.reset_passed(home, time.time())
    return False


def _lower(model):
    """The family one step below a model, as an alias: a fable's opus, an opus's sonnet, a sonnet's haiku; None below
    haiku and for a name this module does not know."""
    rank = model_rank(model)
    return {4: "opus", 3: "sonnet", 2: "haiku"}.get(rank[0]) if rank else None


def _record_error(sid, st, err, on=True):
    """T-12984 step 2: the last turn is an API error, so the way back is not sent into it. A suspended model switches this
    session, and only this one, to the fallback it was moved to (else the family below it); after_stop sends the switch.
    A usage limit marks the account out; a credit error marks it out for a day. With newest off no model moves, but the
    error is still recorded and an account still marked out. Acted on once per error; a clean turn clears the record; an
    unknown read keeps it. models.json is never written here: a suspension is one session's, not the machine's."""
    prev = st.get("error") or {}
    if err and err[0] == "unknown":
        return  # the transcript cannot say what its last turn was: the recorded error stands
    if not err:
        st.pop("error", None)
        return
    kind, model, text = err
    if prev.get("kind") == kind and prev.get("text") == text[:300]:
        return  # the same error again: acted on once, so its did and ts stay as first recorded
    to = None
    if kind == "suspended":
        d = st.get("down") or {}
        to = (d.get("to") if model == d.get("from") else None) or _lower(model)
        if not on:
            to = None
            did = "models.newest is off: nothing switched"
        elif to is None:
            did = f"no model below {model}: nothing switched"
        else:
            did = f"switched to {to}"
            if d.get("to") != to:
                _down(st, model, to, "error")  # the way back to best follows the turn, as after a refusal
            elif st.get("restores"):
                st["gave_up"] = True  # refused again after a way back: the attempts end, as after a refusal
                did += "; refused again after a way back, so Sampo stops trying"
        _note(sid, f"{model} is suspended for this organization: {did}")
    else:
        home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
        until = time.time() + CREDIT_S if kind == "credit" else None  # no reset time is printed for a credit error
        nxt = accounts.fail_over_dir(home, until=until)
        did = f"marked out; the next start uses {nxt['name']}" if nxt else "no second account to move to"
        _note(sid, f"{kind} on this account: {did}")
    st["error"] = {"kind": kind, "text": text[:300], "did": did, "ts": time.time(), "to": to, "sent": None}


def after_stop(pl):
    """Stop: an API error as the last turn is recorded first (T-12984 step 2): a suspended model's session is switched to
    its fallback, and the switch is sent at this Stop, or at the next one while the error stands. Then, at the first Stop
    after a refusal (its own turn is over), the session is switched back, once, unless it was refused again after an
    earlier switch back or the last turn was an API error. Newest off: the error is recorded, no model moves."""
    try:  # T-3741: Codex follows its newest model at every Stop, before any early return (codex_newest reads the setting)
        moved = codex_newest()
        if moved:
            _note(pl.get("session_id") or "-", f"codex model {moved}")
    except (OSError, ValueError):
        pass  # an unreadable Codex config never breaks the Stop hook
    path = pl.get("transcript_path")
    sid = pl.get("session_id")
    if not sid and path and path.endswith(".jsonl"):  # T-12984: a payload without session_id still names <sid>.jsonl
        sid = os.path.basename(path)[:-len(".jsonl")]
    if not sid:
        _note("-", "stop without session_id and without a transcript: way back not counted")
        return None
    if not os.path.exists(_file(sid)) and not (path and os.path.isfile(path)):
        return None
    policy = _cfg(session=True)
    on = policy.get("newest", True) is True
    channel = None
    with c.lock(_dir(), timeout=5):
        st = _load(sid)
        if path and on:
            _scan(sid, st, path)
        err = transcript_api_error(path) if path else UNKNOWN
        _record_error(sid, st, err, on)
        rec = st.get("error") or {}
        if on and rec.get("kind") == "suspended" and rec.get("to") and not rec.get("sent"):
            if _send(sid, rec["to"]):
                rec["sent"] = time.time()
                st["error"] = rec
            else:  # T-12984: the channel is named in the log; the next Stop tries again while the error stands
                _note(sid, f"switch to {rec['to']} not sent: no channel to the session right now")
        d = st.get("down")
        if d and on:
            d["stops"] = d.get("stops", 0) + 1
            if rec.get("kind") not in API_KINDS and not st.get("gave_up") and not d.get("sent"):
                choice = way_back(d, policy.get("pin"))
                if choice:
                    channel = _send(sid) if choice == "best" else _send(sid, choice)
                if channel:
                    d.update(sent=time.time(), return_model=choice)
                    st["restores"] = st.get("restores", 0) + 1
                elif not choice:
                    _note(sid, "way back not sent: check the model name or pin")
                else:  # T-12984: a Stop that sends nothing names why (no SDK inbox, or the tmux pane is not ready)
                    _note(sid, "way back not sent: no channel to the session right now (no SDK inbox, or tmux pane not ready)")
        _save(sid, st)
    if channel and pl.get("cwd"):
        try:
            project = c.find_project(pl["cwd"])
            if project:
                c.log_event(project, "model_back", session=sid, data={"channel": channel})
        except OSError:
            _note(sid, "switch sent but its project event could not be recorded")
    return None


DAILY = "model-daily.json"  # T-5293: the day of the last refresh, one file under the Sampo home (one per machine)


def daily(p, now=None):
    """T-5293: the once-a-day refresh of settings.json and Codex to models.newest (setup.fix_model), one stamp per machine
    however many projects tick. Run from the hourly timer's tick only. A change is logged as model_repin in p's ledger.
    Newest off changes nothing. Returns what changed, or ''."""
    if not newest_on():
        return ""
    now = time.time() if now is None else now
    day = time.strftime("%Y-%m-%d", time.localtime(now))
    path = os.path.join(c.state_dir(), DAILY)
    try:
        with open(path, encoding="utf-8") as f:
            if json.load(f).get("day") == day:
                return ""
    except (OSError, ValueError, AttributeError):
        pass
    from sampo import setup
    what = setup.fix_model()
    c.write_atomic(path, json.dumps({"day": day}) + "\n")
    if what:
        c.log_event(p, "model_repin", data={"what": c.fit(c.plain(what), 300)})
    return what


def downgraded():
    """Sessions sitting on a lower model after a fallback, and sessions whose last turn was an API error (T-12984):
    what the band and `sampo models status` show, each with its way back. An error-only row has from and to None."""
    out = []
    pin = _cfg(session=True).get("pin")
    folder = _dir()  # T-13806: once: per file it was a state_dir() walk of the fallbacks (5,497 files, 56 s a profile)
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return out
    now = time.time()
    for n in names:
        if not n.endswith(".json"):
            continue
        path = os.path.join(folder, n)
        try:  # T-13806: a file not written in RECENT_S holds no recent down or error (each is stamped when written)
            if now - os.path.getmtime(path) >= RECENT_S:
                continue
            with open(path, encoding="utf-8") as f:
                st = json.load(f)
            d = st.get("down")
            e = st.get("error")
        except (OSError, ValueError, AttributeError):
            continue
        down = isinstance(d, dict) and now - d.get("ts", 0) < RECENT_S
        err = isinstance(e, dict) and now - e.get("ts", 0) < RECENT_S
        if not down and not err:
            continue
        if down:
            choice = d.get("return_model") if d.get("sent") else way_back(d, pin)
            way = f"/model {choice}" if choice else "check the model name or pin"
            if st.get("gave_up"):
                way += " or /clear switches back; refused again, so Sampo stopped trying"
            elif d.get("sent"):
                way = f"{way} sent; {way} if it didn't land" if choice else f"{WAY_BACK} sent"
        else:  # T-12984: the wording names what the way back waits for, by kind of error
            tail = {"limit": " after the limit resets", "credit": " after credit is added"}.get(e.get("kind"),
                                                                                              " once it works again")
            choice = way_back({}, pin)
            way = (f"/model {choice}" if choice else "check the model name or pin") + tail
        out.append({"sid": n[:-5], "from": d.get("from") if down else None, "to": d.get("to") if down else None,
                    "source": d.get("source") if down else None,
                    "ts": (d if down else e).get("ts"), "sent": bool(down and d.get("sent")),
                    "gave_up": bool(st.get("gave_up")), "way_back": way,
                    "error": e.get("kind") if err else None, "did": e.get("did") if err else None})
    return out


def summary(r, sid_len=8):
    """One line for a downgraded row: the drop, the API error the session ended on and what was done about it, the way back."""
    head = f"session {r['sid'][:sid_len]}"
    if r.get("from"):
        why = "suspended model" if r.get("source") == "error" else "refusal fallback"  # T-12984: an error's own switch
        head += f" dropped {r['from']} -> {r['to']} ({why})"
    if r.get("error"):
        head += f" ({r['error']}: {r['did']})"
    return f"{head}; {r['way_back']}"
