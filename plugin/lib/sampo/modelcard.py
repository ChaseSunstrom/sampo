"""T-5134, T-5137: tag a models.json profile from its model's own card (the page its makers publish).

tags(text) runs the model-tags card (plugin/cards/model-tags: one local-model call, its answer held to the schema over
models.PURPOSES and to the card's own numbers) and returns the purposes the model is for, the sampling its makers ask for
(body) and the jobs it is weak at (avoid). apply(name, facts) writes them into that profile of models.json, keeping its other
keys, and models.route then reads them. cmd_tag is `sampo models tag [NAME FILE]` (modelup.cmd_models hands it the words).
Models advise and proof decides: nothing here writes an answer the schema and the checker did not pass."""
import json
import os
import stat
import sys
import tempfile

from sampo import callcards, core as c, models, modelup

CARD = "model-tags"
TEXT_CAP = 24_000  # characters of a model card the local model reads (a README's head: its usage notes come first)
FILE_CAP = 1 << 20  # bytes of the file read at all: a model card is a page, never a download
SAMPLING = {"temperature": (0, 2), "top_p": (0, 1), "top_k": (0, 1000), "min_p": (0, 1), "repeat_penalty": (0.5, 2)}


def _read(path, cap):
    with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise models.ModelError(f"{path}: expected a regular file")
        data = f.read(cap + 1)
        if len(data) > cap:
            raise models.ModelError(f"{path}: exceeds {cap} bytes")
        return data.decode("utf-8")


def _unique(items):
    data = dict(items)
    if len(data) != len(items):
        raise ValueError("duplicate configuration keys")
    return data


def tags(text, reply=None):
    """(facts, None) for a model card's text, or (None, why): facts is {purposes, body, avoid}, as the card's schema and
    checker passed them. reply stands in for the local model (a test's)."""
    if not isinstance(text, str) or not text.strip():
        return None, "the model card is empty"
    with tempfile.TemporaryDirectory(prefix="sampo-modeltags-", ignore_cleanup_errors=True) as tmp:
        scratch = os.path.realpath(tmp)
        with open(os.path.join(scratch, "card.md"), "w", encoding="utf-8", errors="replace") as f:
            f.write(text[:TEXT_CAP])
        r = callcards.call(CARD, {"path": "card.md"}, scratch, cache=False, inject_model=reply, origin="models tag")
    if r.get("ok") and isinstance(r.get("facts"), dict):
        return r["facts"], None
    return None, f"{r.get('status')}: {r.get('error') or 'no answer'}"[:600]


def _path():
    return os.path.join(models.foreman_home(), "models.json")


def _raw(path):
    """models.json's whole object, or ModelError: tagging edits a file the user keeps, so it never makes or mends one."""
    try:
        data = json.loads(_read(path, FILE_CAP), object_pairs_hook=_unique)
    except FileNotFoundError:
        raise models.ModelError(f"{path}: no models.json here (it holds the profiles a tag is written into)") from None
    except (OSError, ValueError, RecursionError) as e:
        raise models.ModelError(f"{path}: unreadable models.json ({e})") from None
    if not isinstance(data, dict) or not isinstance(data.get("profiles"), dict):
        raise models.ModelError(f"{path}: models.json has no \"profiles\" object")
    return data


def _check(facts):
    """facts as the card gives them, or ModelError saying what is wrong: apply never trusts its caller's shape."""
    if not isinstance(facts, dict) or set(facts) != {"purposes", "body", "avoid"}:
        raise models.ModelError("the tags are not an object of purposes, body and avoid")
    pu, av, body = facts.get("purposes"), facts.get("avoid"), facts.get("body")
    for k, v in (("purposes", pu), ("avoid", av)):
        if not isinstance(v, list) or any(x not in models.PURPOSES for x in v) or len(set(v)) != len(v):
            raise models.ModelError(f"{k} must be a list of {', '.join(models.PURPOSES)}")
    if not pu:
        raise models.ModelError("purposes must name at least one job")
    if set(pu) & set(av):
        raise models.ModelError(f"{', '.join(sorted(set(pu) & set(av)))} is in both purposes and avoid")
    if not isinstance(body, dict) or any(k not in SAMPLING or isinstance(v, bool) or not isinstance(v, (int, float))
                                         for k, v in body.items()):
        raise models.ModelError(f"body must hold numbers for {', '.join(SAMPLING)} only")
    for k, value in body.items():
        lo, hi = SAMPLING[k]
        if not lo <= value <= hi or (k == "top_k" and type(value) is not int):
            raise models.ModelError(f"invalid sampling setting for {k}")
    return pu, av, body


def apply(name, facts, path=None, *, expected=None):
    """Serialize the short update with pin/newest. Never hold the lock during inference."""
    try:
        with modelup.config_lock():
            return _apply(name, facts, path, expected)
    except (OSError, ValueError, c.LockTimeout) as e:
        raise models.ModelError(f"cannot write model tags ({e})") from None


def _apply(name, facts, path, expected):
    """Write facts' purposes, avoid and body into profile `name` of models.json (path, default $FOREMAN_HOME's), keeping its
    other keys; a body already there keeps the keys the tags don't name, and an empty avoid drops an old one. The profile is
    read back through models._profile before the file is replaced, so a tag that would break it is refused. Returns the
    profile as written; ModelError (file untouched) for an unknown profile, a bad shape or an unreadable file."""
    pu, av, body = _check(facts)
    path = path or _path()
    data = _raw(path)
    profs = data["profiles"]
    if not isinstance(name, str) or not isinstance(profs.get(name), dict):
        raise models.ModelError(f"{path}: no profile {name!r} (it has: {', '.join(sorted(profs)) or 'none'})")
    if expected is not None and profs[name] != expected:
        raise models.ModelError("profile changed during inference, retry with its current card")
    prof = dict(profs[name])
    if "body" in prof and not isinstance(prof["body"], dict):
        raise models.ModelError("the existing body is not an object")
    prof["purposes"] = list(pu)
    if av:
        prof["avoid"] = list(av)
    else:
        prof.pop("avoid", None)
    if body:
        prof["body"] = {**(prof["body"] if isinstance(prof.get("body"), dict) else {}), **body}
    models._profile(name, prof, path)  # raises ModelError naming the file when the result is no profile
    data["profiles"] = {**profs, name: prof}
    c.write_atomic(path, json.dumps(data, indent=2, allow_nan=False) + "\n", mode=0o600)
    return prof


def _words(v):
    return ", ".join(v) if v else "none"


def listing():
    """(lines, untagged local profile names) for every profile of models.json: its purposes and avoid."""
    profs = models._config()[1]  # the file's own profiles, whatever the machine switch hides from a call
    lines, missing = [], []
    for n, p in profs.items():
        lines.append(f"{n}  purposes: {_words(p.get('purposes'))}  avoid: {_words(p.get('avoid'))}")
        if not p.get("purposes") and models.profile_local(p):
            missing.append(n)
    return lines, missing


def tag_cards(folder, reply=None, path=None):
    """(lines, left): every local profile of models.json with no purposes is tagged from folder/NAME.md, its own model
    card (T-3750); left names the profiles that stayed untagged (no card, or no tags from it)."""
    path = path or _path()
    profs = _raw(path)["profiles"]
    lines, left = [], []
    for name, prof in profs.items():
        if prof.get("purposes") or not models.profile_local(prof):
            continue
        try:
            text = _read(os.path.join(folder, name + ".md"), FILE_CAP)
        except (OSError, UnicodeError, models.ModelError):
            lines.append(f"{name}  no model card at {os.path.join(folder, name + '.md')}")
            left.append(name)
            continue
        facts, why = tags(text, reply)
        if facts is None:
            lines.append(f"{name}  no tags: {why}")
            left.append(name)
            continue
        try:
            apply(name, facts, path, expected=prof)
        except models.ModelError as e:
            lines.append(f"{name}  not written: {e}")
            left.append(name)
            continue
        lines.append(f"{name}  purposes: {_words(facts['purposes'])}  avoid: {_words(facts['avoid'])}")
    return lines, left


def _say(msg):
    print(f"sampo models tag: {msg}", file=sys.stderr)


def cmd_tag(words):
    """`sampo models tag [NAME FILE]`: the exit status. No words: each profile's purposes and avoid (1 when a local profile
    has no purposes). NAME FILE: tag that profile from the model card FILE (2: bad words or file, 1: no answer passed)."""
    if not words:
        try:
            lines, missing = listing()
        except models.ModelError as e:
            _say(str(e))
            return 2
        print("\n".join(lines) if lines else "no profile in models.json (nothing to tag)")
        if missing:
            _say(f"no purposes for the local profile(s) {', '.join(missing)}: sampo models tag NAME FILE reads them from the "
                 "model's own card")
            return 1
        return 0
    if len(words) == 2 and words[0] == "--cards":  # T-3750: every untagged local profile, from DIR/NAME.md
        try:
            lines, left = tag_cards(words[1])
        except models.ModelError as e:
            _say(str(e))
            return 2
        print("\n".join(lines) if lines else "no untagged local profile (nothing to tag)")
        if left:
            _say(f"untagged: {', '.join(left)}")
            return 1
        return 0
    if len(words) != 2:
        _say("usage: sampo models tag [NAME FILE | --cards DIR] (no words lists each profile's purposes and avoid)")
        return 2
    name, file = words
    try:
        profs = _raw(_path())["profiles"]
        if not isinstance(profs.get(name), dict):
            raise models.ModelError(f"no profile {name!r} in models.json (it has: {', '.join(sorted(profs)) or 'none'})")
        text = _read(file, FILE_CAP)
    except UnicodeError:
        _say("expected a UTF-8 model card")
        return 2
    except models.ModelError as e:
        _say(str(e))
        return 2
    except OSError as e:
        _say(f"{file}: {e.strerror or e}")
        return 2
    facts, why = tags(text)
    if facts is None:
        _say(f"no tags for {name}: {why}")
        return 1
    try:
        apply(name, facts, expected=profs[name])
    except models.ModelError as e:
        _say(str(e))
        return 1
    body = ", ".join(f"{k}={v}" for k, v in facts["body"].items()) or "none"
    print(f"{name}  purposes: {_words(facts['purposes'])}  avoid: {_words(facts['avoid'])}  body: {body}")
    return 0
