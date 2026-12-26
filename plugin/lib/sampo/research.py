"""fm research ask (T-0206): web research as an engine, not one agent's word. What the project already knows comes
first (fm recall); the question is split into sub-questions (by a tool-less planner child, or --sub); each is researched
by its own `claude -p` child that can only search and fetch the web; every claim must cite a page and quote it; then
each cited page is fetched here and the quoted words are looked for, so a claim is marked verified, not found or
unchecked before anyone relies on it. One note goes to the project's research/ (recall finds it next time).

Only public https pages are fetched (every redirect re-checked), at most 3 MB each."""
import calendar
import hashlib
import html
import http.client
import ipaddress
import itertools
import json
import os
import re
import shutil
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from sampo import budget
from sampo import core as c

NO_MCP = ["--strict-mcp-config", "--mcp-config", json.dumps({"mcpServers": {}})]
WEB_TOOLS = "WebSearch,WebFetch"
PLANNER = ("Split the question below into 2-{n} sub-questions that together answer it and can each be researched on "
           "the web on their own. Reply with only the sub-questions, one per line, each starting with '- '.")
RESEARCHER = """You research one sub-question on the web for a software engineer. Use WebSearch, then WebFetch the most
authoritative pages (official docs, source repositories, specs, papers, maintainers' posts before blogs and forums).
Reply with claim lines only, in exactly this format, one per line:
- CLAIM: <one specific, checkable statement> | SOURCE: <the https URL you fetched> | QUOTE: "<5-25 words copied exactly from that page>" | TIER: primary|secondary|community | DATE: <the page's publication or update date, or unknown>
Then the strongest evidence against your own answer, same format but starting "- AGAINST:" (search for it on purpose).
Then what you could not find out: "- OPEN: <question>".
Rules: every CLAIM and AGAINST quotes words that really are on the cited page (they are checked by fetching it);
prefer recent sources and say when a source is older than a year; no claim without a source; 3-10 claims."""
_FIELD = re.compile(r"\|\s*(SOURCE|QUOTE|TIER|DATE):\s*", re.I)
MAX_PAGE = 3_000_000
FETCH_S = 30  # a whole page, not each read: a server dripping bytes can't hold a worker
MIN_QUOTE = 4  # words: "the" is on every page


class Claim:
    def __init__(self, text, url, quote, tier, date, kind="claim"):
        self.text, self.url, self.quote, self.tier, self.date, self.kind = text, url, quote, tier, date, kind
        self.status, self.why = "unchecked", "not checked"
        self.sub, self.model, self.support = 0, "", ""  # T-0229: which sub-question and model, and who else says it


def parse_claims(text):
    """{"claims": [Claim], "open": [str]} from a researcher's claim lines; other lines are ignored."""
    claims, open_ = [], []
    for line in text.splitlines():
        m = re.match(r"\s*[-*]\s*(CLAIM|AGAINST|OPEN):\s*(.+)$", line, re.I)
        if not m:
            continue
        kind, rest = m.group(1).lower(), m.group(2)
        if kind == "open":
            open_.append(rest.strip())
            continue
        parts = _FIELD.split(rest)
        fields = {k.upper(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
        claims.append(Claim(parts[0].strip(), fields.get("SOURCE", ""), fields.get("QUOTE", "").strip('"“” '),
                            fields.get("TIER", "").lower() or "unknown", fields.get("DATE", "unknown"), kind))
    return {"claims": claims, "open": open_}


def public_https(url):
    """True for an https URL whose host resolves only to public addresses (no localhost, LAN or cloud metadata)."""
    try:
        u = urllib.parse.urlsplit(url)
        if u.scheme != "https" or not u.hostname:
            return False
        infos = socket.getaddrinfo(u.hostname, u.port or 443, proto=socket.IPPROTO_TCP)
    except (ValueError, OSError):
        return False
    # ponytail: resolved here and again by urllib (DNS rebinding could differ); pin the address if that ever matters
    return bool(infos) and all(ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in infos)


_KEY_HEADERS = ("authorization", "x-goog-api-key")  # T-12166: API credentials, never sent to another host


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_https(newurl):
            raise urllib.error.URLError(f"redirect to a non-public or non-https URL ({c.fit(newurl, 80)})")
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlsplit(newurl).hostname != urllib.parse.urlsplit(req.full_url).hostname:
            for name in [k for k in new.headers if k.lower() in _KEY_HEADERS]:  # urllib copies every header on a redirect
                del new.headers[name]
        return new


def read_bounded(resp, limit, seconds):
    """(bytes, timed_out): at most limit bytes of an open response, and the whole body within seconds, not each socket
    read, so a server dripping bytes can't hold a worker. The one bounded reader: fetch and outside's _get use it."""
    raw, deadline = b"", time.monotonic() + seconds
    while len(raw) < limit:
        if time.monotonic() >= deadline:
            return raw, True
        chunk = resp.read1(min(65536, limit - len(raw)))
        if not chunk:
            break
        raw += chunk
    return raw, False


def fetch(url, headers=None):
    """(page text, None) or (None, why). headers: extra request headers (T-12166: an API key goes here, not in the URL)."""
    if not public_https(url):
        return None, "not a public https URL"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Sampo research check)",
                                               "Accept": "text/html,text/plain,*/*", **(headers or {})})
    try:
        with urllib.request.build_opener(_Redirect).open(req, timeout=15) as resp:
            raw, _ = read_bounded(resp, MAX_PAGE, FETCH_S)  # a partial page past the limit or the time is still a page
            charset = resp.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as e:
        return None, c.fit(str(getattr(e, "reason", e)) or type(e).__name__, 80)
    return _decode(raw, charset), None


def _decode(raw, charset):
    try:
        return raw.decode(charset, "replace")
    except LookupError:  # a charset the server made up
        return raw.decode("utf-8", "replace")


def _norm(text):
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = text.translate(str.maketrans("‘’“”–— ", "''\"\"-- "))
    return re.sub(r"\s+", " ", text).strip().lower()


def _words(text):
    """T-0313: the text's words alone, padded, for an in-order match that markup can't break (markdown escapes,
    highlighted code, \\" in a quote were 6 of 16 real quotes marked not found)."""
    return " " + " ".join(re.findall(r"[^\W_]+", _norm(text))) + " "


def cached_fetch(url, fetch=fetch):
    """T-0239: a page fetched at most once a day — verification and repeat asks read the cached text (successes only;
    earlier days are pruned when a page is written)."""
    root, day = os.path.join(c.state_dir(), "research-cache"), time.strftime("%Y-%m-%d")
    path = os.path.join(root, day, hashlib.sha256(url.encode()).hexdigest()[:40] + ".txt")
    try:
        with open(path, encoding="utf-8") as f:
            return f.read(), None
    except OSError:
        pass
    page, why = fetch(url)
    if page is not None and len(page) >= 500 and not _SOFT_ERROR.search(page[:4000]):  # review: a challenge or an
        try:                                                                              # error page isn't cached
            for old in os.listdir(root) if os.path.isdir(root) else []:
                if old != day and re.fullmatch(r"\d{4}-\d\d-\d\d", old):
                    shutil.rmtree(os.path.join(root, old), ignore_errors=True)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.write_atomic(path, page)
        except OSError:
            pass  # a cache that can't be written costs a refetch, never the check
    return page, why


_SOFT_ERROR = re.compile(r"(?i)just a moment\.\.\.|cf-chl|attention required|access denied|enable javascript and "
                         r"cookies|are you a robot|captcha")
_NEG = re.compile(r"\b(not|never|cannot|can't|doesn't|don't|isn't|aren't|won't|deprecated|unsupported)\b", re.I)


def _domain(url):
    """The registrable part of a URL's host — docs.alpha.dev and blog.alpha.dev are one source, not two."""
    # ponytail: last two labels (three under a 2-letter country code's com/co/org…); the public suffix list if needed
    labels = (urllib.parse.urlsplit(url or "").hostname or "").lower().split(".")
    keep = 3 if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in ("co", "com", "org", "net", "ac", "gov",
                                                                             "edu") else 2
    return ".".join(labels[-keep:]) if labels != [""] else ""


def cross_check(claims, models=()):
    """T-0229: each claim's support — another site saying the same ('also: …', '(unchecked)' when that quote couldn't be
    checked; a quote not on its page doesn't count) or none ('single source'); with two models whether both said it —
    and possible contradictions: across sub-questions or models, a similar AGAINST line, or a similar claim differing
    in negation. Word overlap (≥ 3 stems and half the union), so it flags, it doesn't judge. [(claim, other)]"""
    from sampo import recall
    words = {id(x): set(recall._tokens(x.text)) for x in claims}

    def similar(x, y):
        a, b = words[id(x)], words[id(y)]
        return len(a & b) >= 3 and len(a & b) >= 0.5 * len(a | b)
    conflicts, seen = [], set()
    answered = {(x.sub, x.model) for x in claims}  # a model that said nothing about a sub-question can't disagree
    for x in claims:
        if x.kind != "claim":
            continue
        like = [y for y in claims if y is not x and similar(x, y)]
        agree = [y for y in like if y.kind == "claim" and y.status != "not found"
                 and bool(_NEG.search(y.text)) == bool(_NEG.search(x.text))]
        others = {}
        for y in agree:
            d = _domain(y.url)
            if d and d != _domain(x.url):
                others[d] = others.get(d) or y.status == "verified"
        x.support = ("also: " + ", ".join(d + ("" if ok else " (unchecked)") for d, ok in sorted(others.items())[:2])
                     if others else "single source")
        if len(models) > 1 and x.model in models:  # T-12166: a community post is no model's answer, so no model tag
            other = next(m for m in models if m != x.model)
            x.support += (" · both models" if any(y.model != x.model for y in agree) else
                          f" · only {x.model}" if (x.sub, other) in answered else f" · {other} gave no answer")
        for y in like:
            key = frozenset((x.text, y.text))
            if (y.sub != x.sub or y.model != x.model) and key not in seen and (
                    y.kind == "against" or bool(_NEG.search(y.text)) != bool(_NEG.search(x.text))):
                seen.add(key)  # one line per pair of statements, however many models repeated them
                conflicts.append((x, y))
    return conflicts


def verify(claims, fetch=None):
    """Mark each claim verified (its quote is on its page), not found, or unchecked (no source, or the page can't be
    read: a 403, a JavaScript-only page). Pages come through the day's cache unless a fetch is given."""
    fetch = fetch or cached_fetch
    def safe(url):  # one bad page costs its claims, never the run (and the paid research with it)
        try:
            return fetch(url)
        except Exception as e:
            return None, f"{type(e).__name__}: {c.fit(str(e), 60)}"
    urls = sorted({_url(x) for x in claims if _url(x) and x.quote and x.kind != "community"})  # T-5560: only the URL a note line shows is fetched
    with ThreadPoolExecutor(8) as pool:
        pages = dict(zip(urls, pool.map(safe, urls)))
    for x in claims:
        if x.kind == "community":  # T-12166: a post's title is its author's claim, and would match its own page
            x.status, x.why = "unchecked", "a post's title: its author's claim, not checked against the page"
            continue
        elif not _url(x) or not x.quote:
            x.status = "unchecked"
            x.why = "source is not one plain URL" if x.url and not _url(x) else "no source or quote"
            continue
        page, why = pages[_url(x)]
        if page is None:
            x.status, x.why = "unchecked", why
        elif len(_words(x.quote).split()) < MIN_QUOTE:
            x.status, x.why = "unchecked", f"quote too short to check (under {MIN_QUOTE} words)"
        elif _norm(x.quote) in _norm(page) or _words(x.quote) in _words(page):  # CJK has no word gaps to pad
            x.status, x.why = "verified", ""
        else:
            x.status, x.why = "not found", "the quoted words aren't on the page"


_PAGE_FETCH = fetch  # the default page reader; community_recent takes its own (tests inject one)
COMMUNITY_MAX = 10  # posts per source
MAX_DAYS = 3650  # --days: ten years at most, so every window stays a small number
X_RECENT_DAYS = 7  # X's recent search reaches this far back (its API limit)


def in_window(created_epoch, days, now=None):
    """T-12166: True when a unix time is within the last `days` days (an hour's clock skew allowed ahead)."""
    now = time.time() if now is None else now
    return now - days * 86400 <= created_epoch <= now + 3600


def _hn_items(data):
    return [(h.get("title"), f"https://news.ycombinator.com/item?id={h['objectID']}", h.get("created_at_i"))
            for h in data["hits"][:COMMUNITY_MAX] if h.get("objectID")]


def _reddit_items(data):
    out = []
    for child in data["data"]["children"][:COMMUNITY_MAX]:
        d = child.get("data") or {}
        if str(d.get("permalink", "")).startswith("/"):
            out.append((d.get("title"), "https://www.reddit.com" + d["permalink"], d.get("created_utc")))
    return out


def _iso(s):
    """Unix seconds of an RFC 3339 UTC time such as 2026-12-10T17:00:00Z (ValueError when it is not one)."""
    return calendar.timegm(time.strptime(str(s)[:19], "%Y-%m-%dT%H:%M:%S"))


def _yt_items(data):
    return [(i["snippet"]["title"], "https://www.youtube.com/watch?v=" + urllib.parse.quote(i["id"]["videoId"], safe=""),
             _iso(i["snippet"]["publishedAt"])) for i in data.get("items", [])[:COMMUNITY_MAX] if i.get("id", {}).get("videoId")]


def _x_items(data):
    return [(t["text"], "https://x.com/i/web/status/" + urllib.parse.quote(str(t["id"]), safe=""), _iso(t["created_at"]))
            for t in data.get("data", [])[:COMMUNITY_MAX]]  # no matches: X sends no "data" key


def community_recent(q, days, fetch=None):
    """T-12166: (claims, failures, skipped) for posts created within the last `days` days that match q. Hacker News and
    Reddit need no key. YouTube and X are searched only with their key in secrets.env (YOUTUBE_API_KEY, X_BEARER_TOKEN),
    sent as a request header, never in the URL; without one each is skipped and named in `skipped`. Each post is a
    community Claim quoting its title and citing its permalink, so verify() checks it like any other claim. The window is
    enforced here, on each post's own creation time. A source that fails adds (name, reason) to failures and contributes
    nothing."""
    from sampo import models
    get = fetch or _PAGE_FETCH
    now = time.time()
    cutoff = int(now - days * 86400)
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(cutoff))
    period = "week" if days <= 7 else "month" if days <= 31 else "year" if days <= 365 else "all"  # the code filters the window
    sources = [
        ("Hacker News", _hn_items, "https://hn.algolia.com/api/v1/search_by_date?" + urllib.parse.urlencode(
            {"query": q, "tags": "story", "numericFilters": f"created_at_i>{cutoff}", "hitsPerPage": COMMUNITY_MAX}), None),
        ("Reddit", _reddit_items, "https://www.reddit.com/search.json?" + urllib.parse.urlencode(
            {"q": q, "sort": "new", "t": period, "limit": COMMUNITY_MAX, "type": "link"}),
         {"User-Agent": "Sampo research (community search)"}),  # Reddit asks for a descriptive client, not a browser's
    ]
    skipped = []
    yt_key, x_key = models.secret("YOUTUBE_API_KEY"), models.secret("X_BEARER_TOKEN")
    if yt_key:
        sources.append(("YouTube", _yt_items, "https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode(
            {"part": "snippet", "type": "video", "order": "date", "q": q, "maxResults": COMMUNITY_MAX,
             "publishedAfter": since}), {"X-Goog-Api-Key": yt_key}))
    else:
        skipped.append(("YouTube", "not searched, no YOUTUBE_API_KEY in secrets.env"))
    if x_key:  # X's recent search reaches 7 days back and no further: a longer window is searched for 7 days, and said so
        x_since = max(cutoff, int(now) - X_RECENT_DAYS * 86400 + 60)  # a minute inside X's limit, not on it
        if days > X_RECENT_DAYS:
            skipped.append(("X", f"searched the last {X_RECENT_DAYS} days only: X's recent search reaches no further"))
        sources.append(("X", _x_items, "https://api.x.com/2/tweets/search/recent?" + urllib.parse.urlencode(
            {"query": q + " -is:retweet", "max_results": COMMUNITY_MAX, "tweet.fields": "created_at",
             "start_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(x_since))}), {"Authorization": "Bearer " + x_key}))
    else:
        skipped.append(("X", "not searched, no X_BEARER_TOKEN in secrets.env"))
    def read(src):  # one source that raises costs its own posts, never the others (as verify's safe())
        try:
            return get(src[2], src[3])
        except Exception as e:
            return None, f"{type(e).__name__}: {c.fit(str(e), 60)}"
    with ThreadPoolExecutor(len(sources)) as pool:  # the sources are read at once, as verify reads its pages
        fetched = list(pool.map(read, sources))
    claims, failures = [], []
    for (name, parse, _, _), (text, why) in zip(sources, fetched):
        if text is None:
            failures.append((name, why))
            continue
        try:
            items = parse(json.loads(text))
        except (ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError) as e:
            failures.append((name, f"not the JSON it should be ({type(e).__name__})"))
            continue
        for title, link, created in items:
            if isinstance(title, str) and title.strip() and isinstance(created, (int, float)) \
                    and in_window(created, days, now):
                claims.append(Claim(title.strip(), link, title.strip(), "community",
                                    time.strftime("%Y-%m-%d", time.gmtime(created)), "community"))  # kind: never verified
    return claims, failures, skipped


def _child(model, tools, system, *, project=None, among=1):
    c.refuse_if_paused(c.launch_target(project))
    from sampo import ideas
    return ["claude", *ideas.READ_ONLY_FLAGS, "-p", "--model", model, "--no-session-persistence", "--output-format", "json",
            "--max-budget-usd", f"{budget.share(among):g}",  # T-0776: its share of what the command's cap has left
            "--setting-sources", "project,local",
            "--tools", tools, *(["--allowed-tools", tools] if tools else []), *NO_MCP, "--append-system-prompt", system]


def _run(jobs, timeout, *, project):
    """[(text or None, error)] for [(argv, stdin)], run in parallel in a scratch folder (T-0295: fmideas' runner)."""
    from sampo import ideas
    return ideas.run_children([(argv, stdin, "") for argv, stdin in jobs], timeout, "research", role="research", project=project,
                              each=0.2)  # T-8635


MARK = {"verified": "✓", "not found": "✗", "unchecked": "?"}


_SOURCE_URL = re.compile(r'https?://[^\s"]+')


def _url(x):
    """The claim's source URL as the note line may show it (T-5560): one URL with no space or double quote, so the
    model's SOURCE field cannot carry a ' — ' or a second tail; anything else is no source."""
    u = (x.url or "").strip()
    return u if _SOURCE_URL.fullmatch(u) else ""


def _how(x):
    """T-2397: how a claim was learned: read (a cited page), ran (its source is a command) or recalled (no source)."""
    u = (x.url or "").strip()
    return "ran" if u.startswith(("run:", "`")) else "read" if _url(x) else "recalled"


# str.splitlines' line breaks (T-5560): a model field holding one would start a note line of its own
_LINE_BREAKS = re.compile(r"[\r\n\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")


def _field(s, quote=False, parens=False):
    """A model-written field, made unable to forge the note line's ' — ' separator or its source tail, or to start a
    line of its own (T-5560): every str.splitlines break becomes a space, no em-dash separator is left inside it, no
    double quote in a quote, no parenthesis in a tier, date, why or support. The source URL is not a field: _url keeps
    it only when it is one URL, so no space or double quote in it can start a tail."""
    s = _LINE_BREAKS.sub(" ", str(s or "")).replace(" — ", " – ")
    if quote:
        s = s.replace('"', "'")
    if parens:
        s = s.replace("(", "[").replace(")", "]")
    return s


def _line(x):
    return (f"- {MARK[x.status]} [{_how(x)}] {_field(x.text)} — {_url(x) or 'no source'}"
            + (f' "{_field(x.quote, quote=True)}"' if x.quote else "")
            + f" ({_field(x.tier, parens=True)}, {_field(x.date, parens=True)}"
            + (f"; {x.status}: {_field(x.why, parens=True)}" if x.status != "verified" else "; quote found") + ")"
            + (f" · {_field(x.support, parens=True)}" if x.support else ""))


def cmd_ask(args):
    from sampo import cli
    p = cli.resolve(args)
    c.refuse_if_paused(p)
    if args.file:  # T-0239: a queue of questions, one note each (each budget-checked on its own)
        if args.name or args.sub or args.question:
            raise cli.UsageError("--file takes no question, --name or --sub: each line is planned and named on its own")
        if getattr(args, "days", None) is not None and not 1 <= args.days <= MAX_DAYS:  # refused up front, not per line
            raise cli.UsageError(f"--days takes 1 to {MAX_DAYS} (the window in days)")
        try:
            with open(args.file, encoding="utf-8", errors="replace") as f:
                lines = [ln.strip()[:500] for ln in itertools.islice(f, 1000)]  # bounded however big the file is
        except OSError as e:
            raise cli.UsageError(f"--file: {e.strerror or e}")
        qs = [ln for ln in lines if ln and not ln.startswith("#")]
        if not qs or len(qs) > 20:
            raise cli.UsageError(f"{args.file}: {len(qs) or 'no'} questions — give 1 to 20, one per line")
        notes, failed = [], []
        for q in qs:  # review: one failing question doesn't hide the notes already written, or stop the rest
            try:
                notes.append(_ask(p, args, q)[0])
            except cli.UsageError as e:
                failed.append({"question": q, "error": str(e)})
        cli.out(args, {"notes": notes, "failed": failed}, "\n".join(
            [f"Research note: {n['path']} ({n['claims']} claims, {n['conflicts']} possible conflict(s))" for n in notes]
            + [f"failed: {x['question']} — {x['error']}" for x in failed]))
        unverified = sum(n.get("not_found") or 0 for n in notes)
        if unverified:
            print(f"sampo: {unverified} claim(s) quote words that aren't on the cited page: treat them as unverified",
                  file=sys.stderr)
        return 1 if failed else 0
    q = (args.question or "").strip()
    if not q:
        raise cli.UsageError("ask what? (a question, or --file FILE with one per line)")
    res, text, count = _ask(p, args, q)
    cli.out(args, res, text)
    if count["not found"]:
        print(f"sampo: {count['not found']} claim(s) quote words that aren't on the cited page: treat them as unverified",
              file=sys.stderr)


def _ask(p, args, q, frames=None):
    """(result, summary text, counts) for one question: recall, plan, research (on two models with --quorum), verify,
    cross-check, one note. frames: {sub-question: its own question frame}; a sub-question without one gets q."""
    from sampo import cli
    from sampo import recall
    if getattr(args, "days", None) is not None and not 1 <= args.days <= MAX_DAYS:
        raise cli.UsageError(f"--days takes 1 to {MAX_DAYS} (the window in days)")
    # most of the question's words, or it isn't known yet
    known = [h for h in recall.recall(p, q, n=5, cover=0.67) if h[1] in ("research", "brief", "decision")]
    subs = [s.strip() for s in args.sub or [] if s.strip()]
    try:
        budget.check("research", budget.estimate("research", (0 if subs else 1) + min(len(subs) or args.fanout,
                                                                                          args.fanout)
                                                     * (2 if args.quorum else 1), 0.2),
                       "a smaller --fanout" + (", or no --quorum" if args.quorum else ""))
    except budget.BudgetError as e:
        raise cli.UsageError(str(e))
    try:
        if not subs:
            [(plan, err)] = _run([(_child(args.model, "", PLANNER.format(n=args.fanout), project=p, among=1 + args.fanout), f"Question: {q}\n")],
                                 args.timeout, project=p.slug)
            subs = [ln.strip()[2:].strip() for ln in (plan or "").splitlines() if ln.strip().startswith("- ")]
            if not subs:
                raise cli.UsageError(f"the planner gave no sub-questions ({err or c.fit(plan or '', 120)}); "
                                       f"pass them with --sub")
        subs = subs[:args.fanout]
        models = [args.model] + ([args.quorum] if args.quorum and args.quorum != args.model else [])
        runs = {m: _run([(_child(m, WEB_TOOLS, RESEARCHER, project=p, among=len(subs) * len(models)),
                          f"Question: {(frames or {}).get(s, q)}\nSub-question: {s}\n") for s in subs],
                        args.timeout, project=p.slug) for m in models}  # T-0229 --quorum: the same researchers on a second model
    except OSError as e:
        raise cli.UsageError(str(e))
    answers = runs[args.model]
    parsed = {m: [parse_claims(a or "") for a, _ in got] for m, got in runs.items()}
    for m, per_sub in parsed.items():
        for i, got in enumerate(per_sub):
            for x in got["claims"]:
                x.sub, x.model = i, m
    claims = [x for per_sub in parsed.values() for got in per_sub for x in got["claims"]]
    days = getattr(args, "days", None)
    community, community_failed, community_skipped = [], [], []
    if days:  # T-12166: posts from the last N days, each one a claim verify() checks like the rest
        community, community_failed, community_skipped = community_recent(q, days)
        for x in community:
            x.sub, x.model = -1, "community"
        claims += community
    if not claims:
        why = "; ".join(err or c.fit(c.plain(a or ""), 100) for a, err in answers)
        raise cli.UsageError(f"no claims came back ({why})")
    if not args.no_verify:
        verify(claims)
    conflicts = cross_check(claims, models)
    unique = list({(x.sub, x.kind, x.text, x.url): x for x in claims}.values())  # both models' copies count once
    count = {k: sum(x.status == k for x in unique) for k in MARK}
    single = sum(x.kind == "claim" and x.support.startswith("single source") for x in unique)
    body = [f"# Research: {q}", "",
            f"Asked {c.now()[:10]} · {len(subs)} sub-question(s) · {len(unique)} claims: {count['verified']} quote "
            f"found, {count['not found']} quote not found, {count['unchecked']} unchecked. ✓ means the quoted words "
            f"are on the cited page, not that the claim is true; 'also:', 'single source' and possible conflicts come "
            f"from word overlap between claims, not from reading them.", ""]
    if known:
        body += ["## Already known (fm recall)"] + [f"- [recalled] {h[2]}" for h in known] + [""]
    for i, (s, (_, err)) in enumerate(zip(subs, answers)):
        mine, listed = [x for x in claims if x.sub == i], set()
        lines = []
        for x in mine:  # the same claim from both models is listed once (its support says both)
            if (x.kind, x.text, x.url) not in listed:
                listed.add((x.kind, x.text, x.url))
                lines.append((x.kind, _line(x)))
        opens = [o for got in (per_sub[i] for per_sub in parsed.values()) for o in got["open"]]
        body += [f"## {s}"] + [ln for k, ln in lines if k == "claim"]
        against = [ln for k, ln in lines if k == "against"]
        body += (["", "Against:"] + against if against else []) + (["", "Open:"] + [f"- {o}" for o in dict.fromkeys(opens)]
                                                                     if opens else [])
        body += [f"- ({m} failed: {got[i][1]})" if len(models) > 1 else f"- (failed: {got[i][1]})"
                 for m, got in runs.items() if got[i][1]]  # review: a second model that failed is named, not silent
        body.append("")
    if days:  # T-12166: the community section says what was searched, what failed and what is not searched at all
        body += [f"## Community posts, last {days} day(s) (the newest {COMMUNITY_MAX} per source are read, each dated "
                 f"in code)"]
        body += [_line(x) for x in community] or ["- (no posts in the window)"]
        body += [f"- ({name} failed: {why})" for name, why in community_failed]
        body += [f"- ({name}: {why})" for name, why in community_skipped]
        body.append("")
    if conflicts:  # T-0229: answers that disagree — settle these before a decision rests on either
        body += ["## Possible conflicts (similar claims that disagree, across sub-questions or models)"] + [
            f"- {x.text} ({_domain(x.url) or 'no source'}) ⟷ {y.text} ({_domain(y.url) or 'no source'})"
            for x, y in conflicts] + [""]
    body += ["## Decision", "- Recommendation: (what to do, decided from the claims above)",  # T-0599
             "- Would change if: (the fact that would flip it)",
             f"- Record it: fm task set {args.task or 'ID'} --section Decision --text \"Recommendation: …; would change "
             f"if: …\" (a RESEARCH task closing without one warns)", ""]
    name = args.name or "ask-" + (re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")[:40] or "q") + "-" \
        + time.strftime("%Y%m%d-%H%M")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", name):
        raise cli.UsageError(f"research name must be a plain file name, got {name!r}")
    path = os.path.join(p.dir, "research", name + ".md")
    with c.lock(p.dir):
        n = 2
        while not args.name and os.path.exists(path):  # review: two asks in one minute keep both notes
            path = os.path.join(p.dir, "research", f"{name}-{n}.md")
            n += 1
        name = os.path.basename(path)[:-3]
        c.write_atomic(path, c.defang(c.redact("\n".join(body))))
        c.log_event(p, "research", task=args.task, data={"name": name, "claims": len(unique), **count,
                                                          "conflicts": len(conflicts), "single": single},
                    session=cli.session())
        c.regen_views(p)
    res = {"path": path, "subs": subs, "claims": len(unique), "known": [h[2] for h in known], **count,
           "conflicts": len(conflicts), "single_source": single, "models": models,
           "failed": [err for got in runs.values() for _, err in got if err]
           + [f"{name}: {why}" for name, why in community_failed]
           }  # the unsearched sources are named in the note's community section, not failures
    text = (f"Research note: {path}\n  {len(unique)} claims over {len(subs)} sub-question(s): "
            f"{count['verified']} ✓ quote found, {count['not found']} ✗ not on the page, {count['unchecked']} ? "
            f"unchecked · {single} single-source · {len(conflicts)} possible conflict(s)"
            + (f"\n  already known: {'; '.join(c.fit(h[2], 80) for h in known[:3])}" if known else "")
            + "".join(f"\n  failed: {e}" for e in res["failed"]))
    return {k.replace(" ", "_"): v for k, v in res.items()}, text, count
