"""T-6123: a tool result a local model is sent is shrunk by the Bash compact-output rules (plugin/hooks/compact, T-0783)
before it enters the request, so the 2-slot local endpoint prefills less. The shrink is a pure function of the result's
text: the same result shrinks the same way on every send, so the prefix stays byte-stable for the server's cache. The
original is written whole under the run's state, named by a hash of its bytes, and the `retrieve` tool returns it by
that id, untouched. Nothing here calls a model."""
import hashlib
import importlib.machinery
import importlib.util
import os
import re

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hooks", "compact")
ID = re.compile(r"[0-9a-f]{16}")
RETRIEVED = "[Sampo retrieved original"  # a retrieve result is never shrunk again (its own text would loop)
MARKER = "retrieve tool, id "  # the shrunk text names the id it was stored under
RETRIEVE = {"name": "retrieve", "description": "Return the full original of a result that was cut to a summary: its id is "
             "in the cut text (\"full output: the retrieve tool, id ...\"). grep (a regex, with around context lines), "
             "or lines (A-B) returns only that part.",
            "parameters": {"type": "object", "required": ["id"], "properties": {
                "id": {"type": "string"}, "grep": {"type": "string"}, "lines": {"type": "string"},
                "around": {"type": "integer", "minimum": 0, "maximum": 20}}}}
_compact = None


def _shrinker():
    """The compact-output hook's compact(text, path), loaded from its file (the hook is a script with no .py name and
    imports nothing from Sampo, so it is loaded by path, not imported)."""
    global _compact
    if _compact is None:
        loader = importlib.machinery.SourceFileLoader("sampo_compact_hook", os.path.normpath(HOOK))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        _compact = mod.compact
    return _compact


def _sid(raw):
    """A result's id: the first 16 hex digits of its SHA-256."""
    return hashlib.sha256(raw).hexdigest()[:16]


def _store(root, sid, raw):
    """The original's bytes under root, named by its id; written once, atomically."""
    os.makedirs(root, exist_ok=True)
    path = os.path.join(root, sid)
    if not os.path.exists(path):
        from sampo.base.infra import nofollow
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "wb", opener=nofollow) as fh:
            fh.write(raw)
        os.replace(tmp, path)


def shrink(text, root):
    """(text the model is sent, or None when the result is short enough to pass whole, id or None). The original is
    stored under root only when it is shrunk."""
    text = str(text or "")
    if not root or text.startswith(RETRIEVED):
        return None, None
    raw = text.encode("utf-8", "surrogatepass")  # a lone surrogate (a JSON \ud800 escape) must not end the run
    sid = _sid(raw)
    out = _shrinker()(text, f"the retrieve tool, id {sid}")
    if out is None:
        return None, None
    try:
        _store(root, sid, raw)
    except OSError:  # a full or unwritable folder: the result goes whole, never lost
        return None, None
    return out, sid


def fetch(root, sid, grep=None, lines=None, around=None):
    """The original result for a retrieve call's id, as text; None for no such id. With grep, lines or around (T-6128)
    only that part of it: the same selection as sampo out."""
    if not ID.fullmatch(str(sid or "")) or not root:
        return None
    try:
        with open(os.path.join(root, sid), "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    try:
        text = raw.decode("utf-8", "surrogatepass")  # as _store encoded it: the text the tool gave, to the byte
    except UnicodeDecodeError:  # not written here
        text = raw.decode("utf-8", "replace")
    if grep is None and lines is None and around is None:
        return f"{RETRIEVED}, id {sid}; the whole result as it was read]\n" + text
    from sampo import outfetch
    if not all(v is None or isinstance(v, str) for v in (grep, lines)) or (around is not None and not isinstance(around, int)):
        return "error: grep and lines are strings, around a whole number"
    try:
        rows, keep = outfetch.select(text, grep, lines, around)
    except ValueError as error:
        return f"error: {error}"
    shown, _ = outfetch.render(rows, keep)
    return f"{RETRIEVED} part, id {sid}; {len(rows)} lines in all]\n" + ("\n".join(shown) or "No matches.")


def root_for(journal):
    """The folder a run keeps its originals in: beside its journal (<code>/<tid>.originals)."""
    if not journal:
        return None
    return journal[:-len(".jsonl")] + ".originals" if journal.endswith(".jsonl") else None


def local(profile):
    """The local-model path only (T-6123): a loopback profile, the rule models.profile_local shares."""
    from sampo import models
    return bool(profile) and models.profile_local(profile)


def compress(msgs, root, is_result):
    """(msgs with each long result shrunk, tokens before, tokens after). is_result(msg) says which messages are tool
    results. Deterministic: the same messages give the same output on every call."""
    out, raw, sent = [], 0, 0
    for x in msgs:
        text = str(x.get("content") or "")
        raw += len(text)
        if is_result(x):
            cut, _ = shrink(text, root)
            if cut is not None:
                x = dict(x, content=cut)
        sent += len(str(x.get("content") or ""))
        out.append(x)
    return out, raw // 4, sent // 4


