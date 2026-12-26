"""T-12825. Compact agent instructions still expose their checks, commands and consent boundaries."""
# map-links: docs/NO_PROSE.md, plugin/rules/sampo.md, plugin/templates/brief-kind.md, plugin/templates/lead-brief.md
from pathlib import Path
import unittest

from helpers import PLUGIN
from sampo import core as c, cost, doctor

ROOT = Path(PLUGIN)


class AlwaysLoaded(unittest.TestCase):
    def test_count_the_real_installation_and_keep_the_operating_budget(self):
        sizes = cost.always_loaded_bytes(rules=doctor.plugin_rule_files(PLUGIN))
        self.assertEqual(sizes["rules"], Path(c.rules_path(PLUGIN)).stat().st_size)
        self.assertLessEqual(sizes["rules"], 5700)

    def test_grammar_order_and_finish_options_have_one_authoritative_home(self):
        rules = Path(c.rules_path(PLUGIN)).read_text()
        intake = (ROOT / "skills/intake/references/language.md").read_text()
        finish = (ROOT / "skills/next/SKILL.md").read_text()
        for marker in ("sampo intake", "sampo queue", "TAG?:", "NOW:", "sampo task finish ID", "/sampo:next"):
            self.assertIn(marker, rules)
        for marker in ("DONE-WHEN", "CONTEXT", "RESEARCH", "PERF", "MUST", "NEVER", "SKIP", "#T-", "@src/"):
            self.assertIn(marker, intake)
        for flag in ("--audit", "--lens", "--docs", "--lesson", "--commit"):
            self.assertIn(flag, finish)
        self.assertNotIn("RESEARCH → CLEAN → PERFORMANCE", rules)
        self.assertNotIn("[--lesson", rules)

    def test_user_only_grants_and_proof_stay_visible_without_loading_a_skill(self):
        rules = Path(c.rules_path(PLUGIN)).read_text()
        for marker in ("user types `/fm-trust on` (never you)", "never run `triggers set`", "sampo standing off",
                       "sampo pause --now --for-user", "destructive or irreversible", "What only the user can grant",
                       "sampo task evidence ID --step N --run", "sampo check", "exits 0", "3 failed attempts",
                       "sampo audit prep ID", "Safety guards are never overridden."):
            self.assertIn(marker, rules)


class ProcedureRoutes(unittest.TestCase):
    def test_summaries_link_to_real_resume_positions_without_repeating_the_contents(self):
        skills = ("brainstorm", "coverage", "design-extract", "genesis", "improve", "intake", "library",
                  "performance", "playbooks", "problem-solving", "release", "skill-writing", "small-model-brief",
                  "ui-design")
        for name in skills:
            with self.subTest(name=name):
                folder = ROOT / "skills" / name
                body = (folder / "SKILL.md").read_text()
                procedure = (folder / "references/procedure.md").read_text()
                self.assertIn("`references/procedure.md`", body)
                self.assertIn("after a compaction", body)
                if name == "improve":
                    self.assertIn("numbered step", body)
                    self.assertIn("5b. **Automated generations", procedure)
                else:
                    self.assertIn("grep -n '^## '", body)
                    self.assertIn("\n## ", procedure)
                self.assertNotIn("this stub keeps", body)
        steps = (ROOT / "skills/brainstorm/references/procedure.md").read_text()
        for n in range(1, 9):
            self.assertRegex(steps, rf"(?m)^## [^\n]+\n\n{n}\. ")

    def test_the_gate_checks_counts_and_the_author_still_checks_assumptions(self):
        intake = (ROOT / "skills/intake/SKILL.md").read_text()
        for word in ("question round", "assumptions", "three approaches", "before", "sampo focus"):
            self.assertIn(word, intake)
        tower = (ROOT / "skills/genesis/SKILL.md").read_text()
        self.assertIn("sampo rune step --json", tower)
        self.assertNotIn("Stages in order", tower)
        for name in ("SKILL.md", "references/procedure.md"):
            body = (ROOT / "skills/small-model-brief" / name).read_text()
            self.assertNotIn("frontier quality", body)
            self.assertIn("3 failed calls", body)


class BriefBoundaries(unittest.TestCase):
    def test_worker_gets_a_write_boundary_and_draft_only_instructions_for_every_kind(self):
        from sampo import work
        for kind in ("DOCUMENT", "ANALYSIS", "OPS", "MESSAGE"):
            with self.subTest(kind=kind):
                brief = work.brief(kind, "T-7", "A task", workspace_path="/isolated/task")
                self.assertIn("Write only in `/isolated/task`", brief)
                self.assertIn("Never send or run a draft", brief)
                self.assertIn("relative path", brief)
                self.assertIn("could not check", brief)
                self.assertNotIn("the guard refuses", brief)
                if kind in ("OPS", "MESSAGE"):
                    self.assertIn("only as an approved draft", brief)

    def test_trimmed_handoffs_keep_the_final_edit_and_no_cache_checks(self):
        for name, limit in (("brief-kind.md", 310), ("lead-brief.md", 400)):
            self.assertLessEqual((ROOT / "templates" / name).stat().st_size, limit)
        lead = (ROOT / "templates/lead-brief.md").read_text()
        for marker in ("FIX", "FOREMAN_NO_TEST_CACHE=1", "diff and tests", "after the final change",
                       "sampo audit prep $id", "before acceptance", "five-lens"):
            self.assertIn(marker, lead)


def dispositions():
    """Index the report's path and inclusive line ranges. No contents or copies of the rules live in the test."""
    import re
    report = (ROOT.parent / "docs/NO_PROSE.md").read_text()
    return re.findall(r"(?m)^\| `((?:rules|skills|templates)/[^`]+)` \| (all|\d+(?:-\d+)?) \| ((?:Kept|Check) [^|]+) \|$", report)


def ledger(references=False):
    """One record per non-empty source line, including examples so no imperative is missed by a keyword filter."""
    from fnmatch import fnmatchcase
    rows = dispositions()
    files = [*ROOT.glob("rules/*.md"), *ROOT.glob("templates/*brief*.md"), *ROOT.glob("skills/*/SKILL.md")]
    if references:
        files.extend(f for f in ROOT.glob("skills/**/*") if f.suffix in (".md", ".html") and f.name != "SKILL.md")
    for file in sorted(files):
        name = file.relative_to(ROOT).as_posix()
        if file.is_symlink():
            if name == "rules/foreman.md" and file.resolve() == ROOT / "rules/sampo.md":
                continue
            raise ValueError(f"unexpected link in the instruction inventory: {name}")
        matches = [(span, reason) for pattern, span, reason in rows if fnmatchcase(name, pattern)]
        for number, text in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if not text.strip():
                continue
            reasons = [reason for span, reason in matches
                       if span == "all" or int(span.split("-")[0]) <= number <= int(span.split("-")[-1])]
            if len(reasons) != 1:
                raise ValueError(f"{name} line {number} has {len(reasons)} dispositions in docs/NO_PROSE.md")
            yield name, number, text, reasons[0]


TEST_NAME = r"\b(test_[a-z0-9_]+)\.(?!py\b)([A-Za-z_]\w*)(?:\.([A-Za-z_]\w*))?"


def _top_names(path):
    """T-12825: the module-level names of a Python file (defs, classes, simple assignments), read by ast; nothing is imported."""
    import ast
    names = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names[node.name] = node
        elif isinstance(node, ast.Assign):
            names.update({t.id: node for t in node.targets if isinstance(t, ast.Name)})
    return names


def unresolved_names(text):
    """T-12825: the test_module.Class[.method] names under plugin/tests and the sampo_module.function names under
    plugin/lib/sampo that a doc names but no file defines."""
    import ast
    import re
    stems = sorted(p.stem for p in (ROOT / "lib/sampo").glob("*.py"))
    missing, seen = [], set()
    for m in re.finditer(TEST_NAME, text):
        mod, cls, meth = m.groups()
        path = ROOT / "tests" / f"{mod}.py"
        node = _top_names(path).get(cls) if path.exists() else None
        if not isinstance(node, ast.ClassDef) or (meth and not any(
                isinstance(x, ast.FunctionDef) and x.name == meth for x in node.body)):
            missing.append(m.group(0))
    for m in re.finditer(r"\b(%s)\.(?!py\b)([A-Za-z_]\w*)" % "|".join(stems), text):
        mod, fn = m.groups()
        if (mod, fn) not in seen:
            seen.add((mod, fn))
            if fn not in _top_names(ROOT / "lib/sampo" / f"{mod}.py"):
                missing.append(m.group(0))
    return missing


class Inventory(unittest.TestCase):
    def test_each_named_check_exists(self):  # T-12825: every test and sampo function docs/NO_PROSE.md names is defined
        report = (ROOT.parent / "docs/NO_PROSE.md").read_text(encoding="utf-8")
        self.assertEqual(unresolved_names(report), [])
        self.assertEqual(unresolved_names("see test_no_prose.NoSuchClass.test_x and core.no_such_fn"),
                         ["test_no_prose.NoSuchClass.test_x", "core.no_such_fn"], "a made-up name is reported")

    def test_each_input_line_has_one_disposition(self):
        paths = {name for name, *_ in ledger(references=True)}
        self.assertIn("rules/sampo.md", paths)
        self.assertIn("templates/lead-brief.md", paths)
        self.assertIn("skills/brainstorm/references/procedure.md", paths)
        self.assertNotIn("rules/foreman.md", paths)
        from fnmatch import fnmatchcase
        for pattern, _, _ in dispositions():
            self.assertTrue(any(fnmatchcase(path, pattern) for path in paths), pattern)


if __name__ == "__main__":
    import sys
    if "--ledger" in sys.argv:
        import csv
        output = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        output.writerow(("source", "line", "text", "disposition"))
        output.writerows(ledger("--references" in sys.argv))
    else:
        unittest.main()
