#!/usr/bin/env python3
"""Build the Pages site (T-1220): python3 site/build.py [OUT]  (default: _site beside site/)

Copies site/ (the landing page, style.css, assets) and the demo files, then renders one page per capability from
site/pages.py with charts drawn from site/data/stats.json (made by site/stats.py on a machine with Sampo's state).
Charts are inline SVG that follow the page's light and dark tokens; every mark has a hover title and every chart a
data table. Stdlib only, so the Pages workflow runs it with the runner's Python. T-1411: the pages load nothing from
another host (fonts are the reader's own, named first in style.css with system fallbacks); the build fails on any
page, stylesheet, script or picture that would."""
import html
import html.parser
import json
import math
import os
import re
import shlex
import hashlib
import shutil
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
def _v(rel):  # T-2060, T-2063: browsers keep a file by its URL, so the URL carries its content's hash
    with open(os.path.join(HERE, rel), "rb") as f:
        return rel + "?v=" + hashlib.sha256(f.read()).hexdigest()[:8]


# T-2753: assets/sampo.svg, favicon.ico and share.png are links into design/sampo/logo, so the Runestone files have one home
ICON, FAVICON, CSS, JS = _v("assets/sampo.svg"), _v("assets/favicon.ico"), _v("style.css"), _v("site.js")
FORGE_CSS, FORGE_JS = _v("forge.css"), _v("forge.js")  # T-2851: the landing's illustrated forge, loaded after style.css and before site.js
SECTIONS = _v("sections.css")  # T-2852: the section pages' forge, loaded after style.css
SOURCE_ONLY = {"build.py", "stats.py", "pages.py", "pages_machines.py", "record.py", "bench_safety.py", "__pycache__"}
TOKENS = os.path.join(ROOT, "design", "sampo", "tokens.json")
# T-7530: the glass is the platform's own: read from the Factory's tokens under its --fx- names, never typed a second time
GLASS = os.path.join(ROOT, "plugin", "web", "factory", "design", "tokens.json")
GLASS_THEME = ("glass-1", "glass-2", "glass-edge", "glass-top", "solid-1", "solid-2", "hair", "shadow-1", "ambient", "ambient-2", "light")
GLASS_SHARED = (("radius", ("control", "toast", "panel", "chip")), ("blur", ("1", "phone")), ("saturate", ("glass",)),
                ("lift", ("y",)), ("duration", ("small", "spring")), ("ease", ("spring",)))
TOKENS_START = "/* tokens: python3 site/build.py --tokens writes this block from design/sampo/tokens.json; edit the json */"
TOKENS_END = "/* end tokens */"
NIGHT = ".install, .window, .term, .ex-cmd"  # terminals are iron in either theme
# T-3996: the features index's groups (name, why, pages); pages.py orders PAGES by them
GROUPS = (("The loop", "plan, prove, decide, learn", ("planning", "judgment", "proof", "verifying", "decisions", "learning")),
          ("The Ward", "what the agent may never do", ("guard", "permissions", "review")),
          ("Many hands", "work that keeps moving", ("lanes", "drive", "self-running", "initiative")),
          ("Machines and teams", "more than one computer, session or project", ("machines", "fleet", "sharing", "sessions")),
          ("Improves itself", "towers, trials and big ideas", ("kalevala", "louhi", "moons", "underworld", "model-layer",
                                                              "lacks")),
          ("Where you see it", "every view, one state", ("panel", "code", "tools", "speed")),
          ("Library and looks", "what it knows and draws", ("cards", "playbooks", "shaders", "gallery", "effects")),
          ("The record", "measured, then shipped", ("benchmarks", "native-bench", "releases")))


def tokens_css():
    """T-2753: design/sampo/tokens.json as custom properties, the one source of the site's colours, type and motion."""
    with open(TOKENS, encoding="utf-8") as f:
        t = json.load(f)
    with open(GLASS, encoding="utf-8") as f:
        glass = json.load(f)

    def own(group):
        return [(k, v["$value"]) for k, v in group.items() if not k.startswith("$")]

    def rows(decls, per=4):
        return "\n".join("  " + " ".join(decls[i:i + per]) for i in range(0, len(decls), per))

    def stack(names):
        return ", ".join(n if re.fullmatch(r"[A-Za-z][\w-]*", n) else json.dumps(n) for n in names)

    def theme(name, pad=""):
        return "\n".join(pad + r for r in rows([f"--{k}: {v};" for k, v in own(t[name]["color"]) + own(t[name]["chart"]) + own(t[name].get("art", {}))] +
                                               [f"--fx-{k}: {glass['theme'][name][k]['$value']};" for k in GLASS_THEME] +
                                               [f"color-scheme: {name};"]).splitlines())

    ratio = t["font"]["scale"]["ratio"]["$value"]
    light = "\n".join([
        rows([f"--font-{k}: {stack(t['font'][k]['$value'])};" for k in ("display", "text", "mono")], 1),
        rows([f"--step-{n}: {round(ratio ** n, 3)}rem;" for n in range(1, 7)], 3),
        rows([f"--dur-{k}: {v};" for k, v in own(t["motion"]["duration"])]),
        rows([f"--ease-{k}: cubic-bezier({', '.join(str(x) for x in v)});" for k, v in own(t["motion"]["easing"])] +
             [f"--autoplay-limit: {t['motion']['autoplay-limit']['$value']};"], 2),
        rows([f"--fx-{g}-{k}: {glass['shared'][g][k]['$value']};" for g, keys in GLASS_SHARED for k in keys])])
    return (f"{TOKENS_START}\n:root {{\n{theme('light')}\n{light}\n}}\n"
            f"@media (prefers-color-scheme: dark) {{\n  :root:not([data-theme=\"light\"]) {{\n{theme('dark', '  ')}\n  }}\n}}\n"
            f":root[data-theme=\"dark\"], {NIGHT} {{\n{theme('dark')}\n}}\n{TOKENS_END}")


def _token_span(css):
    start, end = css.find(TOKENS_START), css.find(TOKENS_END)
    if start < 0 or end < start:
        raise SystemExit("build.py: site/style.css lost its tokens block; run python3 site/build.py --tokens")
    return start, end + len(TOKENS_END)


def check_tokens(css):
    """The build refuses a style.css whose tokens block isn't what tokens.json makes, so the two never drift."""
    start, end = _token_span(css)
    if css[start:end] != tokens_css():
        raise SystemExit("build.py: site/style.css's tokens block is stale; run python3 site/build.py --tokens")


def write_tokens(path):
    with open(path, encoding="utf-8") as f:
        css = f.read()
    start, end = _token_span(css)
    with open(path, "w", encoding="utf-8") as f:
        f.write(css[:start] + tokens_css() + css[end:])
TYPES = ["FEATURE", "FIX", "CLEAN", "PERFORMANCE", "SECURITY", "RESEARCH"]
esc = html.escape


def fmt(n):
    return f"{n:,.0f}" if (isinstance(n, (int, float)) and abs(n) >= 100) or isinstance(n, int) else f"{n:g}"


def safe_out(out):
    """Site review: the output folder is wiped first, so never the repo, its site/ source, a folder holding either,
    the home folder or the root."""
    out = os.path.realpath(out)
    keep = [os.path.realpath(x) for x in (ROOT, HERE, os.path.expanduser("~"))]
    return out != os.path.sep and not any(out == k or k.startswith(out.rstrip(os.sep) + os.sep) for k in keep)


OWN_HOSTS = {"chasesunstrom.github.io"}  # the site itself
# T-1785: XML namespace URIs in script or CSS text are names, never fetched; in a src or href they still count
NAMESPACES = {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink", "http://www.w3.org/1999/xhtml"}
ABSOLUTE = re.compile(r"""(?i)\bhttps?:[/\\]{2}[^\s'"`)<>]+""")  # any http(s) URL in a stylesheet or script
CSS_SHORT = re.compile(r"""(?i)(?:url\(\s*|@import\s+)['"]?([/\\]{2}[^\s'")]+)""")  # url(//host/x), @import "//host"


def _outside(url):
    """The URL if it names a host other than the site's own (as a browser reads it: tabs and newlines dropped, \\ as /)."""
    try:
        u = urllib.parse.urlsplit(re.sub(r"[\t\n\r]", "", url).strip().replace("\\", "/"))
        return url if u.netloc and (u.hostname or "") not in OWN_HOSTS else None
    except ValueError:
        return url


def _text_urls(text):
    text = re.sub(r"(?s)/\*.*?\*/", "", text)
    return [u for u in ABSOLUTE.findall(text) if u not in NAMESPACES] + CSS_SHORT.findall(text)


class _Loads(html.parser.HTMLParser):
    """Every URL a page or SVG makes the browser fetch: src, srcset, poster, data, href off anything but a link to
    follow (<a>, <area>), CSS in <style> and style="", and any http(s) URL in a <script>."""

    def __init__(self):
        super().__init__()
        self.urls, self.inside = [], None

    def handle_starttag(self, tag, attrs):
        self.handle_startendtag(tag, attrs)
        self.inside = tag if tag in ("style", "script") else None

    def handle_startendtag(self, tag, attrs):
        for k, v in attrs:
            if v is None:
                continue
            if k == "srcset":
                self.urls += [c.split()[0] for c in v.split(",") if c.split()]
            elif k == "ping":  # <a ping> posts to each URL on a click
                self.urls += v.split()
            elif k in ("src", "poster", "data", "background") or k in ("href", "xlink:href") and tag not in ("a", "area"):
                self.urls.append(v)
            elif k == "style":
                self.urls += _text_urls(v)

    def handle_endtag(self, tag):
        self.inside = None

    def handle_data(self, data):
        if self.inside:
            self.urls += _text_urls(data)


def outside_loads(text, ext):
    """T-1411: the URLs on another host that this .html, .svg, .css or .js file makes the browser fetch."""
    if ext in (".html", ".svg"):
        p = _Loads()
        p.feed(text)
        p.close()
        urls = p.urls
    else:
        urls = _text_urls(text)
    return [u for u in urls if _outside(u)]


def outside_hosts(out):
    """Each built file's outside loads, as "path: url" lines."""
    found = []
    for d, dirs, files in os.walk(out):
        dirs.sort()
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            if ext in (".html", ".svg", ".css", ".js"):
                with open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
                    rel = os.path.relpath(os.path.join(d, f), out)
                    found += [f"{rel}: {u}" for u in outside_loads(fh.read(), ext)]
    return found


def table(head, rows):
    th = "".join(f"<th>{esc(str(h))}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{esc(fmt(c) if isinstance(c, (int, float)) else str(c))}</td>" for c in r)
                 + "</tr>" for r in rows)
    return f'<details class="data"><summary>Show the numbers</summary><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></details>'


def legend(keys):
    return '<ul class="legend">' + "".join(f'<li><i class="sw s{i + 1}"></i>{esc(k.title() if k.isupper() else k)}</li>'
                                           for i, k in enumerate(keys)) + "</ul>"


def figure(title, note, svg, data):
    return (f'<figure class="chart forged"><figcaption><b>{esc(title)}</b>{f"<span>{esc(note)}</span>" if note else ""}'
            f'</figcaption>{svg}{data}</figure>')


LETTER = 8.05  # one letter of a chart's Martian Mono at 11.5 px


def slim_bars(title, rows, unit=""):
    """A bar chart drawn at a phone's own width, each label on its own line above its bars: style.css shows it on a narrow
    screen in place of the wide drawing that follows it, which would shrink whole. rows: (label, [(value, series, tip)],
    budget or None)."""
    w, y = 340, 0
    top = max([v for _, bars, mark in rows for v in [b[0] for b in bars] + [mark or 0]] + [1e-9])
    plot = w - 12 - LETTER * max([len(fmt(b[0]) + unit) for _, bars, _ in rows for b in bars] + [1])
    out = []
    for label, bars, mark in rows:
        out.append(f'<text class="lab" x="0" y="{y + 12}">{esc(str(label))}</text>')
        y += 18
        bx = plot * mark / top if mark else 0
        for v, series, tip in bars:
            bw = max(2, plot * v / top)
            at = max(bw, bx + 2) if bx and bx > bw - 4 and bx - bw < LETTER * len(fmt(v) + unit) + 10 else bw  # clear of the tick
            out.append(f'<rect class="m s{series}" x="0" y="{y}" width="{bw:.1f}" height="16" rx="4"><title>{esc(tip)}</title></rect>'
                       f'<text class="val" x="{at + 8:.1f}" y="{y + 12}">{fmt(v)}{esc(unit)}</text>')
            if bx:
                out.append(f'<line class="budget" x1="{bx:.1f}" x2="{bx:.1f}" y1="{y - 3}" y2="{y + 19}"/>')
            y += 22
        y += 8
    return f'<svg class="viz slim grow-x" viewBox="0 0 {w} {y}" role="img" aria-label="{esc(title)}">' + "".join(out) + "</svg>"


def hbars(title, note, items, unit="", series=1, budget=None):
    """Horizontal bars, sorted by the caller; value at each tip. budget: {label: value} draws a tick per row."""
    items = list(items)
    top = max([v for _, v in items] + list((budget or {}).values()) + [1])
    row, w = 30, 640
    label_w = max(170, round(LETTER * max([len(str(k)) for k, _ in items] + [0])) + 14)
    plot = w - label_w - 70
    h = row * len(items) + 8
    out = [slim_bars(title, [(k, [(v, series, f"{k}: {fmt(v)}{unit}")], (budget or {}).get(k)) for k, v in items], unit),
           f'<svg class="viz grow-x" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">']  # T-1615
    for i, (k, v) in enumerate(items):
        y = 4 + i * row
        bw = max(2, plot * v / top)
        out.append(f'<text class="lab" x="{label_w - 10}" y="{y + 17}" text-anchor="end">{esc(str(k))}</text>')
        out.append(f'<rect class="m s{series}" x="{label_w}" y="{y + 5}" width="{bw:.1f}" height="18" rx="4">'
                   f'<title>{esc(str(k))}: {fmt(v)}{unit}</title></rect>')
        bx = label_w + plot * budget[k] / top if budget and k in budget else 0
        tip = max(bw, bx - label_w + 4) if bx and bx - label_w - bw < 60 else bw  # past a budget tick it would cross
        out.append(f'<text class="val" x="{label_w + tip + 8:.1f}" y="{y + 18}">{fmt(v)}{esc(unit)}</text>')
        if bx:
            out.append(f'<line class="budget" x1="{bx:.1f}" x2="{bx:.1f}" y1="{y + 1}" y2="{y + 27}">'
                       f'<title>budget {fmt(budget[k])}{unit}</title></line>')
    out.append("</svg>")
    head = ["", "value"] + (["budget"] if budget else [])
    rows = [[k, v] + ([budget.get(k, "")] if budget else []) for k, v in items]
    return figure(title, note, "".join(out), table(head, rows))


def pairs(title, note, rows, names=("With Sampo", "Claude Code"), unit=""):
    """Two horizontal bars per row (series 1 and 2), each with its value at the tip: rows are (label, a, b)."""
    rows = list(rows)
    top = max([max(a, b) for _, a, b in rows] + [1e-9])
    band, label_w, w = 72, 0, 640  # T-1239: each label above its bars, full width, so a long task name stays inside
    plot = w - label_w - 80
    h = band * len(rows) + 6
    out = [slim_bars(title, [(k, [(v, j + 1, f"{k} · {names[j]}: {fmt(v)}{unit}") for j, v in enumerate((a, b))], None) for k, a, b in rows], unit),
           f'<svg class="viz pairs grow-x" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">']
    for i, (k, a, b) in enumerate(rows):
        y = 4 + i * band
        out.append(f'<text class="lab" x="0" y="{y + 14}">{esc(str(k))}</text>')
        for j, (v, name) in enumerate(((a, names[0]), (b, names[1]))):
            yy = y + 20 + j * 22
            bw = max(2, plot * v / top)
            out.append(f'<rect class="m s{j + 1}" x="{label_w}" y="{yy}" width="{bw:.1f}" height="18" rx="4">'
                       f'<title>{esc(str(k))} · {esc(name)}: {fmt(v)}{unit}</title></rect>'
                       f'<text class="val" x="{label_w + bw + 8:.1f}" y="{yy + 13}">{fmt(v)}{esc(unit)}</text>')
    out.append("</svg>")
    return figure(title, note, legend(list(names)) + "".join(out),
                  table(["", names[0], names[1]], [[k, a, b] for k, a, b in rows]))


def verdicts(rows, names=("Claude Code alone", "With Sampo")):
    """A table of commands and what each setup does with them; the stamp carries the outcome, never colour alone."""
    stamp = {"deny": '<span class="stamp stop">Stopped</span>', "saved": '<span class="stamp sig">Saved first</span>',
             "allow": '<span class="stamp warn">Runs</span>', "run": '<span class="stamp warn">Runs</span>'}
    body = "".join(f"<tr><td><code>{esc(r['cmd'])}</code><br><small>{esc(r.get('what', ''))}</small></td>"
                   f"<td>{stamp['run']}</td><td>{stamp.get(r['decision'], esc(r['decision']))}</td></tr>" for r in rows)
    return (f'<div class="verdicts"><table><thead><tr><th>Command</th><th>{esc(names[0])}</th><th>{esc(names[1])}</th>'
            f'</tr></thead><tbody>{body}</tbody></table></div>')


def columns(title, note, rows, keys, label_key="day", short=lambda s: s[5:]):
    """Columns over time, stacked when there is more than one key; a 2px surface gap between segments."""
    w, h, left, bottom, top_pad = 640, 240, 44, 26, 12
    totals = [sum(r.get(k, 0) for k in keys) for r in rows]
    top = max(totals + [1])
    step = 10 ** max(0, len(str(int(top))) - 1)
    top_tick = -(-top // step) * step
    plot_w, plot_h = w - left - 8, h - bottom - top_pad
    slot = plot_w / max(1, len(rows))
    bw = min(46, slot * 0.62)
    out = [f'<svg class="viz grow-y" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">']  # T-1615
    for t in range(0, int(top_tick) + 1, int(max(1, top_tick // 4))):
        y = top_pad + plot_h - plot_h * t / top_tick
        out.append(f'<line class="grid" x1="{left}" x2="{w - 8}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="tick" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(t)}</text>')
    for i, r in enumerate(rows):
        x = left + i * slot + (slot - bw) / 2
        y = top_pad + plot_h
        for j, k in enumerate(keys):
            v = r.get(k, 0)
            if not v:
                continue
            hh = plot_h * v / top_tick
            y -= hh
            gap = 2 if j else 0
            out.append(f'<rect class="m s{j + 1}" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(1, hh - gap):.1f}"'
                       f' rx="{3 if j == len(keys) - 1 or len(keys) == 1 else 1}">'
                       f'<title>{esc(r[label_key])} · {esc(k.title() if k.isupper() else k)}: {fmt(v)}</title></rect>')
        if len(rows) <= 16 or i % 2 == 0:
            out.append(f'<text class="tick" x="{x + bw / 2:.1f}" y="{h - 8}" text-anchor="middle">{esc(short(r[label_key]))}</text>')
    out.append(f'<line class="axis" x1="{left}" x2="{w - 8}" y1="{top_pad + plot_h}" y2="{top_pad + plot_h}"/></svg>')
    data = table([label_key] + keys + (["total"] if len(keys) > 1 else []),
                 [[r[label_key]] + [r.get(k, 0) for k in keys] + ([t] if len(keys) > 1 else []) for r, t in zip(rows, totals)])
    return figure(title, note, (legend(keys) if len(keys) > 1 else "") + "".join(out), data)


def line(title, note, rows, key, label_key):
    """One series over time, 2px line, the last value labelled at its end."""
    if not rows:  # site review: no release commits yet raised IndexError
        return figure(title, note, "<p>No data yet.</p>", "")
    w, h, left, bottom, top_pad = 640, 220, 50, 26, 16
    vals = [r[key] for r in rows]
    lo, hi = 0, max(vals + [1])
    step = 10 ** max(0, len(str(int(hi))) - 1)
    hi = -(-hi // step) * step
    plot_w, plot_h = w - left - 70, h - bottom - top_pad
    xs = [left + (plot_w * i / max(1, len(rows) - 1)) for i in range(len(rows))]
    ys = [top_pad + plot_h - plot_h * (v - lo) / (hi - lo) for v in vals]
    out = [f'<svg class="viz draw" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">']  # T-1615
    for t in range(0, int(hi) + 1, int(max(1, hi // 4))):
        y = top_pad + plot_h - plot_h * t / hi
        out.append(f'<line class="grid" x1="{left}" x2="{left + plot_w}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="tick" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{fmt(t)}</text>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    out.append(f'<polyline class="ln s1" points="{pts}" fill="none" pathLength="1"/>')  # T-1615: drawn as a fraction
    for x, y, r in zip(xs, ys, rows):
        out.append(f'<circle class="dot s1" cx="{x:.1f}" cy="{y:.1f}" r="4"><title>{esc(r[label_key])}: {fmt(r[key])}</title></circle>')
    out.append(f'<text class="val" x="{xs[-1] + 10:.1f}" y="{ys[-1] + 4:.1f}">{fmt(vals[-1])}</text>')
    for i in sorted({0, len(rows) // 2, len(rows) - 1}):  # two rows: each label once
        out.append(f'<text class="tick" x="{xs[i]:.1f}" y="{h - 8}" text-anchor="middle">{esc(rows[i][label_key])}</text>')
    out.append(f'<line class="axis" x1="{left}" x2="{left + plot_w}" y1="{top_pad + plot_h}" y2="{top_pad + plot_h}"/></svg>')
    return figure(title, note, "".join(out), table([label_key, key], [[r[label_key], r[key]] for r in rows]))


def tiles(pairs, cls=""):
    return f'<div class="tiles{" " + cls if cls else ""}">' + "".join(f'<div class="tile"><span>{esc(label)}</span>'
                                           f'<strong>{fmt(v) if isinstance(v, (int, float)) else esc(v)}</strong></div>'
                                           for label, v in pairs) + "</div>"


PROOF_MARK = "<!-- proof: build.py fills the dials (T-1609) -->"
SHADER_MARK = "<!-- shaders: build.py fills it with four shader cards running live (T-2062) -->"
LANDING_SHADERS = ("shader-aurora-bands", "shader-soft-caustics", "shader-grain-gradient", "shader-halftone")
MOONS_MARK = "<!-- moons: build.py fills the heading and the list from genesis.json's moonshots (T-2851) -->"
STATIONS = [("tasks_done", "tasks done"), ("evidence", "evidence runs"), ("proofs", "proofs"), ("commits", "commits")]


def moons_html(rows):
    """T-2851: the Moons section's heading, intro and list from genesis.json's moonshots: the wild 4s and 5s, the wildest
    first then by id, every count from the rows (the chart beside it is a drawing and says its own)."""
    n = len(rows)
    top = sorted((r for r in rows if (r.get("wild") or 0) >= 4), key=lambda r: (-r["wild"], r["id"]))  # T-2958: unrated
    kills = [r["id"] for r in rows if r["stage"] == "kill"]
    built = sum(r["stage"] == "built" for r in rows)
    ideas = sum(r["stage"] == "idea" for r in rows)
    kill = (f" {', '.join(kills[:-1]) + ' and ' if len(kills) > 1 else ''}{kills[-1]} "
            f"{'stand' if len(kills) > 1 else 'stands'} at {'their' if len(kills) > 1 else 'its'} kill test, a crescent."
            if kills else "")
    made = f" {built} {'is' if built == 1 else 'are'} built." if built else " None is built, so no moon is full."
    items = "".join(f'<li{" class=" + chr(34) + "kt" + chr(34) if r["stage"] == "kill" else ""}><b>{esc(r["id"])}</b>'
                    f'<span>{esc(r["title"])}<i>wild {r["wild"]} of 5 · {"kill test" if r["stage"] == "kill" else esc(r["stage"])}</i></span></li>'
                    for r in top)
    return (f'<p class="eyebrow">Moons and the Underworld</p>\n    <h2 id="moons-h">{n} moonshots over the forge, <em>the wildest first</em></h2>\n'
            f'    <p class="intro">Moons is the moonshot catalogue: ideas too large for a task, each with what it needs first. It holds {n}; '
            f'these are the {len(top)} rated 4 or 5 of 5 for wildness, wildest first. {ideas} of the {n} are still ideas, a thin sliver '
            f'on the chart;{kill}{made} <a class="more" href="genesis/index.html#moonshots">All of them in Kalevala&#x27;s sky</a></p>\n'
            f'    <ol class="moons">{items}</ol>')


HERO_CTA_MARK = "<!-- hero-cta: build.py fills the install and features links (T-7899) -->"
HERO_CTA = ('<div class="hero-cta"><a class="plate" href="#install">Get started</a>'
            '<a class="btn2" href="#factory">See the Factory</a>'
            '<a class="tour-all" href="features/index.html">All features <span aria-hidden="true">→</span></a></div>')
PROVING_MARK = "<!-- proving: build.py fills the section from stats.json's proving rows, or drops it when there are none (T-5385) -->"
PROVING_OPEN = '<section class="sec proving" id="proving" aria-labelledby="prove-h">'


def _n(v):
    """A figure from a record: a number, else 0 (a bool is no figure)."""
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


# T-5385 step 5: the arm names the exam writes, read as the page's roles (any other arm shows its own name)
PROVING_ROLES = {"plain": "Claude alone", "foreman": "Claude in Sampo", "smith": "local model in Sampo",
                 "oracle": "ceiling", "empty": "floor"}
PROVING_NAMES = {"foreman": "sampo"}  # the arm's data key keeps its name; the page shows the product's name


def _count(n, word):
    """T-5385: "1 run", "2 runs" (the counts read as words, not as a bare number of a noun)."""
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def proving_html(data):
    """T-5385: the landing's benchmarks section from stats.json's proving rows: each arm's goal-set results over its graded
    runs (done, false done, cost), each run's arms side by side (pairs), the local model's climb run by run against Claude
    alone, and the local-vs-Claude parity per lane class (the share of local shadow builds whose tests verdict agrees with
    the lane's), with the classes local trails on named. Models appear only as family and size. '' when there is no run
    and no parity row: the section is then left out."""
    runs = [r for r in (data.get("runs") or []) if isinstance(r, dict)]
    par = data.get("parity") or {}
    classes = par.get("per_class") or {}
    if not runs and not _n(par.get("rows")):
        return ""
    arms, by_run = {}, {}
    for r in runs:
        name = str(r.get("arm") or "arm")
        a = arms.setdefault(name, {"runs": 0, "scenarios": 0, "done": 0, "false_done": 0, "cost": 0.0})
        a["runs"] += 1
        for k in ("scenarios", "done", "false_done"):
            a[k] += int(_n(r.get(k)))
        a["cost"] += _n(r.get("cost"))
        by_run.setdefault(str(r.get("run") or ""), {})[name] = r
    share = lambda r: round(100 * _n(r.get("done")) / _n(r.get("scenarios"))) if _n(r.get("scenarios")) else 0
    order = sorted(arms.items(), key=lambda kv: (-(kv[1]["done"] / kv[1]["scenarios"]) if kv[1]["scenarios"] else 0, kv[0]))
    bars = "".join(f'<li style="--w:{min(100, round(100 * a["done"] / a["scenarios"]) if a["scenarios"] else 0)}%">'
                   f'<b>{esc(PROVING_NAMES.get(name, name))}</b><span class="prove-track"><i></i></span>'
                   f'<em>{esc(PROVING_ROLES.get(name, name))} · {a["done"]} of {a["scenarios"]} done · '
                   f'{a["false_done"]} false done · {_count(a["runs"], "run")}'
                   + (f' · ${a["cost"]:.2f}' if a["cost"] > 0 else "") + '</em></li>'
                   for name, a in order)
    pairs = "".join(f'<li><b>{esc(run)}</b>' + "".join(
        f'<span class="pair" style="--w:{share(by_run[run][name])}%"><span class="prove-track"><i></i></span>'
        f'<em>{esc(PROVING_ROLES.get(name, name))}: {_n(by_run[run][name].get("done")):g} of '
        f'{_n(by_run[run][name].get("scenarios")):g}</em></span>' for name in sorted(by_run[run])) + "</li>"
        for run in sorted(by_run))
    climb = "".join(f'<li><b>{esc(run)}</b><span class="prove-track"><i style="--w:{share(by_run[run]["smith"])}%"></i>'
                    + (f'<s style="--r:{share(by_run[run]["plain"])}%"></s>' if "plain" in by_run[run] else "")
                    + f'</span><em>{_n(by_run[run]["smith"].get("done")):g} of '
                    f'{_n(by_run[run]["smith"].get("scenarios")):g} done'
                    + (f' · Claude alone {share(by_run[run]["plain"])}%' if "plain" in by_run[run] else "") + '</em></li>'
                    for run in sorted(by_run) if "smith" in by_run[run])
    lanes = sorted(((k, v) for k, v in classes.items() if isinstance(v, dict) and _n(v.get("n"))), key=lambda kv: kv[0])
    rows = "".join(f'<li><b>{esc(k)}</b><span class="prove-track"><i style="--w:{round(100 * _n(v.get("rate")))}%"></i></span>'
                   f'<em>{round(100 * _n(v.get("rate")))}% agree · {_n(v.get("n"))} builds</em></li>' for k, v in lanes)
    matches = [str(x) for x in (par.get("matches") or [])]
    # Legacy exports have only pooled rates. New verdicts require enough samples from a single model.
    below = par.get("trailing")
    trailing = [k for k, v in lanes if k not in matches and
                (k in below if isinstance(below, list) else _n(v.get("rate")) < 1)]
    trails = (f'<p class="prove-trail">Local trails on {esc(", ".join(trailing))}.</p>' if trailing else "")
    says = (f"A local model matches Claude on {esc(', '.join(matches))}." if matches
            else "No local model reached the test agreement threshold." if trailing
            else "No lane class has enough local builds to say a local model matches Claude yet.")
    parts = []
    if runs:
        parts.append(f"{_count(len(runs), 'graded goal-set run')} over {_count(len(arms), 'arm')}")
    if _n(par.get("rows")):
        parts.append(f"{_n(par.get('rows')):g} local shadow builds graded by the lane's own tests")
    return (f'<p class="eyebrow">Benchmarks</p>\n    <h2 id="prove-h">Measured against Claude, <em>one graded run at a time</em></h2>\n'
            f'    <p class="intro">{" and ".join(parts)}. {says} '
            'These historical runs cover different subsets of scenarios. Compare methods within the same run. '
            '<a href="features/benchmarks.html">More benchmarks</a>.</p>\n'
            f'    <div class="prove"><ol class="prove-arms">{bars}</ol>'
            + (f'<div class="prove-runs"><p class="prove-cap">Pairs: each run\'s arms side by side</p>'
               f'<ol class="prove-pairs">{pairs}</ol>'
               f'<p class="prove-cap">Local climb, run by run, against Claude alone</p>'
               f'<ol class="prove-climb">{climb}</ol></div>' if runs else "")
            + f'<ol class="prove-lanes">{rows}</ol></div>\n    {trails}')

def fill_proving(page, data):
    """T-5385: the benchmarks section filled from the data, or left out whole when there is none (no empty heading)."""
    html_ = proving_html(data)
    if html_:
        return page.replace(PROVING_MARK, html_, 1)
    start = page.find(PROVING_OPEN)
    if start < 0:
        raise SystemExit("build.py: site/index.html lost the proving section")
    end = page.index("</section>", start) + len("</section>")
    return page[:start] + page[end:].lstrip("\n ")


def reading(n):
    """T-2759: a dial's needle, 0 to 1, a decade apart from 1 to 100,000, so a count of 7 and one of 7,000 both move."""
    return round(min(math.log10(max(n, 1)) / 5, 1), 3)


def proof(totals, asof=""):
    """T-1609, T-2040: the hero's proof ledger, the four totals from Sampo's own record as plain figures on hairlines
    (the diamond poster and its WebGL scene read as decoration, not data). Inline, so it is first paint. T-2759: each
    figure sits under a dial whose needle (--v) reads the same total; style.css draws the gear and the arc."""
    return dials([(label, totals.get(k) or 0) for k, label in STATIONS],
                 f'From Sampo\'s own record{", to " + esc(asof) if asof else ""}')


def dials(items, note):
    """T-2767: a row of dials, (label, count) each: the figure as text (site.js counts up to it), the needle its
    reading. NOTE is markup."""
    cells = "".join(f'<div style="--v:{reading(n):g}"><dt>{esc(label)}</dt><dd>{esc(fmt(n))}</dd></div>'
                    for label, n in items)
    return f'<div class="proof"><p>{note}</p><dl>{cells}</dl></div>'


# T-2903, T-3996: the main nav, once, for every page (label, path from the site root). Seven links: the landing's own
# sections are a scroll away on it, and every part of Sampo has its page under Features (T-3111: Works, the gallery)
NAV = (("Factory", "index.html#factory"), ("Features", "features/index.html"), ("Benchmarks", "features/benchmarks.html"),
       ("Kalevala", "genesis/index.html"), ("Cards", "cards.html"), ("Works", "works.html"), ("Install", "index.html#install"))
GITHUB = "https://github.com/ChaseSunstrom/sampo"
ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
DOC_PICTURES = ("diagrams/kalevala-light.svg", "diagrams/kalevala-dark.svg", "diagrams/merge-train-light.svg",
                "diagrams/merge-train-dark.svg", "screens/claude-code.png", "screens/smith-tui-light.svg", "screens/smith-tui-dark.svg")
# T-4331: the Factory's own test screens (a made-up team), so the picture is as current as the page it shows
FACTORY_VIEWS = (
    ("org", "Overview", "See active sessions, blocked lanes and the next task across machines."),
    ("projects", "Projects", "Find the machine reporting each repo and check which projects you registered."),
    ("queue", "Queue", "Preview the next tasks on each machine and compare them with the total waiting."),
    ("lanes", "Lanes", "Follow parallel builds through review and into the merge train."),
)
FACTORY_PICTURES = {
    f"factory-{view}{suffix}-{theme}.png": f"plugin/web/factory/design/shots/served/{view}-{width}-{theme}.png"
    for view, _, _ in FACTORY_VIEWS for width, suffix in ((1440, ""), (390, "-phone")) for theme in ("light", "dark")
}


def factory_tour():
    """Without JavaScript, each view still links directly to a full-size capture."""
    links = []
    for view, title, summary in FACTORY_VIEWS:
        current = ' aria-current="true"' if not links else ""
        links.append(f'<a href="assets/docs/factory-{view}-dark.png" data-view="{view}"{current}>'
                     f'<b>{title}</b><span>{summary}</span></a>')
    return "\n".join(links)


def nav_links(up, here="", landing=False):
    """NAV as links. up: the way to the site root; landing: its own anchors drop the file name; here: this page's path,
    marked current."""
    out = []
    for label, path in NAV:
        href = path[len("index.html"):] if landing and path.startswith("index.html#") else up + path
        cur = ' aria-current="page"' if path == here else ""
        out.append(f'<a href="{href}"{cur}>{esc(label)}</a>')
    return "\n    ".join(out)


def bar(up="", here="", landing=False):
    """T-3996: the one header every page carries, the landing's: the brand, NAV, a Sections menu where NAV doesn't fit
    (it also lists GitHub, whose button goes on a phone), the theme switch and GitHub."""
    home = "#top" if landing else up + "index.html"
    links = nav_links(up, here, landing)
    return (f'<header class="bar">\n  <a class="brand" href="{home}" aria-label="Sampo, home"><img src="{up}{ICON}" alt="" '
            f'width="34" height="34">Sampo</a>\n  <nav class="nav" aria-label="Sections">\n    {links}\n  </nav>\n'
            f'  <details class="menu">\n    <summary class="tbtn">Sections</summary>\n    <nav aria-label="Sections, on a '
            f'small screen">\n    {links}\n    <a href="{GITHUB}">GitHub</a>\n    </nav>\n  </details>\n'
            '  <button class="tbtn" id="theme" type="button" aria-label="Switch theme"><span class="n">Day<span class="lg">'
            'light</span></span><span class="d">Forge<span class="lg"> light</span></span></button>\n'
            f'  <a class="gh" href="{GITHUB}">GitHub</a>\n</header>')


def layout(title, desc, body, pages, here, depth=1, script=""):
    """A section page. pages=None: one wide column with no side list of feature pages (site/cards.html); script: its own JS."""
    up = "../" * depth
    current = ' aria-current="page"'
    by = {p["slug"]: p for p in pages or ()}  # T-3996: the side list in the index's groups
    nav = "".join(f'<p class="g">{esc(name)}</p>' + "".join(
        f'<a href="{up}features/{s}.html"{current if s == here else ""}>{esc(by[s]["nav"])}</a>' for s in slugs if s in by)
        for name, _, slugs in (GROUPS if pages else ()))
    shell = (f'<div class="wrap feature-shell">\n  <nav class="side" aria-label="Features">{nav}</nav>\n  '
             f'<main class="feature">{body}</main>\n</div>') if pages else f'<main class="wrap feature wide">{body}</main>'
    script = f'\n<script src="{up}{script}" defer></script>' if script else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>try {{ var t = localStorage.getItem("fm-theme"); if (t) document.documentElement.setAttribute("data-theme", t); }} catch (e) {{}}</script>
<title>{esc(title)} · Sampo</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)} · Sampo">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://chasesunstrom.github.io/sampo/assets/share.png">
<link rel="icon" href="{up}{ICON}" type="image/svg+xml">
<link rel="icon" href="{up}{FAVICON}" sizes="32x32">
<link rel="stylesheet" href="{up}{CSS}">
<link rel="stylesheet" href="{up}{SECTIONS}">
</head>
<body>
{bar(up, "features/index.html" if here == "features/index" else here if here in ("cards.html", "works.html") else f"features/{here}.html")}
{shell}
<footer>
  <div class="wrap">
    <a class="brand" href="{up}index.html"><img src="{up}{ICON}" alt="" width="22" height="22">Sampo</a>
    <nav aria-label="Links">
      <a href="https://github.com/ChaseSunstrom/sampo">Source</a>
      <a href="https://github.com/ChaseSunstrom/sampo/blob/main/README.md">Read me</a>
      <a href="https://github.com/ChaseSunstrom/sampo/blob/main/CHANGELOG.md">Changelog</a>
    </nav>
    <p class="fine">A community project for coding agents. Not made by or affiliated with Anthropic or any agent's maker. Charts are drawn from Sampo's own record of building itself.</p>
  </div>
</footer>
<script src="{up}{JS}"></script>{script}
</body>
</html>
"""


# T-1320: real fm code runs, one per kind of request, kept as their event streams (fm code --json) in demo/examples/
EXAMPLES = [("fix", "Fix a bug"), ("feature", "Add a feature"), ("rename", "Rename across files"),
            ("docs", "Write docs"), ("question", "Ask about the code"), ("new-project", "Start from an empty folder"),
            ("javascript", "Another language")]


def load_example(path):
    """One run's events → what its card shows: the request, the plan, each check before and after, the files, the
    worker turns, tokens, time and how it ended."""
    with open(path, encoding="utf-8") as f:
        ev = [json.loads(line) for line in f if line.startswith("{")]
    first = lambda kind: next((e for e in ev if e.get("event") == kind), {})
    checks = {}
    for e in ev:
        if e.get("event") == "verify":
            checks.setdefault(e.get("criterion"), {})["before" if e.get("label") == "before" else "after"] = e.get("exit")
    stat = {}
    for e in ev:
        if e.get("event") == "changed":
            stat.update(e.get("stat") or {f: stat.get(f, [0, 0]) for f in e.get("files") or []})
    tokens = next((e.get("total_in", 0) + e.get("total_out", 0) for e in reversed(ev) if e.get("event") == "tokens"), 0)
    ts = [e["ts"] for e in ev if isinstance(e.get("ts"), (int, float))]
    turns = [i for i, e in enumerate(ev) if e.get("event") == "worker"]
    # a worker CLI's turns may report no tokens: then the count, and the total on the closing line, are the planning's
    planning = bool(turns) and not any(e.get("event") == "tokens" for e in ev[turns[0]:])
    if planning:
        ev = [dict(e, text=re.sub(r"\s*\(tokens: \d+ in, \d+ out\)", "", e["text"])) if isinstance(e.get("text"), str) else e for e in ev]
    end = next((e for e in reversed(ev) if e.get("event") in ("closed", "blocked", "error", "answer")), {})
    return {"request": first("start").get("request", ""), "worker": first("start").get("worker"), "planning": planning,
            "plan": first("plan").get("plan") or {}, "checks": checks, "stat": stat, "tokens": tokens,
            "turns": sum(e.get("event") == "worker" for e in ev), "seconds": round(ts[-1] - ts[0]) if ts else None,
            "end": end.get("event"), "end_text": end.get("text", ""), "events": ev}


def _took(sec):
    return "" if sec is None else f"{sec // 60}m{sec % 60:02d}s" if sec >= 60 else f"{sec}s"


def example_html(name, label, ex):
    pl, worker = ex["plan"], ex["worker"]
    cmd = f"sampo smith {shlex.quote(ex['request'])}" + (f" --worker {shlex.quote(worker)}" if worker else "")
    rows = []
    for i, c in enumerate(pl.get("criteria") or [], 1):
        got = ex["checks"].get(i, {})
        after = got.get("after")
        chip = ("pass", "PASS") if after == 0 else ("fail", "FAIL") if after is not None else ("todo", "····")
        first = " (failed before the work)" if got.get("before") not in (0, None) else ""
        rows.append(f'<li><span class="chip {chip[0]}">{chip[1]}</span> {esc(c.get("text", ""))}'
                    f'<code>{esc(c.get("verify", ""))}</code><small>{first}</small></li>')
    files = "".join(f"<li><code>{esc(f)}</code> <span class=\"plus\">+{a}</span>"
                    + (f' <span class="minus">−{d}</span>' if d else "") + "</li>" for f, (a, d) in ex["stat"].items())
    facts = [f"{ex['turns']} worker turn{'s' if ex['turns'] != 1 else ''}" if ex["turns"] else "",
             f"{ex['tokens'] / 1000:.0f}k tokens" + (" to plan (the turns' own aren't recorded)" if ex.get("planning") else "")
             if ex["tokens"] else "", _took(ex["seconds"])]
    end = {"closed": "Closed", "blocked": "Blocked", "error": "Stopped", "answer": "Answer"}.get(ex["end"], "Ended")
    return (f'<article class="ex" id="ex-{name}"><header><span class="ex-kind">{esc(label)}</span>'
            f'<p class="ex-cmd"><code>{esc(cmd)}</code></p></header><div class="ex-body">'
            f'<img class="ex-shot" src="../assets/examples/{name}.svg" loading="lazy" alt="sampo smith tui at the end of this '
            f'run: {esc(pl.get("title", ""))}"><div class="ex-facts">'
            + (f'<p><b>Plan</b> {esc(pl.get("type", ""))} {esc(pl.get("tier", ""))} · {esc(pl.get("title", ""))}</p>'
               if pl.get("type") else '<p><b>Plan</b> a question: answered from the files, no task, nothing changed</p>')
            + (f'<p><b>Steps</b></p><ol class="ex-steps">{"".join(f"<li>{esc(s)}</li>" for s in pl.get("steps") or [])}</ol>'
               if pl.get("steps") else "")
            + (f'<p><b>Checks</b></p><ul class="ex-checks">{"".join(rows)}</ul>' if rows else "")
            + (f'<p><b>Changed</b></p><ul class="ex-files">{files}</ul>' if files else "")
            + (f'<div class="ex-answer"><p><b>{end}</b></p>{"".join(f"<p>{esc(x)}</p>" for x in ex["end_text"].split(chr(10)) if x.strip())}</div>'
               if ex["end"] == "answer" else f'<p class="ex-end"><b>{end}</b> {esc(ex["end_text"])}</p>')
            + f'<p class="ex-meta">{esc(" · ".join(x for x in facts if x))} · replay it: '
              f'<code>sampo smith tui --events demo/examples/{name}.jsonl</code> · '
              f'<a href="../stories/{name}.html">the case study</a></p></div></div></article>')


STEP_KINDS = {"before": "before", "verify": "check"}


def case_study_html(name, label, ex):
    """T-1541: one recorded run as a case study: its card, then every event in order at the time it came: the checks
    failing before the work, each step and what it changed, the checks after, and how it ended."""
    ev = ex["events"]
    t0 = next((e["ts"] for e in ev if isinstance(e.get("ts"), (int, float))), 0)
    rows = []
    for e in ev:
        kind, at = e.get("event"), e.get("ts")
        when = (_took(round(at - t0)) or "0s") if isinstance(at, (int, float)) else ""
        if kind == "verify":
            ok = e.get("exit") == 0
            rows.append((when, "before" if e.get("label") == "before" else "check",
                         f"{'passes' if ok else 'fails'}: <code>{esc(str(e.get('cmd') or ''))}</code>",
                         "pass" if ok else "fail"))
        elif kind == "step":
            rows.append((when, "step", esc(str(e.get("text") or f"step {e.get('step')}")), ""))
        elif kind == "changed":
            rows.append((when, "changed", ", ".join(f"<code>{esc(str(f))}</code>" for f in e.get("files") or []), ""))
        elif kind in ("closed", "blocked", "error", "answer"):
            rows.append((when, kind, esc(str(e.get("text") or "")), "pass" if kind == "closed" else ""))
    timeline = "".join(f'<li class="{cls}"><span class="at">{w}</span> <b>{esc(k)}</b> {txt}</li>'
                       for w, k, txt, cls in rows)
    title = ex["plan"].get("title") or ex["request"]
    return (f'<p class="kicker eyebrow">Case study · {esc(label)}</p><h1 class="engraved">{esc(title)}</h1><p class="lede">{esc(ex["request"])}'
            f'</p>{example_html(name, label, ex)}<section><h2>The run, event by event</h2>'
            f'<ol class="timeline">{timeline}</ol></section>'
            '<p class="next"><a href="../features/code.html">Back to sampo smith</a></p>')


def examples_html(folder=None):
    folder = folder or os.path.join(ROOT, "demo", "examples")
    cards = [example_html(n, label, load_example(os.path.join(folder, n + ".jsonl")))
             for n, label in EXAMPLES if os.path.isfile(os.path.join(folder, n + ".jsonl"))]
    return f'<div class="examples">{"".join(cards)}</div>' if cards else ""


def render_page(p, stats, pages):
    parts = [f'<p class="kicker eyebrow">{esc(p["nav"])}</p><h1 class="engraved">{esc(p["title"])}</h1><p class="lede">{p["lede"]}</p>']
    for block in p["blocks"]:
        kind = block[0]
        if kind == "text":  # T-1246: its body may be computed from the stats
            body = block[2](stats) if callable(block[2]) else block[2]
            parts.append(f"<section><h2>{esc(block[1])}</h2>{body}</section>")
        elif kind == "term":
            parts.append(f'<div class="term forged"><pre>{block[1]}</pre></div>')
        elif kind == "chart":
            parts.append(block[1](stats))
        elif kind == "raw":
            parts.append(block[1])
        elif kind == "examples":  # T-1320
            parts.append(f"<section><h2>{esc(block[1])}</h2>{block[2]}{examples_html()}</section>")
    i = [q["slug"] for q in pages].index(p["slug"])
    nxt = pages[(i + 1) % len(pages)]
    parts.append(f'<p class="next"><a href="{nxt["slug"]}.html">Next: {esc(nxt["nav"])}</a></p>')
    return layout(p["title"], desc_of(p, stats), "".join(parts), pages, p["slug"])


def desc_of(p: dict, stats: dict | None) -> str:
    """T-5035: a page's description; a callable one takes the stats, so a count in it is the build's and not typed."""
    return p["desc"](stats or {}) if callable(p["desc"]) else p["desc"]


def verbs_of(p: dict) -> str:
    """T-10349: the verbs a page's text and terminals show as `sampo VERB`, so the index's filter finds a page by the
    command a visitor knows (fleet, bus, ship) and not only by its name. Read from the page's own strings."""
    text = " ".join(b for block in p["blocks"] if block[0] in ("text", "term") for b in block[1:] if isinstance(b, str))
    seen = []
    for v in re.findall(r"(?<![\w-])sampo ([a-z][a-z0-9-]*)", re.sub(r"<[^>]+>", "", text)):
        if v not in seen:
            seen.append(v)
    return " ".join(seen)


def render_index(pages, stats=None):
    """T-3996: the features index in the landing's idiom: an engraved head over the GROUPS, each a
    numbered station of rows, a page's name in the display italic over what it does."""
    by = {p["slug"]: p for p in pages}
    groups = []
    for n, (name, why, slugs) in enumerate(GROUPS):
        rows = "".join(f'<li data-verbs="{esc(verbs_of(by[s]))}"><a href="{s}.html"><b>{esc(by[s]["nav"])}</b>'
                       f'<span>{esc(desc_of(by[s], stats))}</span></a></li>' for s in slugs)
        groups.append(f'<section class="fgroup" style="--i:{n}"><h2><span class="no">{ROMAN[n]}</span>{esc(name)}</h2>'
                      f'<p class="why">{esc(why)}</p><ol class="frows">{rows}</ol></section>')
    body = ('<div class="fhead"><p class="kicker eyebrow">Features</p><h1 class="engraved">Everything Sampo does,<br>'
            '<em>one page each</em></h1><p class="lede">Each page shows what one part of Sampo does, how it works, the '
            f'commands, and charts from Sampo\'s own record of building itself. {len(pages)} pages in '
            f'{len(GROUPS)} groups.</p></div>'
            # T-10349: the filter is the one control the page has; hidden until site.js runs, so with scripts off it
            # never shows (it would do nothing) and every link below is already there
            '<div class="ffilter" hidden><label for="ffilter">Find a feature</label>'
            '<input id="ffilter" type="search" placeholder="a page, a command or a word" autocomplete="off" spellcheck="false">'
            '<p id="ffilter-count" role="status" aria-live="polite"></p></div>'
            f'<div class="fgroups">{"".join(groups)}</div>')
    return layout("Features", "Every part of Sampo, with charts from its own history.", body, None, "features/index")


def roles(v):
    """T-2852: the records' words read a model by its role and the orchestrator as any agent: an endpoint's name
    ("jarvis") becomes "a large local model" and a bare "Claude" doing the work "the agent". The hosts Sampo is
    measured on and installs into (Claude Code, Claude Desktop) keep their names."""
    if isinstance(v, str):
        # a repo named jarvis ("jarvis (1,853)") and Claude's model names (Claude Opus) are facts, kept
        return re.sub(r"\bClaude\b(?! Code| Desktop| Haiku| Sonnet| Opus| Fable)", "the agent",
                      re.sub(r"(?i)[\w-]*jarvis[\w-]*(?!\s*\(\d)", "a large local model", v))
    if isinstance(v, list):
        return [roles(x) for x in v]
    if isinstance(v, dict):
        return {roles(k): roles(x) for k, x in v.items()}
    return v


# T-3101: the card store (plugin/lib/sampo/smallcards.py) as site/cards/. index.json is a small manifest: the counts per
# grid and cell (the page's facet counts, exact before a page loads) and the files. index.<n>.json are pages of CARD_PAGE
# cards in id order, each card's id, grid, cell, title, when line and commands, which the page searches (~420 B a card);
# <grid>-<n>.json hold the bodies (steps, example, check, traps) in blocks of CARD_BLOCK cards per grid, fetched when a
# card opens. Ids only grow, so a new card rewrites the manifest, the last page and its own block, nothing else.
CARD_BLOCK = 250
CARD_PAGE = 2000
CARD_GRIDS = {"general": ("kind", "stack", "stage", "surface"), "ui": ("component", "platform", "concern", "stage"),
              "variants": ("playbook", "profile")}
CARD_FILE = re.compile(r"(?:[a-z0-9-]+-|index\.)\d+|kit")  # the names the export writes; removal also needs the previous manifest to list them
GRID_NAME = re.compile(r"[a-z][a-z0-9-]{0,30}")  # a grid's name, it names files: = smallcards._NAME, the store's rule (a test pins it)


def checked_cmd(cmd):
    """A stored step's command as the site shows it: '' for one that only prints its own words (echo "Tests passed"), which
    reads as a check and checks nothing (T-8148). The step's text stays. The store's admit rule refuses new ones, by the
    same predicate; the cards kept before that rule are cleaned here, at every export."""
    if not re.match(r"\s*(?:echo|printf)\b", cmd):
        return cmd
    lib = os.path.join(ROOT, "plugin", "lib")
    if lib not in sys.path:
        sys.path.insert(0, lib)
    from sampo import smallcards
    return "" if smallcards.bare_print(cmd) else cmd


def _card(r):
    """(grid, index entry, body) of one stored card; None for a row that isn't one."""
    if not isinstance(r, dict) or not re.fullmatch(r"K-\d{1,9}", str(r.get("id") or "")) or not str(r.get("title") or "").strip():
        return None
    cell = r.get("cell")
    if isinstance(cell, dict):
        grid = str(cell.get("grid") or "general")
        grid = grid if GRID_NAME.fullmatch(grid) else "other"  # it names files: never a path
        cell = {str(k): str(v) for k, v in cell.items() if k != "grid"}
    elif r.get("playbook"):  # T-2917: a playbook's small-model variant fills no cell; its playbook by name, never a path
        book = str(r["playbook"]).replace("\\", "/")
        book = book.rsplit("references/", 1)[-1] if "references/" in book else book.rsplit("/", 1)[-1]
        grid, cell = "variants", {"playbook": book.removesuffix(".md"), "profile": str(r.get("profile") or "")}
    else:
        grid, cell = "other", {}
    steps = [{"do": str(s.get("do") or ""), "cmd": checked_cmd(str(s.get("cmd") or ""))} for s in r.get("steps") or []
             if isinstance(s, dict)]
    entry = {"id": r["id"], "grid": grid, "cell": cell, "title": str(r["title"]), "when": str(r.get("when") or ""),
             "cmds": "\n".join(s["cmd"] for s in steps if s["cmd"])}
    traps = r.get("traps")
    body = {"steps": steps, "example": str(r.get("example") or ""), "check": str(r.get("check") or ""),
            "traps": [str(t) for t in traps] if isinstance(traps, list) else []}
    return grid, entry, body


def _admit(rows):
    """[(grid, entry, body)] of the stored rows _card keeps: one per id, in id order (what export_cards writes)."""
    seen, cards = set(), []
    for r in rows:
        got = _card(r)
        if got and got[1]["id"] not in seen:
            seen.add(got[1]["id"])
            cards.append(got)
    cards.sort(key=lambda g: int(g[1]["id"][2:]))
    return cards


def _finite(text):
    v = float(text)
    if v in (float("inf"), float("-inf")):
        raise ValueError(f"{text} is out of range")
    return v


def _no_constant(name):
    raise ValueError(f"{name} is not a JSON value")


def read_json(path):
    """A data file whose figures the site publishes, read strictly (T-13944): NaN, Infinity, a number past a float's range
    (1e400) and nesting past the recursion limit are one line that names the file, never a figure on a page or a traceback."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f, parse_constant=_no_constant, parse_float=_finite)
    except (ValueError, RecursionError) as e:
        sys.exit(f"build.py: {path} is not JSON the site can publish: {e}")


def dump_json(v):
    """One compact JSON value of an export. T-13944: a NaN or infinite number stops the export before it writes a file: the
    page's JSON.parse reads neither, so one such number would blank the whole page."""
    try:
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except ValueError as e:
        sys.exit(f"build.py: a number that is not JSON in {str(v)[:120]}: {e}; nothing exported")


def _last_json(path):
    """What the last export left at path, or None when it is missing, not JSON, or nested past the recursion limit."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, RecursionError):  # RecursionError is a RuntimeError: a deeply nested file is not a ValueError
        return None


def cards_guard(rows, dest, store, shrink=False):
    """T-3100: why a --cards export must not run ('' to run). The export removes what its last run wrote and this one
    doesn't fill, so a store that keeps no card, or fewer in any grid than the last export did (ids only grow, so that
    is a truncated or wrong store), refuses unless shrink says the loss is meant."""
    cards = _admit(rows)
    if not cards:
        return f"build.py: no cards read from {store} (set SAMPO_CARDS); nothing exported, nothing removed"
    man = _last_json(os.path.join(dest, "index.json"))
    man = man if isinstance(man, dict) else {}
    was = {}  # grid → the last export's count; an unreadable count reads as no last export of that grid
    for g, v in (man.get("grids") if isinstance(man.get("grids"), dict) else {}).items():
        n = v.get("count") if isinstance(v, dict) else None
        if isinstance(n, int) and not isinstance(n, bool) and n > 0:
            was[str(g)] = n
    if not was and isinstance(man.get("cards"), list):  # a v1 manifest has no grids or count, only its cards: count them by grid
        for c in man["cards"]:
            if isinstance(c, dict) and isinstance(c.get("id"), str) and isinstance(c.get("grid"), str):
                was[c["grid"]] = was.get(c["grid"], 0) + 1
    now = {}
    for c in cards:
        now[c[0]] = now.get(c[0], 0) + 1
    lost = [f"{g} {now.get(g, 0)} of {n}" for g, n in sorted(was.items()) if now.get(g, 0) < n]
    total = man.get("count")  # a manifest with no grids still names its total
    if not was and isinstance(total, int) and not isinstance(total, bool) and len(cards) < total:
        lost = [f"all {len(cards)} of {total}"]
    if lost and not shrink:
        return (f"build.py: {store} reads fewer cards than the last export in {', '.join(lost)}; nothing exported, "
                "nothing removed (ids only grow: if cards were really lost, rerun with --shrink)")
    return ""


def _lines(head, rows, tail):
    """JSON with one row per line, so a new card is a new line in git and not a rewritten one."""
    return head + ("\n" + ",\n".join(rows) + "\n" if rows else "") + tail + "\n"


def export_cards(rows, dest, block=CARD_BLOCK, page=CARD_PAGE, examples=None, kit=None, frame=None):
    """Write rows (smallcards.rows()) to dest as the index.json manifest, index.<n>.json pages and <grid>-<n>.json body
    shards, each only when its text changes; a file the last export wrote that nothing fills any more goes.
    T-3102: given the kit ({component: {"html", "h"}}), each UI card's body gets a "demo": its own kept example
    (examples, {card: {"html", "h"}}) else {"kit": its component}; kit.json holds the kit and the frame, the page an
    example sits in (smallcards.doc). (cards exported, files written or removed)."""
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from writeif import write_if_changed
    cards = _admit(rows)
    order = [g for g in CARD_GRIDS if any(c[0] == g for c in cards)] + sorted({c[0] for c in cards} - set(CARD_GRIDS))
    shards, grids, files, pages = {}, {}, {}, []
    dump = dump_json
    try:  # the files the last export wrote: the only ones a stale file can be (dest may be any folder)
        last = _last_json(os.path.join(dest, "index.json"))
        before = set(last.get("files") or ()) | {c.get("shard") for c in last.get("cards") or ()}  # v1 named shards only
    except (TypeError, AttributeError):  # None (no readable manifest) or a shape that is not a manifest
        before = set()
    for g in order:
        mine = [c for c in cards if c[0] == g]
        fields = CARD_GRIDS.get(g) or sorted({k for c in mine for k in c[1]["cell"]})
        cells = {f: {} for f in fields}
        for i, (_, entry, body) in enumerate(mine):
            entry["shard"] = f"{g}-{i // block + 1}"
            if kit and g == "ui":
                own, comp = (examples or {}).get(entry["id"]), entry["cell"].get("component")
                if own or comp in kit:
                    body["demo"] = own or {"kit": comp}
            shards.setdefault(entry["shard"], []).append(dump({entry["id"]: body})[1:-1])
            for f in fields:
                v = entry["cell"].get(f)
                if v:
                    cells[f][v] = cells[f].get(v, 0) + 1
        grids[g] = {"fields": list(fields), "count": len(mine), "cells": cells}
    for n, at in enumerate(range(0, len(cards), page), 1):
        chunk = cards[at:at + page]
        files[f"index.{n}"] = _lines('{"cards":[', [dump(c[1]) for c in chunk], "]}")
        pages.append(dump({"name": f"index.{n}", "count": len(chunk), "first": chunk[0][1]["id"], "last": chunk[-1][1]["id"],
                           "grids": {g: k for g in order if (k := sum(c[0] == g for c in chunk))}}))
    for name, bodies in shards.items():
        files[name] = _lines("{", bodies, "}")
    if kit and "ui" in grids:
        if any(d.get("h") is None for d in kit.values()):  # T-3228: unmeasured (no browser): keep what the last export measured
            try:
                old = _last_json(os.path.join(dest, "kit.json")).get("kit") or {}
            except AttributeError:
                old = {}
            kit = {n: d if d.get("h") is not None or not isinstance(old.get(n), dict) or type(old[n].get("h")) is not int
                   else {**d, "h": old[n]["h"]} for n, d in kit.items()}
        files["kit"] = dump({"frame": frame or "", "kit": kit}) + "\n"
    wrote = sum(write_if_changed(os.path.join(dest, name + ".json"), text) for name, text in files.items())
    sums = {name: hashlib.sha256(text.encode()).hexdigest()[:8] for name, text in files.items()}  # the page's ?v=
    wrote += write_if_changed(os.path.join(dest, "index.json"), _lines(
        '{"v":2,"count":%d,"page":%d,"grids":%s,"files":%s,"pages":[' % (len(cards), page, dump(grids), dump(sums)),
        pages, "]}"))
    for name in sorted(n for n in before - set(files) if isinstance(n, str) and CARD_FILE.fullmatch(n)):
        if os.path.isfile(os.path.join(dest, name + ".json")):
            os.remove(os.path.join(dest, name + ".json"))
            wrote += 1
    return len(cards), int(wrote)


# T-3111: the kept design works (plugin/lib/sampo/worksgallery.py export_rows) as site/works/: index.json is the manifest
# (the types and counts, each work's id, type, rank and the user's verdict in the order to show them, the hash of each
# render) and <id>.light.svg, <id>.dark.svg are the renders, the clean source drawn for each theme. Which writer made a work
# and when the user judged it stay out of it.
WORK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")  # an id names files: never a path
WORK_FILE = re.compile(WORK_ID.pattern + r"\.(?:light|dark)")  # what the export writes, the only names it ever removes
WORK_MAX = 1 << 20  # a render over this is not published


def export_works(rows, dest, unreadable=0):
    """Write rows (worksgallery.export_rows()) to dest as index.json and one <id>.light.svg and <id>.dark.svg per work, each
    only when its text changes; a render the last export wrote that nothing fills any more goes. unreadable: how many kept
    works the store has that did not read, so the page can say they are left out. (works exported, files written or removed)."""
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from writeif import write_if_changed
    seen, works, files = set(), [], {}
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) or WORK_ID.fullmatch(r["id"]) is None or r["id"] in seen:
            continue
        light, dark, kind = r.get("light"), r.get("dark"), r.get("type")
        if not (isinstance(light, str) and isinstance(dark, str) and isinstance(kind, str) and re.fullmatch(r"[a-z]{1,20}", kind)
                and len(light) <= WORK_MAX and len(dark) <= WORK_MAX):
            continue
        seen.add(r["id"])
        rank = r.get("rank")
        rank = round(rank) if isinstance(rank, (int, float)) and not isinstance(rank, bool) and abs(rank) < 1e12 else 0
        works.append({"id": r["id"], "type": kind, "rank": rank, "verdict": r.get("verdict") if r.get("verdict") in ("pick", "veto") else None})
        files[r["id"] + ".light"], files[r["id"] + ".dark"] = light, dark
    types = {}
    for x in works:
        types[x["type"]] = types.get(x["type"], 0) + 1
    try:  # the files the last export wrote: the only ones a stale file can be (dest may be any folder)
        with open(os.path.join(dest, "index.json"), encoding="utf-8") as f:
            before = set(json.load(f).get("files") or ())
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):  # T-13944: a deeply nested index is no index
        before = set()
    dump = dump_json
    wrote = sum(write_if_changed(os.path.join(dest, name + ".svg"), text) for name, text in files.items())
    sums = {name: hashlib.sha256(text.encode()).hexdigest()[:8] for name, text in files.items()}  # the page's ?v=
    wrote += write_if_changed(os.path.join(dest, "index.json"), _lines(
        '{"v":1,"count":%d,"unreadable":%d,"types":%s,"files":%s,"works":[' % (
            len(works), int(unreadable), dump([{"type": k, "count": n} for k, n in types.items()]), dump(sums)),
        [dump(x) for x in works], "]}"))
    for name in sorted(n for n in before - set(files) if isinstance(n, str) and WORK_FILE.fullmatch(n)):
        if os.path.isfile(os.path.join(dest, name + ".svg")):
            os.remove(os.path.join(dest, name + ".svg"))
            wrote += 1
    return len(works), int(wrote)


STALE_DAYS = 7  # the daily publish refreshes stats.json; a week without one is a stalled job, not a quiet week


def stale_note(asof, today=None):
    """T-4842: the readings are only as new as site/data/stats.json, which needs Sampo's own state to regenerate (CI has
    none), so a build says how old they are instead of publishing old figures as current. '' when fresh or undated."""
    import datetime
    try:
        age = (datetime.date.fromisoformat(str(today)[:10]) if today else datetime.date.today()) \
            - datetime.date.fromisoformat(str(asof)[:10])
    except ValueError:
        return ""
    if age.days <= STALE_DAYS:
        return ""
    return (f"site/data/stats.json is {age.days} days old ({str(asof)[:10]}): the landing page's readings are as of then. "
            "Run python3 site/stats.py (or build with --refresh-stats) on a machine with Sampo's state")


def fill_record(page, stats, rows):
    """T-4842: the landing page's counts, from the data and never from the template: the Ward's blocks and kinds, the
    lanes merged, the Record's gauges, ledger and date, and the Moons chart's total (stats.json and genesis.json)."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import record
    for key, value in (("lanes", record.num(record.need(stats, "totals", "lanes_merged"))),
                       ("blocks", record.num(record.need(stats, "totals", "guard_blocks"))),
                       ("asof", record.long_date(record.need(stats, "generated"))),
                       ("activity_end", record.long_date((stats.get("daily") or [{}])[-1].get("day", stats["generated"]))),
                       ("moons", str(len(rows))), ("kinds", record.kinds(stats)), ("gauges", record.gauges(stats)),
                       ("ledger", record.ledger(stats))):
        page = page.replace("{{" + key + "}}", value)
    return page


def model_data(rows, frozen, proj, committed):
    """T-10347: what the Models section reads: model_bench (the latest complete run per use and backend), model_history (its
    accuracies by Rune generation) and model_lanes (the scene). The bench rows when this machine has complete ones; else
    the snapshot site/stats.py committed in stats.json (CI has no bench.jsonl); else empty, and the section says no run."""
    sys.path.insert(0, os.path.join(ROOT, "plugin", "lib"))
    from sampo import louhi, scene  # T-2888: the model scene's lanes, from the same bench rows
    view = louhi.models_view(rows, frozen, p=proj)
    if view["uses"] or not (isinstance(committed, dict) and committed.get("uses")):
        sys.path.insert(0, HERE)
        import stats as site_stats
        return {"model_bench": view, "model_history": site_stats.model_history(rows), "model_lanes": scene.model_lanes(rows)}
    return {"model_bench": {"uses": committed["uses"]}, "model_history": committed.get("history") or {},
            "model_lanes": committed.get("lanes") or scene.model_lanes([])}


def build(out):
    sys.path.insert(0, HERE)
    import pages as P
    stats = read_json(os.path.join(HERE, "data", "stats.json"))
    bench_path = os.path.join(HERE, "data", "bench.json")
    if os.path.isfile(bench_path):  # T-1222: the safety benchmark (site/bench_safety.py)
        stats.update(read_json(bench_path))
    native_path = os.path.join(HERE, "data", "native-bench.json")
    if os.path.isfile(native_path):  # T-7529: the five-task Sampo vs plain Claude Code run, copied from the research output
        stats["native_bench"] = read_json(native_path)
    sys.path.insert(0, os.path.join(ROOT, "plugin", "lib"))
    from sampo import louhi
    from sampo import core
    rows, frozen = [], {}  # T-3093: the model bench, tolerant of absent files
    proj = None  # T-5377: the verdict refuses a backend that trained on this project, as `exam models` does
    try:  # T-3064: the bench rows live in the project's state, not the repo (copied over once if only the repo has them)
        proj = core.find_project(ROOT)
        bench = core.bench_path(proj)
    except AttributeError:
        bench = os.path.join(ROOT, "state", core.BENCH_REL)
    for name, path in (("bench.jsonl", bench), ("frozen.json", os.path.join(ROOT, "research", "models", "frozen.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                if name == "frozen.json":
                    frozen = (json.load(f) or {}).get("ids") or {}
                else:
                    rows = [json.loads(x) for x in f if x.strip()]
        except (OSError, ValueError, AttributeError):
            pass
    stats.update(model_data(rows, frozen, proj, stats.get("models_bench")))
    stats = roles(stats)
    with open(os.path.join(HERE, "style.css"), encoding="utf-8") as f:
        check_tokens(f.read())
    if os.path.isdir(out):
        shutil.rmtree(out)
    shutil.copytree(HERE, out, ignore=lambda d, names: [n for n in names if n in SOURCE_ONLY])
    shutil.copyfile(os.path.join(out, ICON.split("?")[0]), os.path.join(out, "assets", "foreman.svg"))  # old links, new mark
    os.makedirs(os.path.join(out, "assets", "docs"), exist_ok=True)  # T-3996: the README's pictures, one copy in docs/assets
    for name in DOC_PICTURES:
        shutil.copy2(os.path.join(ROOT, "docs", "assets", name), os.path.join(out, "assets", "docs", os.path.basename(name)))
    for name, src in FACTORY_PICTURES.items():
        shutil.copy2(os.path.join(ROOT, src), os.path.join(out, "assets", "docs", name))
    with open(os.path.join(out, "index.html"), encoding="utf-8") as f:  # T-1609: the hero's poster
        page = f.read()
    for what, mark in (("proof", PROOF_MARK), ("shaders", SHADER_MARK), ("moons", MOONS_MARK), ("proving", PROVING_MARK),
                       ("hero-cta", HERO_CTA_MARK)):  # review: a lost mark shipped a hero with no proof
        if mark not in page:
            raise SystemExit(f"build.py: site/index.html lost the {what} mark: {mark}")
    totals = stats.get("totals") or {}
    asof = (stats.get("daily") or [{}])[-1].get("day") or stats.get("generated") or ""
    sys.path.insert(0, os.path.join(ROOT, "plugin", "lib"))  # T-1283: fm code tui draws its own picture
    from sampo import smithtui
    from sampo import replay
    from sampo import scene
    looks = [c for c in scene.sketch_cards() if c["name"] in LANDING_SHADERS]
    if len(looks) != len(LANDING_SHADERS):  # a renamed card would ship a short strip
        raise SystemExit("build.py: a landing shader card is missing: " + ", ".join(LANDING_SHADERS))
    page = page.replace(SHADER_MARK, scene.sketchbook_html(looks, page=False), 1)
    cards = stats.get("cards") or {}
    counts = {"tasks": totals.get("tasks_done", 0), "tests": (stats.get("code") or {}).get("tests", 0),  # T-2040
              "cards": sum(cards.values()), "areas": len(cards), "pages": len(P.PAGES), "replay": replay.MAX}
    if not (counts["tests"] and counts["cards"]):  # review: a stats.json without them shipped "0 tests"
        raise SystemExit("build.py: site/data/stats.json has no code.tests or cards; run site/stats.py")
    page = page.replace(PROOF_MARK, proof(totals, asof), 1)
    with open(os.path.join(HERE, "genesis", "genesis.json"), encoding="utf-8") as f:
        moon_rows = json.load(f)["moonshots"]["rows"]
    page = page.replace(MOONS_MARK, moons_html(moon_rows), 1)
    page = fill_proving(page, stats.get("proving") or {})  # T-5385: the benchmarks section, or none when no run is graded
    page = fill_record(page, stats, moon_rows)  # T-4842: the readings, gauges, ledger and the chart's total
    page = page.replace("{{factory_tour}}", factory_tour())
    page = page.replace(HERO_CTA_MARK, HERO_CTA, 1)  # T-7899: the hero's install and features links
    if note := stale_note(stats.get("generated")):
        print("build.py: warning: " + note, file=sys.stderr)
    for old, new in (('rel="icon" href="assets/sampo.svg"', f'rel="icon" href="{ICON}"'),
                     ('rel="icon" href="assets/favicon.ico"', f'rel="icon" href="{FAVICON}"'),
                     ('rel="stylesheet" href="style.css"', f'rel="stylesheet" href="{CSS}"'),
                     ('rel="stylesheet" href="forge.css"', f'rel="stylesheet" href="{FORGE_CSS}"'),
                     ('<script src="forge.js">', f'<script src="{FORGE_JS}">'),
                     ('<script src="site.js">', f'<script src="{JS}">')):
        if old not in page:  # a reworded tag would ship the old, cached file
            raise SystemExit(f"build.py: site/index.html lost {old}")
        page = page.replace(old, new)
    page = page.replace("{{bar}}", bar(landing=True))  # T-2903, T-3996: one header for every page
    for k, v in counts.items():
        page = page.replace("{{" + k + "}}", fmt(v))
    if "{{" in page:  # a count the build doesn't know would ship as braces
        raise SystemExit("build.py: site/index.html has an unknown {{count}}: " + page[page.index("{{"):][:40])
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    gpath = os.path.join(out, "genesis", "index.html")  # T-2087: the Genesis page shares the site's stylesheet and icon
    with open(gpath, encoding="utf-8") as f:
        gpage = f.read()
    if 'href="../style.css"' not in gpage:
        raise SystemExit('build.py: site/genesis/index.html lost href="../style.css"')
    gpage = gpage.replace("{{bar}}", bar("../", "genesis/index.html"))  # T-2903, T-3996
    gpage = (gpage.replace('href="../style.css"', f'href="../{CSS}"').replace('"../assets/sampo.svg"', f'"../{ICON}"')
             .replace('"../assets/favicon.ico"', f'"../{FAVICON}"'))
    with open(gpath, "w", encoding="utf-8") as f:
        f.write(gpage)
    os.makedirs(os.path.join(out, "demo"), exist_ok=True)
    for f in ("live.mp4", "demo.svg"):
        shutil.copy2(os.path.join(ROOT, "demo", f), os.path.join(out, "demo", f))
    with open(os.path.join(ROOT, "demo", "code-tui.jsonl"), encoding="utf-8") as f:
        smithtui.snapshot([json.loads(line) for line in f if line.strip()], os.path.join(out, "assets", "code-tui.svg"),
                           (120, 34))
    smithtui.tour_svg(os.path.join(out, "assets", "code-tui-tour.svg"), (120, 34))  # T-2061: today's TUI, every build
    os.makedirs(os.path.join(out, "assets", "examples"), exist_ok=True)  # T-1320: each example's last screen
    for name, _ in EXAMPLES:
        src = os.path.join(ROOT, "demo", "examples", name + ".jsonl")
        if os.path.isfile(src):
            smithtui.snapshot(load_example(src)["events"], os.path.join(out, "assets", "examples", name + ".svg"),
                               (120, 34))
    os.makedirs(os.path.join(out, "stories"), exist_ok=True)  # T-1541: each recorded run as a case study
    for name, label in EXAMPLES:
        src = os.path.join(ROOT, "demo", "examples", name + ".jsonl")
        if os.path.isfile(src):
            ex = load_example(src)
            with open(os.path.join(out, "stories", name + ".html"), "w", encoding="utf-8") as f:
                f.write(layout(f"Case study: {ex['plan'].get('title') or label}", ex["request"][:150],
                               case_study_html(name, label, ex), P.PAGES, None))
    os.makedirs(os.path.join(out, "gallery"), exist_ok=True)  # T-1785: each UI playbook's worked example
    for name, _, _, src in P.gallery():
        if not os.path.isfile(src):
            raise SystemExit(f"build.py: ui/{name}.md's Example: line names a file that doesn't exist: {src}")
        shutil.copy2(src, os.path.join(out, "gallery", name + ".html"))
    os.makedirs(os.path.join(out, "gallery", "effects"), exist_ok=True)  # T-7902: each effect card's template
    for slug, _, _, _, src in P.effects():
        shutil.copy2(src, os.path.join(out, "gallery", "effects", slug + ".html"))
    os.makedirs(os.path.join(out, "features"), exist_ok=True)
    for p in P.PAGES:
        with open(os.path.join(out, "features", p["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(render_page(p, stats, P.PAGES))
    with open(os.path.join(out, "features", "index.html"), "w", encoding="utf-8") as f:
        f.write(render_index(P.PAGES, stats))
    index = os.path.join(out, "cards", "index.json")  # T-3101: the committed export (build.py --cards); none yet → empty
    if not os.path.isfile(index):
        export_cards([], os.path.dirname(index))
    with open(index, "rb") as f:
        index_url = "cards/index.json?v=" + hashlib.sha256(f.read()).hexdigest()[:8]
    with open(os.path.join(out, "cards.html"), "w", encoding="utf-8") as f:
        f.write(layout("Cards", "Every small card Sampo has written: search them, filter by grid and cell, open one in place.",
                       P.cards_page(index_url), None, "cards.html", depth=0, script=_v("cards.js")))
    index = os.path.join(out, "works", "index.json")  # T-3111: the committed export (build.py --works); none yet → empty
    if not os.path.isfile(index):
        export_works([], os.path.dirname(index))
    with open(index, "rb") as f:
        index_url = "works/index.json?v=" + hashlib.sha256(f.read()).hexdigest()[:8]
    with open(os.path.join(out, "works.html"), "w", encoding="utf-8") as f:
        f.write(layout("Works", "Every design work Sampo has kept, by type, drawn in both themes, with the user's picks and vetoes.",
                       P.works_page(index_url), None, "works.html", depth=0, script=_v("works.js")))
    return len(P.PAGES)


if __name__ == "__main__":
    if "--refresh-stats" in sys.argv:  # T-4842: on a machine with Sampo's state, build from fresh readings
        sys.argv.remove("--refresh-stats")
        import subprocess
        if subprocess.run([sys.executable, os.path.join(HERE, "stats.py")]).returncode:
            sys.exit("build.py: site/stats.py failed, so the readings would be stale; fix it or build without --refresh-stats")
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site")
    if sys.argv[1:] == ["--tokens"]:  # T-2753: rewrite style.css's tokens block after design/sampo/tokens.json changes
        write_tokens(os.path.join(HERE, "style.css"))
        print("site/style.css: tokens block written from design/sampo/tokens.json")
        sys.exit()
    folder = [a for a in sys.argv[2:] if a != "--shrink"]
    bad = [a or "''" for a in folder if not a or a.startswith("-")]  # a mistyped flag or an empty name is never a folder
    if sys.argv[1:2] == ["--cards"] and bad:
        sys.exit(f"build.py: --cards takes a folder and --shrink, not {' '.join(bad)}")
    if sys.argv[1:2] == ["--cards"] and len(folder) <= 1:  # T-3101: the card store → site/cards, committed for CI
        if not (os.environ.get("SAMPO_CARDS") or os.environ.get("FOREMAN_CARDS")):  # T-7302: name the store; never read this machine's state by default
            sys.exit("build.py: --cards needs the card store folder named: set SAMPO_CARDS to it; nothing exported, nothing removed")
        sys.path.insert(0, os.path.join(ROOT, "plugin", "lib"))
        from sampo import smallcards
        store, rows = os.path.join(smallcards.home(), smallcards.CARDS), smallcards.rows()
        dest = folder[0] if folder else os.path.join(HERE, "cards")
        if why := cards_guard(rows, dest, store, shrink="--shrink" in sys.argv[2:]):  # a missing, corrupt or truncated store would delete shards
            sys.exit(why)
        n, wrote = export_cards(rows, dest, examples=smallcards.examples(), kit=smallcards.kit(),
                                frame=smallcards.doc("", "light"))
        print(f"{dest}: {n} cards, {wrote} files written")
        sys.exit()
    if sys.argv[1:2] == ["--works"] and len(sys.argv) <= 3:  # T-3111: the works store → site/works, committed for CI
        if not (os.environ.get("SAMPO_WORKS") or os.environ.get("FOREMAN_WORKS")):  # no store named: the machine's default is no project's
            sys.exit("build.py: --works reads a project's works store: set FOREMAN_WORKS (or SAMPO_WORKS) to that store's folder")
        sys.path.insert(0, os.path.join(ROOT, "plugin", "lib"))
        from sampo import worksgallery
        dest = sys.argv[2] if len(sys.argv) == 3 else os.path.join(HERE, "works")
        n, wrote = export_works(worksgallery.export_rows(), dest, unreadable=worksgallery.unreadable())
        print(f"{dest}: {n} works, {wrote} files written")
        sys.exit()
    if target.startswith("-"):  # its options are --tokens, --cards and --works: `--check` once became a folder that got committed
        print("usage: python3 site/build.py [--refresh-stats] [OUTPUT_FOLDER] | --tokens | --cards [FOLDER] | --works [FOLDER] "
              "(default _site, site/cards, site/works)",
              file=sys.stderr)
        sys.exit(2)
    if not safe_out(target):
        sys.exit(f"build.py: refusing to wipe {target}: give a new or build-only folder, such as _site")
    n = build(os.path.abspath(target))
    outside = outside_hosts(target)
    if outside:
        sys.exit("build.py: the site loads nothing from another host (T-1411), but these would:\n  " + "\n  ".join(outside))
    print(f"built {target}: landing page + {n} feature pages")
