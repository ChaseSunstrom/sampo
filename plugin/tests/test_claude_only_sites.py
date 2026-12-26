"""T-14500. Check the library's Claude argv builders against the table shown by sampo roles."""
# map-links: plugin/lib/sampo/modelup.py plugin/lib/sampo/verbs/roles.py
import ast
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import re
import unittest

from helpers import LIB as PLUGIN_LIB
from sampo import cli, modelup

LIB = Path(PLUGIN_LIB) / "sampo"
COMMAND = re.compile(r"^(?:\S*/)?claude\s+(?:\S+\s+)*?(?:-p|--print)(?:\s|$)")


class _Sites(ast.NodeVisitor):
    """Count constructors, even two in one function. Do not import or run the files under test."""

    def __init__(self, module):
        self.module = module
        self.owner = "<module>"
        self.names = {}
        self.found = Counter()

    def hit(self, suffix=""):
        self.found[f"{self.module}.{self.owner}{suffix}"] += 1

    def visit_FunctionDef(self, node):
        previous = self.owner, self.names
        self.owner, self.names = node.name, self.names.copy()
        self.generic_visit(node)
        self.owner, self.names = previous

    visit_AsyncFunctionDef = visit_FunctionDef
    visit_ClassDef = visit_FunctionDef

    def visit_ImportFrom(self, node):
        for item in node.names:
            self.names[item.asname or item.name] = item.name

    def word(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.Name):
            return self.names.get(node.id, node.id)
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Call) and self.word(node.func) == "which" and node.args:
            return self.word(node.args[0])
        return ""

    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                self.names[target.id] = self.word(node.value)
        self.generic_visit(node)

    def executable(self, node):
        return (isinstance(node, (ast.List, ast.Tuple)) and node.elts
                and self.word(node.elts[0]).rsplit("/", 1)[-1] == "claude")

    def printed(self, node):
        return isinstance(node, (ast.List, ast.Tuple)) and any(
            self.printed(arg.value) if isinstance(arg, ast.Starred) else self.word(arg) in ("-p", "--print")
            for arg in node.elts)

    def visit_List(self, node):
        if self.executable(node) and self.printed(node):
            self.hit()
        self.generic_visit(node)

    visit_Tuple = visit_List

    def visit_BinOp(self, node):
        # A complete left operand is already counted by visit_List.
        if (isinstance(node.op, ast.Add) and self.executable(node.left)
                and not self.printed(node.left) and self.printed(node.right)):
            self.hit()
        self.generic_visit(node)

    def visit_Call(self, node):
        name = self.word(node.func)
        if name == "child_cmd":
            self.hit()
        elif name in ("run", "Popen", "call", "check_output", "check_call", "system", "split") and node.args:
            if COMMAND.match(self.word(node.args[0])):
                self.hit()
        self.generic_visit(node)

    def visit_Dict(self, node):
        for key, value in zip(node.keys, node.values):
            template = self.word(value)
            if "{prompt}" in template and COMMAND.match(template):
                self.hit("." + self.word(key))
        self.generic_visit(node)


def sites(module, source):
    scan = _Sites(module)
    # Avoid parsing large modules that only mention Claude or have unrelated flag prefixes.
    if "child_cmd" in source or ("claude" in source and "-p" in source
                                 and re.search(r"""['"/]claude['"\s]""", source)
                                 and re.search(r"""['"](?:-p|--print)['"]|['"/]claude\s+.*-p""", source)):
        scan.visit(ast.parse(source, filename=module))
    return scan.found


def roles(*flags):
    args = cli._build_parser(only="roles").parse_args(["roles", *flags])
    with contextlib.redirect_stdout(io.StringIO()) as output:
        args.fn(args)
    return output.getvalue()


class ClaudeOnlySites(unittest.TestCase):
    def test_every_site_and_only_real_sites_are_registered(self):
        actual = Counter()
        for path in LIB.rglob("*.py"):
            module = ".".join(path.relative_to(LIB).with_suffix("").parts)
            actual.update(sites(module, path.read_text(encoding="utf-8")))
        declared = Counter(site for row in modelup.role_backends() for site in row["sites"])
        self.assertFalse(actual - declared, f"register the new Claude sites in role_backends: {actual - declared}")
        self.assertFalse(declared - actual, f"stale Claude sites in role_backends: {declared - actual}")

    def test_a_new_site_alias_or_second_constructor_in_a_known_function_is_visible(self):
        found = sites("new", """
from sampo.ideas import child_cmd as build
def call():
    binary = 'claude'
    a = [binary, *flags, '-p', prompt]
    b = ('/opt/bin/claude', '--print', prompt)
    c = [shutil.which('claude'), '-p', prompt]
    return build(model, system)
async def shell():
    subprocess.run('claude -p prompt', shell=True)
    return {'plan': 'claude -p {prompt}'}
""")
        self.assertEqual(found, {"new.call": 4, "new.shell": 1, "new.shell.plan": 1})
        self.assertEqual(found - Counter({"new.call": 1}), {"new.call": 3, "new.shell": 1, "new.shell.plan": 1})

    def test_split_arguments_count_once_and_never_hide_a_second_role(self):
        found = sites("parts", """
def joined():
    return ["claude"] + ["--print", prompt]
def expanded():
    return ["claude", *("-p", prompt)]
def suffixed():
    return ["claude", "-p", prompt] + ["--print"]
""")
        self.assertEqual(found, {"parts.joined": 1, "parts.expanded": 1, "parts.suffixed": 1})

    def test_mentions_and_other_binaries_are_not_sites(self):
        self.assertFalse(sites("other", """
# claude -p
usage = 'claude -p prompt'
returncode = run(['git', 'log', '-p'])
log = ['claude', '--version']
argv = ['gemini', '-p', 'claude']
"""))

    def test_roles_lists_the_same_backends_in_text_and_json(self):
        rows = json.loads(roles("--json"))["roles"]
        table = {row["role"]: row for row in rows}
        self.assertEqual(len(rows), len(table))
        self.assertEqual(table["critic"]["backends"], ["claude"])
        for role in ("fix", "judge"):
            self.assertEqual(table[role]["backends"], ["claude", "local"])
            self.assertFalse(table[role]["claude_only"])
        self.assertIn("advisory", table["judge"]["detail"].lower())
        self.assertIn("Python", table["fix"]["detail"])
        self.assertIn("local", table["run-plan"]["backends"])
        self.assertIn("local", table["working-set"]["backends"])
        self.assertIn("opencode", table["session"]["backends"])
        self.assertIn("adversary", table["audit"]["detail"])
        text = {line.split()[0]: line for line in roles().splitlines()[1:]}
        for row in rows:
            self.assertTrue(row["sites"])
            self.assertEqual(row["claude_only"], row["backends"] == ["claude"])
            self.assertIn(row["role"], text)
            self.assertIn(", ".join(row["backends"]), text[row["role"]])
