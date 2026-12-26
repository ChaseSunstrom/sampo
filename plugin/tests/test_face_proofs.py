"""T-5284. Every public section points to concrete tests. Resolve names statically, never execute a map entry.
T-7531: so does each guide under docs/ that the README sends a reader to, and its links lead somewhere."""
# map-links: README.md docs/README.md docs/features.md docs/ward.md docs/smith.md docs/headless.md docs/agents.md docs/claude-code.md docs/proofs.json site/pages.py site/build.py
import ast
import html
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


def headings(text):
    names = re.findall(r"^##[ \t]+([^\n]+)", text, re.M)
    return {n.strip() for n in names + re.findall(r"<summary>\s*<b>([^<]+)</b>\s*</summary>", text)}


def guides(text):
    """The pages of docs/ that the README links, without their anchors."""
    return set(re.findall(r"\]\((docs/[\w-]+\.md)(?:#[^)]*)?\)", text))


def dead_links(rel, root=ROOT):
    """[link] of each relative link or picture of the page `rel` that names no file, or a heading its file does not have."""
    page, dead = root / rel, []
    for link in re.findall(r"\]\(([^)\s]+)\)", page.read_text()) + re.findall(r'(?:src|srcset)="([^"]+)"', page.read_text()):
        if re.match(r"[a-z]+:", link):
            continue
        name, _, anchor = link.partition("#")
        path = page.parent / name if name else page
        slugs = set()
        if anchor and path.is_file():
            slugs = {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#+[ \t]+([^\n]+)", path.read_text(), re.M)}
        if not path.exists() or (anchor and anchor not in slugs):
            dead.append(link)
    return dead


# T-7531 review: a command that refuses, or does nothing, on a machine that has not run its first step -> that step, as a
# reader has to see it beside the command. The README may point at the features guide's table, which holds them all.
FIRST_STEPS = {"sampo factory install": "sampo factory token new", "sampo factory open": "sampo factory token new",
               "sampo kalevala start": "sampo rune init", "sampo rune step": "sampo rune init", "sampo rune init": "> GEN0.md",
               "sampo kalevala step": ("sampo kalevala start", "sampo claude-bench on", "$8"), "sampo louhi steer run": "sampo louhi steer cases",
               "sampo fleet": "SAMPO_CLAIMS_REMOTE", "sampo prove --migration": "--yes-run", "sampo prove --data": "--yes-run",
               "sampo prove --release": "--yes-run", "sampo find --ladder": "--yes-run", "sampo bench duel": "sampo claude-bench on",
               "sampo louhi steer": "sampo claude-bench on", "sampo ci-watch": "gh auth login", "sampo pr threads": "gh auth login",
               "sampo pr train": "gh auth login", "sampo serve": "systemd", "sampo lane race": "planned"}
STEPS_TABLE = "features.md#what-needs-a-step-first"


def steps_missing(text):
    """[(command, its first step)] of each command the text shows without saying what has to come before it."""
    return [(cmd, step) for cmd, steps in FIRST_STEPS.items() if re.search(re.escape(cmd) + r"(?![\w-])", text)
            for step in ((steps,) if isinstance(steps, str) else steps) if step not in text]


def pages():
    from test_site_build import site
    from test_site_commands import PAGE_KINDS
    return {"features/" + p["slug"] for p in site("pages").PAGES} | {k.removesuffix(".html") for k in PAGE_KINDS}


def test_ids(folder, module):
    path = folder / (module + ".py")
    if path.is_symlink() or not path.is_file():
        return set()
    return {f"{module}.{cls.name}.{fn.name}" for cls in ast.parse(path.read_text()).body
            if isinstance(cls, ast.ClassDef) for fn in cls.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
            and fn.name.startswith("test_")}


def problems(proofs, expected, folder):
    if not isinstance(proofs, dict):
        return ["expected a proof map"]
    errors, known = [], {}
    for extra in proofs.keys() - expected.keys():
        errors.append("unknown area " + extra)
    for group, keys in expected.items():
        entries = proofs.get(group)
        if not isinstance(entries, dict):
            errors.append("missing area " + group)
            continue
        for stale in sorted(entries.keys() - keys):
            errors.append(f"{group} removed {stale}")
        for title in sorted(keys):
            ids = entries.get(title)
            if not isinstance(ids, list) or not ids:
                errors.append(f"{group} missing {title}")
                continue
            for name in ids:
                if not isinstance(name, str) or not re.fullmatch(r"test_\w+\.\w+\.test_\w+", name, re.ASCII):
                    errors.append(f"{group} {title} invalid test {name!r}")
                    continue
                module = name.partition(".")[0]
                if module not in known:
                    known[module] = test_ids(folder, module)
                if name not in known[module]:
                    errors.append(f"{group} {title} unknown test {name}")
    return errors


def unique(rows):
    result = {}
    for key, value in rows:
        if key in result:
            raise ValueError(f"duplicate proof key {key}")
        result[key] = value
    return result


class Guides(unittest.TestCase):  # T-7531: the depth of the README lives in docs/, one page a subject
    def test_every_link_and_heading_a_guide_names_is_there(self):
        found = guides((ROOT / "README.md").read_text())
        self.assertGreaterEqual(len(found), 8, found)
        self.assertEqual({p: dead_links(p) for p in sorted(found | {"README.md"}) if dead_links(p)}, {})

    def test_a_dead_link_and_a_missing_heading_are_named(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# A\n[ok](b.md#two-words) [gone](c.md) [head](b.md#three) [web](https://example.com/x)\n<img src=\"no.png\">\n")
            (root / "b.md").write_text("## Two words\n")
            self.assertEqual(dead_links("a.md", root), ["c.md", "b.md#three", "no.png"])

    def test_the_features_guide_has_a_section_for_every_row_of_the_readmes_table(self):
        table = (ROOT / "README.md").read_text().split("| | What you get | Try |", 1)[1].split("</details>", 1)[0]
        rows = re.findall(r"^\| \*\*([^*]+)\*\* \|", table, re.M)
        self.assertGreaterEqual(len(rows), 15, rows)
        sections = re.findall(r"^## (.+)$", (ROOT / "docs/features.md").read_text(), re.M)
        self.assertEqual(sections[:len(rows)], rows, "docs/features.md: one section a row, in the table's order")

    def test_a_command_is_shown_with_the_step_a_fresh_machine_needs_first(self):
        for rel in sorted(guides((ROOT / "README.md").read_text()) | {"README.md"}):
            text = (ROOT / rel).read_text()
            with self.subTest(page=rel):
                missing = steps_missing(text)
                if "docs/" + STEPS_TABLE in text:  # the README points at the table, but walks through these three itself
                    missing = [x for x in missing if x[0].startswith(("sampo factory", "sampo rune", "sampo kalevala"))]
                self.assertEqual(missing, [])
        from test_site_build import site
        for page in site("pages").PAGES:
            words = " ".join([page["lede"]] + [x for block in page["blocks"] for x in block if isinstance(x, str)])
            with self.subTest(page="features/" + page["slug"]):
                self.assertEqual(steps_missing(html.unescape(re.sub(r"<[^>]+>", "", words))), [])

    def test_a_command_without_its_first_step_is_named(self):
        self.assertEqual(steps_missing("Run `sampo factory install`."), [("sampo factory install", "sampo factory token new")])
        self.assertEqual(steps_missing("`sampo factory token new`, then `sampo factory install`"), [])

    def test_a_guide_says_nothing_of_the_retired_live_page(self):  # T-4331: `sampo watch --web` only prints the Factory's address
        for rel in sorted(guides((ROOT / "README.md").read_text()) - {"docs/factory.md"} | {"README.md"}):
            self.assertNotRegex((ROOT / rel).read_text(), r"(?i)watch --web|live board|the live page", rel)


class ProofMap(unittest.TestCase):
    def test_the_public_map_names_real_tests(self):
        readme = (ROOT / "README.md").read_text()
        expected = {"readme": headings(readme), "docs": guides(readme), "site": pages()}
        proofs = json.loads((ROOT / "docs/proofs.json").read_text(), object_pairs_hook=unique)
        missing = problems(proofs, expected, ROOT / "plugin/tests")
        self.assertFalse(missing, "\n".join(missing))

    def test_missing_removed_and_bad_test_ids_are_named_even_when_a_section_has_one_valid_test(self):
        expected = {"readme": headings("## Kept\n<summary><b>Title</b></summary>"), "site": {"features/new"}}
        valid = "test_face_proofs.ProofMap.test_the_public_map_names_real_tests"
        broken = {"readme": {"Kept": [valid, valid + "_gone"], "Title": [], "Gone": [valid]}, "site": {}}
        messages = problems(broken, expected, ROOT / "plugin/tests")
        self.assertEqual(len(messages), 4, messages)
        for text in ("missing Title", "missing features/new", "removed Gone", "unknown test " + valid + "_gone"):
            self.assertIn(text, "\n".join(messages))

    def test_duplicate_sections_cannot_overwrite_their_proof(self):
        with self.assertRaisesRegex(ValueError, "duplicate proof key Plan"):
            json.loads('{"Plan": [], "Plan": []}', object_pairs_hook=unique)
