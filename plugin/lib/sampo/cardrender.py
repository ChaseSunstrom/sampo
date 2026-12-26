"""T-5140. Parent-side visual gates for a bundled picture card's confined, source-checked output."""
# map-links: plugin/lib/sampo/callcards.py plugin/lib/sampo/works.py plugin/lib/sampo/shot.py
from sampo import shot, works


def _failure(work):
    for gate in work["gates"]:
        if gate["ok"] is False:
            return "checker_failed", f"{work['path']}: {gate['gate']}: {gate['got']} ({gate['bar']})"


def post_check(inputs, writes):
    """None or (status, reason). Inspect the exact bytes headed to apply, never a path supplied by the card."""
    stem = inputs.get("out")
    paths = [f"{stem}-{palette}.svg" for palette in ("dark", "light")]
    if not isinstance(stem, str) or not stem or set(writes) != set(paths):
        return "checker_failed", "works requires exactly the dark and light SVG pair"
    pair = []
    for path in paths:
        work = works.inspect(writes[path], "card")
        work["path"] = path
        failed = _failure(work)
        if failed:
            return failed
        pair.append(work)
    try:
        browser, why = shot.find_browser("art check")
        if not browser:
            return "environment", f"not rendered: {why}"
        with shot.killable():
            works._render_all(browser, pair, None)
    except Exception as exc:
        return "environment", f"not rendered: {type(exc).__name__}"
    for work in pair:
        failed = _failure(work)
        if failed:
            return failed
        required = {"blank", "clip", "unique"}
        if work["text"]:
            required.add("contrast")
        if work["animated"]:
            required.add("motion")
        missing = required - {g["gate"] for g in work["gates"] if g["ok"] is True}
        if work.get("rendered") is not True or missing:
            why = work.get("error") or ", ".join(sorted(missing)) or "no render verdict"
            return "environment", f"{work['path']}: not rendered: {why}"
    return None
