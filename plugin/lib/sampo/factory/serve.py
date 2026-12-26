"""`sampo factory serve` and `sampo factory org list` (T-10519): the Factory hub on one port, its state under one data
folder. The container's entrypoint runs serve; a restart on the same folder keeps every org.

Refusals, before anything listens (fail closed), exit code 2:
  - a non-loopback bind unless security.serve_reasons passes (T-12196): a trusted_proxy setting, and a review record
    whose Code id matches the serve path. A tls setting alone is refused: the hub serves plain HTTP. A loopback bind with a
    trusted_proxy or another machine's Host name set is held to the record too (security.exposed);
  - a port outside 0-65535, or an address the OS will not bind;
  - a config.json in the data folder that is not a JSON object, or whose audit_keep_days is not a whole number from 1.
The audit chain is pruned by that setting (default 90 days, the newest 1000 rows always kept) at start and daily, and so are
the event log and the tables that machines and members grow (retention_loop).
While serving, a client whose address is neither loopback nor the config's trusted_proxy has its connection closed
(api.Server.verify_request), so trusted_proxy means what the Dockerfile says for a non-loopback bind.

Requests are authenticated by authn.authenticate, which is T-10506's authz with the hub's sessions (T-11199). The
hub serves the web page and its API (web.py); the first sign-in token comes from `sampo factory token new`.

Data folder: --data, else $SAMPO_FACTORY_DATA, else $XDG_STATE_HOME/sampo-factory, else ~/.local/state/sampo-factory. Its files: factory.db (the store) and
config.json (optional). Stdlib only."""
import contextlib
import getpass
import http.client
import ipaddress
import json
import os
import re
import shlex
import shutil
import signal
import sqlite3
import stat
import sys
import threading
import time
import urllib.error
import urllib.parse
from sampo import core as c
from sampo import serve as sserve
from sampo.factory import agent, api, authn, collab, commits, orders, orgs, providers, security, usage, web
from sampo.factory import config as org_config
from sampo.factory import store as st

DB_NAME = "factory.db"
CONFIG_NAME = "config.json"
MODULES = [orgs, org_config, providers, usage, web, collab, orders, commits]  # the hub's route modules, in order (api.MODULES holds only orgs: api cannot import web)
HUB_UNIT = "sampo-factory-hub.service"  # `sampo factory install` (T-12236): the hub's user unit
AGENT_UNIT = "sampo-factory-agent.service"  # this machine's agent's user unit
LIVE_UNIT = "sampo-live.service"  # the live page's user service: install stops and disables it once the hub holds the report
HUB_URL = re.compile(r"https?://[\w.\-:\[\]/~]+")  # no '@' (no user:password in a unit), space, control character, quote or %
HUB_URL_FILE = "factory-hub.url"  # the URL `sampo factory install` recorded in the state folder; `sampo watch --web` reads it
LIVE_RETIRED_FILE = "factory-live.retired"  # install's marker: line 1 the live page mode, then the files install wrote (_write_marker)
LIVE_MODES = ("enable", "start", "none")  # uninstall's live page step: enable --now (it was enabled), start (it only ran), none
RUN_ENV = ("FOREMAN_HOME", "FOREMAN_STATE", "XDG_STATE_HOME", "SAMPO_FACTORY_DATA")  # copied into the units when set


class FactoryError(Exception):
    """A refusal the verb reports on stderr; the message is the whole reason."""


def _host_list(value):
    """The config's allowed_hosts as a list of text: a string is one name; anything else that is not a list is none."""
    if isinstance(value, str):
        return [value]
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else None


def _merge_hosts(config, extra):
    """The config's allowed_hosts plus the `--allow-host` names, in that order, as one list; None when neither names a
    host (the hub then keeps its own default)."""
    listed = _host_list(config.get("allowed_hosts"))
    if listed is None and not extra:
        return None
    return list(listed or []) + [h for h in (extra or []) if h not in (listed or [])]


def open_store(path):
    """st.Store(path), or a FactoryError naming the file when it is not a usable SQLite store (a text file, a locked or
    unreadable one): the verbs report it and exit 2, never a traceback (T-12771). Every verb opens the store through here, so
    each has its folder checked (data_folder)."""
    data_folder(os.path.dirname(os.path.abspath(path)))
    try:
        return st.Store(path)
    except (sqlite3.Error, OSError) as e:
        raise FactoryError("the Factory store %s cannot be opened: %s" % (path, e)) from None


def data_folder(data):
    """Make the data folder, this user's alone (0700), or make an existing one so. It is the Factory's own: whoever can write
    to it can put a store of theirs in the hub's place. Refused: one that belongs to another account (which could do that
    whatever its mode), and a first start in one that is open to others and already holds what is not the Factory's: closing
    it would take that from them, and leaving it open would not be private."""
    try:
        os.makedirs(data, mode=0o700, exist_ok=True)
        info, held = os.stat(data), set(os.listdir(data))
    except OSError as e:
        raise FactoryError("the data folder %s cannot be used: %s. Give another folder with --data, or have this one made for this "
                           "account (as root: install -d -m 700 -o %d %s)" % (data, e, os.geteuid(), shlex.quote(data))) from None
    if info.st_uid != os.geteuid():
        raise FactoryError("the data folder %s belongs to another account (uid %d): run this as that account, or give another folder "
                           "with --data. If all that it holds is your own, give it to this account: chown -R %d %s"
                           % (data, info.st_uid, os.geteuid(), shlex.quote(data)))
    if info.st_mode & 0o077:
        other = [] if DB_NAME in held else sorted(held - {CONFIG_NAME, "keys"})
        if other:
            raise FactoryError("the data folder %s is open to other accounts and holds more than the Factory's files (%s): make it "
                               "private (chmod 700) or give another one with --data" % (data, ", ".join(other[:3])))
        try:
            os.chmod(data, 0o700)
        except OSError as e:
            raise FactoryError("the data folder %s cannot be made private: %s. Give another folder with --data" % (data, e)) from None
        print("the data folder %s was open to other accounts: it is this account's alone now (0700)" % data, file=sys.stderr)


def default_data():
    """The state folder when --data is not given: $SAMPO_FACTORY_DATA, else under $XDG_STATE_HOME, else under
    ~/.local/state (the database is state, not user data)."""
    env = c.env_get("SAMPO_FACTORY_DATA")  # T-12766: core.mirror_env moved a SAMPO_X the user set to FOREMAN_X
    if env:
        return env
    state = os.environ.get("XDG_STATE_HOME")
    if state:
        return os.path.join(state, "sampo-factory")
    return os.path.join(os.path.expanduser("~"), ".local", "state", "sampo-factory")


def load_config(data):
    """config.json in the data folder: {} when absent, the parsed object otherwise. A non-object is refused."""
    path = os.path.join(data, CONFIG_NAME)
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            config = json.load(f)
    except (OSError, ValueError) as e:
        raise FactoryError("the factory config %s cannot be read: %s" % (path, e))
    if not isinstance(config, dict):
        raise FactoryError("the factory config %s must be a JSON object" % path)
    return config


RETENTION_PAUSE = 24 * 3600  # the audit chain is pruned at start and then this often


def retention_days(config):
    """The audit retention in days: config.json's audit_keep_days (a whole number from 1), else the store's default."""
    days = config.get("audit_keep_days", st.AUDIT_KEEP_DAYS)
    if not isinstance(days, int) or isinstance(days, bool) or days < 1:
        raise FactoryError("audit_keep_days in the factory config must be a whole number of days, 1 or more")
    return days


def retention_loop(store, days, stop, pause=RETENTION_PAUSE):
    """Prune the audit chain and the event log now, then every `pause` seconds until `stop` is set (T-11171). A prune that
    fails is printed and tried again next time: the hub serves on. The audit chain keeps `days`; the event log keeps
    st.EVENT_KEEP_DAYS, and never fewer than its newest EVENT_KEEP_MIN rows (the operator pass's MEDIUM). The other tables that
    machines and members grow keep an age and a number of rows per org (st.prune_rows). A break in the audit chains is printed
    each time: nothing else looks for one on its own."""
    while True:
        try:
            removed = store.prune_audit(keep_days=days)
            if removed:
                print("sampo factory: audit retention cut %d rows older than %d days" % (removed, days), flush=True)
            whole, at = store.verify_chain()
            if not whole:
                print("sampo factory: the audit record was changed from outside: row %d does not follow from the rows before it" % at,
                      file=sys.stderr, flush=True)
            cut = store.prune_events()
            if cut:
                print("sampo factory: event retention cut %d events older than %d days" % (cut, st.EVENT_KEEP_DAYS),
                      flush=True)
            for table, rows in sorted(store.prune_rows().items()):
                print("sampo factory: retention cut %d rows of %s" % (rows, table), flush=True)
        except Exception as e:  # a locked or full store is the next round's: nothing here may end the hub
            print("sampo factory: audit retention failed (%s); trying again later" % e, file=sys.stderr, flush=True)
        if stop.wait(pause):
            return


def run_serve(host, port, data=None, out=None, allow_hosts=None):
    """Serve until SIGTERM or SIGINT, then close the store and return 0. A refusal raises FactoryError before anything
    listens. out is the stdout stream (sys.stdout by default). allow_hosts: Host names to answer to besides the
    config's allowed_hosts (`--allow-host`, which `sampo factory install --hub URL` passes for the URL's name)."""
    out = out or sys.stdout
    data = data or default_data()
    if not 0 <= port <= 65535:
        raise FactoryError("the port %s is outside 0-65535" % port)
    data_folder(data)  # before its config is read: another account's folder says what that account wants
    config = load_config(data)
    # fail closed: a hub that others can reach, by its bind or through a proxy on this machine, needs every check (T-12196)
    reasons = security.serve_reasons((host, port), config, allow_hosts=allow_hosts)
    if not reasons and security.exposed((host, port), config, allow_hosts):
        try:
            security.pin_imports()  # T-11325: what it imports from here on is what was reviewed
        except (OSError, ValueError) as e:
            reasons = [str(e)]
    if reasons:
        way_out = "use 127.0.0.1 or ::1 to serve locally" if not security.binds_loopback((host, port)) else \
            "a trusted_proxy, allowed_hosts or --allow-host setting says a proxy on this machine brings others here: without it the " \
            "hub serves this machine alone"
        raise FactoryError("refused to bind %s:%s: %s; %s" % (host, port, "; ".join(reasons), way_out))
    days = retention_days(config)
    store = open_store(os.path.join(data, DB_NAME))
    server = None
    retention_stop = threading.Event()
    try:
        try:
            server = api.make_server(store, authn.authenticate, modules=MODULES, host=host, port=port,
                                     trusted_proxy=config.get("trusted_proxy"), root=data,
                                     allowed_hosts=_merge_hosts(config, allow_hosts))
        except (OSError, OverflowError) as e:
            raise FactoryError("cannot listen on %s:%s: %s" % (host, port, e))
        real_port = server.server_address[1]

        def stop(signum, frame):
            # shutdown() waits for the serve loop to end, which runs in this thread: it must not run here
            threading.Thread(target=server.shutdown, daemon=True).start()

        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        print("sampo factory: listening on http://%s:%d (data %s)" % (host, real_port, data), file=out, flush=True)
        print("sampo factory: open http://%s:%d/ and sign in with a token; no token yet? run: sampo factory token new "
              "--org NAME --member NAME --data %s (the first run creates the org and its owner)" % (host, real_port, data),
              file=out, flush=True)
        threading.Thread(target=retention_loop, args=(store, days, retention_stop), daemon=True).start()
        server.serve_forever()
    finally:
        retention_stop.set()
        if server is not None:
            server.server_close()
        store.close()
    return 0


@contextlib.contextmanager
def stop_on_signals(stop):
    """T-12236: SIGTERM and SIGINT set the threading.Event `stop` while the block runs; the old handlers come back after.
    Signal handlers are set from the main thread only (signal.signal raises anywhere else)."""
    def on_signal(signum, frame):
        stop.set()
    old = {s: signal.signal(s, on_signal) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        yield stop
    finally:
        for s, h in old.items():
            signal.signal(s, h)


def run_agent(hub, enrollment_token=None, state_path=None, snapshot_fn=None, interval=agent.INTERVAL_S, stop=None):
    """`sampo factory agent` (T-12236): enroll with the hub, then post live.report() on a timer until SIGTERM or SIGINT
    (or `stop`, an Event, is set). Returns 0; 2 when the hub URL is missing or refused (not http or https, or plain
    http to a non-loopback host), before anything is sent. The enrollment token comes from the environment, not argv."""
    if not hub:
        print("sampo factory agent: set --hub or SAMPO_FACTORY_HUB_URL (and SAMPO_FACTORY_ENROLLMENT_TOKEN on the "
              "first run)", file=sys.stderr)
        return 2
    try:
        a = agent.Agent(hub, state_path=state_path, enrollment_token=enrollment_token, snapshot_fn=snapshot_fn)
    except ValueError as e:
        print("sampo factory agent: %s" % e, file=sys.stderr)
        return 2
    if stop is None:
        stop = threading.Event()
    with stop_on_signals(stop):
        agent.run(a, interval=interval, stop=stop)
    return 0


def _sampo_argv():
    return [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo")]


def _unit_text(description, words, env=()):
    """A user unit for one sampo factory process: the same MARK and restart policy as `sampo serve`, no token in it."""
    home = c.foreman_home()
    if re.search(r"[\x00-\x1f\x7f]", home):  # the home is written as a comment line: no newline or other control text
        raise ValueError("factory install: the Foreman home path has control characters a unit cannot hold")
    return "\n".join([
        sserve.MARK, f"{sserve.HOME_TAG}{home}", "[Unit]", f"Description={description}",
        f"StartLimitIntervalSec={sserve.RESTART['window_s']}", f"StartLimitBurst={sserve.RESTART['burst']}", "",
        # T-12236 adversary: PATH folders inside the repo the install runs from are left out (T-7051: direnv's PATH_add)
        "[Service]", "Type=simple", f'Environment="PATH={sserve._path_env(c.git_root(os.getcwd()))}"', *env,
        "ExecStart=" + " ".join(map(sserve._arg, words)),
        "Restart=always", f"RestartSec={sserve.RESTART['delay_s']}", "",
        "[Install]", "WantedBy=default.target", ""])


def _run_env():
    """Build both units' environment and the names for the install note from the same snapshot.
    Reject control characters and keep folder values out of the note (T-12236, T-12766)."""
    lines, names = [], []
    for k in RUN_ENV:
        v = c.env_get(k)  # T-12766: a SAMPO_X the user set is mirrored to FOREMAN_X when core loads
        if v:
            if re.search(r"[\x00-\x1f]", v):
                raise ValueError(f"factory install: {k} has control characters")
            lines.append(f"Environment={sserve._arg(k + '=' + v)}")
            names.append(k)
    # a home that is a link (/home to /var/home): the unit gets the folder itself. Its own start is judged by real paths, and
    # with the link for a home, all that this account keeps below it was a system folder's
    home, real = os.path.expanduser("~"), os.path.realpath(os.path.expanduser("~"))
    if os.path.isabs(home) and os.path.normpath(home) != real:
        if re.search(r"[\x00-\x1f]", real):
            raise ValueError("factory install: the home folder has control characters")
        lines.append(f"Environment={sserve._arg('HOME=' + real)}")
    return lines, names


def known_hub_url():
    """The Factory address `sampo watch --web` shows: $SAMPO_FACTORY_HUB_URL, else the URL `sampo factory install`
    recorded in the state folder; "" when neither is set (or the chosen text is not a hub URL: watch prints it to the
    terminal, so a control character or a space is refused here too)."""
    env = (c.env_get("SAMPO_FACTORY_HUB_URL") or "").strip()
    if env:
        return env if HUB_URL.fullmatch(env) else ""
    try:
        with open(os.path.join(c.state_dir(), HUB_URL_FILE)) as f:
            url = f.read().strip()
    except OSError:
        return ""
    return url if HUB_URL.fullmatch(url) else ""


def _owned(path):
    """True when no unit is at path yet, or the unit there is a regular file this Foreman home wrote: the Sampo mark and
    this home's line (factory_units checks the same two). Another home's unit (same name, other FOREMAN_HOME) is not ours. A
    directory, a symlink or an unreadable file is not ours (False): the install refuses it, it does not trace back."""
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return True
    except OSError:
        return False
    if not stat.S_ISREG(mode):
        return False
    try:
        with open(path) as f:
            text = f.read()
    except OSError:
        return False
    return sserve.MARK in text and f"\n{sserve.HOME_TAG}{c.foreman_home()}\n" in text


def _is_session_reply(raw):
    """web.py's GET /api/v1/session: a JSON object with "active" (the hub's own answer, not any server's)."""
    try:
        body = json.loads(raw)
    except ValueError:
        return False
    return isinstance(body, dict) and "active" in body


def _pid_owns_listener(pid, port):
    """True when process pid holds a socket that listens on port. Linux: /proc/net/tcp and tcp6 name the inodes of the
    listening sockets on the port, and the process's fd table names its sockets by inode. Another user's process has no
    readable fd table (False)."""
    inodes = set()
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(table) as f:
                rows = f.read().splitlines()[1:]
        except OSError:
            continue
        for row in rows:
            cols = row.split()  # local address "IP:PORT" in hex, state 0A is LISTEN, the inode is the tenth column
            if len(cols) > 9 and cols[3] == "0A" and int(cols[1].rsplit(":", 1)[1], 16) == port:
                inodes.add(cols[9])
    if not inodes:
        return False
    fd_dir = f"/proc/{pid}/fd"
    try:
        fds = os.listdir(fd_dir)
    except OSError:
        return False
    for fd in fds:
        try:
            target = os.readlink(os.path.join(fd_dir, fd))
        except OSError:
            continue
        if target.startswith("socket:[") and target[len("socket:["):-1] in inodes:
            return True
    return False


def _hub_listener_is_ours(port):
    """True when the socket on port belongs to the hub unit's main process (systemd's MainPID): the hub binds its port
    first or not at all, so a stranger that holds the port is not the hub (T-12236 review)."""
    pid = sserve._systemctl("show", "-p", "MainPID", "--value", HUB_UNIT, check=False).stdout.strip()
    return pid.isdigit() and int(pid) > 0 and _pid_owns_listener(int(pid), port)


def _hub_answers(url, tries=20, pause=0.25, port=None):
    """Probe the session route with no proxy or redirect. For loopback or a local hub behind a named proxy
    (explicit port), the unit must be active and own its listener. A remote hub is reached by HTTPS only."""
    parts = urllib.parse.urlsplit(url)
    local = port is not None or parts.hostname in agent.LOOPBACK
    if parts.hostname not in agent.LOOPBACK and parts.scheme != "https":
        return False
    port = port or parts.port or (443 if parts.scheme == "https" else 80)
    for _ in range(tries):
        if not local or (sserve._systemctl("is-active", HUB_UNIT, check=False).stdout.strip() == "active"
                         and _hub_listener_is_ours(port)):
            try:
                with agent._OPENER.open(url + "/api/v1/session", timeout=2) as r:
                    if r.status == 200 and _is_session_reply(r.read(agent.MAX_REPLY + 1)):
                        return True
            except urllib.error.HTTPError as e:
                with contextlib.suppress(OSError, http.client.HTTPException):
                    e.close()
            except (OSError, http.client.HTTPException):
                pass
        time.sleep(pause)
    return False


def _live_mode():
    """What the live page service is now, in the words uninstall restores: "enable" when it is enabled (it starts at
    login), "start" when it only runs, "" when neither. Install stops it either way; uninstall gives back exactly this
    (T-12236 review: a page the user disabled and left running is started again, never enabled)."""
    if sserve._systemctl("is-enabled", LIVE_UNIT, check=False).stdout.strip() == "enabled":
        return "enable"
    if sserve._systemctl("is-active", LIVE_UNIT, check=False).stdout.strip() == "active":
        return "start"
    return ""


def _write_marker(mode, state, url):
    """Install's marker in the unit dir (where uninstall finds the units): the live page mode, then the files install wrote
    (the hub URL and the agent state), so an uninstall run from another shell still removes them. T-13195: last the URL
    itself, the proof that a hub URL file outside the uninstall's own state folder is the one install wrote."""
    c.write_atomic(os.path.join(sserve.unit_dir(), LIVE_RETIRED_FILE),
                   "\n".join((mode, os.path.join(c.state_dir(), HUB_URL_FILE), state, "url=" + url)) + "\n", mode=0o600)


def _read_marker():
    """(mode, paths, url) from install's marker, or None when install left none here. A marker from before the mode line
    starts with a path: it means "enable", the mode that version restored. url is "" in a marker that names none."""
    path = os.path.join(sserve.unit_dir(), LIVE_RETIRED_FILE)
    if not _plain_file(path, STATE_FILE_MAX):
        return None
    try:
        with open(path) as f:
            lines = f.read().splitlines()
    except (OSError, ValueError):
        return None
    url = next((x[4:] for x in lines if x.startswith("url=")), "")
    if lines and lines[0] in LIVE_MODES:  # T-12236 adversary: install writes absolute paths; a relative line is not its
        return lines[0], [p for p in lines[1:] if os.path.isabs(p)], url
    return "enable", [p for p in lines if os.path.isabs(p)], url


def _local_org(data, org=None):
    """The id of the org an install on this machine enrolls into (T-12719): `org` by name, or the store's only org.
    None when the data folder has no store, it cannot be read, the name is not in it, or several orgs and no name.
    Read-only: the store is opened with mode=ro, so asking creates nothing."""
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        return None
    try:
        con = sqlite3.connect("file:%s?mode=ro" % urllib.parse.quote(path), uri=True, timeout=5)
        try:
            rows = con.execute("SELECT id, name FROM orgs ORDER BY name").fetchall()
        finally:
            con.close()
    except sqlite3.Error:
        return None
    if org:
        return next((r[0] for r in rows if r[1] == org), None)
    return rows[0][0] if len(rows) == 1 else None


def _mint_enrollment(data, org_id):
    """An enrollment token for `org_id`, from the store in `data` (what `sampo factory token enroll` does)."""
    from sampo.factory import machines
    store = open_store(os.path.join(data, DB_NAME))
    try:
        return machines.Machines(store).issue_enrollment(org_id)
    finally:
        store.close()


def install_units(port=8080, hub=None, data=None, state_path=None, org=None, local_hub=False):
    """Install the agent and, for loopback or --local-hub, the hub's systemd user unit (T-14680).
    Reload, enable and restart them. Every value is checked and every existing unit is checked for
    the Sampo mark before anything is written (ValueError, PolicyError). The agent is enabled only once this machine has
    enrolled; the enrollment token is read from the environment at enroll time and never written into a unit."""
    if not shutil.which("systemctl"):
        raise c.PolicyError("sampo factory install needs systemd --user (no systemctl here)")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("factory install: the port must be 1 to 65535")
    url = (hub or f"http://127.0.0.1:{port}").rstrip("/")  # the probe and the agent join their paths to this, no double slash
    if not HUB_URL.fullmatch(url):
        raise ValueError("factory install: the hub URL must be http or https with no spaces, quotes, '@' or control characters")
    agent.Client(url)  # refuses plain http to a host off loopback, before anything is written
    parts = urllib.parse.urlsplit(url)
    if not parts.hostname or parts.port == 0:
        raise ValueError("factory install: the hub URL needs a host and a valid port")
    loopback = parts.hostname in agent.LOOPBACK
    local = loopback or local_hub
    if loopback and (parts.port or (443 if parts.scheme == "https" else 80)) != port:
        # the probe checks that the listener on --port is the hub; a URL on another loopback port would send the enrollment
        # token to whatever listens there (T-12236 review)
        raise ValueError(f"factory install: the loopback hub URL {url} must name --port {port}, the port the hub binds")
    # T-12236: the folders are resolved here, from this shell, and written into the units: the units run the folders
    # that the install checked (a unit gets no shell environment otherwise). A relative folder is made absolute first: the
    # hub unit has no working directory, so a relative one would resolve under the home (T-12236 review).
    # A link is followed now: the hub's own start has no terminal, and the guard passes there only the folder itself.
    data = os.path.realpath(data or default_data())
    state = state_path or agent.default_state_path()
    for what, value in (("data folder", data), ("agent state file", state)):
        if re.search(r"[\x00-\x1f]", value):
            raise ValueError(f"factory install: the {what} path has control characters")
    token = c.env_get("SAMPO_FACTORY_ENROLLMENT_TOKEN")  # T-12766: read after core.mirror_env, as FOREMAN_X too
    a = agent.Agent(url, state_path=state, enrollment_token=token)
    mint_org = None
    if a.state is None and not a.enrollment_token:
        # T-12719: a hub on this machine has its store in the data folder, so the install can mint its own enrollment
        # token (below, once the hub is up) and one command starts both; else the agent could not start here, so this
        # install would not start this machine: refused before anything is written
        if not loopback:
            raise ValueError("factory install: for the first install at a non-loopback URL, run "
                             "sampo factory token enroll --org NAME on the hub machine. Set "
                             "SAMPO_FACTORY_ENROLLMENT_TOKEN on this machine to the returned token and retry "
                             "(nothing was written)")
        mint_org = _local_org(data, org)
        if mint_org is None:
            raise ValueError("factory install: this machine is not enrolled and SAMPO_FACTORY_ENROLLMENT_TOKEN is not set in "
                             "this shell; set it for the first install, or give --org NAME for a hub on this machine "
                             "whose store (%s) holds that org: the install then mints the token itself (nothing was "
                             "written)" % os.path.join(data, DB_NAME))
    run_env, variables = _run_env()
    texts = {}
    if local:
        hub_argv = _sampo_argv() + ["factory", "serve", "--host", "127.0.0.1", "--port", str(port), "--data", data]
        if not loopback and api.host_of(parts.netloc):
            # T-13551: the local hub must accept its proxy's Host name as well as loopback.
            hub_argv += ["--allow-host", api.host_of(parts.netloc)]
        texts[HUB_UNIT] = _unit_text("Sampo factory hub (the Factory web page and API)", hub_argv, run_env)
    agent_argv = _sampo_argv() + ["factory", "agent", "--state", state]
    texts[AGENT_UNIT] = _unit_text("Sampo factory agent (reports this machine to the hub)", agent_argv,
                                   [f"Environment={sserve._arg('SAMPO_FACTORY_HUB_URL=' + url)}", *run_env])
    d = sserve.unit_dir()
    paths = {name: os.path.join(d, name) for name in texts}
    for name, p in paths.items():
        if not _owned(p):
            raise c.PolicyError(f"{p} exists and was not written by sampo; move it aside, then install again")
    if not local:
        if not _hub_answers(url, tries=1):
            raise ValueError(f"factory install: the remote hub did not answer at {url} (nothing was written)")
        if a.state:
            try:
                agent._prove_hub(a)  # refuse a different hub before replacing a working agent unit
            except agent.HubError as e:
                raise ValueError(f"factory install: the remote hub did not prove its identity ({e}); "
                                 "the saved enrollment and units are unchanged") from e
    sserve._systemctl("show-environment")  # the user bus answers: a refusal here leaves no unit written (T-12236 review)
    if local:
        try:
            data_folder(data)  # closed here, where a person reads why it can't be: the unit's own start would only fail
        except FactoryError as e:
            raise ValueError(f"factory install: {e} (no unit was written)") from e
    os.makedirs(d, exist_ok=True)
    for name, p in paths.items():
        c.write_atomic(p, texts[name], mode=0o644)
    sserve._systemctl("daemon-reload")
    if local:
        sserve._systemctl("enable", HUB_UNIT)
        sserve._systemctl("restart", HUB_UNIT)
        # systemd's restart returns before the hub binds: a hub that died on a taken port must not look installed
        if not _hub_answers(url, port=port):
            raise ValueError("factory install: the hub did not come up on %s (is another process on that port? see "
                             "`systemctl --user status %s`); the agent and the live page service are unchanged"
                             % (url, HUB_UNIT))
    os.makedirs(c.state_dir(), exist_ok=True)
    c.write_atomic(os.path.join(c.state_dir(), HUB_URL_FILE), url + "\n", mode=0o600)  # what `sampo watch --web` shows
    # the live page's mode before install stops it; a re-install keeps the mode the first install recorded (the page is
    # already off then). Written now, so an uninstall finds the files whatever happens next (T-12236 review).
    prior = _read_marker()
    _write_marker(_live_mode() or (prior[0] if prior else "none"), state, url)
    notes = []
    if variables:
        notes.append("the units run with this shell's folder variables (%s): re-run install from the shell you mean"
                     % ", ".join(variables))
    if mint_org is not None:  # the hub is up on its loopback port; its store takes the token through the store's own lock
        try:
            a.enrollment_token = _mint_enrollment(data, mint_org)
        except (FactoryError, st.StoreError, ValueError, sqlite3.Error) as e:
            notes.append(f"this machine did not enroll: the install could not mint an enrollment token ({e})")
    live_ok, live_why = False, "no saved enrollment"
    if a.state is not None:  # a saved enrollment is only as good as the hub that issued it: the hub's report proves it
        live_ok, live_why = _report_live(a, data, challenged=a.verified)
    if a.state is None and a.enrollment_token:
        # Enroll this machine with the token from this shell or the local hub (never written to a unit).
        try:
            d = os.path.dirname(os.path.abspath(state))
            os.makedirs(d, exist_ok=True)
            if not os.access(d, os.W_OK):  # checked before the token is spent: the hub takes an enrollment token once
                raise OSError(f"the state folder {d} is not writable")
            agent._ensure_enrolled(a)
        except (agent.HubError, ValueError, OSError) as e:
            a.state, a.client.token = None, None  # an enroll whose state was not saved is no enrollment
            notes.append(f"this machine did not enroll: {e}")
        else:
            live_ok, live_why = _report_live(a, data)
    enrolled = a.state is not None
    if enrolled:
        sserve._systemctl("enable", AGENT_UNIT)
        sserve._systemctl("restart", AGENT_UNIT)
        if live_ok:  # the marker written above says what uninstall gives back (none when the page was not running)
            r = sserve._systemctl("disable", "--now", LIVE_UNIT, check=False)
            notes.append(f"the live page service ({LIVE_UNIT}) is stopped and disabled: the Factory's machines and usage "
                         "hold this machine's live report" if r.returncode == 0 else
                         f"systemctl exit {r.returncode} for {LIVE_UNIT}: check that the live page service is stopped "
                         "and disabled")
        else:
            notes.append(f"the live page service ({LIVE_UNIT}) still runs: {live_why}")
    else:
        sserve._systemctl("disable", "--now", AGENT_UNIT, check=False)  # a leftover agent unit must not run unenrolled
        notes.append(f"the agent is not enabled yet: run `SAMPO_FACTORY_HUB_URL={url} "
                     "SAMPO_FACTORY_ENROLLMENT_TOKEN=<token> sampo factory agent` once to enroll, then install again")
        notes.append(f"the live page service ({LIVE_UNIT}) still runs until this machine has enrolled")
    return {"factory_url": url, "units": list(paths.values()), "agent_enabled": enrolled, "notes": notes}


def _report_live(a, data, *, challenged=False):
    """Retire the live page only when the hub holds the posted rows. A remote hub checks its own store
    on the authenticated report and returns a boolean. Only a verified hub can invalidate the enrollment."""
    remote = urllib.parse.urlsplit(a.client.base).hostname not in agent.LOOPBACK
    if remote and not challenged:
        try:
            agent._prove_hub(a)  # a public session reply alone cannot authorize sending a saved machine token
        except agent.HubError as e:
            return False, f"the remote hub did not prove its identity ({e}); the machine token was kept"
    try:
        snap = a.snapshot_fn()
        body = dict(snap, verify_store=True) if remote else snap
        reply = a.client.post(f"/api/v1/machines/{a.state['machine_id']}/report", body)
    except agent.HubError as e:
        if e.status == 401:
            agent._forget(a, hub_verified=True)  # the hub probe above just proved this is the hub
            return False, f"the hub does not know this machine ({e}); enroll it again with a token"
        return False, f"the hub did not take this machine's live report ({e})"
    except Exception as e:
        return False, f"the live report failed ({e})"
    # the hub's ack names the machine it stored: a bare {"ok": true} from another server on the port is not a store
    if not isinstance(reply, dict) or reply.get("ok") is not True or reply.get("machine_id") != a.state["machine_id"]:
        return False, "the hub did not confirm this machine's live report"
    if remote:
        if reply.get("verified") is not True:
            return False, "the remote hub did not verify the stored rows; check its version and retry the install"
        return True, ""
    return _read_back(data, a.state["machine_id"], snap)


def _read_back(data, machine_id, snap):
    """(True, "") when the Factory's store holds the report just posted, read the way its machines and usage views read
    it: the machine's stored report has the same sessions (the overview's counts, T-12236 intent review), lanes, trains
    and tasks, and every posted usage row is stored for the machine. Else (False, why)."""
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        return False, "the Factory's store has no machines yet"
    store = None
    try:
        store = open_store(path)
        held = store.query("SELECT report FROM machines WHERE id = ?", (machine_id,))
        stored_usage = {r[0] for r in store.query("SELECT id FROM usage_rows WHERE machine = ?", (machine_id,))}
    except Exception as e:
        return False, f"the Factory's store could not be read ({e})"
    finally:
        if store is not None:
            store.close()
    if not held:
        return False, "the Factory's store holds no report for this machine"
    try:
        stored = json.loads(held[0][0] or "{}")
    except ValueError:
        return False, "the Factory's stored report is not JSON"
    posted_usage = {r.get("id") for r in snap.get("usage") or [] if isinstance(r, dict)}
    posted = json.loads(json.dumps(snap))  # the JSON the hub stored (tuples as lists), compared by content
    from sampo.factory import machines
    same = machines.same_report(stored, posted) and posted_usage <= stored_usage
    return (True, "") if same else (False, "the Factory's machines and usage do not hold this machine's live rows")


FACTORY_UNITS = (HUB_UNIT, AGENT_UNIT)


def factory_units(ask_systemd=False):
    """{unit name: path} for the hub's and this machine's agent's user units that this Foreman home wrote (the Sampo mark
    and the home line). ask_systemd also takes the ones systemd loaded from elsewhere. `sampo uninstall` removes them
    (T-12236 review: they outlived the uninstall and kept posting)."""
    d = sserve.unit_dir()
    out = {}
    for name in FACTORY_UNITS:
        path = os.path.join(d, name)
        if ask_systemd and not os.path.exists(path):
            path = sserve._fragment(name, path)
        text = sserve._read(path) or ""
        if sserve.MARK in text and f"\n{sserve.HOME_TAG}{c.foreman_home()}\n" in text:
            out[name] = path
    return out


def restore_live_page():
    """`sampo uninstall` (T-12236 review): the live page service that `sampo factory install` disabled comes back, when
    install's marker says it did disable it, and the files install left (the hub URL and the machine token) go. The
    marker and the paths it names are install's, so an uninstall run from another shell finds them too. Returns the
    notes to print."""
    notes = []
    rec = _read_marker()
    if rec is None:  # no marker: install did not run here, so nothing of its is ours to undo (a hand enrollment stays)
        return notes
    mode, paths, url = rec
    if mode == "enable":
        r = sserve._systemctl("enable", "--now", LIVE_UNIT, check=False)
        notes.append(f"the live page service ({LIVE_UNIT}) is re-enabled" if r.returncode == 0 else
                     f"systemctl exit {r.returncode} for {LIVE_UNIT}: enable the live page service by hand")
    elif mode == "start":
        r = sserve._systemctl("start", LIVE_UNIT, check=False)
        notes.append(f"the live page service ({LIVE_UNIT}) is started again" if r.returncode == 0 else
                     f"systemctl exit {r.returncode} for {LIVE_UNIT}: start the live page service by hand")
    ours = [p for p in paths if _install_wrote(p, url)]
    notes += [f"{c.plain(p)} was left: it does not read as the file the install wrote"
              for p in paths if p not in ours and os.path.lexists(p)]
    for p in [*ours, os.path.join(sserve.unit_dir(), LIVE_RETIRED_FILE)]:
        with contextlib.suppress(OSError):
            os.remove(p)
    return notes


URL_FILE_MAX = 4096  # the hub URL file is one line
STATE_FILE_MAX = 65536  # an agent state is a small JSON object


def _plain_file(path, cap):
    """True when path is a regular file of at most cap bytes: not a symlink, FIFO or device. lstat comes first, so a FIFO
    is never opened (an open would block the uninstall) and a link is never followed."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISREG(info.st_mode) and info.st_size <= cap


def _install_wrote(path, url):
    """True when path, a line of install's marker, is a file install wrote. The marker is a plain file, so its word alone
    removes nothing (T-12236 adversary review); each file is checked as a plain one before any read (T-13195).
    The hub URL file counts in this shell's state folder; anywhere else (install may have run under another state folder,
    T-12236) only when it holds exactly the URL the marker recorded (`url`). An agent state counts when it reads as one,
    a machine_id and its token, wherever `install --state PATH` put it."""
    if os.path.basename(path) == HUB_URL_FILE:
        if not _plain_file(path, URL_FILE_MAX):
            return False
        if os.path.abspath(path) == os.path.join(c.state_dir(), HUB_URL_FILE):
            return True
        try:
            with open(path) as f:
                return bool(url) and f.read() == url + "\n"
        except (OSError, ValueError):
            return False
    return _plain_file(path, STATE_FILE_MAX) and agent.load_state(path) is not None


def remove_factory_units(found):
    """Stop, disable and remove each {name: path} unit, then one daemon-reload (the uninstall's sequence for them). Returns
    a line per unit saying what became of it (serve._disable_now)."""
    said = []
    for name, path in found.items():
        said.append(sserve._disable_now(name))
        if os.path.exists(path):
            os.remove(path)
    if found:
        sserve._systemctl("daemon-reload", check=False)
    return said


def run_install(port=8080, hub=None, data=None, state_path=None, out=None, org=None, local_hub=False):
    """`sampo factory install`: prints the Factory address. Returns 0; 2 with the refusal on stderr (nothing written)."""
    try:
        r = install_units(port=port, hub=hub, data=data, state_path=state_path, org=org, local_hub=local_hub)
    except (ValueError, c.PolicyError) as e:
        print("sampo factory install: %s" % e, file=sys.stderr)
        return 2
    unit = f" (user unit {HUB_UNIT})" if any(os.path.basename(path) == HUB_UNIT for path in r["units"]) else ""
    print("sampo factory: the Factory is at %s%s" % (r["factory_url"], unit), file=out)
    if r["agent_enabled"]:
        print("sampo factory: this machine's agent reports to it (user unit %s)" % AGENT_UNIT, file=out)
    for n in r["notes"]:
        print("sampo factory: %s" % n, file=out)
    return 0


def cmd_factory(args):
    """The `sampo factory` verb: `serve` returns the run's exit code; `agent` runs this machine's agent (run_agent);
    `install` writes the user units for the hub and this machine's agent (run_install); `org list` prints the orgs
    (--json: an object)."""
    if args.factory_cmd == "serve":
        try:
            return run_serve(args.host, args.port, args.data, allow_hosts=getattr(args, "allow_host", None))
        except FactoryError as e:
            print("sampo factory: %s" % e, file=sys.stderr)
            return 2
    if args.factory_cmd == "agent":
        return run_agent(getattr(args, "hub", None) or c.env_get("SAMPO_FACTORY_HUB_URL"),
                         enrollment_token=c.env_get("SAMPO_FACTORY_ENROLLMENT_TOKEN") or None,
                         state_path=getattr(args, "state", None))
    if args.factory_cmd == "install":
        return run_install(port=args.port, hub=getattr(args, "hub", None), data=args.data, org=getattr(args, "org", None),
                           local_hub=getattr(args, "local_hub", False))
    if args.factory_cmd == "token":
        return cmd_token(args)
    if args.factory_cmd == "bootstrap":
        return cmd_bootstrap(args)
    if args.factory_cmd == "machine":
        return cmd_machine(args)
    if args.factory_cmd == "open":
        return cmd_open(args)
    if args.factory_cmd == "link":
        return cmd_link(args)
    rows = list_orgs(args.data)
    if getattr(args, "json", False):
        print(json.dumps({"orgs": rows}, indent=2))  # ASCII: an older store may hold a name with terminal controls
    elif rows:
        for r in rows:
            print("%s  %s" % (c.plain(r["name"]), r["id"]))
    else:
        print("no orgs in %s" % (args.data or default_data()))
    return 0


def cmd_token(args):
    """`sampo factory token new`: a sign-in token, printed once. With no org yet it creates the org and its owner (the
    first sign-in); with the org present it issues one for its existing member. Works on the state folder, so it runs
    beside a serving hub (the store locks each write). `token recover` (B1) is `new` for a store that already holds a
    token: a new token for an existing owner whose own is lost, audited as authz.recover."""
    if getattr(args, "token_cmd", "new") == "enroll":
        return _token_enroll(args)
    data = args.data or default_data()
    recover = getattr(args, "token_cmd", "new") == "recover"
    if recover and not os.path.isfile(os.path.join(data, DB_NAME)):  # a recovery never creates a store
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(os.path.join(data, DB_NAME))
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        authn.ensure_schema(store)
        secret = (authn.recover_token if recover else authn.new_token)(store, args.org, args.member)
    except (ValueError, st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    print("sampo factory: token for %s in %s (shown once, for scripts and agents; to sign in yourself, run sampo factory "
          "open, or paste it at the Factory's sign-in page):" % (args.member, args.org))
    print(secret)
    return 0


def cmd_bootstrap(args):
    """`sampo factory bootstrap arm|rotate|revoke` (T-11175): the operator's only way to arm the first-owner bootstrap
    token. Nothing arms it on its own: no route, no server start and no install calls arm. arm and rotate print the
    secret once; revoke ends an unused token for good. Whoever holds the state folder (0700) runs it, as with token new."""
    data = args.data or default_data()
    if not os.path.isfile(os.path.join(data, DB_NAME)):
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(os.path.join(data, DB_NAME))
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        authn.ensure_schema(store)
        if args.bootstrap_cmd == "revoke":
            orgs.revoke_bootstrap_token(store)
            secret = None
        else:
            secret = (orgs.rotate_bootstrap_token if args.bootstrap_cmd == "rotate" else orgs.new_bootstrap_token)(store)
    except (st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    if secret is None:
        print("sampo factory: the bootstrap token is revoked: no one can create the first owner with it")
        return 0
    print("sampo factory: bootstrap token (shown once; paste it at the Factory's first-owner page):")
    print(secret)
    return 0


def _tunnel_command(ssh, port):
    """The ssh command that brings this hub's port to the computer the SSH session came from. ssh: SSH_CONNECTION's words.
    It is text the owner pastes into a shell, so an address or port that is none becomes a placeholder, and the rest is quoted."""
    try:
        host, at = str(ipaddress.ip_address(ssh[2])), int(ssh[3])
        if not 0 < at < 65536:
            raise ValueError(at)
    except (IndexError, ValueError):
        return "ssh -N -L %d:127.0.0.1:%d YOU@THIS-MACHINE" % (port, port)
    return "ssh -N -L %d:127.0.0.1:%d%s %s" % (port, port, "" if at == 22 else " -p %d" % at,
                                              shlex.quote("%s@%s" % (getpass.getuser(), host)))


def _open_browser(store, code, url, seconds=authn.OPEN_CODE_SECONDS):
    """Open the sign-in link in this machine's browser without putting it on a command line, where every local account
    could read it: the browser gets a file's name, and the file, private to the user (0600 in a new 0700 folder), goes on to
    the link. It is removed once the link is used up, or on a signal; False when no browser took it. This call waits for that."""
    import signal
    import tempfile
    import webbrowser  # a lazy import: only this verb opens a browser
    run = os.environ.get("XDG_RUNTIME_DIR") or ""  # in memory where there is one, so the link never reaches a disk
    folder = tempfile.mkdtemp(prefix="sampo-factory-open-", dir=run if os.path.isdir(run) and os.access(run, os.W_OK) else None)
    path = os.path.join(folder, "open.html")

    def stop(signum, frame):
        if not c.after_compile(signum, frame):
            raise SystemExit(128 + signum)  # so the finally below runs
    old = {}
    try:
        for s in (signal.SIGTERM, signal.SIGHUP):
            with contextlib.suppress(ValueError):  # not the main thread: the file still goes at its time
                old[s] = signal.signal(s, stop)
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
            f.write('<!doctype html><meta charset="utf-8"><meta name="referrer" content="no-referrer">'
                    '<meta http-equiv="refresh" content="0;url=%s"><title>Sampo Factory</title>\n' % url)
        if not webbrowser.open("file://" + urllib.parse.quote(path)):
            return False
        end = time.monotonic() + seconds
        while time.monotonic() < end and not authn.open_code_over(store, code):
            time.sleep(0.25)
        return True
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        for s, handler in old.items():
            signal.signal(s, handler or signal.SIG_DFL)


def cmd_open(args):
    """`sampo factory open [--org NAME] [--member NAME]` (T-14776): a one-time sign-in link for this machine's browser,
    valid for authn.OPEN_CODE_SECONDS and usable once, tied to the owner's live owner token (the only owner, unless named).
    Whoever holds the state folder (0700) runs it, as with token new; the hub answers the link only to a loopback peer
    (web._open). In an SSH session the browser is on the other computer: the link reaches the hub through the SSH tunnel
    this prints, so SSH's own login is the sign-in, and no browser is opened here (a text browser would use the link up)."""
    data = args.data or default_data()
    if not os.path.isfile(os.path.join(data, DB_NAME)):
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(os.path.join(data, DB_NAME))
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        authn.ensure_schema(store)
        org, member, token_id = authn.open_target(store, args.org, args.member)
        code = authn.issue_open_code(store, token_id)
        _hand_over(args, store, org, member, code)
    except (ValueError, st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    return 0


def _hand_over(args, store, org, member, code):
    """Print the sign-in link, always, and open it here unless the browser is at the other end of an SSH session."""
    url = "http://127.0.0.1:%d/open/%s" % (args.port, code)
    ssh = (os.environ.get("SSH_CONNECTION") or "").split()  # client address and port, then this machine's
    if ssh:
        print("sampo factory: this is an SSH session. If the tunnel is not open yet, run this on the computer with your "
              "browser first, then sampo factory open here again:")
        print("  " + _tunnel_command(ssh, args.port))
    print("sampo factory: sign-in link for %s in %s (valid %d s, works once; the hub on port %d must be running):"
          % (c.plain(member), c.plain(org), authn.OPEN_CODE_SECONDS, args.port))
    print(url, flush=True)  # before the wait below, for a browser that can't read the file
    if not ssh:
        with contextlib.suppress(Exception):  # the printed link is still good
            _open_browser(store, code, url)


def _token_enroll(args):
    """`sampo factory token enroll --org NAME` (T-12762): an enrollment token for the org, printed once and valid for
    machines.ENROLL_TTL. A machine trades it once for its own report-only token (`sampo factory install` reads it from
    SAMPO_FACTORY_ENROLLMENT_TOKEN). Whoever runs it holds the state folder (0700), so it is the owner's word; no store
    or org is created here."""
    from sampo.factory import machines
    data = args.data or default_data()
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(path)
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        orgs.ensure_schema(store)
        rows = store.query("SELECT id FROM orgs WHERE name = ?", (args.org,))
        if not rows:
            print(f"sampo factory: no org named {c.fit(c.plain(args.org), 60)} (sampo factory org list names them)",
                  file=sys.stderr)
            return 2
        secret = machines.Machines(store).issue_enrollment(rows[0][0])
    except (ValueError, st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    print(f"sampo factory: enrollment token for {args.org} (shown once, valid {machines.ENROLL_TTL // 3600} h; "
          "give it to sampo factory install as SAMPO_FACTORY_ENROLLMENT_TOKEN):")
    print(secret)
    return 0


def cmd_machine(args):
    """`sampo factory machine revoke|rotate --org NAME MACHINE_ID` (T-11170): cut off or re-key one of the org's machines.
    Whoever runs it holds the state folder (0700), as with token new. Revoke ends the machine's token at once; rotate
    prints a new token for the same machine (shown once) and ends the old one in the same transaction."""
    from sampo.factory import machines
    data = args.data or default_data()
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(path)
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        orgs.ensure_schema(store)
        rows = store.query("SELECT id FROM orgs WHERE name = ?", (args.org,))
        if not rows:
            print(f"sampo factory: no org named {c.fit(c.plain(args.org), 60)} (sampo factory org list names them)",
                  file=sys.stderr)
            return 2
        hub = machines.Machines(store)
        if args.machine_cmd == "revoke":
            hub.revoke(rows[0][0], args.id)
            token = None
        else:
            token = hub.rotate(rows[0][0], args.id)
    except (ValueError, st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    if token is None:
        print("sampo factory: machine %s revoked: its token no longer authenticates" % args.id)
        return 0
    print("sampo factory: new token for machine %s (shown once; the old one no longer authenticates):" % args.id)
    print(token)
    return 0


def cmd_link(args):
    """`sampo factory link PROJECT [ROOT] --org NAME` (T-14163): name the local clone a project's claims are read from, so
    GET /api/v1/projects/ID/claims answers. Only whoever holds the state folder names a path: no API request does."""
    data = args.data or default_data()
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        print(f"sampo factory: no Factory store in {data}: run sampo factory token new --org NAME --member NAME first",
              file=sys.stderr)
        return 2
    try:
        store = open_store(path)
    except FactoryError as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    try:
        orgs.ensure_schema(store)
        collab.ensure_schema(store)
        rows = store.query("SELECT p.id, p.org_id FROM projects p JOIN orgs o ON o.id = p.org_id WHERE o.name = ? AND p.name = ?",
                           (args.org, args.project))
        if not rows:
            raise ValueError("no project %s in the org %s" % (c.fit(c.plain(args.project), 60), c.fit(c.plain(args.org), 60)))
        root = os.path.realpath(args.root)
        collab.link_project_repo(store, rows[0][1], rows[0][0], root, args.remote, shared=args.shared)
    except (ValueError, st.StoreError, sqlite3.Error) as e:
        print("sampo factory: %s" % e, file=sys.stderr)
        return 2
    finally:
        store.close()
    print("sampo factory: the claims of %s are read from %s: GET /api/v1/projects/%s/claims" % (args.project, root, rows[0][0]))
    return 0


def list_orgs(data=None):
    """Every org in the data folder's store, by name. An empty list when no store exists yet (nothing is created)."""
    data = data or default_data()
    path = os.path.join(data, DB_NAME)
    if not os.path.isfile(path):
        return []
    store = open_store(path)
    try:
        orgs.ensure_schema(store)
        rows = store.query("SELECT id, name, created_at FROM orgs ORDER BY name")
    finally:
        store.close()
    return [{"id": r[0], "name": r[1], "created_at": r[2]} for r in rows]
