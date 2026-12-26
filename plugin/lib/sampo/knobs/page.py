"""T-10569. Browse registered settings locally. Edits share the command's destination checks.
Only active budget and weekly stop stores have forms in the built-in catalogue. Private references
are hidden. The existing settings server owns transport, rendering policy and idle shutdown."""
import html
import json
import urllib.parse

from sampo import settingsserve
from sampo.knobs import cli as config
from sampo.knobs import layers as L
from sampo.knobs import pins
from sampo.knobs import registry

SHOWN_LAYERS = ("project", "machine")  # org and task layers need a name the page is not given
STYLE = """
:root{--ink:#182934;--dim:#486075;--line:#d2dfe3;--paper:#fff;--back:#f2f6f6;--accent:#006c62}
@media(prefers-color-scheme:dark){:root{--ink:#eef4f7;--dim:#afc6d1;--line:#384750;--paper:#17242e;
--back:#101b22;--accent:#71e1cf}}
*{box-sizing:border-box}body{margin:0 auto;max-width:58rem;padding:clamp(1rem,4vw,3rem);
font:1rem/1.5 system-ui,sans-serif;color:var(--ink);background:var(--back);overflow-wrap:anywhere}
h1{letter-spacing:-.04em;margin:0 0 .6em}h2{margin:2rem 0 .6rem;text-transform:capitalize;font-size:1.25rem}
section{border:1px solid var(--line);background:var(--paper);border-radius:.75rem;padding:1.1rem;margin:.85rem 0}
section p{margin:.35rem 0}.key,.v{font-family:ui-monospace,monospace}.key{font-weight:650;color:var(--accent)}
form,.layers{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap;padding:0;margin:.9rem 0 .15rem}
.layers{gap:1.4rem;list-style:none;font-size:.9rem}.dim{color:var(--dim)}.pin{border-left:3px solid #c80;padding-left:.6em}
button,input,select{border:1px solid var(--line);border-radius:.4rem;padding:.55rem .85rem;
font:inherit;background:var(--paper);color:var(--ink);max-width:100%}input{flex:1;min-width:8rem}
button{background:var(--accent);color:var(--paper);font-weight:600;cursor:pointer;border-color:var(--accent)}
button[name=unset]{color:var(--ink);background:transparent;border-color:var(--line)}button:hover{text-decoration:underline}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
""" + settingsserve.BASE_STYLE


def _hidden_text():
    return "(hidden)"


def _text(knob, value):
    """A stored value as the page may show it, or None: a value that no longer passes the key's own checks is hidden."""
    if knob.type == "secret_ref":
        return None
    try:
        clean = L.REG.validate(knob.key, value)
    except registry.BadValue:
        return None
    if isinstance(clean, str):
        return clean
    if isinstance(clean, list):
        return ", ".join(str(x) for x in clean)
    return json.dumps(clean)


def _shown(knob, value):
    if value is None or value is L.MISSING:
        return "-"
    t = _text(knob, value)
    return _hidden_text() if t is None else (t if t != "" else "(empty)")


def _field(knob, current):
    e = html.escape
    raw = _text(knob, current) if current is not None else ""
    raw = "" if raw is None else raw
    if knob.type == "choice":
        return '<select name="value">%s</select>' % "".join(
            '<option value="%s"%s>%s</option>' % (e(str(c)), " selected" if str(c) == raw else "", e(str(c))) for c in knob.choices)
    if knob.type == "bool":
        return '<select name="value">%s</select>' % "".join(
            '<option value="%s"%s>%s</option>' % (v, " selected" if v == raw else "", v) for v in ("true", "false"))
    return '<input name="value" value="%s" aria-label="%s value">' % (e(raw), e(knob.key))


def _matches(knob, q):
    q = q.strip().lower()
    return not q or q in knob.key.lower() or q in knob.doc.lower() or q in knob.area.lower()


def _editable(knob, layer):
    if knob.type == "secret_ref" or config._native(layer, knob.key):
        return False
    has_store = knob.key in L.ADAPTERS or knob.key in L.PROJECT_ADAPTERS
    return not has_store or not config._stored_only(knob.key, layer)


def _section(knob, project, pin):
    e = html.escape
    try:
        rows = L.explain(knob.key, p=project)
    except L.Refused as x:
        return ('<section id="k-%s"><p class="key">%s</p><p>%s</p><p class="msg bad">%s</p></section>'
                % (e(knob.key), e(knob.key), e(knob.doc), e(str(x))))
    held = {layer: v for layer, v, is_set in rows if is_set}
    winner = next((layer for layer in L.LAYERS if layer in held), L.DEFAULT_LAYER)
    current = held[winner] if winner in held else knob.default
    layers = [layer for layer in SHOWN_LAYERS if layer != "project" or project]
    values = "".join('<li>%s <span class="v">%s</span></li>' % (e(l), e(_shown(knob, held.get(l)))) for l in layers)
    note = ""
    if pin:
        note = ('<p class="pin">pinned on the %s layer by %s: %s</p>'
                % (e(str(pin.get("layer"))), e(str(pin.get("who"))), e(str(pin.get("why")))))
    editable = [layer for layer in layers if _editable(knob, layer)]
    form = ""
    if editable:
        options = "".join("<option>%s</option>" % e(l) for l in editable)
        initial = held.get(editable[0], knob.default) if len(editable) == 1 else current
        form = ('<form method="post" action="/set"><input type="hidden" name="key" value="%(k)s">%(field)s'
                '<select name="layer" aria-label="layer for %(k)s">%(opts)s</select><button>Set</button>'
                '<button name="unset" value="1">Reset</button></form>'
                % {"k": e(knob.key), "field": _field(knob, initial), "opts": options})
    if config._stored_only(knob.key, winner):
        note += '<p class="dim">This value is stored only. Runtime settings use their native stores.</p>'
    return (
        '<section id="k-%(k)s"><p><span class="key">%(k)s</span> <span class="dim">(%(t)s, default %(d)s)</span></p>'
        '<p>%(doc)s</p><p>Selected value <b>%(value)s</b> from <b>%(w)s</b></p>'
        '<ul class="layers">%(vals)s</ul>%(note)s%(form)s</section>'
        % {"k": e(knob.key), "t": e(knob.type), "d": e(_shown(knob, knob.default)), "doc": e(knob.doc), "w": e(winner),
           "vals": values, "note": note, "form": form, "value": e(_shown(knob, current))})


def draw_page(nonce, msg, bad, project, q=""):
    e = html.escape
    L._load_catalogue()
    try:
        pinned = pins.pins()
        pin_problem = ""
    except pins.Pinned as x:
        pinned, pin_problem = {}, str(x)
    shown = [k for k in L.REG.all() if _matches(k, q)]
    out = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sampo settings</title>'
           '<style nonce="%s">%s</style></head><body><h1>Sampo settings</h1>' % (e(nonce), STYLE)]
    if msg:
        out.append('<p class="msg%s">%s</p>' % (" bad" if bad else "", e(msg)))
    if pin_problem:
        out.append('<p class="msg bad">%s</p>' % e(pin_problem))
    out.append('<form method="get" action="/"><input type="search" placeholder="Filter settings" name="q" value="%s" aria-label="search settings">'
               '<button>Search</button></form>' % e(q))
    out.append('<p class="dim">%d of %d settings%s</p>' % (len(shown), len(L.REG.all()), " (project %s)" % e(project) if project else ""))
    if not shown:
        out.append("<p>no setting matches that search</p>")
    area = None
    for knob in shown:
        if knob.area != area:
            area = knob.area
            out.append("<h2>%s</h2>" % e(area))
        out.append(_section(knob, project, pinned.get(knob.key)))
    return "".join(out + ["</body></html>"])


def edit(fields, project):
    """One posted edit: (ok, message). Everything goes through layers.set / layers.unset."""
    key, layer = fields.get("key", ""), fields.get("layer", "")
    try:
        knob = L._knob(key)
        if layer not in SHOWN_LAYERS:
            raise L.Refused("pick a layer: %s" % " or ".join(SHOWN_LAYERS))
        if not _editable(knob, layer):
            return False, "No editable store for this setting on that layer. Use its dedicated command."
        p = project if layer == "project" else None
        if "unset" in fields:
            res = L.unset(layer, key, p=p, who="settings page", why="reset on the settings page")
            return True, "%s reset on the %s layer: now %s (%s layer)" % (key, layer, _shown(knob, res.value), res.layer)
        res = L.set(layer, key, fields.get("value", ""), p=p, who="settings page", why="edited on the settings page")
    except L.WrittenNotLogged as x:  # the store changed: a saved edit (200) whose message carries the warning
        return True, f"Saved with an audit warning. {x}"
    except L.Refused as x:
        return False, str(x)
    return True, "%s set on the %s layer: now %s (%s layer)" % (key, layer, _shown(knob, res.value), res.layer)


class Handler(settingsserve.Handler):
    CMD, PATHS = "sampo config serve", ("/set",)
    q = ""

    def do_GET(self):
        got = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("q", [""])
        self.q = got[0][:200]
        super().do_GET()

    def draw(self, nonce, msg, bad):
        return draw_page(nonce, msg, bad, self.server.project, self.q)

    def act(self, path, fields):
        return edit(fields, self.server.project)


def make(project=None):
    """A server bound to 127.0.0.1 on a random port, not yet serving: (server, the URL's one-time token)."""
    return settingsserve.make(project, Handler)


serve = settingsserve.serve


def run(project=None):
    """sampo config serve: print the URL once, serve until Ctrl-C, SIGTERM or the idle limit."""
    server, token = make(project)
    return settingsserve.run(server, token, "Sampo settings")
