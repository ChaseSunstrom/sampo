"""T-14628: refresh the numbers docs/showcase/showcase.html shows (its data-count elements) from the tree, so they are never
typed by hand, and the command index's entries: a verb `sampo help --all` gained or lost. Run `python3 scripts/showcase_counts.py` to rewrite the page; `--check` exits 1 when the page is stale.
test_showcase imports tree_counts and refresh; the design critic reads a change to these numbers alone as no design change."""
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugin")
PAGE = os.path.join(ROOT, "docs", "showcase", "showcase.html")
DATA_COUNT = re.compile(r'(<[^<>]*\bdata-count="(\w+)"[^<>]*>)[\d,]+(?=<)')


def tree_counts():
    if os.path.join(PLUGIN, "lib") not in sys.path:
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
    from sampo import cli
    cli.build_parser()
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        tasks = set(re.findall(r"\bT-\d{4,}\b", f.read()))
    with open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8") as f:
        hooks = json.load(f)["hooks"]
    return {"tasks": len(tasks),
            "modules": len([p for p in glob.glob(os.path.join(PLUGIN, "lib", "sampo", "*.py"))
                            if os.path.basename(p) != "__init__.py"]),
            "verbs": sum(len(row.split()) for _, row in cli.HELP_TIERS),
            "tests": len(glob.glob(os.path.join(PLUGIN, "tests", "test_*.py"))),
            "hooks": len(hooks)}


def refresh(text, counts=None):
    """The page text with each data-count element set to the tree's count (an unknown name is left as it is)."""
    counts = tree_counts() if counts is None else counts
    return DATA_COUNT.sub(lambda m: m.group(1) + f"{counts[m.group(2)]:,}" if m.group(2) in counts else m.group(0), text)


def refresh_index(text):
    """The page text with each help tier's list holding exactly the verbs of that tier: a new verb goes in before the next
    one the list already has, with its help line; one that is gone or moved leaves. The other entries stay as they are."""
    from sampo import cli
    from sampo import core as c
    parser = cli.build_parser()
    sub = next(a for a in parser._actions if hasattr(a, "_choices_actions"))
    helps = {a.dest: cli._no_ids(" ".join((a.help or "").split())) for a in sub._choices_actions}
    head, mark, rest = text.partition('id="command-index"')
    if not mark:
        return text
    for title, row in cli.HELP_TIERS:
        start = rest.index(f"<h3>{title} <small>")
        first = rest.index('<ul class="verbs">\n', start) + len('<ul class="verbs">\n')
        last = rest.index("</ul>", first)
        lines = {m[1]: m[0] for m in re.finditer(r'(?m)^<li data-verb="([^"]+)">.*$', rest[first:last])}
        names = row.split()
        order = [v for v in lines if v in names]  # the page's own order, new verbs beside their neighbour in help
        for i, v in enumerate(names):
            if v not in lines:
                lines[v] = (f'<li data-verb="{html.escape(v)}"><code>{html.escape(v)}</code>'
                            f'<span>{html.escape(c.fit(helps.get(v, ""), 80))}</span></li>')
                after = next((n for n in names[i + 1:] if n in order), None)
                order.insert(order.index(after) if after else len(order), v)
        rest = rest[:first] + "".join(lines[v] + "\n" for v in order) + rest[last:]
    count = sum(len(row.split()) for _, row in cli.HELP_TIERS)
    return head + mark + re.sub(r"All \d+ commands", f"All {count} commands", rest, count=1)


def main(argv):
    with open(PAGE, encoding="utf-8") as f:
        text = f.read()
    fresh = refresh_index(refresh(text))
    if "--check" in argv:
        if fresh != text:
            print(f"stale: {PAGE} shows numbers or commands the tree does not have; run python3 scripts/showcase_counts.py")
            return 1
        return 0
    if fresh != text:
        with open(PAGE, "w", encoding="utf-8") as f:
            f.write(fresh)
        print(f"refreshed {PAGE}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
