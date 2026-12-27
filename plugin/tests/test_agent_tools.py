"""T-14455 (recurrence batch 5, K35): each agent type's tool list enforces its role. Read-only agents (reviewer, scout,
debugger, recon) hold no Edit, Write or Bash, so a literal reading of "never edits" cannot break it; card_call
runs read cards only. The editing agents (builder, fixer, resolver, reproducer) keep Bash: tests run only through `sampo task evidence`, which is a Bash call, so a
builder with no Bash could not record its evidence (K35's literalist type is therefore not buildable as first drafted).
The worker writes task files but never edits code: it holds Write and neither Edit nor Bash."""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from helpers import PLUGIN, read_text
from sampo import core as c

AGENTS = os.path.join(PLUGIN, "agents")
READ_ONLY = ("reviewer", "scout", "debugger", "recon")
EDITORS = ("builder", "fixer", "resolver", "reproducer")


def _tools(name):
    head = read_text(os.path.join(AGENTS, f"{name}.md")).split("---", 2)[1]
    for line in head.splitlines():
        if line.startswith("tools:"):
            return {t.strip() for t in line.split(":", 1)[1].split(",") if t.strip()}
    raise AssertionError(f"{name} declares no tools line")


class Names(unittest.TestCase):  # T-5501: the agents lost the fm- prefix; a session or a record from before keeps it
    def test_the_agent_files_are_the_table_and_carry_their_own_names(self):
        self.assertEqual({f[:-3] for f in os.listdir(AGENTS) if not os.path.islink(os.path.join(AGENTS, f))}, set(c.AGENT_KINDS))
        for name in c.AGENT_KINDS:
            self.assertRegex(read_text(os.path.join(AGENTS, f"{name}.md")), rf"(?m)^name: {name}$")

    def test_an_old_file_name_is_a_link_to_the_role_and_no_agent_of_its_own(self):
        """A host that was not renewed yet reads its role by the old name. Claude Code loads the manifest's list, not the folder."""
        from sampo import agents
        self.assertEqual({f: os.readlink(os.path.join(AGENTS, f)) for f in os.listdir(AGENTS) if os.path.islink(os.path.join(AGENTS, f))},
                         {f"fm-{name}.md": f"{name}.md" for name in c.AGENT_KINDS})
        with open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            self.assertEqual(sorted(json.load(f)["agents"]), sorted(f"./agents/{name}.md" for name in c.AGENT_KINDS))
        self.assertEqual({name for kind, name, _ in agents._sources() if kind == "agent"}, {c.HOST_ROLE + name for name in c.AGENT_KINDS})

    def test_a_printed_launch_says_when_the_session_has_the_old_role(self):  # T-6016
        for rel, names in {"cli.py": ["reviewer"] * 2, "auditrun.py": ["reviewer"], "second.py": ["reviewer"],
                           "lanes.py": ["builder", "resolver", "worker"]}.items():
            text = read_text(os.path.join(PLUGIN, "lib", "sampo", rel))
            self.assertEqual(sorted(re.findall(r'spawn\.stale_line\("(\w+)"\)', text)), names, rel)

    def test_every_name_an_agent_has_had_is_the_one_agent(self):
        for name in c.AGENT_KINDS:
            old = "fm-" + name
            for typ in (f"sampo:{name}", f"sampo:{old}", f"foreman:{old}", old, f"sampo-{name}"):
                self.assertEqual(c.agent_kind(typ), name, typ)
            self.assertEqual(c.ns_names(name), (f"sampo:{name}", f"sampo:{old}", f"foreman:{old}"))
            for typ in (old, f"sampo:{old}", f"foreman:{old}", f"sampo:{name}"):
                self.assertEqual(c.ns_names(typ), c.ns_names(name), f"a rule that asks for {typ} holds for the role by each name")
        for other in (None, "", "builder", "pr-tools:builder", "sampo:next", "Explore", ["x"]):
            self.assertEqual(c.agent_kind(other), "", other)

    def test_no_live_file_names_an_agent_by_its_old_name(self):
        out = subprocess.run(["git", "-C", os.path.dirname(PLUGIN), "grep", "-lE", "sampo:fm-(" + "|".join(c.AGENT_KINDS) + ")", "--",
                              "plugin", "mods", "docs", "scripts", "site", "README.md", "INSTALL.md", "MASTER.md", "SAMPO.md",
                              ":!plugin/tests", ":!docs/LANE_REVIEW.md", ":!docs/research", ":!docs/factory-security.md",
                              ":!site/data/stats.json"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, f"git did not search the checkout, so this says nothing about the names (exit {out.returncode}: {out.stderr.strip()})")
        # site/data/stats.json counts recorded launches under the name each one ran by
        # the Factory's review record: its past entries keep their words (security.record_edit_reason), the page above them does not
        live, history = read_text(os.path.join(os.path.dirname(PLUGIN), "docs", "factory-security.md")).split("\n## Re-stamps\n")
        self.assertNotRegex(live, "sampo:fm-")
        self.assertEqual(history.count("sampo:fm-"), 2, "a new entry names an agent by its present name")
        # on purpose, both: the guards' shared cases of a launch by an old name, and the review's second try where a session from
        # before the rename has the role by its old name only
        self.assertEqual(out.stdout.split(), ["plugin/lib/sampo/fastbuild.py", "plugin/workflows/review.js"], "what a session from before launches")


class AgentTools(unittest.TestCase):
    def test_every_agent_declares_its_tools(self):
        names = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(AGENTS, "*.md")))
        self.assertGreaterEqual(len(names), 9, names)
        for name in names:
            with self.subTest(agent=name):
                self.assertTrue(_tools(name))

    def test_read_only_agents_hold_no_edit_write_or_bash(self):
        for name in READ_ONLY:
            with self.subTest(agent=name):
                self.assertFalse(_tools(name) & {"Edit", "Write", "Bash"}, f"{name} is read-only")

    def test_editing_agents_keep_bash_for_the_evidence_call(self):
        for name in EDITORS:
            with self.subTest(agent=name):
                self.assertIn("Edit", _tools(name))
                self.assertIn("Bash", _tools(name), "tests run only through sampo task evidence, a Bash call")

    def test_the_worker_writes_files_but_never_edits_code(self):
        tools = _tools("worker")
        self.assertIn("Write", tools)
        self.assertFalse(tools & {"Edit", "Bash"}, "worker never edits code")

    def test_every_agent_can_still_search_where_claude_code_has_no_grep(self):
        """T-15046, T-15049: an agent with Bash is told `git grep`; one without holds the tool that runs read cards only."""
        from sampo import doctor, mcp
        with open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            manifest = json.load(f)
        (server,) = manifest["mcpServers"]
        card = f"mcp__plugin_{manifest['name']}_{server}__card_call"
        self.assertIn("card_call", mcp.ALWAYS_LOAD, "deferred, a subagent with no ToolSearch could not reach it")
        self.assertIn(card, doctor.READ_ONLY_TOOLS)
        for path in sorted(glob.glob(os.path.join(AGENTS, "*.md"))):
            name = os.path.basename(path)[:-3]
            with self.subTest(agent=name):
                body = read_text(path)
                self.assertRegex(body, r"Grep(?: or Glob)? is unavailable|Without Grep")
                if name.endswith("resolver"):  # a pilot runs it on an allow list, and git grep can start a program (-O)
                    self.assertNotIn("git grep", body)
                    self.assertIn("the read cards `symbol-refs` and `code-slice`", body)
                elif "Bash" in _tools(name):
                    self.assertIn("git grep -nF", body)
                else:
                    self.assertIn(card, _tools(name))
                    for word in ("card_call", "`symbol-refs`", "`code-slice`"):
                        self.assertIn(word, body)

    def test_the_guard_lets_a_builder_run_every_search_line_of_the_library_cards(self):
        """T-15043: a card's Verify lines are searches. A builder runs them as written; the reviewer, who has no Bash, is told
        to run Grep with the same pattern."""
        import fmguard
        self.assertIn('`git grep -nE "PATTERN" -- GLOB` line is a search', read_text(os.path.join(AGENTS, "reviewer.md")))
        base = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        repo, home = os.path.join(base, "repo"), os.path.join(base, "home")
        os.makedirs(os.path.join(repo, ".git"))
        os.makedirs(home)
        ctx = fmguard.Ctx(cwd=repo, project_root=repo, home=home, foreman_home=os.path.join(home, ".sampo"))
        seen, refused = 0, []
        for path in glob.glob(os.path.join(PLUGIN, "skills", "library", "cards", "**", "*.md"), recursive=True):
            for cmd in re.findall(r"`(git grep -[^`]+)`", read_text(path)):
                seen += 1
                said = fmguard.check("Bash", {"command": cmd}, ctx)
                if said:
                    refused.append((os.path.basename(path), cmd, said))
        self.assertGreater(seen, 60)
        self.assertEqual(refused, [])

    def test_the_builder_contract_says_tests_go_through_evidence(self):
        body = read_text(os.path.join(AGENTS, "builder.md"))
        self.assertIn("sampo task evidence", body)


if __name__ == "__main__":
    unittest.main()
