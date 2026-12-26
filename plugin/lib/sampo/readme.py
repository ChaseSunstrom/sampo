"""sampo readme (T-3703): a README's figures for any project, so it shows the product and how it works without anyone
asking. plan reads the repo (its page and API routes, CLI commands, entry points, services) and proposes the figures;
shots starts the app (--cmd) or uses a running one (--url), waits until it answers, and screenshots each route at
desktop (1440×900) and phone (390×844) width, light and dark when the app has a dark scheme, through shot.py's
headless Chromium; a page whose text holds a private string (secrets, the user's private terms, home paths, private
IPs, emails, internal hosts, the machine's logins) is refused and named by kind, never shot. diagram draws a spec's
nodes, edges and groups as a dark and a light SVG, laid out by rank (never by hand), in the repo's own tokens or the
Board look; check holds a README's images to their files, alt text, dark/light pairs, size budgets and private text.
The readme-visuals skill is the procedure around it."""
import fnmatch
import html
import json
import os
import re
import shlex
import shutil
import signal
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

from sampo import core as c
from sampo import killsafe

VIEWS = (("desktop", (1440, 900)), ("phone", (390, 844)))
SCREENS, DIAGRAMS = os.path.join("docs", "assets", "screens"), os.path.join("docs", "assets", "diagrams")
RECORD = "shots.json"  # T-4006: in SCREENS, each shot's route, view size, scheme and the command that remakes it
RASTER_KB, SVG_KB = 400, 150  # check's budgets per file
READY_S, WAIT_FOR_S = 60, 15
MAX_ROUTES, MAX_NODES, MAX_EDGES, MAX_GROUPS = 12, 80, 160, 12
MAX_READ = 200_000  # bytes of one source file the plan reads
BOARD_TOKENS = os.path.join(c.PLUGIN_ROOT, "web", "live", "board-tokens.json")
ACCENTS = ("cyan", "yellow", "pink", "green", "violet", "orange")  # the Board's panel accents, in panel order


def _board():
    """The Board look (the live page's dense dark kit, T-3659) from its board-tokens.json; these values when it can't
    be read. Each light accent is dark enough for text on white, each dark one bright on the near-black."""
    try:
        with open(BOARD_TOKENS, encoding="utf-8") as f:
            kit = json.load(f)
        return {t: {"bg": kit[t]["bg"], "panel": kit[t]["panel"], "line": kit[t]["line"], "ink": kit[t]["ink"],
                    "muted": kit[t]["muted"], "accents": [kit[t][a] for a in ACCENTS]} for t in ("dark", "light")}
    except (OSError, ValueError, KeyError, TypeError):
        return {"dark": {"bg": "#0A0D13", "panel": "#0F141D", "line": "#253043", "ink": "#E6EAF2", "muted": "#8D97AB",
                         "accents": ["#22D3EE", "#F5C542", "#FF4FA0", "#3DDC84", "#9D8CFF", "#4FA3FF"]},
                "light": {"bg": "#F3F5F9", "panel": "#FFFFFF", "line": "#D3DAE6", "ink": "#0E1420", "muted": "#566176",
                          "accents": ["#0A7189", "#8A6100", "#C2186B", "#127544", "#5B47D1", "#1D63C4"]}}


BOARD = _board()


# ---------------------------------------------------------------- privacy

_INTERNAL = c.lazy(r"(?i)(?<![\w.-])(?:[a-z0-9-]+\.)+(?:home|lan|local|internal|localdomain|corp|intranet|private|test)"
                   r"(?![\w-]|\.[a-z0-9])")
_DOC_MAIL = c.lazy(r"(?i)@(?:[\w-]+\.)*(?:example\.(?:com|org|net)|example|invalid)$")


def _mask(value):
    """Enough of a found value to find it on the page, never the whole of it."""
    return value[:max(1, min(4, len(value) // 3))] + "…"


def drawing_text(spec):
    """T-9983: keep the complete JSON scan and also screen the strings as the drawing receives them.
    JSON quotes and backslashes would otherwise hide a term before XML escaping or label clipping."""
    raw = json.dumps(spec, ensure_ascii=False)
    if "\\" not in raw:
        return raw

    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, (list, tuple, dict)):
            for part in value:
                yield from strings(part)
                if isinstance(value, dict):
                    yield from strings(value[part])
    return raw + "\n" + "\n".join(strings(spec))


def private_hits(text):
    """[(kind, a masked hint)] for each private string in text, a kind's first find only: secret (kind only), private
    (the user's sampo private terms), home, ip (private ranges: 10/8, 172.16/12, 192.168/16, CGNAT, link-local), email
    (not example.com/org/net), domain (an internal TLD: .home .lan .local .internal .test …) and login (the machine's)."""
    from sampo import profile
    if not isinstance(text, str) or not text:
        return []
    found = {}
    if c.secret_kinds(text):
        found["secret"] = ""  # a secret's own characters never reach the terminal
    terms = tuple(c.private_terms())
    for rx, _ in c._private_res(terms) if terms else ():
        m = rx.search(text)
        if m:
            found.setdefault("private", _mask(m.group(0)))
    home = os.path.expanduser("~").rstrip("/")
    m = c._HOMES.search(text) or c._CLAUDE_HOMES.search(text)
    if m or (len(home) > 1 and home in text):
        found["home"] = _mask(m.group(0) if m else home)
    for m in c._IPV4.finditer(text):
        a, b, *rest = (int(x) for x in m.groups())
        if max(a, b, *rest) <= 255 and (a == 10 or (a, b) in ((192, 168), (169, 254)) or a == 172 and 16 <= b <= 31
                                        or a == 100 and 64 <= b <= 127):
            found.setdefault("ip", _mask(m.group(0)))
    for m in profile._EMAIL.finditer(text):
        if not _DOC_MAIL.search(m.group(0)):
            found.setdefault("email", _mask(m.group(0)))
    m = _INTERNAL.search(text)
    if m:
        found["domain"] = _mask(m.group(0))
    rx = profile._login_re(profile._logins())
    m = rx and rx.search(text)
    if m:
        found["login"] = _mask(m.group(0))
    return sorted(found.items())


def _said(hits):
    return ", ".join(f"{k} ({v})" if v else k for k, v in hits)


# ---------------------------------------------------------------- the repo

_SKIP_DIR = c.lazy(r"(^|/)(node_modules|dist|build|vendor|third_party|\.next|\.svelte-kit|site-packages|__pycache__|"
                   r"tests?|spec|fixtures|docs?|examples?)/")
_CODE_EXT = (".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".html", ".vue", ".svelte", ".astro")
_PY_ROUTE = c.lazy(r"@(\w+)\.(get|post|put|patch|delete|route|api_route|websocket)\(\s*[rbuf]?['\"]([^'\"]*)['\"]"
                   r"([^)\n]*)")
_JS_ROUTE = c.lazy(r"\b(?:app|router|server)\.(get|post|put|patch|delete|all|use)\(\s*['\"`](/[^'\"`]*)['\"`]")
_DJANGO = c.lazy(r"\b(?:re_)?path\(\s*r?['\"]\^?([^'\"$]*)\$?['\"]")
_JSX_ROUTE = c.lazy(r"<Route\b[^>]*?\bpath=['\"{`]+([^'\"}`]+)")
_HASH = c.lazy(r"""['"`](#/[\w-]+(?:/[\w-]+)*)/?['"`]""")  # a whole literal: "#/watch", never "#/tv/${id}"
_PREFIX = c.lazy(r"\bAPIRouter\([^)]*prefix\s*=\s*['\"]([^'\"]+)['\"]|\bBlueprint\([^)]*url_prefix\s*=\s*['\"]([^'\"]+)")
_ARGPARSE = c.lazy(r"\badd_parser\(\s*['\"]([\w-]+)['\"]")
_CLICK = c.lazy(r"@[\w.]+\.command\(\s*(?:name\s*=\s*)?['\"]([\w-]+)['\"]")
_PAGES_DIR = c.lazy(r"(?:^|/)(?:src/)?pages/(.+)\.(?:jsx?|tsx?|mdx?|vue|astro|svelte)$")  # Next, Nuxt, Astro
_PAGE_DIR = c.lazy(r"(?:^|/)(?:src/)?(?:app|routes)/((?:[^/]+/)*)\+?page\.(?:jsx?|tsx?|mdx?|svelte)$")  # Next app/, SvelteKit
_FASTAPI = c.lazy(r"(?m)^(\w+)\s*=\s*FastAPI\(")
_FLASK = c.lazy(r"(?m)^(\w+)\s*=\s*Flask\(")
_SERVICE = c.lazy(r"(?i)\b(sqlite3?|postgres(?:ql)?|psycopg2?|mysql|mariadb|redis|mongo(?:db)?|kafka|rabbitmq|"
                  r"elasticsearch|boto3|celery|ollama|openai|anthropic)\b")
_COMPOSE = c.lazy(r"(?m)^services:\s*\n((?:[ \t]+.*\n|\s*\n)*)")


def repo_root(start=None):
    """The git checkout around start (the working folder by default), else start itself."""
    start = os.path.abspath(start or os.getcwd())
    top = c._git(start, "rev-parse", "--show-toplevel").strip()
    return top if top and os.path.isdir(top) else start


def _files(root):
    """The repo's files (tracked and new, never ignored), relative; a walk when it isn't a git checkout."""
    out = c.git_paths(c._git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", timeout=20, fail=None))
    if out:
        return out[:50_000]
    # display only: an unreadable listing (None) takes the same walk as an empty one, as a folder that isn't a checkout does
    found = []
    for d, dirs, names in os.walk(root):
        dirs[:] = sorted(x for x in dirs if (not x.startswith(".") or x == ".github") and x != "node_modules")
        found += [os.path.relpath(os.path.join(d, n), root) for n in sorted(names)]
        if len(found) > 50_000:
            break
    return found


def _read(root, rel, cap=MAX_READ):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
            return f.read(cap)
    except OSError:
        return ""


def _add(seen, out, item):
    if item and item not in seen:
        seen.add(item)
        out.append(item)


def scan(root, parts=False, *, local_only=False):
    """{pages, api, cli, entry, services, surfaces, start} what a README's figures can show, read from the source, and
    with parts=True (T-3733, only sampo panels plan: it reads up to PART_FILES more files) {queues, jobs, stores,
    pipelines, tests, test_cmd, deploy, commands, deps, route_file, totals}."""
    from sampo import map as smap
    from sampo import mission
    files = _files(root)
    if local_only:
        files = [f for f in files if not os.path.isabs(f) and ".." not in f.split(os.sep)
                 and os.path.isfile(os.path.join(root, f)) and os.path.realpath(os.path.join(root, f)) == os.path.join(root, f)]
    pages, api, cli_cmds, seen = [], [], [], set()
    services, apps = [], []
    route_file, cmd_files = "", {}  # T-3733: where the first route and each command were read, for sampo panels plan
    for rel in files:
        low = rel.lower()
        if not low.endswith(_CODE_EXT) or _SKIP_DIR.search(low) or c.TESTISH.search(rel) or ".min." in low:
            continue
        found_before = len(pages) + len(api)
        page = _page_file(rel)
        if page:
            _add(seen, pages, page)
        if os.path.basename(low) == "index.html":
            _add(seen, pages, "/")  # a static page or an app's shell: served at the start page
        if not route_file and len(pages) + len(api) > found_before:
            route_file = rel  # file-routed pages need a citation even without a handler literal
        text = _read(root, rel)
        if not text:
            continue
        py = low.endswith(".py")
        pre = _PREFIX.search(text) if py else None
        prefix = (pre.group(1) or pre.group(2)) if pre else ""
        for owner, method, path, rest in _PY_ROUTE.findall(text) if py else ():
            listed = re.search(r"methods\s*=\s*[\[(]([^\])]*)", rest)
            gets = "GET" in listed.group(1).upper() if listed else method in ("get", "route", "api_route")
            _sort(((prefix if owner != "app" else "") + path) or "/", gets, pages, api, seen)
        for method, path in _JS_ROUTE.findall(text) if not py else ():  # @router.get("/x") reads as JS too
            if method != "use":
                _sort(path, method in ("get", "all"), pages, api, seen)
        if os.path.basename(low) == "urls.py":
            for path in _DJANGO.findall(text):
                _sort("/" + path.lstrip("/"), True, pages, api, seen)
        for path in _JSX_ROUTE.findall(text):
            _sort(path if path.startswith("/") else "/" + path, True, pages, api, seen)
        for path in _HASH.findall(text):
            _add(seen, pages, path)
        if not route_file and len(pages) + len(api) > found_before:
            route_file = rel
        for name in _ARGPARSE.findall(text) + _CLICK.findall(text):
            cmd_files.setdefault(name, rel)
            _add(seen, cli_cmds, name)
        if py:
            for rx, kind in ((_FASTAPI, "fastapi"), (_FLASK, "flask")):
                m = rx.search(text)
                if m:
                    apps.append((kind, rel, m.group(1)))
    manifests = {}
    for rel in files:
        base = os.path.basename(rel)
        if base in ("package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod", "Dockerfile",
                    "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml", "manage.py") \
                and not _SKIP_DIR.search(rel.lower()):
            if base not in manifests or rel.count("/") < manifests[base].count("/"):  # the root's own before a subfolder's
                manifests[base] = rel
    for base in ("package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod"):
        text = _read(root, manifests[base]) if base in manifests else ""
        for m in _SERVICE.finditer(text):
            _add(seen, services, m.group(1).lower())
        if base == "package.json" and text:
            try:
                bins = json.loads(text).get("bin")
            except ValueError:
                bins = None
            for name in (bins if isinstance(bins, dict) else {}):
                _add(seen, cli_cmds, name)
        if base == "pyproject.toml":
            block = re.search(r"(?ms)^\[project\.scripts\]\s*\n(.*?)(?=^\[|\Z)", text)
            for name in re.findall(r"(?m)^([\w-]+)\s*=", block.group(1) if block else ""):
                _add(seen, cli_cmds, name)
    for base in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"):
        m = _COMPOSE.search(_read(root, manifests[base])) if base in manifests else None
        for name in re.findall(r"(?m)^  ([\w.-]+):\s*$", m.group(1) if m else ""):
            _add(seen, services, name)
    # the start page first, then paths before hash routes, top-level sections before deep ones, a search page last
    pages.sort(key=lambda r: (r != "/", r.startswith("#"), r.count("/"), "search" in r))
    try:
        surfaces = mission.surfaces(root)
    except c.PolicyError:  # display only: an unlisted repo shows no surfaces, as the figures show none it can't read
        surfaces = []
    found = {"pages": pages[:200], "api": api[:500], "cli": cli_cmds[:200],  # ponytail: caps against a runaway scan
             "entry": [f for f in files if smap._ENTRY.search(f) and c.CODE.search(f) and not f.endswith(".html")
                       and not _SKIP_DIR.search(f.lower())][:8],
             "services": services[:12], "surfaces": surfaces,
             "start": _start(root, files, manifests, apps)}
    return dict(found, **_parts(root, files, manifests, found, route_file, cmd_files)) if parts else found


def _page_file(rel):
    """The route a file-routed page serves (pages/about.tsx, app/about/page.tsx, src/routes/about/+page.svelte), or
    None: an API file, a _app or a [param] route has no screen to shoot."""
    m = _PAGES_DIR.search(rel)
    if m:
        parts = m.group(1).split("/")
        parts = parts[:-1] if parts[-1] == "index" else parts
    else:
        m = _PAGE_DIR.search(rel)
        parts = [x for x in (m.group(1).split("/") if m else []) if x and not (x[0] == "(" and x[-1] == ")")]
    if not m or parts[:1] == ["api"] or any(x.startswith("_") or "[" in x for x in parts):
        return None
    return "/" + "/".join(parts)


def _sort(path, page, pages, api, seen):
    """A route to pages (a GET screen) or api (an API route, or a GET with a path parameter: no value to shoot)."""
    if re.search(r"(^|/)api(/|$)|\.(json|xml|txt)$", path) or not page:
        _add(seen, api, path)
    elif not re.search(r"[{<:*\[]", path):
        _add(seen, pages, path)


def _start(root, files, manifests, apps):
    """A command that starts the app locally, or None: package.json's dev or start script, a FastAPI or Flask app,
    Django's runserver, or a static index.html at the root."""
    pkg = _read(root, manifests["package.json"]) if "package.json" in manifests else ""
    try:
        scripts = json.loads(pkg).get("scripts") or {} if pkg else {}
    except ValueError:
        scripts = {}
    if isinstance(scripts, dict) and ("dev" in scripts or "start" in scripts):
        where = os.path.dirname(manifests["package.json"])
        tool = "pnpm" if "pnpm-lock.yaml" in files else "yarn" if "yarn.lock" in files else "npm"
        run = f"{tool} run dev" if "dev" in scripts else f"{tool} start"
        return f"cd {shlex.quote(where)} && {run}" if where else run  # quoted: sampo visuals runs it unread (T-5279)
    for kind, rel, var in apps:
        mod = os.path.splitext(rel)[0]
        if kind == "fastapi":
            d = os.path.dirname(rel)
            return f"uvicorn {'--app-dir ' + shlex.quote(d) + ' ' if d else ''}{shlex.quote(os.path.basename(mod) + ':' + var)} --port 8000"
        return f"python3 -m flask --app {shlex.quote(rel)} run --port 8000"
    if "manage.py" in manifests:
        return f"python3 {shlex.quote(manifests['manage.py'])} runserver 127.0.0.1:8000"
    if "index.html" in files:
        return "python3 -m http.server 8000 --bind 127.0.0.1"
    return None


# T-5279 review: what a script starts outside its own process group: a container, a service, a process put in the background.
# App.stop ends the group only, so whatever these start would run on after the shots.
_STAYS = c.lazy(r"\b(?:docker(?:-compose)?|podman|nerdctl|compose|kubectl|minikube|vagrant|systemctl|launchctl|pm2|forever|"
                r"supervisord|supervisorctl|nohup|setsid|disown|daemonize|start-stop-daemon|tmux|screen|brew|supabase|"
                r"make|just|task|foreman|honcho|sudo)\b|--(?:daemon|detach|background)\b|(?<![&>])&(?![&>\d])|\bservice\s+\w+\s+start\b")
_SHELL_FILE = c.lazy(r"(?:^|[;&|]\s*)(?:\.{0,2}/|(?:ba|z|da)?sh\s)|\S\.(?:sh|bash|zsh)\b")


def stays_in_its_group(root, start):
    """Whether stopping a found start command ends all it starts, as far as its text says: False for a package script that
    (itself, before or after it, or through another script it names) starts a container or a service, puts something in the
    background, or hands over to a shell file, make and the like, whose text is not read here."""
    words = shlex.split(start)
    where = words[1] if words[:1] == ["cd"] else ""
    if not any(w in c.NODE_TOOLS for w in words):
        return True  # one server Sampo named itself: flask, uvicorn, manage.py, http.server
    try:
        scripts = json.loads(_read(root, os.path.join(where, "package.json"))).get("scripts") or {}
    except (ValueError, AttributeError):
        return False
    todo, seen = [words[-1]], set()
    while todo:
        name = todo.pop()
        for part in (name, "pre" + name, "post" + name):
            text = scripts.get(part)
            if part in seen or not isinstance(text, str):
                continue
            seen.add(part)
            if _STAYS.search(text) or _SHELL_FILE.search(text):
                return False
            todo += [s for w in re.findall(r"[\w:.*-]+", text) for s in scripts if fnmatch.fnmatchcase(s, w)]  # run-p "dev:*" too
    return bool(seen)


# T-3733: the parts a panel can picture besides routes and services: queues, scheduled jobs, stores, pipelines, tests,
# deploy files and commands. Each item names the file it was read from, so a panel never shows a part it can't cite.
_VENDOR = c.lazy(r"(^|/)(node_modules|vendor|third_party|site-packages|dist|build|\.next)/")
_PART_EXT = (".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".sql", ".prisma")
_CELERY_TASK = c.lazy(r"(?m)^@[\w.]*(?:shared_task|task)\b[^\n]*\n(?:@[^\n]*\n)*(?:async )?def (\w+)")
_CELERY_APP = c.lazy(r"\bCelery\(\s*['\"]([^'\"]+)")
_CELERY_IMPORT = c.lazy(r"(?m)^\s*(?:from\s+celery\b|import\s+celery\b)")
_CELERY_PKG = c.lazy(r"(?i)\bcelery\b")
_DELAY = c.lazy(r"\b(\w+)\.(?:delay|apply_async)\(")
_BULL_QUEUE = c.lazy(r"(?:(\w+)\s*=\s*)?new\s+Queue\(\s*['\"`]([^'\"`]+)['\"`]")
_BULL_WORKER = c.lazy(r"new\s+Worker\(\s*['\"`]([^'\"`]+)['\"`]")
_BULL_ADD = c.lazy(r"\b(\w+)\.add\(\s*['\"`]([^'\"`]+)['\"`]")
_CRON = c.lazy(r"\b(?:cron\.schedule|schedule\.scheduleJob|\w+\.add_job)\(\s*(?:['\"`][^'\"`]*['\"`]\s*,\s*)?(\w+)")
_SCHEDULED = c.lazy(r"(?m)^@\w+\.scheduled_job\([^\n]*\n(?:@[^\n]*\n)*(?:async )?def (\w+)")
_STORE = c.lazy(r"(?im)create\s+table|__tablename__|declarative_base|\b(?:db|models)\.Model\b|mongoose\.(?:model|Schema)|"
                r"new\s+Schema\(|sql\.Open\(|\*sql\.DB|gorm\.Model|^model\s+\w+\s*\{")
_STRUCT = c.lazy(r"(?i)^\s*(?:class\s+\w+\([\w., ]*(?:base|model|schema|document|table)\w*|create\s+table\b|__tablename__|type\s+\w+\s+struct|model\s+\w+\s*\{|"
                 r"(?:const|let|var)\s+\w+\s*=\s*(?:new\s+)?(?:mongoose|Schema)|\w+\s*=\s*(?:db\.)?(?:Column|models\.\w+Field)\()")
_COBRA = c.lazy(r"(?s)\b(\w+)\s*=\s*&cobra\.Command\{[^}]*?\bUse:\s*\"([\w-]+)")
_TEST_COUNT = {".py": c.lazy(r"(?m)^\s*(?:async\s+)?def\s+test\w*\("), ".go": c.lazy(r"(?m)^func\s+Test\w+\("),
               ".rs": c.lazy(r"(?m)^\s*#\[test\]"),
               "js": c.lazy(r"(?m)^\s*(?:test|it)(?:\.\w+)*\(\s*['\"`]")}
_CI_NOT_A_NAME = ("async", "function", "lambda", "def")
_DEP_NAME = {"psycopg": "postgres", "psycopg2": "postgres", "postgresql": "postgres", "mongo": "mongodb", "sqlite3": "sqlite"}
PART_FILES, PART_READ = 2000, 100_000  # ponytail: a repo's worth of files at most, and a slice of each


def _dep(name):
    n = name.lower()
    return _DEP_NAME.get(n, n)


def _compose(text):
    """[{name, image, lines}]: each service of a compose file, with the lines of config it takes."""
    m = _COMPOSE.search(text + "\n")
    out, cur = [], None
    for line in (m.group(1) if m else "").splitlines():
        head = re.match(r"^  ([\w.-]+):\s*$", line)
        if head:
            cur = {"name": head.group(1), "image": "", "lines": 0}
            out.append(cur)
        elif cur is not None and line.strip():
            cur["lines"] += 1
            image = re.match(r"\s+image:\s*['\"]?([^\s'\"#]+)", line)
            if image:
                cur["image"] = image.group(1)
    return out[:20]


def _stages(text):
    """[{name, lines}]: a Dockerfile's build stages (FROM ... AS name), each with its instruction lines."""
    out = []
    for line in text.splitlines():
        head = re.match(r"(?i)FROM\s+\S+(?:\s+AS\s+(\S+))?", line)
        if head:
            out.append({"name": head.group(1) or f"stage {len(out) + 1}", "lines": 0})
        elif out and line.strip() and not line.lstrip().startswith("#"):
            out[-1]["lines"] += 1
    return out[:10]


def _pipeline(rel, text):
    """The stages of a CI file: a GitHub workflow's jobs in file order, a GitLab file's stages list."""
    if rel.endswith(".gitlab-ci.yml"):
        m = re.search(r"(?m)^stages:\s*\n((?:[ \t]*-[^\n]*\n)+)", text + "\n")
        return [x.strip(" '\"") for x in re.findall(r"(?m)^\s*-\s*(.+)$", m.group(1))] if m else []
    m = re.search(r"(?m)^jobs:\s*\n((?:[ \t]+.*\n|[ \t]*\n)*)", text + "\n")
    return re.findall(r"(?m)^  ([\w.-]+):\s*$", m.group(1)) if m else []


def _test_cmd(root, tests, manifests):
    """The command that runs the repo's tests, from what the tests are written in."""
    exts = [os.path.splitext(t["file"])[1] for t in tests]
    top = max(set(exts), key=exts.count) if exts else ""
    if top == ".go":
        return "go test ./..."
    if top == ".rs":
        return "cargo test"
    if top == ".py":
        unit = any("import unittest" in _read(root, t["file"], 4000) for t in tests[:3] if t["file"].endswith(".py"))
        return "python3 -m unittest" if unit else "pytest"
    try:
        script = json.loads(_read(root, manifests.get("package.json", ""))).get("scripts", {}).get("test")
    except (ValueError, AttributeError):
        script = None
    return script if isinstance(script, str) and 0 < len(script) <= 40 and "no test specified" not in script else "npm test"


def _parts(root, files, manifests, found, route_file, cmd_files):
    """{queues, jobs, stores, pipelines, tests, test_cmd, deploy, commands, deps, route_file}: the parts besides routes."""
    tasks, app, queues_js, workers, adds, delays = [], "", [], {}, [], {}
    jobs, stores, pipelines, tests, commands = [], [], [], [], []
    # T-14907: a @task is a Celery task only where Celery is in play: the file imports it, or the project lists it
    celery_pkg = any(_CELERY_PKG.search(_read(root, manifests[b])) for b in ("pyproject.toml", "requirements.txt") if b in manifests)
    for rel in files:
        base = os.path.basename(rel)
        if (rel.startswith(".github/workflows/") and base.lower().endswith((".yml", ".yaml"))) or base == ".gitlab-ci.yml":
            stages = _pipeline(rel, _read(root, rel, PART_READ))
            if stages:
                pipelines.append({"file": rel, "name": base, "stages": stages[:12]})
    seen = 0
    for rel in files:
        low = rel.lower()
        ext = os.path.splitext(low)[1]
        if ext not in _PART_EXT or _VENDOR.search(low) or ".min." in low:
            continue
        seen += 1
        if seen > PART_FILES:
            break
        text = _read(root, rel, PART_READ)
        if not text:
            continue
        if c.TESTISH.search(rel):
            rx = _TEST_COUNT.get(ext) or (_TEST_COUNT["js"] if ext in c.JS_TAILS else None)
            n = len(rx.findall(text)) if rx else 0
            if n:
                tests.append({"file": rel, "count": n})
            continue
        if _SKIP_DIR.search(low):
            continue
        if ext == ".py":
            if celery_pkg or _CELERY_IMPORT.search(text):
                tasks += [(n, rel) for n in _CELERY_TASK.findall(text)]
            app = app or (_CELERY_APP.search(text).group(1) if _CELERY_APP.search(text) else "")
            for name in _DELAY.findall(text):
                delays[name] = delays.get(name, 0) + 1
            jobs += [{"name": n, "file": rel} for n in _SCHEDULED.findall(text)]
        if ext in (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".py"):
            jobs += [{"name": n, "file": rel} for n in _CRON.findall(text) if n not in _CI_NOT_A_NAME]
        if ext in c.JS_TAILS:
            queues_js += [(v, q, rel) for v, q in _BULL_QUEUE.findall(text)]
            for q in _BULL_WORKER.findall(text):
                workers.setdefault(q, rel)
            adds += [(v, j, rel) for v, j in _BULL_ADD.findall(text)]
        if ext == ".go":
            for var, use in _COBRA.findall(text):
                if var.lower() not in ("rootcmd", "root"):
                    commands.append({"name": use, "file": rel})
        if _STORE.search(text):
            stores.append({"file": rel, "lines": _structure(text)})
    queues = _queues(tasks, app, delays, queues_js, workers, adds)
    return {"queues": queues[:6], "jobs": jobs[:12],
            "stores": stores[:6], "pipelines": pipelines[:4],
            # what the lists above were cut from: a panel says "30 test files", not the 12 kept
            "totals": {"queues": len(queues), "jobs": len({j["name"] for j in jobs}), "stores": len(stores),
                       "tests": len(tests), "test_count": sum(t["count"] for t in tests)},
            "tests": sorted(tests, key=lambda t: (os.path.basename(t["file"]), t["file"]))[:12],
            "test_cmd": _test_cmd(root, tests, manifests) if tests else "",
            "deploy": _deploy(root, files, manifests),
            "commands": (commands + [{"name": n, "file": cmd_files.get(n) or manifests.get("package.json")
                                      or manifests.get("pyproject.toml") or ""} for n in found["cli"]])[:12],
            "deps": _deps(root, manifests), "route_file": route_file}


def _structure(text):
    """The lines that say what a store holds (a class, a table, a struct), never a value: a line with private text is out."""
    return [x.rstrip() for x in text.splitlines() if _STRUCT.search(x) and not private_hits(x)][:12]


def _queues(tasks, app, delays, queues_js, workers, adds):
    """[{kind, name, file, worker, jobs: [{name, calls, file}]}]: a Celery app's tasks and each BullMQ queue's jobs, with
    how many places enqueue each (the call sites: a count, never a rate)."""
    out, seen = [], set()
    if tasks:
        where = max(sorted({f for _, f in tasks}), key=lambda f: sum(1 for _, g in tasks if g == f))
        out.append({"kind": "celery", "name": app or "celery", "file": where, "worker": where,
                    "jobs": [{"name": n, "calls": delays.get(n, 0), "file": f} for n, f in tasks][:20]})
    for var, qname, rel in queues_js:
        if qname in seen:
            continue
        seen.add(qname)
        counts, first = {}, {}
        for v, job, f in adds:
            if var and v == var:
                counts[job] = counts.get(job, 0) + 1
                first.setdefault(job, f)
        out.append({"kind": "bullmq", "name": qname, "file": rel, "worker": workers.get(qname, ""),
                    "jobs": [{"name": j, "calls": n, "file": first[j]} for j, n in counts.items()][:20]})
    return out


_COMPOSE_FILES = ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml")


def _deploy(root, files, manifests):
    """[{kind: compose, file, services} and {kind: dockerfile, file, stages}]: how the repo is run in containers."""
    out = []
    for base in _COMPOSE_FILES:
        services = _compose(_read(root, manifests[base], PART_READ)) if base in manifests else []
        if services:
            out.append({"kind": "compose", "file": manifests[base], "services": services})
            break
    if "Dockerfile" in manifests:
        out.append({"kind": "dockerfile", "file": manifests["Dockerfile"],
                    "stages": _stages(_read(root, manifests["Dockerfile"], PART_READ))})
    return out


def _deps(root, manifests):
    """[{name, file}]: the datastores, brokers and APIs the manifests and compose images name, one name each."""
    out, seen = [], set()

    def add(name, rel):
        n = _dep(name)
        if n not in seen:
            seen.add(n)
            out.append({"name": n, "file": rel})
    for base in ("package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "go.mod"):
        for m in _SERVICE.finditer(_read(root, manifests[base]) if base in manifests else ""):
            add(m.group(1), manifests[base])
    for base in _COMPOSE_FILES:
        for svc in _compose(_read(root, manifests[base], PART_READ)) if base in manifests else ():
            m = _SERVICE.search(svc["image"])
            if m:
                add(m.group(1), manifests[base])
    return out[:12]


def figures(found, name):
    """[{kind, what, where}]: the product first, then how it works, then what it costs."""
    out, pages = [], found["pages"]
    if pages:
        out.append({"kind": "screenshot", "what": f"the start page ({pages[0]}), desktop and phone, dark and light",
                    "where": "top, under the title: what the product looks like"})
        out += [{"kind": "screenshot", "what": f"the {p} screen, desktop", "where": "Features, beside its section"}
                for p in pages[1:4]]
    elif found["cli"]:
        out.append({"kind": "terminal", "what": f"a real run of {name} {found['cli'][0]} and what it prints",
                    "where": "top, under the title: what using it looks like"})
    parts = [x for x in (c.joinmore(found["entry"], 3),
                         f"{len(found['api'])} API routes" if found["api"] else "",
                         f"commands {c.joinmore(found['cli'], 4)}" if found["cli"] else "",
                         f"services {c.joinmore(found['services'], 5)}" if found["services"] else "") if x]
    out.append({"kind": "diagram", "what": "architecture: " + ("; ".join(parts) or "the main parts and what talks to "
                                                                                    "what"),
                "where": "How it works"})
    if pages and found["api"]:
        flow = f"a request's path: {pages[0]} → {found['api'][0]} → its work → what it stores"
    elif found["cli"]:
        flow = f"a command's path: {found['cli'][0]} → its steps → what it writes"
    else:
        flow = "the main flow, input to output"
    out.append({"kind": "diagram", "what": "flow: " + flow, "where": "How it works, under the architecture"})
    out.append({"kind": "chart", "what": "what it costs: install size, dependencies, time or memory of a real run "
                                         "(measured, never estimated)", "where": "Requirements or Performance"})
    return out


def plan(root, *, local_only=False):
    found = scan(root, local_only=local_only)
    name = os.path.basename(root.rstrip("/"))
    routes = ",".join(found["pages"][:6]) or "/"  # not a list: --routes' value; plan_text lists every page
    cmd = found["start"] or "<the command that starts it>"
    nxt = [f'sampo readme shots --cmd "{cmd}" --routes {routes}' if found["pages"] or found["start"] else
           "sampo readme shots --url <where it runs> --routes /",
           f"sampo readme diagram {DIAGRAMS}/architecture.json  (write the spec: nodes, edges, groups)",
           "sampo readme check"]
    return dict(found, name=name, figures=figures(found, name), next=nxt)


def plan_text(got):
    head = (f"sampo readme plan: {got['name']}" + (f" ({', '.join(got['surfaces'])})" if got["surfaces"] else "")
            + f": {len(got['pages'])} page routes, {len(got['api'])} API routes, {len(got['cli'])} commands")
    lines = [head]
    if got["pages"]:
        lines.append("Pages: " + c.joinmore(got["pages"], MAX_ROUTES, " ", "--json"))
    lines.append("Figures (kind · what it shows · where in the README):")
    lines += [f"  {i}. {f['kind']} · {f['what']} · {f['where']}" for i, f in enumerate(got["figures"], 1)]
    lines.append("Next:")
    lines += [f"  {x}" for x in got["next"]]
    return "\n".join(lines)


# ---------------------------------------------------------------- shots

_URL = c.lazy(r"https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1?\])(?::\d{2,5})?[^\s'\"<>)]*")
_ANSI = c.lazy(r"\x1b\[[0-9;?]*[A-Za-z]")
TEXT_JS = ("[document.title, document.body ? document.body.innerText : '', Array.from(document.querySelectorAll("
           "'input,textarea')).map(e => e.value).join('\\n')].join('\\n')")


class App:
    """The app --cmd starts: its own process group, its output kept (the last 64 KB) to find its URL and say why it
    stopped; stop() ends the whole group."""

    def __init__(self, cmd, root):
        # A direct visuals or readme invocation need not have passed through a session hook.
        import fmguard
        from sampo import cli
        ctx = cli._guard_ctx(None, None)
        ctx.cwd = os.path.realpath(root)
        ctx.project_root = fmguard.project_root_for(ctx.cwd, ctx.home)
        if block := fmguard.check("Bash", {"command": cmd}, ctx):
            raise c.PolicyError(f"Sampo refused the screenshot command ({block.category})")
        env = dict(os.environ, PYTHONUNBUFFERED="1", NO_COLOR="1", FORCE_COLOR="0", BROWSER="none")
        # shell: --cmd is the user's own command line, as they would type it (cd web && npm run dev)
        self.proc = subprocess.Popen(cmd, shell=True, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, start_new_session=True, env=env)
        self.out = ""
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        for line in iter(self.proc.stdout.readline, b""):
            self.out = (self.out + _ANSI.sub("", line.decode("utf-8", "replace")))[-65536:]

    def url(self):
        m = _URL.search(self.out)
        return m and re.sub(r"//(?:0\.0\.0\.0|\[::\])", "//127.0.0.1", m.group(0))

    def last(self):
        return c.redact(" / ".join(x.strip() for x in self.out.strip().splitlines()[-4:]))[:400]

    def stop(self):
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                killsafe.killpg(self.proc.pid, sig)
            except (ProcessLookupError, PermissionError):
                break
            try:
                self.proc.wait(5)
                break
            except subprocess.TimeoutExpired:
                continue
        self.reader.join(2)


def _answers(url):
    try:
        urllib.request.urlopen(url, timeout=2).close()
        return True
    except urllib.error.HTTPError:
        return True  # it answered: up, whatever it said
    except (urllib.error.URLError, OSError, ValueError):
        return False


class FoundApp(RuntimeError):
    """A found start command whose pages can't be told to be its own. The words are Sampo's, never the app's output."""


def listening():
    """The TCP ports something on this machine listens on now, from /proc or netstat; None when neither can say."""
    out, read = set(), False
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(table, encoding="ascii", errors="replace") as f:
                rows = f.read(4 << 20).splitlines()[1:]
        except OSError:
            continue
        read = True
        out |= {int(f[1].rsplit(":", 1)[1], 16) for f in map(str.split, rows) if len(f) > 3 and f[3] == "0A"}
    if read:
        return out
    try:
        got = subprocess.run(["netstat", "-an"], capture_output=True, text=True, errors="replace", timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    ports = re.findall(r"(?m)^tcp\S*\s+\d+\s+\d+\s+\S*[.:](\d+)\s+.*\bLISTEN", got.stdout)
    return {int(p) for p in ports} if got.returncode == 0 else None


def ready(app, url, timeout):
    """The app's URL once it answers: --url, else the first local URL it prints. RuntimeError when it exits or the
    time runs out."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        at = url or (app and app.url())
        if at and _answers(at):
            return at
        if app and app.proc.poll() is not None:
            raise RuntimeError(f"the app exited ({app.proc.returncode}) before it answered: {app.last() or 'no output'}")
        time.sleep(0.3)
    raise RuntimeError(f"nothing answered at {url or (app and app.url()) or 'a printed local URL'} in {timeout} s"
                       + (f"; its output: {app.last()}" if app and app.last() else ""))


def slug(route, taken):
    raw = urllib.parse.urlsplit(route)
    path = (raw.fragment if route.startswith("#") else raw.path).strip("/")
    s = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(path)[0].lower()).strip("-")[:40] or "home"
    name, i = s, 1
    while name in taken:
        i += 1
        name = f"{s}-{i}"
    taken.add(name)
    return name


def target(base, route):
    if re.match(r"(?i)https?://", route):
        return route
    if route.startswith("#"):
        return base.split("#")[0] + route
    return urllib.parse.urljoin(base, route)


def _chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(body, zlib.crc32(kind)))


def optimise(data):
    """The smallest of Chromium's PNG, an optimiser's (oxipng or optipng when one is on PATH; nothing is installed)
    and an opaque RGB re-encode at zlib 9. ponytail: no filters in the re-encode; oxipng does better when present."""
    import tempfile
    from sampo import img as simg
    best = data
    try:
        im = simg.decode(data)
        n, row = im.width * im.height, im.width * 3
        if im.rgba[3::4] == b"\xff" * n:  # a screenshot is opaque: three channels, not four
            rgb = bytearray(n * 3)
            for ch in range(3):
                rgb[ch::3] = im.rgba[ch::4]
            raw = b"".join(b"\0" + rgb[y * row:(y + 1) * row] for y in range(im.height))
            ihdr = struct.pack(">IIBBBBB", im.width, im.height, 8, 2, 0, 0, 0)
            alt = data[:8] + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b"")
            best = min(best, alt, key=len)
    except ValueError:
        pass
    tool = shutil.which("oxipng") or shutil.which("optipng")
    if tool:
        with tempfile.TemporaryDirectory(prefix="sampo-readme-") as d:
            p = os.path.join(d, "s.png")
            with open(p, "wb") as f:
                f.write(best)
            args = [tool, "-o", "2", "--strip", "safe", p] if "oxipng" in tool else [tool, "-quiet", "-o2", p]
            try:
                subprocess.run(args, capture_output=True, timeout=120, check=True)
                with open(p, "rb") as f:
                    best = min(best, f.read(), key=len)
            except (OSError, subprocess.SubprocessError):
                pass
    return best


def _text(b):
    got = b.call("Runtime.evaluate", b.sid, expression=TEXT_JS, returnByValue=True)
    return str((got.get("result") or {}).get("value") or "")


# T-3870: every picture in view has loaded: a page that asks for its data after its load event draws them later than that
_DRAWN_JS = "[...document.images].every(i => i.complete || i.getBoundingClientRect().top > innerHeight)"


def _drawn(b, also, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        got = b.call("Runtime.evaluate", b.sid, expression=_DRAWN_JS + (f" && {also}" if also else ""), returnByValue=True)
        if (got.get("result") or {}).get("value") is not False:  # false: not yet; anything else can't be waited for
            return True
        time.sleep(0.25)
    return False


def _wait_for(b, text, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if text in _text(b):
            return True
        time.sleep(0.25)
    return False


def picture(rel_dark, rel_light, alt, width=None):
    w = f' width="{width}"' if width else ""
    alt = html.escape(alt, quote=True)
    if rel_dark is None:
        return f'<img alt="{alt}" src="{rel_light}"{w}>'
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{rel_dark}">\n'
            f'  <img alt="{alt}" src="{rel_light}"{w}>\n</picture>')


_SAMPO_SURFACE = re.compile(r"(?:^|[\s;&|(/\"'])(?:sampo|fm|foreman)\s+(?:-\S+\s+(?:[^-\s]\S*\s+)?)*"
                            r"(?:watch|live|board|pane|panels?|factory)\b")  # T-3870 review: fm, a path, and global flags too


def sampo_surface(cmd=None, url=None):
    """T-3870: True when a shot's --cmd starts a Sampo board, pane or live page, or its --url is one: a loopback page
    with the live token or its /api/ and /static/ paths, or the Factory hub. Those show the user's own projects."""
    if cmd and _SAMPO_SURFACE.search(cmd):
        return True
    if not url:
        return False
    u = urllib.parse.urlsplit(url)
    if u.hostname in ("127.0.0.1", "localhost", "::1") and ("t" in urllib.parse.parse_qs(u.query)
                                                            or u.path.startswith(("/api/", "/static/"))):
        return True
    try:
        from sampo.factory import serve as fserve
        hub = fserve.known_hub_url()
    except Exception:  # no Factory recorded: the URL is not its hub
        hub = None
    return bool(hub) and url.startswith(hub)


def shots(root, cmd=None, url=None, routes=None, wait_for=None, timeout=READY_S, out=None, size=None, full=False,
          fixture=None, found=False):
    """{url, shots, snippets, refused, failed, notes}. found: cmd was read from the project's files, not typed: its port must
    be free before it starts, and it must run from its first answer to its last shot (FoundApp otherwise).
    Each route at each view, light then dark; one file per view when
    the two match (no dark scheme). A route whose text holds a private string is refused, and nothing of it written.
    size: the desktop view's (width, height), 1440×900 by default; full: each shot is the whole page, below the fold
    (shot.py's --full, T-6029). fixture: what the app was fed, as the user names it. Each shot's record (route, view,
    size, scheme, the command that remakes it) goes in docs/assets/screens/shots.json beside the shots (T-4006).
    T-3870: with neither cmd nor url, the fixture is a snapshot file and the live page is fed it here. A cmd or url that is
    a Sampo board, pane or live page reads the user's own projects, whatever its fixture is called: refused, nothing written."""
    if sampo_surface(cmd, url):
        raise RuntimeError("this shows your own projects: a Sampo page is shot only from a recording with invented names, "
                           "sampo readme shots --fixture SNAPSHOT.json (without --cmd or --url): nothing was written")
    if not cmd and not url:
        from sampo import live
        try:
            with live.recorded(os.path.join(root, fixture or "")) as page:
                return _shoot(root, None, page, routes or ["/"], wait_for, timeout, out, size, full, fixture, "",
                              "!!document.querySelector('img.bd-picture')")
        except ValueError as e:
            raise RuntimeError(f"--fixture: {e}") from None
    return _shoot(root, cmd, url, routes, wait_for, timeout, out, size, full, fixture,
                  f"--cmd {shlex.quote(cmd)}" if cmd else f"--url {shlex.quote(url)}", found=found)


def _alive(app):
    if app.proc.poll() is not None:
        raise FoundApp(f"the app stopped (exit {app.proc.returncode}) while its address still answered or was being shot")


def _shoot(root, cmd, url, routes, wait_for, timeout, out, size, full, fixture, src, drawn="", found=False):
    from sampo import shot
    out = os.path.abspath(out or os.path.join(root, SCREENS))
    routes = routes or scan(root)["pages"][:6] or ["/"]
    path, why = shot.find_browser("sampo readme shots")
    if not path:
        raise RuntimeError(why)
    views = [(VIEWS[0][0], tuple(size) if size else VIEWS[0][1])] + list(VIEWS[1:])
    res = {"url": None, "shots": [], "snippets": [], "refused": [], "failed": [], "notes": [] if not why else [why]}
    taken_ports = listening() if found else None
    if found and taken_ports is None:
        raise FoundApp("this machine can't say which ports are taken, so another program's page could pass for the app's")
    app = App(cmd, root) if cmd else None
    try:
        with shot.killable():
            res["url"] = base = ready(app, url, timeout)
            if found:
                at = urllib.parse.urlsplit(base)
                port = at.port or (443 if at.scheme == "https" else 80)
                if port in taken_ports:
                    raise FoundApp(f"another program had port {port} before the app started")
                _alive(app)
            os.makedirs(out, exist_ok=True)
            b = shot.shared(path, views[0][1], 1, reduced=True)  # T-3631: one browser per run
            try:
                taken = set()
                for route in routes:
                    recs = []
                    _route(b, base, route, slug(route, taken), out, root, wait_for, res, views, full, recs, drawn)
                    for name, rec in recs:  # T-4006: the command that makes this shot again, route by route
                        rec.update(fixture=fixture or None, cmd=_recipe(src, route, rec, wait_for, fixture, views[0][1]))
                        res.setdefault("records", {})[name] = rec
                if found:
                    _alive(app)
            finally:
                b.close()
    finally:
        if app:
            app.stop()
    if res.get("records"):  # the record is committed beside the shots: its command text gets the same scan
        try:
            hits = _record_hits(res["records"])
        except c.PrivateTermsUnreadable:  # T-4804: not scanned, so not written
            res["notes"].append(f"{RECORD} not written: the private-term list cannot be read (sampo doctor)")
        else:
            if hits:
                res["notes"].append(f"{RECORD} not written: the command or fixture holds private text ({_said(hits)}); "
                                    "name a path or a fixture that is fine to show")
            else:
                _write_records(out, res["records"])
    return res


def parse_size(raw):
    """(width, height) from WxH (x or ×): ValueError unless both are whole numbers within the viewport caps."""
    from sampo import shot
    m = re.fullmatch(r"\s*(\d+)\s*[x×X]\s*(\d+)\s*", raw or "")
    if not m or not (1 <= int(m[1]) <= shot.MAX_WIDTH and 1 <= int(m[2]) <= shot.MAX_HEIGHT):
        raise ValueError(f"WIDTHxHEIGHT, each a whole number (width 1 to {shot.MAX_WIDTH}, height 1 to "
                         f"{shot.MAX_HEIGHT}): {raw!r}")
    return int(m[1]), int(m[2])


def _recipe(src, route, rec, wait_for, fixture, desktop):
    """The command that makes one shot again: a run remakes every view, so it names the run's desktop size (--size
    sizes the desktop view only; the phone view is always 390x844)."""
    w, h = desktop
    parts = ["sampo readme shots", *([src] if src else []), f"--routes {shlex.quote(route)}", f"--size {w}x{h}"]
    if rec["full"]:
        parts.append("--full")
    if wait_for:
        parts.append(f"--wait-for {shlex.quote(wait_for)}")
    if fixture:
        parts.append(f"--fixture {shlex.quote(fixture)}")
    return " ".join(parts)


def _strings(v):
    """Every string in a JSON-like value (keys too), as it is: not escaped the way json.dumps would write it."""
    if isinstance(v, dict):
        return [s for kv in v.items() for x in kv for s in _strings(x)]
    if isinstance(v, (list, tuple)):
        return [s for x in v for s in _strings(x)]
    return [v] if isinstance(v, str) else []


def _record_hits(records):
    """T-8415: the private strings in a record set. Scanned raw: the JSON text escapes a quote or a backslash, so a
    private term holding one is missed there."""
    return private_hits("\n".join(_strings(records)))


def _write_records(out, records):
    """docs/assets/screens/shots.json: each shot's record, merged with the earlier runs' and without the shots
    no longer on disk (a rerun replaces the shots it made, so its record replaces theirs)."""
    path = os.path.join(out, RECORD)
    old = {}
    try:
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        pass
    kept = {k: v for k, v in (old.items() if isinstance(old, dict) else []) if os.path.isfile(os.path.join(out, k))}
    kept.update(records)
    terms = c.private_terms()  # T-7903: read once for the record, not per string
    c.write_atomic(path, json.dumps({k: _public_record(v, terms) for k, v in sorted(kept.items())}, indent=1,
                                    ensure_ascii=False) + "\n")


def _public_record(rec, terms):
    """T-7903: a shot record's strings as the public copy holds them (a home path shows as ~); the shot names, the keys
    the existence check reads, stay as they are. The route is a web path the app serves, so it stays as it is, and the
    command's --routes argument keeps it, so the command still remakes the shot. A record that is not a dict passes through."""
    if not isinstance(rec, dict):
        return rec
    route = rec.get("route") if isinstance(rec.get("route"), str) else None
    out = {}
    for k, v in rec.items():
        if not isinstance(v, str) or k == "route":
            out[k] = v
        elif k == "cmd" and route is not None:
            out[k] = _public_cmd(v, route, terms)
        else:
            out[k] = c.redact_local(v, terms)
    return out


def _public_cmd(cmd, route, terms):
    """The remake command as the public copy holds it: its --routes argument stays as the route is, the rest is redacted."""
    arg = f"--routes {shlex.quote(route)}"
    head, found, tail = cmd.partition(arg)
    if not found:
        return c.redact_local(cmd, terms)
    return c.redact_local(head, terms) + arg + c.redact_local(tail, terms)


def _route(b, base, route, name, out, root, wait_for, res, views=VIEWS, full=False, recs=None, drawn=""):
    """One route at every view, light then dark; written only once every view has passed the privacy scan.
    recs gets (file name, {route, view, size, scheme, full, ...}) for each file written (T-4006)."""
    from sampo import shot
    at, taken = target(base, route), []
    for view, size in views:
        pngs, title = {}, ""
        for scheme in ("light", "dark"):
            try:
                b.emulate(size, 1, scheme, reduced=True)
                shot.load(b, "about:blank")  # a fresh load each time: a hash route alone fires no load event
                res["notes"] += [f"{route} {view} {scheme}: {n}" for n in shot.load(b, at)]
                if wait_for and not _wait_for(b, wait_for, WAIT_FOR_S):
                    res["notes"].append(f"{route} {view} {scheme}: {wait_for!r} never showed in {WAIT_FOR_S} s")
                if not _drawn(b, drawn, WAIT_FOR_S):
                    res["notes"].append(f"{route} {view} {scheme}: a picture was still loading after {WAIT_FOR_S} s")
                text = _text(b)
                hits = private_hits(text)
                if hits:
                    res["refused"].append({"route": route, "view": view, "scheme": scheme,
                                           "kinds": [k for k, _ in hits], "found": _said(hits)})
                    return  # nothing of the route is written
                title = title or " ".join(text.split("\n", 1)[0].split())[:80]  # TEXT_JS puts document.title first
                if full:
                    pngs[scheme], note = b.full()
                    if note:
                        res["notes"].append(f"{route} {view} {scheme}: {note}")
                else:
                    pngs[scheme] = b.png()
            except c.PrivateTermsUnreadable:  # T-4804: not scanned, so nothing is written; a status of its own
                res["failed"].append({"route": route, "error": c.PRIVATE_UNREADABLE, "private_list": "unreadable"})
                return
            except (OSError, RuntimeError, EOFError, ValueError) as e:
                res["failed"].append({"route": route, "error": shot.safe(str(e))[:300]})
                return
        taken.append((view, pngs, title, size))
    for view, pngs, title, size in taken:
        one = pngs["light"] == pngs["dark"]  # ponytail: an animated page without a dark scheme keeps two near twins
        names = {None: f"{name}-{view}.png"} if one else {s: f"{name}-{view}-{s}.png" for s in ("light", "dark")}
        for stale in {f"{name}-{view}.png", f"{name}-{view}-light.png", f"{name}-{view}-dark.png"} - set(names.values()):
            if os.path.isfile(os.path.join(out, stale)) and not os.path.islink(os.path.join(out, stale)):
                os.unlink(os.path.join(out, stale))  # an earlier run's other form of this view
        for scheme, fname in names.items():
            dest = os.path.join(out, fname)
            c.write_atomic(dest, optimise(pngs[scheme or "light"]))
            res["shots"].append(dest)
            if recs is not None:
                recs.append((fname, {"route": route, "view": view, "size": list(size),
                                     "scheme": scheme or "light and dark", "full": bool(full)}))
        rel = lambda f: os.path.relpath(os.path.join(out, f), root).replace(os.sep, "/")  # noqa: E731
        res["snippets"].append(picture(None if one else rel(names["dark"]), rel(names[None] if one else names["light"]),
                                       f"{title or name}: {route}, {view}", None if view == "desktop" else 300))


# ---------------------------------------------------------------- diagram

FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
GLYPH = 0.62  # a monospace glyph's advance, of its size (Menlo .602, DejaVu .602, Consolas .55): wide errs safe
LABEL, SUB, HEAD, TITLE, EDGE = 13, 11, 11, 16, 10
PX, PY, DOT = 12, 9, 22  # a node's padding, and the room its dot takes on the left
GAP_IN, GAP_RANK, GAP_STACK = 52, 92, 26
PAD, HEADER, MARGIN = 16, 36, 28


def _w(text, size, track=0.0):
    return len(text) * (size * GLYPH + track)


def _n(v):
    return format(round(v, 1), "g")


def _cut(text, n=36):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 1] + "…"


def _layers(name, title, nodes, edges, direction):
    def layer(nid):
        if nid in ("app", "routes"):
            return "entry"
        if nid == "store" or nid.startswith("dep"):
            return "services"
        return "work"

    bodies = [dict(n, group=layer(n["id"])) for n in nodes]
    groups = [dict(id=k, label=label) for k, label in (("entry", "Entry and routes"), ("work", "Work"),
                                                      ("services", "Stores and services"))
              if any(n["group"] == k for n in bodies)]
    return dict(name=name, title=title, direction=direction, nodes=bodies, edges=edges, groups=groups)


def _flow_path(nodes, edges):
    """One longest connected sequence in the small (at most ten nodes) architecture graph."""
    def walk(nid, seen):
        paths = [[e] + walk(e["to"], seen | {e["to"]}) for e in edges
                 if e["from"] == nid and e["to"] not in seen]
        return max(paths, key=len, default=[])

    return max((walk(n["id"], {n["id"]}) for n in nodes), key=len)


def _write_drafts(root, specs, force):
    """Pin each directory while descending. Publish a new spec only if its name is still free."""
    import stat
    written, kept = [], []
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, flags)
    try:
        for folder in DIAGRAMS.split(os.sep):
            try:
                os.mkdir(folder, dir_fd=fd)
            except FileExistsError:
                pass
            child = os.open(folder, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        for filename in specs:
            try:
                mode = os.stat(filename, dir_fd=fd, follow_symlinks=False).st_mode
            except FileNotFoundError:
                continue
            if not stat.S_ISREG(mode):
                raise ValueError(f"{filename} must be a regular file")
            if not force:
                kept.append(filename)
        for filename, spec in specs.items():
            if filename in kept:
                continue
            text = json.dumps(spec, indent=2, ensure_ascii=False) + "\n"
            if force:
                c.write_atomic(filename, text, dirfd=fd)
            else:
                tmp = ".draft-" + os.urandom(12).hex()
                c.write_atomic(tmp, text, dirfd=fd)
                try:
                    os.link(tmp, filename, src_dir_fd=fd, dst_dir_fd=fd)
                except FileExistsError:
                    kept.append(filename)
                    continue
                finally:
                    os.unlink(tmp, dir_fd=fd)
            written.append(filename)
    finally:
        os.close(fd)
    return written, kept


def draft(root, *, force=False, write=True):
    """T-5277. Cite the same files and links as panels plan. Never infer a missing edge."""
    from sampo import panels
    root = os.path.realpath(root)
    panel, parts, skipped = panels._arch(scan(root, parts=True, local_only=True))
    result = dict(architecture=None, flow=None, parts=[], skipped=[], written=[], kept=[], reason="")
    if not panel:
        return dict(result, reason="No linked parts found. No diagrams written.")
    data = panel["data"]
    nodes = [dict(node, file=part["file"]) for node, part in zip(data["nodes"], parts, strict=True)]
    for node in nodes:
        path = os.path.join(root, node["file"])
        if not os.path.isfile(path) or os.path.realpath(path) != path:
            raise ValueError("A diagram source is missing or linked outside the scan")
    arch = _layers("architecture", "How the parts connect", nodes, data["edges"], "LR")
    edges = _flow_path(nodes, data["edges"])
    by_id = {n["id"]: n for n in nodes}
    route = [by_id[edges[0]["from"]]] + [by_id[e["to"]] for e in edges]
    flow = _layers("flow", "One path through the system", route, edges, "TB")
    hits = private_hits(drawing_text([arch, flow, parts]))
    if hits:
        raise ValueError(f"the diagram draft holds private text: {_said(hits)}")
    result.update(architecture=arch, flow=flow, parts=parts, skipped=skipped)
    if write:
        result["written"], result["kept"] = _write_drafts(root, {"architecture.json": arch, "flow.json": flow}, force)
    return result


def load_spec(path):
    """The spec, checked: ValueError names the first problem."""
    try:
        with open(path, encoding="utf-8") as f:
            spec = json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"can't read {path}: {e}") from None
    if not isinstance(spec, dict):
        raise ValueError("the spec is a JSON object: {nodes, edges, groups, title, direction}")
    nodes, edges, groups = spec.get("nodes"), spec.get("edges", []), spec.get("groups", [])
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= MAX_NODES:
        raise ValueError(f"nodes: a list of 1 to {MAX_NODES} {{id, label, sub, group}}")
    if not isinstance(edges, list) or len(edges) > MAX_EDGES or not isinstance(groups, list) or len(groups) > MAX_GROUPS:
        raise ValueError(f"edges: a list of up to {MAX_EDGES} {{from, to, label}}; groups: up to {MAX_GROUPS} "
                         "{id, label, sub}")
    ids, gids = set(), set()
    for g in groups:
        if not isinstance(g, dict) or not isinstance(g.get("id"), str) or not g["id"] or g["id"] in gids:
            raise ValueError(f"group {str(g)[:60]}: each needs its own string id")
        gids.add(g["id"])
    for n in nodes:
        if not isinstance(n, dict) or not isinstance(n.get("id"), str) or not n["id"] or n["id"] in ids:
            raise ValueError(f"node {str(n)[:60]}: each needs its own string id")
        if n.get("group") is not None and n["group"] not in gids:
            raise ValueError(f"node {n['id']}: no group {n['group']!r}")
        ids.add(n["id"])
    for e in edges:
        if not isinstance(e, dict) or e.get("from") not in ids or e.get("to") not in ids:
            bad = [str(e.get(k)) for k in ("from", "to") if isinstance(e, dict) and e.get(k) not in ids]
            raise ValueError(f"edge {str(e)[:80]}: no node {' or '.join(bad) or '(from and to)'}")
    if spec.get("direction", "LR") not in ("LR", "TB"):
        raise ValueError("direction: LR (left to right, the default) or TB (top to bottom)")
    return spec


def _ranks(items, edges):
    """{item: rank}: the longest path to it, back edges (found depth-first in the items' order) left out."""
    out_edges = {i: [] for i in items}
    for a, b in edges:
        if a != b and b not in out_edges[a]:
            out_edges[a].append(b)
    state, back = {}, set()

    def visit(i):
        state[i] = 1
        for j in out_edges[i]:
            if state.get(j) == 1:
                back.add((i, j))
            elif j not in state:
                visit(j)
        state[i] = 2
    for i in items:
        if i not in state:
            visit(i)
    rank = {i: 0 for i in items}
    for _ in range(len(items)):  # relax: at most n rounds on a DAG
        moved = False
        for a in items:
            for b in out_edges[a]:
                if (a, b) not in back and rank[b] < rank[a] + 1:
                    rank[b], moved = rank[a] + 1, True
        if not moved:
            break
    return rank


def _mix(a, b, t):
    from sampo import design
    x, y = design.parse_colour(a), design.parse_colour(b)
    return design.hex_of(tuple(p + (q - p) * t for p, q in zip(x, y)))


def _readable(fg, bgs, toward, need=4.6):
    """fg moved toward `toward` until it reads at `need`:1 on each of bgs."""
    from sampo import design
    for i in range(21):
        col = _mix(fg, toward, i / 20)
        if all(design.contrast(design.parse_colour(col), design.parse_colour(b)) >= need for b in bgs):
            return col
    return toward


def palette(root):
    """{theme: {bg, panel, line, ink, muted, accents}, "source"}: DESIGN.md's ## Tokens (or a tokens.json), else the
    repo's CSS custom properties, read by sampo design and mapped to roles by their names; a role the tokens lack is
    mixed from bg and text; no bg and text: the Board look."""
    from sampo import design
    tokens, source = None, "the Board look"
    for rel in ("DESIGN.md", os.path.join("docs", "DESIGN.md"), "tokens.json", "design-tokens.json"):
        if os.path.isfile(os.path.join(root, rel)):
            try:
                tokens, source = design.read_design(os.path.join(root, rel)), rel
                break
            except (ValueError, OSError):
                continue
    if tokens is None:
        css = [os.path.join(root, f) for f in _files(root) if f.endswith(".css") and ".min." not in f
               and not _SKIP_DIR.search(f.lower())][:20]
        if css:
            try:
                rows = design.extract(css)[0]
                tokens, source = {r["name"]: r for r in rows if r["kind"] == "colour"}, "the repo's CSS custom properties"
            except (ValueError, OSError):
                tokens = None
    out = {"source": source}
    for theme in ("dark", "light"):
        roles = {k: h for k, (_, h) in design.token_roles(tokens, theme == "dark").items()} if tokens else {}
        if "bg" not in roles or "text" not in roles or design.contrast(  # T-3853: roles mixed from many sheets
                design.parse_colour(roles["bg"]), design.parse_colour(roles["text"])) < 4.5:  # can read white on white
            out[theme], out["source"] = dict(BOARD[theme]), "the Board look"
            continue
        bg, ink = roles["bg"], roles["text"]
        panel = roles.get("raised") or _mix(bg, ink, 0.04)
        out[theme] = {"bg": bg, "panel": panel, "line": roles.get("border") or _mix(bg, ink, 0.18), "ink": ink,
                      "muted": _readable(roles.get("muted") or _mix(ink, bg, 0.42), (bg, panel), ink),
                      "accents": list(dict.fromkeys(h for h in (roles.get(k) for k in ("accent", "ok", "warn", "bad"))
                                                    if h)) or [_mix(ink, bg, 0.3)]}
    if out["source"] == "the Board look":
        return {"source": out["source"], "dark": dict(BOARD["dark"]), "light": dict(BOARD["light"])}
    if out["dark"] == out["light"]:  # tokens for one scheme only: the other is the Board's neutrals with these accents
        mine = "dark" if design._luminance(design.parse_colour(out["dark"]["bg"])) < 0.2 else "light"
        other = "light" if mine == "dark" else "dark"
        out[other] = dict(BOARD[other], accents=out[mine]["accents"])
    for theme in ("dark", "light"):  # every stroke and badge at 3:1 at least on its ground (WCAG non-text contrast)
        t = out[theme]
        t["accents"] = [_readable(a, (t["bg"], t["panel"]), t["ink"], 3.0) for a in t["accents"]]
    return out


def layout(spec):
    """Every box and edge in screen pixels: {width, height, panels, nodes, edges, title}. Groups are numbered panels
    ranked as units by the edges between them; inside a panel, its nodes by their own edges; one barycentre sweep
    orders each rank. LR runs ranks left to right, TB top to bottom."""
    lr = spec.get("direction", "LR") == "LR"
    swap = (lambda a, b: (a, b)) if lr else (lambda a, b: (b, a))  # (main, cross) <-> (x, y)
    groups = {g["id"]: g for g in spec.get("groups", [])}
    nodes = {n["id"]: dict(n, label=_cut(n.get("label") or n["id"]), sub=_cut(n.get("sub") or "", 44)) for n in spec["nodes"]}
    edges = [(e["from"], e["to"]) for e in spec.get("edges", [])]
    unit_of = {i: f"g:{n['group']}" if n.get("group") else f"n:{i}" for i, n in nodes.items()}
    units = list(dict.fromkeys(unit_of[i] for i in nodes))
    for i, n in nodes.items():  # a node's own size
        n["w"] = max(_w(n["label"], LABEL), _w(n["sub"], SUB)) + DOT + 2 * PX
        n["h"] = 2 * PY + LABEL + (SUB + 5 if n["sub"] else 0)
    inner = {}
    for u in units:  # each unit's nodes laid out by their own edges, in (main, cross) inside its content box
        members = [i for i in nodes if unit_of[i] == u]
        r = _ranks(members, [(a, b) for a, b in edges if unit_of[a] == unit_of[b] == u])
        cols = [[i for i in members if r[i] == k] for k in range(max(r.values()) + 1)]
        main_sz = [max(swap(nodes[i]["w"], nodes[i]["h"])[0] for i in col) for col in cols]
        cross_sz = [sum(swap(nodes[i]["w"], nodes[i]["h"])[1] for i in col) + 14 * (len(col) - 1) for col in cols]
        total_c = max(cross_sz)
        m = 0
        for col, msz, csz in zip(cols, main_sz, cross_sz):
            cpos = (total_c - csz) / 2
            for i in col:
                if lr:  # a column's boxes share its width: edges and labels line up
                    nodes[i]["w"] = msz
                nm, nc = swap(nodes[i]["w"], nodes[i]["h"])
                inner[i] = (m + (msz - nm) / 2, cpos)
                cpos += nc + 14
            m += msz + GAP_IN
        cw, ch = swap(m - GAP_IN, total_c)  # content box in screen px
        if u.startswith("g:"):
            g = groups[u[2:]]
            # the kit's chrome keeps 76 px beside chip, title and sub (whole glyphs): 32 here, the sub's " · " and 2 PAD
            head = _w(f"{len(units):02d}", HEAD) + 32 + _w(_cut(g.get("label") or g["id"], 28).upper(), HEAD, 0.9) + \
                (_w(" · " + _cut(g.get("sub") or "", 40), HEAD) if g.get("sub") else 0) + 2 * PAD
            pw, ph = max(cw + 2 * PAD, head), ch + HEADER + PAD
            off = ((pw - cw) / 2, HEADER)
        else:
            pw, ph, off = cw, ch, (0, 0)
        inner[u] = {"w": pw, "h": ph, "off": off}
    rank = _ranks(units, [(unit_of[a], unit_of[b]) for a, b in edges if unit_of[a] != unit_of[b]])
    ranks = [[u for u in units if rank[u] == k] for k in range(max(rank.values()) + 1)]
    size = {u: swap(inner[u]["w"], inner[u]["h"]) for u in units}
    totals = [sum(size[u][1] for u in col) + GAP_STACK * (len(col) - 1) for col in ranks]
    widest = max(totals)
    title_h = (TITLE + 22) if spec.get("title") else 0
    pos, m, centre = {}, 0, {}
    preds = {u: [unit_of[a] for a, b in edges if unit_of[b] == u and unit_of[a] != u] for u in units}
    for k, col in enumerate(ranks):
        if k:  # one barycentre sweep: a unit sits near the units that feed it
            col.sort(key=lambda u: (sum(centre[p] for p in preds[u] if p in centre) / max(1, sum(p in centre for p in
                                    preds[u])) if any(p in centre for p in preds[u]) else float("inf"), units.index(u)))
        cpos = (widest - totals[k]) / 2
        msz = max(size[u][0] for u in col)
        for u in col:
            pos[u] = (m + (msz - size[u][0]) / 2, cpos)
            centre[u] = cpos + size[u][1] / 2
            cpos += size[u][1] + GAP_STACK
        m += msz + GAP_RANK
    ox, oy = MARGIN, MARGIN + title_h
    panels, boxes = [], {}
    for n_, u in enumerate(units, 1):
        x, y = swap(*pos[u])
        x, y = x + ox, y + oy
        if u.startswith("g:"):
            g = groups[u[2:]]
            panels.append({"n": n_, "x": x, "y": y, "w": inner[u]["w"], "h": inner[u]["h"], "accent": n_ - 1,
                           "label": _cut(g.get("label") or g["id"], 28), "sub": _cut(g.get("sub") or "", 40)})
        for i in (i for i in nodes if unit_of[i] == u):
            ix, iy = swap(*inner[i])
            boxes[i] = {"x": x + inner[u]["off"][0] + ix, "y": y + inner[u]["off"][1] + iy, "w": nodes[i]["w"],
                        "h": nodes[i]["h"], "label": nodes[i]["label"], "sub": nodes[i]["sub"], "accent": n_ - 1}
    width = max(b["x"] + b["w"] for b in list(boxes.values()) + panels) + MARGIN
    height = max(b["y"] + b["h"] for b in list(boxes.values()) + panels) + MARGIN
    lines = [dict(_route_edge(boxes[e["from"]], boxes[e["to"]], lr), label=_cut(e.get("label") or "", 28),
                  accent=boxes[e["from"]]["accent"]) for e in spec.get("edges", []) if e["from"] != e["to"]]
    for ln in lines:  # a loop swings below (LR) or right of (TB) everything it passes
        height = max(height, ln["reach"][1] + MARGIN)
        width = max(width, ln["reach"][0] + MARGIN)
    if spec.get("title"):
        width = max(width, _w(_cut(spec["title"], 80), TITLE) + 2 * MARGIN)
    return {"width": width, "height": height, "panels": panels, "nodes": boxes, "edges": lines,
            "title": _cut(spec.get("title") or "", 80)}


def _route_edge(a, b, lr):
    """A cubic from a to b: forward along the ranks, across within a rank, or a loop back around."""
    def ab(box):  # (main0, cross0, main1, cross1) of a box
        return (box["x"], box["y"], box["x"] + box["w"], box["y"] + box["h"]) if lr else \
            (box["y"], box["x"], box["y"] + box["h"], box["x"] + box["w"])
    pt = (lambda m, cr: (m, cr)) if lr else (lambda m, cr: (cr, m))
    am0, ac0, am1, ac1 = ab(a)
    bm0, bc0, bm1, bc1 = ab(b)
    acc, bcc, amc, bmc = (ac0 + ac1) / 2, (bc0 + bc1) / 2, (am0 + am1) / 2, (bm0 + bm1) / 2
    if bm0 >= am1 - 1:  # forward
        p0, p3 = (am1, acc), (bm0, bcc)
        d = max(24, (bm0 - am1) / 2)
        p1, p2 = (am1 + d, acc), (bm0 - d, bcc)
    elif bm0 < am1 and bm1 > am0 and (bc0 >= ac1 or bc1 <= ac0):  # the same rank, beside it: across
        down = bc0 >= ac1
        p0, p3 = (amc, ac1 if down else ac0), (bmc, bc0 if down else bc1)
        d = max(18, abs(p3[1] - p0[1]) / 2) * (1 if down else -1)
        p1, p2 = (amc, p0[1] + d), (bmc, p3[1] - d)
    else:  # back: out of a's underside, a U below both, into b's underside
        low = max(ac1, bc1) + 46
        p0, p3 = (amc, ac1), (bmc, bc1)
        p1, p2 = (amc, low), (bmc, low)
    pts = [pt(*p) for p in (p0, p1, p2, p3)]
    mid = tuple((pts[0][k] + 3 * pts[1][k] + 3 * pts[2][k] + pts[3][k]) / 8 for k in (0, 1))
    reach = (max(p[0] for p in pts), max(p[1] for p in pts))
    return {"pts": pts, "mid": mid, "reach": reach}


def panel(p, pal, nn):
    """One numbered Board panel: the frame a group's nodes sit in. T-3662's calling cards replace this one function."""
    from sampo import panels
    k = panels.kit()
    return k.chrome(k.theme(tokens=pal, scheme=pal.get("scheme", "dark")), p["x"], p["y"], p["w"], p["h"], str(nn), p["label"], "", p["accent"], p["sub"])


def _node(b, pal):
    acc = pal["accents"][b["accent"] % len(pal["accents"])]
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    cy = y + PY + LABEL / 2 + 1
    out = [f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="4" fill="{pal["bg"]}" stroke="{acc}" '
           f'stroke-width="1.25"/>',
           f'<circle cx="{_n(x + PX + 4)}" cy="{_n(cy)}" r="7" fill="{acc}" opacity=".18"/>',
           f'<circle cx="{_n(x + PX + 4)}" cy="{_n(cy)}" r="3.5" fill="{acc}"/>',
           f'<text x="{_n(x + PX + DOT)}" y="{_n(y + PY + LABEL - 2)}" font-size="{LABEL}" font-weight="600" '
           f'fill="{pal["ink"]}">{html.escape(b["label"])}</text>']
    if b["sub"]:
        out.append(f'<text x="{_n(x + PX + DOT)}" y="{_n(y + PY + LABEL + SUB + 2)}" font-size="{SUB}" '
                   f'fill="{pal["muted"]}">{html.escape(b["sub"])}</text>')
    return out


def _edge(e, pal, motion=False):
    import math
    acc = pal["accents"][e["accent"] % len(pal["accents"])]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = e["pts"]
    d = f"M{_n(x0)} {_n(y0)}C{_n(x1)} {_n(y1)} {_n(x2)} {_n(y2)} {_n(x3)} {_n(y3)}"
    dx, dy = x3 - x2, y3 - y2
    ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    tip = [(x3, y3), (x3 - 8 * ux - 4 * uy, y3 - 8 * uy + 4 * ux), (x3 - 8 * ux + 4 * uy, y3 - 8 * uy - 4 * ux)]
    out = [f'<path d="{d}" fill="none" stroke="{acc}" stroke-opacity="{".5" if motion else ".8"}" stroke-width="1.5"/>',
           *([f'<path class="f" d="{d}" fill="none" stroke="{acc}" stroke-width="1.5" stroke-dasharray="3 14"/>']
             if motion else []),
           f'<path d="M{" L".join(f"{_n(px)} {_n(py)}" for px, py in tip)}Z" fill="{acc}"/>']
    if e["label"]:
        mx, my = e["mid"]
        lw = _w(e["label"], EDGE) + 10
        out += [f'<rect x="{_n(mx - lw / 2)}" y="{_n(my - 9)}" width="{_n(lw)}" height="16" rx="3" fill="{pal["bg"]}" '
                f'stroke="{pal["line"]}"/>',
                f'<text x="{_n(mx)}" y="{_n(my + 3)}" font-size="{EDGE}" text-anchor="middle" '
                f'fill="{pal["ink"]}">{html.escape(e["label"])}</text>']
    return out


def svg(lay, pal, title, desc, motion=False):
    """The figure. motion: dashes flowing along each edge (stilled under prefers-reduced-motion). ponytail: off by
    default: a continuously repainted 1280 px image times out works check's render on a loaded machine."""
    w, h = lay["width"], lay["height"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_n(w)} {_n(h)}" width="{_n(w)}" height="{_n(h)}" '
             f'role="img" aria-labelledby="t d" font-family="{FONT}">',
             f'<title id="t">{html.escape(title)}</title><desc id="d">{html.escape(desc)}</desc>',
             *(["<style>.f{animation:f 1.7s linear infinite}@keyframes f{to{stroke-dashoffset:-17}}"
                "@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>"] if motion else []),
             f'<rect width="{_n(w)}" height="{_n(h)}" rx="10" fill="{pal["bg"]}"/>']
    if lay["title"]:
        parts.append(f'<text x="{MARGIN}" y="{MARGIN + TITLE - 2}" font-size="{TITLE}" font-weight="700" '
                     f'fill="{pal["ink"]}">{html.escape(lay["title"])}</text>')
    for p in lay["panels"]:
        parts += panel(p, pal, f"{p['n']:02d}")
    for e in lay["edges"]:
        parts += _edge(e, pal, motion)
    for b in lay["nodes"].values():
        parts += _node(b, pal)
    return "\n".join(parts + ["</svg>"]) + "\n"


def diagram(root, spec_path, out=None):
    """{files, snippet, source, gates}: NAME-dark.svg and NAME-light.svg from the spec, and their works source gates."""
    from sampo import works
    spec = load_spec(spec_path)
    name = re.sub(r"[^a-z0-9-]+", "-", str(spec.get("name") or os.path.splitext(os.path.basename(spec_path))[0])
                  .lower()).strip("-") or "diagram"
    hits = private_hits(drawing_text(spec) + "\n" + name)  # the basename can also become the title
    if hits:
        raise ValueError(f"the spec holds private text: {_said(hits)}")
    out = os.path.abspath(out or os.path.join(root, DIAGRAMS))
    os.makedirs(out, exist_ok=True)
    lay, pal = layout(spec), palette(root)
    nodes = {n["id"]: lay["nodes"][n["id"]]["label"] for n in spec["nodes"]}
    desc = "; ".join(f"{nodes[e['from']]} → {nodes[e['to']]}" + (f" ({e['label']})" if e.get("label") else "")
                     for e in spec.get("edges", [])) or ", ".join(nodes.values())
    title = lay["title"] or name
    files, bad = [], []
    for theme in ("dark", "light"):
        path = os.path.join(out, f"{name}-{theme}.svg")
        text = svg(lay, pal[theme], title, desc, spec.get("motion") is True)
        c.write_atomic(path, text)
        files.append(path)
        bad += [f"{os.path.basename(path)}: {g['gate']} {g['got']} ({g['bar']})"
                for g in works.inspect(text.encode(), "figure")["gates"] if g["ok"] is False]
    rel = lambda p: os.path.relpath(p, root).replace(os.sep, "/")  # noqa: E731
    return {"files": files, "snippet": picture(rel(files[0]), rel(files[1]), title), "source": pal["source"],
            "failed": bad}


# ---------------------------------------------------------------- check

_FENCE = c.lazy(r"(?ms)^(```|~~~).*?^\1[^\n]*$|`[^`\n]+`")
_MD_IMG = c.lazy(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
_MD_REF_IMG = c.lazy(r"!\[([^\]]*)\]\[([^\]]*)\]")
_MD_DEF = c.lazy(r"(?m)^\s{0,3}\[([^\]]+)\]:\s*<?(\S+?)>?(?:\s|$)")
_PICTURE = c.lazy(r"(?is)<picture\b.*?</picture\s*>")
_TAG = c.lazy(r"(?is)<(img|source)\b([^>]*)>")
_ATTR = c.lazy(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")
_PAIR = c.lazy(r"(?i)^(.*)-(dark|light)(\.\w+)$")
RASTER = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif")


def _attrs(text):
    return {m.group(1).lower(): next(g for g in m.groups()[1:] if g is not None) for m in _ATTR.finditer(text)}


def images(doc):
    """[{src, alt, tag, picture}] in the README: Markdown images (inline and reference), <img> and <source>; code
    blocks and spans are skipped. picture: the index of the <picture> holding it, else None."""
    doc = _FENCE.sub(lambda m: " " * len(m.group(0)), doc)
    out, defs = [], {k.lower(): v for k, v in _MD_DEF.findall(doc)}
    for k, pic in enumerate(_PICTURE.findall(doc)):
        for tag, attrs in _TAG.findall(pic):
            a = _attrs(attrs)
            src = a.get("src") if tag.lower() == "img" else (a.get("srcset") or "").split(",")[0].split()[:1]
            src = src[0] if isinstance(src, list) and src else src if isinstance(src, str) else ""
            out.append({"src": src, "alt": a.get("alt"), "tag": tag.lower(), "picture": k})
        if not any(x["tag"] == "img" and x["picture"] == k for x in out):
            out.append({"src": None, "alt": None, "tag": "picture", "picture": k})
    rest = _PICTURE.sub(" ", doc)
    for tag, attrs in _TAG.findall(rest):
        a = _attrs(attrs)
        if tag.lower() == "img":
            out.append({"src": a.get("src") or "", "alt": a.get("alt"), "tag": "img", "picture": None})
    out += [{"src": src, "alt": alt, "tag": "md", "picture": None} for alt, src in _MD_IMG.findall(rest)]
    out += [{"src": defs.get((ref or alt).lower(), ""), "alt": alt, "tag": "md", "picture": None}
            for alt, ref in _MD_REF_IMG.findall(rest)]
    return out


PARA_WORDS, PROSE_RUN, OPENING_WORDS = 80, 3, 120  # T-4910: a README is scanned, not read through
_SCANNABLE = re.compile(r"([-*+]|\d+[.)])\s|\||<|!\[|\[!\[|(-{3,}|\*{3,}|_{3,})$")  # a list, table, HTML, figure or rule


def _words(text):
    """The words a reader reads in a line of Markdown: link targets and HTML tags dropped."""
    text = re.sub(r"<[^>]*>", " ", re.sub(r"\]\([^)]*\)", "]", text))
    return sum(1 for w in text.split() if re.search(r"\w", w))


def _blocks(doc):
    """[(line, kind, words)] for a Markdown page's blocks: 'heading', 'prose' (its words counted) or 'other' (a list,
    a table, code fenced or indented, a figure, HTML or a rule, each something a reader scans instead of reads)."""
    out, fence, open_ = [], "", False
    for n, line in enumerate(doc.splitlines(), 1):
        s = line.strip()
        if fence:
            fence = "" if s.startswith(fence) and not s[len(fence):].strip("`~") else fence
            continue
        m = re.match(r"(`{3,}|~{3,})", s)
        if m:
            fence, open_ = m.group(1), False
            out.append((n, "other", 0))
            continue
        if not s:
            open_ = False
            continue
        if open_:  # the block's next line
            if out[-1][1] == "prose" and re.fullmatch(r"=+|-+", s):  # a setext heading's underline
                out[-1] = (out[-1][0], "heading", 0)
            elif out[-1][1] == "prose":
                out[-1] = (out[-1][0], "prose", out[-1][2] + _words(s))
            continue
        kind = ("heading" if s.startswith("#") else "other"
                if line.startswith(("    ", "\t")) or _SCANNABLE.match(s) else "prose")
        out.append((n, kind, _words(s.lstrip("> ")) if kind == "prose" else 0))
        open_ = True
    return out


def prose_findings(doc, name="README.md", opening_rule=True):
    """T-4910: [{file: 'NAME:LINE', problem}] for each wall of text in a README: a paragraph over PARA_WORDS words, more
    than PROSE_RUN prose paragraphs in a row with no list, table, code, figure or heading between them, and an opening
    (from the title to the first section) over OPENING_WORDS words of prose. Counted, not judged: length is structure.
    T-4914: opening_rule=False for a page that is not a README (a report, a PR body), which has no pitch to keep short."""
    blocks, found = _blocks(doc), []
    title_first = bool(blocks) and blocks[0][1] == "heading"
    headings, opening, opening_at, run = 0, 0, None, []

    def flag(line, problem):
        found.append({"file": f"{name}:{line}", "problem": f"a wall of text: {problem}"})

    def end_run():
        if len(run) > PROSE_RUN:
            flag(run[0], f"{len(run)} paragraphs of prose in a row ({PROSE_RUN} at most: break them with a list, a "
                         "table, a figure or a heading)")
        run.clear()
    for line, kind, words in blocks:
        if kind != "prose":
            end_run()
            headings += kind == "heading"
            continue
        if headings < (2 if title_first else 1):
            opening += words
            opening_at = opening_at or line
        if words > PARA_WORDS:
            flag(line, f"a paragraph of {words} words ({PARA_WORDS} at most: split it, or make it a list)")
        run.append(line)
    end_run()
    if opening_rule and opening > OPENING_WORDS:
        found.insert(0, {"file": f"{name}:{opening_at}", "problem": (
            f"a wall of text: the opening runs {opening} words before the first section ({OPENING_WORDS} at most: a "
            "one-line pitch and a figure, then sections)")})
    return sorted(found, key=lambda f: int(f["file"].rsplit(":", 1)[1]))


ENTRY_WORDS = 80  # T-4914: a CHANGELOG entry says what changed for a user; the how lives in the docs (p50 46, p90 91)
FIELD_WORDS = {"TITLE": 15, "LESSON": 50}  # a Close field's own limit; any other field: ENTRY_WORDS
CLOSE_KEYS = ("CHANGELOG", "TITLE", "LESSON", "NUMBERS", "DOCS", "INSIGHT", "DIFFERENTLY")
_FIELD = re.compile(r"([A-Z][A-Z_]*):[ \t]?(.*)")  # one line's 'KEY: value' (no $: it matches a whole doc's first line too)


def changelog_findings(doc, name="CHANGELOG.md"):
    """T-4914: each CHANGELOG entry (a top-level bullet and its continuation lines) over ENTRY_WORDS words, by the line
    it starts on; the file's prose paragraphs by prose_findings' rules (no opening rule)."""
    found, entry = [], None

    def close():
        if entry and entry[1] > ENTRY_WORDS:
            found.append({"file": f"{name}:{entry[0]}", "problem": (
                f"a wall of text: an entry of {entry[1]} words ({ENTRY_WORDS} at most: what changed for the user in a "
                "sentence or two; the how belongs in the docs)")})
    for n, line in enumerate(doc.splitlines(), 1):
        if re.match(r"[-*+]\s", line):
            close()
            entry = [n, _words(line[2:])]
        elif entry and line.strip() and line[:1] in (" ", "\t"):
            entry[1] += _words(line)
        else:
            close()
            entry = None
    close()
    return sorted(found + prose_findings(doc, name, opening_rule=False), key=lambda f: int(f["file"].rsplit(":", 1)[1]))


def close_findings(text, name="Close fields"):
    """T-4914: each task Close field ('KEY: value' lines, a line without a key continuing the one before) over its own
    limit (FIELD_WORDS, else ENTRY_WORDS), by line: a TITLE is a name, a LESSON one rule."""
    found, field = [], None

    def close():
        if field:
            limit = FIELD_WORDS.get(field[1], ENTRY_WORDS)
            if field[2] > limit:
                found.append({"file": f"{name}:{field[0]}", "problem": (
                    f"a wall of text: a {field[1]} of {field[2]} words ({limit} at most: say it shorter; the detail "
                    "belongs in the docs or the task)")})
    for n, line in enumerate((text or "").splitlines(), 1):
        m = _FIELD.match(line)
        if m and m.group(1) in CLOSE_KEYS:
            close()
            field = [n, m.group(1), _words(m.group(2))]
        elif field and line.strip():
            field[2] += _words(line)
    close()
    return found


def prose_kind(path, doc):
    """T-4914: 'changelog' for a CHANGELOG, 'close' for a Close fields file (every line a known field or its
    continuation), else 'prose' (a report, a note, a PR body)."""
    if os.path.basename(path).upper().startswith("CHANGELOG"):
        return "changelog"
    keys = [m.group(1) for m in map(_FIELD.match, doc.splitlines()) if m]
    if keys and _FIELD.match(doc.lstrip()) and all(k in CLOSE_KEYS for k in keys):
        return "close"
    return "prose"


# T-12164: words a model reaches for and a reader hears as written by one. A closed list, matched as whole words.
AI_TELLS = ("delve", "delves", "delving", "tapestry", "it's worth noting", "it is worth noting", "in today's fast-paced",
            "game-changing", "unlock the power of")
_TELL = re.compile(r"(?<![\w-])(" + "|".join(re.escape(t) for t in AI_TELLS) + r")(?![\w-])", re.I)
_INLINE_CODE = re.compile(r"`[^`\n]*`")


def prose_tells(doc, name="README.md"):
    """T-12164: [{file: 'NAME:LINE', problem}] for each AI_TELLS phrase in the prose of a Markdown page. Fenced code, indented
    code, tables, lists and inline code are not prose (_blocks names them), so a phrase there is no finding."""
    lines, found = doc.splitlines(), []
    for n, kind, _ in _blocks(doc):
        if kind not in ("prose", "heading"):
            continue
        text, i = [], n - 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(("```", "~~~")):
            text.append(lines[i])
            i += 1
            if kind == "heading":
                break
        for m in _TELL.finditer(_INLINE_CODE.sub(" ", "\n".join(text))):
            found.append({"file": f"{name}:{n}", "problem": f"an AI-writing tell: {m.group(1)!r} (say the plain thing)"})
    return found


def check_prose(path, kind=None, tells=False):
    """T-4914: {kind, findings} for any Markdown or text an agent wrote, by its kind's limits; no image check.
    T-12164: tells=True (the `--prose` check, not a research verdict) adds prose_tells."""
    with open(path, encoding="utf-8", errors="replace") as f:
        doc = f.read(MAX_READ)
    kind = kind or prose_kind(path, doc)
    name = os.path.basename(path)
    found = (changelog_findings(doc, name) if kind == "changelog" else close_findings(doc, name) if kind == "close"
             else prose_findings(doc, name, opening_rule=False))
    if tells:
        found = sorted(found + prose_tells(doc, name), key=lambda f: int(f["file"].rsplit(":", 1)[1]))
    return {"kind": kind, "findings": found}


RESEARCH_HOURS, RESEARCH_SHOWN = 24, 5  # T-4914: notes written today, and how many walls a gate run names


def research_walls(p, hours=RESEARCH_HOURS):
    """T-4914: one line per wall of text in a research/*.md note (the project's state notes and the repo's own folder)
    changed in the last `hours`, for sampo check to warn with; never raises, so a gate's verdict never depends on it."""
    out, cutoff = [], time.time() - hours * 3600
    for folder in (os.path.join(p.dir, "research"), os.path.join(p.root, "research")):
        try:
            names = [e for e in os.scandir(folder) if e.name.endswith(".md") and e.is_file()
                     and e.stat().st_mtime >= cutoff]
        except OSError:
            continue
        for e in sorted(names, key=lambda e: e.name):
            try:
                found = check_prose(e.path, "prose")["findings"]
            except OSError:
                continue
            out += [f"a wall of text in research/{e.name}:{f['file'].rsplit(':', 1)[1]}: "
                    f"{f['problem'][len('a wall of text: '):]}" for f in found]
    return out[:RESEARCH_SHOWN] + ([f"(+{len(out) - RESEARCH_SHOWN} more walls in research notes: sampo readme check "
                                    "--prose PATH)"] if len(out) > RESEARCH_SHOWN else [])


def check(readme_path, *, confined=None):
    """{images, remote, findings: [{file, problem}]} for one README: its images, then (T-4910) its walls of text."""
    with open(readme_path, encoding="utf-8", errors="replace") as f:
        doc = f.read()
    base, root = os.path.dirname(os.path.abspath(readme_path)), repo_root(os.path.dirname(os.path.abspath(readme_path)))
    found, seen, local, remote = [], set(), set(), 0
    imgs = images(doc)

    def flag(src, problem):
        if (src, problem) not in seen:
            seen.add((src, problem))
            found.append({"file": src, "problem": problem})
    for im in imgs:
        if im["tag"] == "picture":
            first = next((x["src"] for x in imgs if x["picture"] == im["picture"] and x["src"]), "(an empty picture)")
            flag(first, "a picture with no img fallback")
    for im in imgs:
        src = im["src"]
        if src is None:
            continue
        if im["tag"] in ("md", "img") and not (im["alt"] or "").strip():
            flag(src or "(no src)", "no alt text")
        if not src or re.match(r"(?i)[a-z][\w+.-]*:", src) or src.startswith("//"):
            remote += bool(src)
            continue
        rel = urllib.parse.unquote(src.split("#")[0].split("?")[0])
        path = os.path.normpath(os.path.join(root, rel.lstrip("/")) if rel.startswith("/") else os.path.join(base, rel))
        if confined and (os.path.commonpath([path, confined]) != confined or os.path.realpath(path) != path):
            flag(src, "linked or outside the project")
            continue
        if not os.path.isfile(path):
            flag(src, "missing")
            continue
        local.add(path)
        ext = os.path.splitext(path)[1].lower()
        size = os.path.getsize(path)
        if ext in RASTER and size > RASTER_KB * 1024:
            flag(src, f"over {RASTER_KB} KB")
        if ext == ".svg":
            if size > SVG_KB * 1024:
                flag(src, f"over {SVG_KB} KB")
            with open(path, encoding="utf-8", errors="replace") as f:
                try:
                    for kind, _ in private_hits(f.read(2 << 20)):
                        flag(src, f"private text: {kind}")
                except c.PrivateTermsUnreadable:  # T-4804: a check, not a write: it says it could not look
                    flag(src, "private text: not scanned (the private-term list cannot be read: sampo doctor)")
        m = _PAIR.match(src.split("#")[0].split("?")[0])
        if m:
            other = f"{m.group(1)}-{'light' if m.group(2).lower() == 'dark' else 'dark'}{m.group(3)}"
            if im["picture"] is not None:
                mates = [x["src"] for x in imgs if x["picture"] == im["picture"]]
            else:  # GitHub's other form: ![…](x-dark.png#gh-dark-mode-only) beside ![…](x-light.png#gh-light-mode-only)
                mates = [x["src"].split("#")[0] for x in imgs if x["picture"] is None and x["src"]
                         and "-mode-only" in x["src"]] if "-mode-only" in src else []
            if other not in mates:
                flag(src, f"no {'light' if m.group(2).lower() == 'dark' else 'dark'} pair")
    found += prose_findings(doc, os.path.basename(readme_path))
    return {"images": len(local), "remote": remote, "findings": found}


# ---------------------------------------------------------------- the verb

def _shown(path):
    """A path as the terminal shows it: relative to here when it is under here, else whole."""
    rel = os.path.relpath(path)
    return path if rel.startswith("..") else rel


def cmd_readme(args):
    from sampo import cli
    root = os.path.abspath(args.root) if args.root else repo_root()
    if args.action == "draft":
        if args.target or args.out:
            raise cli.UsageError("use sampo readme draft [--root DIR] [--force]")
        try:
            got = draft(root, force=args.force)
        except (ValueError, OSError) as e:
            raise cli.UsageError(f"sampo readme draft: {e}") from None
        lines = [f"{verb} {DIAGRAMS}/{name}" for verb, key in (("Wrote", "written"), ("Kept", "kept"))
                 for name in got[key]]
        return cli.out(args, got, got["reason"] or "\n".join(lines))
    if getattr(args, "force", False):
        raise cli.UsageError("--force applies to readme draft only")
    if args.action == "plan":
        got = plan(root)
        text = plan_text(got)
        if args.brief is not None:
            p = cli.resolve(args)
            with c.lock(p.dir):
                b = c.find_brief(p, args.brief) if args.brief else c.active_brief_fast(p)
                if not b:
                    raise cli.UsageError(f"--brief: no task {args.brief}" if args.brief else
                                         "--brief: no active task (name one: --brief ID)")
                b.set_section("Figures", "\n".join(text.splitlines()[1:]))
                c.save_brief(p, b)
            text += f"\nWritten into {b.id}'s brief (## Figures)."
        return cli.out(args, got, text)
    if args.action == "shots":
        if not args.cmd and not args.url and not args.fixture:
            raise cli.UsageError('sampo readme shots needs --cmd "<the command that starts the app>" or --url URL '
                                 "(sampo readme plan suggests one), or --fixture SNAPSHOT.json for Sampo's own live page")
        routes = [r.strip() for r in (args.routes or "").split(",") if r.strip()] or None
        if routes and len(routes) > MAX_ROUTES:
            raise cli.UsageError(f"--routes takes up to {MAX_ROUTES} routes a run ({len(routes)} given): split them")
        try:
            size = parse_size(args.size) if args.size else None
        except ValueError as e:
            raise cli.UsageError(f"--size {e}") from None
        try:
            res = shots(root, args.cmd, args.url, routes, args.wait_for, args.timeout, args.out, size, args.full,
                        args.fixture)
        except RuntimeError as e:
            cli.out(args, {"error": str(e)}, f"✗ sampo readme shots: {e}")
            raise SystemExit(1)
        lines = [f"sampo readme shots: {res['url']} ({'left running' if args.url else 'stopped'}): "
                 f"{len(res['shots'])} shots in {_shown(os.path.abspath(args.out or os.path.join(root, SCREENS)))}"]
        lines += [f"  ✗ {r['route']}: refused, the page shows private text: {r['found']}; nothing of it was written "
                  "(change the page's data, or sampo private for a term that is fine to show)" for r in res["refused"]]
        lines += [f"  ✗ {r['route']}: {r['error']}" for r in res["failed"]]
        lines += [f"  note: {n}" for n in res["notes"]]
        if res["snippets"]:
            lines += ["", "Paste into the README (alt text: say what the screen shows):", ""] + res["snippets"]
        cli.out(args, res, "\n".join(lines))
        if res["refused"] or res["failed"]:
            raise SystemExit(1)
        return None
    if args.action == "diagram":
        if not args.target:
            raise cli.UsageError("sampo readme diagram SPEC.json: {title, direction: LR|TB, motion: true|false, groups: [{id, label, sub}], "
                                 "nodes: [{id, label, sub, group}], edges: [{from, to, label}]}")
        try:
            res = diagram(root, os.path.abspath(args.target), args.out)
        except ValueError as e:
            raise cli.UsageError(f"sampo readme diagram: {e}") from None
        text = "\n".join([f"sampo readme diagram: {len(res['files'])} files, drawn in {res['source']}:"]
                         + [f"  {os.path.relpath(f, root)}" for f in res["files"]]
                         + [f"  ✗ {x}" for x in res["failed"]]
                         + ["", "Paste into the README:", "", res["snippet"]])
        cli.out(args, res, text)
        if res["failed"]:
            raise SystemExit(1)
        return None
    if getattr(args, "prose", False):  # T-4914: anything an agent wrote, by its kind's limits; no image check
        if not args.target or not os.path.isfile(args.target):
            raise cli.UsageError((f"no such file: {args.target}; " if args.target else "")
                                 + "sampo readme check --prose PATH (a report, a note, a CHANGELOG, a Close fields file)")
        res = check_prose(os.path.abspath(args.target), tells=True)
        head = f"sampo readme check --prose {_shown(os.path.abspath(args.target))} ({res['kind']})"
        cli.out(args, res, "\n".join([head + (": no walls of text." if not res["findings"] else ":")]
                                     + [f"  ✗ {f['file']}: {f['problem']}" for f in res["findings"]]))
        if res["findings"]:
            raise SystemExit(1)
        return None
    path = os.path.abspath(args.target) if args.target else next(
        (os.path.join(root, f) for f in sorted(os.listdir(root)) if re.fullmatch(r"(?i)readme(\.\w+)?", f)), None)
    if not path or not os.path.isfile(path):
        raise cli.UsageError(f"no README here: sampo readme check PATH")
    res = check(path)
    head = (f"sampo readme check {_shown(path)}: {res['images']} images checked"
            + (f", {res['remote']} remote not checked" if res["remote"] else ""))
    cli.out(args, res, "\n".join([head + (": all good." if not res["findings"] else ":")]
                                 + [f"  ✗ {f['file']}: {f['problem']}" for f in res["findings"]]))
    if res["findings"]:
        raise SystemExit(1)
    return None
