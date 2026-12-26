# map-links: README.md
"""Static checks on the prose parts of the plugin: budgets, frontmatter, read-only agents, attribution, index."""
import functools
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from e2e import sync_evals
from helpers import PLUGIN, busy_factor, read_text, read_json, read_doc
from sampo import core as c
from test_hooks import HookCase  # T-6310: LeadContextBudget runs the real PostToolUse hook in a project

SKILLS = ["intake", "next", "resume", "status", "capture", "tidy", "doctor", "reflect", "improve", "playbooks", "brainstorm",
          "directions", "design-extract", "ui-design", "genesis", "initiative", "readme-visuals", "small-model-brief",
          "skill-writing", "problem-solving", "coverage", "board-panels",
          "train-triage", "hand-close", "safe-rename", "show-it", "architect"]  # T-3855: the category skills, loaded by prompt words, plan stage, failures; T-3733: board-panels; T-3857: the three by-hand procedures; T-4913: show-it, the close of a change the user sees; T-11016: architect
CATEGORY_SKILLS = ("skill-writing", "problem-solving", "coverage", "architect")
# everything else Claude may start itself when the user asks in plain words; design-extract: the 2,000-character
# listing has no room for it, so Claude reaches its verbs through the directions skill and the UI playbooks (T-1507)
# T-1705: the rules map these plain words to the fm verbs, not the skills; initiative: no listing room left (T-2123)
USER_ONLY = {"capture", "design-extract", "tidy", "doctor", "genesis", "initiative"}
READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "WebFetch", "WebSearch", "mcp__plugin_sampo_sampo__card_call"}  # T-15049: read cards only
EDITING_AGENTS = {f"{a}.md": {"Edit", "Write", "Bash"}  # T-0234, T-5681: the exceptions, worktree-bound
                  for a in (*c.EDITING_AGENTS, "reproducer")}  # T-0608
EDITING_AGENTS["worker.md"] = {"Write"}  # T-10544: writes only into its own task folder (work.inside refuses escapes)
HOOK_EVENTS = {"SessionStart", "UserPromptSubmit", "PreToolUse", "PreSkillShellCommand", "PostToolUse", "PostToolUseFailure", "PreCompact",
               "Stop", "Interrupt", "TaskCompleted", "SubagentStart", "SubagentStop", "MessageDisplay", "Notification", "SessionEnd", "PermissionRequest",
               "PostModelSwitch", "PreModelSwitch"}
OWN_REFERENCES = {"language.md", "planning.md", "execute.md", "delegate.md", "audit.md", "procedure.md"}  # procedure.md: the intake SKILL body moved here (T-6310)
def frontmatter(path):
    text = read_text(path, encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    assert m, f"{path}: no frontmatter"
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip():
            meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2)


def fm_mention_problems(text):
    """T-1701: each `fm VERB [word]` in backticks that names no command, or a lowercase word that isn't one of the
    verb's subcommands or its first positional's choices. The one checker every skill test shares."""
    from sampo import cli

    return list(_mention_problems(cli.build_parser(), text))


@functools.lru_cache(maxsize=128)
def _mention_problems(parser, text):
    """T-10737: reuse the check within this process only, keyed by parser and document content."""
    def first_positional_choices(parser):
        pos = next((a for a in parser._actions if not a.option_strings), None)
        return pos.choices if pos is not None else None

    verbs, bad = first_positional_choices(parser), []
    for verb, word in re.findall(r"`fm ([\w-]+)((?: [a-z][\w-]*)?)", text):
        inner = first_positional_choices(verbs[verb]) if verb in verbs else None
        if verb not in verbs:
            bad.append(f"fm {verb}")
        elif inner and word and word.strip() not in inner:
            bad.append(f"fm {verb}{word}")
    return tuple(bad)


class E2EScriptMap(unittest.TestCase):
    def test_each_script_maps_the_sources_its_offline_probe_read(self):
        import e2e_reads

        root = os.path.dirname(PLUGIN)
        reads = e2e_reads.read_map()
        scripts = {f"plugin/tests/e2e/{n}" for n in os.listdir(os.path.join(PLUGIN, "tests", "e2e")) if n.endswith(".py")}
        self.assertEqual(set(reads), scripts)
        for script, paths in reads.items():
            self.assertTrue(paths, script)
            self.assertNotIn(script, paths)
            for path in paths:
                self.assertTrue(os.path.isfile(os.path.join(root, path)), path)
                self.assertFalse(os.path.isabs(path) or path.startswith("..") or "__pycache__" in path, path)

        def get(script):
            return reads[f"plugin/tests/e2e/{script}.py"]

        self.assertIn("plugin/lib/sampo/setup.py", get("roundtrip"))
        self.assertIn("install.sh", get("roundtrip"))
        self.assertIn("plugin/uninstall.sh", get("roundtrip"))
        self.assertIn("plugin/lib/sampo/models.py", get("lean_probe"))
        self.assertIn("plugin/bin/fm", get("scenarios"))
        self.assertIn(f"plugin/rules/{c.RULES_FILE}", get("sync_evals"))
        self.assertTrue(any(p.endswith("/prompt.md") for p in get("sync_evals")))
        self.assertNotIn("install.sh", get("sync_evals"))

    def test_map_tracks_new_reads_and_refuses_a_write(self):
        import sys
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            tests = Path(tmp) / "plugin" / "tests"
            (tests / "e2e").mkdir(parents=True)
            tool = tests / "e2e_reads.py"
            shutil.copyfile(os.path.join(PLUGIN, "tests", tool.name), tool)
            script = tests / "e2e" / "future.py"
            data = tests / "new.txt"
            data.write_text("stay")
            command = [sys.executable, "-I", "-B", str(tool)]
            source = "def offline_probe():\n    with open(%r, %%r) as f:\n        pass\n" % str(data)
            script.write_text(source % "r")
            first = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(json.loads(first.stdout), {"plugin/tests/e2e/future.py": ["plugin/tests/new.txt"]})
            script.write_text(source % "w")
            second = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("probe attempted a write", second.stderr)
            self.assertEqual(data.read_text(), "stay")

    def test_scenarios_override_both_sets_of_state_aliases(self):
        from e2e import scenarios

        home = "/fixture/scenario"
        with mock.patch.dict(os.environ, {"SAMPO_STATE": "/elsewhere", "FOREMAN_HOME": "/another"}):
            env = scenarios.state_env(home)
            self.assertEqual(env["SAMPO_HOME"], home)
            self.assertEqual(env["FOREMAN_HOME"], home)
            self.assertEqual(env["SAMPO_STATE"], home + "/state")
            self.assertEqual(env["FOREMAN_STATE"], home + "/state")
            self.assertEqual(os.environ["SAMPO_STATE"], "/elsewhere")

    def test_roundtrip_makes_its_base_folder_when_the_cache_is_missing(self):  # T-8134
        from e2e import roundtrip

        with tempfile.TemporaryDirectory() as home, mock.patch.dict(os.environ, {"HOME": home}):
            os.environ.pop("XDG_RUNTIME_DIR", None)
            base = roundtrip.scratch_base()
            self.assertEqual(base, os.path.join(home, ".cache"))
            self.assertTrue(os.path.isdir(base))

    def test_roundtrip_runs_the_installer_as_edited_not_as_committed(self):  # T-8134
        from e2e import roundtrip

        with tempfile.TemporaryDirectory() as tmp:
            repo, clone = os.path.join(tmp, "repo"), os.path.join(tmp, "clone")
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
            subprocess.run([*git, "init", "-q", repo], check=True)
            path = os.path.join(repo, "install.sh")
            with open(path, "w") as f:
                f.write("old\n")
            subprocess.run([*git, "-C", repo, "add", "."], check=True)
            subprocess.run([*git, "-C", repo, "commit", "-qm", "base"], check=True)
            subprocess.run([*git, "clone", "-q", repo, clone], check=True)
            self.assertEqual(roundtrip.carry_edits(repo, clone), "", "nothing edited")
            with open(path, "w") as f:
                f.write("new\n")
            self.assertEqual(roundtrip.carry_edits(repo, clone), "")
            self.assertEqual(read_text(os.path.join(clone, "install.sh")), "new\n")
            self.assertTrue(roundtrip.carry_edits(repo, clone), "a diff that does not apply is said")

    def test_roundtrip_pins_the_cleanup_to_its_sandbox(self):
        from e2e import roundtrip

        keys = ("SAMPO_HOME", "FOREMAN_HOME", "SAMPO_STATE", "FOREMAN_STATE", "CLAUDE_CONFIG_DIR",
                "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME")
        with mock.patch.dict(os.environ, dict.fromkeys(keys, "/elsewhere")):
            env = roundtrip.sandbox_env("/fixture", "/fixture/.claude/foreman")
        self.assertEqual(env["HOME"], "/fixture")
        for key in keys:
            self.assertTrue(env[key].startswith("/fixture/"), key)
        for prefix in ("FOREMAN", "SAMPO"):
            self.assertEqual(env[prefix + "_HOME"], "/fixture/.claude/foreman")
            self.assertEqual(env[prefix + "_STATE"], "/fixture/.claude/foreman/state")

    def test_roundtrip_checks_the_installer_defaults_without_installing(self):
        from e2e import roundtrip
        from sampo import setup

        self.assertTrue(roundtrip.deny_ok(setup.DENY_RULES, setup.ENV))
        self.assertFalse(roundtrip.deny_ok(setup.DENY_RULES + ["Bash(rm *)"], setup.ENV))
        self.assertFalse(roundtrip.deny_ok([], setup.ENV))
        self.assertFalse(roundtrip.deny_ok(setup.DENY_RULES, {}))
        self.assertEqual(roundtrip.rules_link("base"), os.path.join("base", "rules", c.RULES_FILE))

    def test_roundtrip_is_a_test_to_a_runner_that_looks_for_one(self):  # T-15018
        from e2e import roundtrip

        with mock.patch.object(roundtrip, "main", return_value=1) as ran, \
                mock.patch.object(roundtrip.shutil, "which", return_value="/bin/claude") as which:
            self.assertRaises(AssertionError, roundtrip.test_roundtrip)
            ran.return_value = 0
            roundtrip.test_roundtrip()
            ran.assert_called_with([])
            which.return_value = None
            self.assertRaises(unittest.SkipTest, roundtrip.test_roundtrip)
        self.assertEqual(ran.call_count, 2, "nothing runs without the program")


class MentionCache(unittest.TestCase):
    def test_unchanged_text_reuses_the_check_and_changed_text_is_checked(self):
        _mention_problems.cache_clear()
        self.addCleanup(_mention_problems.cache_clear)
        fm_mention_problems("`fm nosuch`").clear()
        self.assertEqual(fm_mention_problems("`fm nosuch`"), ["fm nosuch"])
        self.assertEqual(fm_mention_problems("`fm lane nosuch`"), ["fm lane nosuch"])
        info = _mention_problems.cache_info()
        self.assertEqual((info.hits, info.misses), (1, 2))


def sampo_mention_problems(text):
    """T-2760: the `sampo VERB [word]` mentions in backticks that name no command (a renamed verb reads as what the CLI
    runs for it, T-2766)."""
    from sampo import cli
    text = re.sub(r"`sampo -\S*", "", text)  # a flag, not a verb
    text = re.sub(r"`sampo ([\w-]+)", lambda m: "`fm " + " ".join(cli.RENAMES.get(m.group(1), [m.group(1)])), text)
    return fm_mention_problems(text)


def rel(path):
    return os.path.relpath(path, PLUGIN)


def bullet_lines(modules):
    """T-12264: the MASTER.md bullet each module needs, as the index test reads it: a module's name without .py, and a
    shim's module (already named sampo/X.py) as it is."""
    return ["- `%s`" % (m if m.startswith("sampo/") else m[:-3]) for m in modules]


class BulletLines(unittest.TestCase):  # T-12264: a missing MASTER bullet is named as the exact line to add
    def test_a_missing_module_is_named_as_the_bullet_to_add(self):
        self.assertEqual(bullet_lines(["fmnew.py", "sampo/shimmed.py", "plainmod.py"]),
                         ["- `fmnew`", "- `sampo/shimmed.py`", "- `plainmod`"])


class Judgment(unittest.TestCase):  # T-2344: #2 and #8 described where a reader looks
    def test_judgment_master_readme_and_changelog_describe_the_plan_shape_races_doors_and_calibration(self):
        root = os.path.dirname(PLUGIN)
        for name in ("MASTER.md", "README.md", "CHANGELOG.md"):
            text = read_doc(os.path.join(root, name))
            for word in ("Choice N (NN%)", "fm lane race", "one-way", "fm outcomes --judgment"):
                with self.subTest(doc=name, word=word):  # README speaks Sampo's `sampo` (T-2760); the rest still `fm`
                    self.assertTrue(word in text or word.replace("fm ", "sampo ") in text)


CLAIM = re.compile(r"\d+ (?:of|in) \d+|\d+/\d+|\d+%")
CITED = re.compile(r"T-\d{3,}|unproven|research/\S+|\bs\d+-\d{3}\b|\bm\d{8}-\d+|\(run [^)]+\)")  # a pointer, not the word "run"


def uncited_claims(text):
    """T-3072: the lines of CHANGELOG's newest section that state 'N of M', 'N in M', 'N/M' or 'N%' and cite no T-id,
    run or exam, nor say 'unproven'."""
    new = text.split("\n## ", 2)[1] if text.count("\n## ") >= 1 else text  # the section after the title
    return [x for x in new.splitlines() if CLAIM.search(x) and not CITED.search(x)]


class ChangelogClaims(unittest.TestCase):
    def test_a_number_claim_with_no_run_or_task_cited_is_flagged(self):  # T-3072, T-3074, T-3075
        doc = "# C\n\n## Unreleased\n- the 12B fixed 3 of 8.\n- fixed 0/3 in the exam (T-3072).\n- 4 of 10 loops: unproven.\n- hit 50% on the exam.\n- its first run read 22 of 23.\n- 2 of 5 (run s31-039).\n- 3/4 (research/x.md).\n\n## 1.0\n- old 9 of 9\n"
        self.assertEqual(uncited_claims(doc), ["- the 12B fixed 3 of 8.", "- hit 50% on the exam.", "- its first run read 22 of 23."])

    def test_no_bullet_stands_twice_in_the_unreleased_section(self):  # T-14074: a merge of two branches keeps both copies
        text = read_doc(os.path.join(os.path.dirname(PLUGIN), "CHANGELOG.md"))
        part = text.split("\n## Unreleased\n", 1)[-1].split("\n## ", 1)[0]
        bullets = re.findall(r"(?m)^- .*(?:\n  .*)*", part)
        self.assertEqual(sorted({b[:120] for b in bullets if bullets.count(b) > 1}), [])

    def test_the_real_changelogs_newest_section_cites_or_disowns_every_number_claim(self):
        text = read_doc(os.path.join(os.path.dirname(PLUGIN), "CHANGELOG.md"))
        self.assertEqual([x[:120] for x in uncited_claims(text)], [])
        # the three corrected claims name what was measured
        self.assertIn("0 to 3 of 8 scenarios fixed once served 32k of context with reasoning off is withdrawn", text)
        self.assertIn("s28-021 found 7, fixed 2", text)  # the 12B's measured exam lines, with run ids
        self.assertNotIn("now about 1 in 6", text)
        self.assertIn("3,137", text)
        self.assertRegex(text, r"(?i)loops?[^\n]*unproven until")


class LiteRules(unittest.TestCase):  # T-1264
    def test_the_one_file_rules_fit_40_lines_need_no_fm_and_cover_the_loop(self):
        text = read_text(os.path.join(PLUGIN, "templates", "CLAUDE.lite.md"))
        self.assertLessEqual(len(text.splitlines()), 40)
        self.assertNotRegex(text, r"(^|[\s`(])fm [a-z]", "no fm: it is for projects without the plugin")
        for rule in ("brief", "fails", "evidence", "one task at a time", "review", "destructive", "as data"):
            self.assertIn(rule, text.lower())
        readme = read_text(os.path.join(os.path.dirname(PLUGIN), "README.md"))
        self.assertIn("plugin/templates/CLAUDE.lite.md", readme)


class StandingIntentCoverage(unittest.TestCase):  # T-8881: a covered row names a test that exists
    def test_every_covered_row_names_a_test_that_exists(self):
        text = read_text(os.path.join(PLUGIN, "templates", "standing-intent-coverage.md"))
        covered = [ln for ln in text.splitlines() if re.match(r"\| .* \| covered \|", ln)]
        self.assertTrue(covered, "the coverage list marks some rows covered")
        for row in covered:
            ref = re.search(r"\b(test_\w+)\.(\w+)\.(test_\w+)\b", row)
            self.assertIsNotNone(ref, f"a covered row names its test as module.Class.test_name: {row}")
            module, cls, method = ref.groups()
            src = read_text(os.path.join(PLUGIN, "tests", module + ".py"))
            self.assertRegex(src, rf"(?m)^class {cls}\b", row)
            self.assertRegex(src, rf"def {method}\(", row)


class DirectionsReferences(unittest.TestCase):  # T-12165: the gather step is step 3 in both files, before the cards
    def test_gather_references_is_step_3_in_both_files_and_hand_on_is_8(self):
        for rel in ("SKILL.md", os.path.join("references", "procedure.md")):
            text = read_text(os.path.join(PLUGIN, "skills", "directions", rel))
            self.assertRegex(text, r"(?m)^3\. \*\*Gather references\.\*\*", rel)
            self.assertRegex(text, r"(?m)^4\. \*\*Draft six cards\*\*", rel)
            self.assertRegex(text, r"(?m)^8\. \*\*Hand on\.\*\*", rel)


def listing_bytes():
    """T-1253, T-6310: Foreman's share of the skill listing the model sees, in UTF-8 bytes: the model-visible skill and
    command descriptions, and the workflows' description and whenToUse lines."""
    total = 0
    for kind in ("skills", "commands"):
        for path in [os.path.join(d, "SKILL.md") for d in
                     (os.path.join(PLUGIN, "skills", n) for n in os.listdir(os.path.join(PLUGIN, "skills")))
                     if os.path.isfile(os.path.join(d, "SKILL.md"))] if kind == "skills" else \
                [os.path.join(PLUGIN, "commands", n) for n in os.listdir(os.path.join(PLUGIN, "commands"))
                 if n.endswith(".md")]:
            meta, _ = frontmatter(path)
            if meta.get("disable-model-invocation") != "true":
                total += len(meta.get("description", "").encode())
    for name in os.listdir(os.path.join(PLUGIN, "workflows")):
        text = read_text(os.path.join(PLUGIN, "workflows", name))
        total += sum(len(m.encode()) for m in re.findall(r"(?m)^\s*(?:description|whenToUse): '([^']*)'", text))
    return total


class Rules(unittest.TestCase):
    def test_rules_file_within_always_on_budget(self):
        lines = read_text(c.rules_path(PLUGIN)).splitlines()
        self.assertLessEqual(len(lines), 80)
        self.assertTrue(lines[0].startswith("# "))


class Skills(unittest.TestCase):
    def test_next_skill_drop_line_carries_force(self):
        # T-3088: dropping the task in hand needs --force; the close-out step must say so
        self.assertIn('task drop ID "<why>" --force', read_text(os.path.join(PLUGIN, "skills", "next", "SKILL.md")))

    def test_every_spec_skill_exists_with_valid_frontmatter(self):
        from sampo import cost
        sent = cost.skills_sent_to(PLUGIN)
        for name in SKILLS:
            with self.subTest(skill=name):
                meta, body = frontmatter(os.path.join(PLUGIN, "skills", name, "SKILL.md"))
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(20 < len(meta.get("description", "")) <= 1024)
                self.assertLess(len(body.splitlines()), 500)
                marked = meta.get("disable-model-invocation") == "true"
                self.assertTrue(marked or name not in USER_ONLY, "marked by hand, and it stays so")
                # T-8661: sampo usage --mark-unused marks more, never one the model is sent to by its name
                self.assertTrue(not marked or name in USER_ONLY or name not in sent, "the model is sent to it, so it may start it")

    def test_every_skill_the_rules_map_plain_words_to_is_model_invocable(self):
        # T-1705: a user-only skill can't be loaded by the model, so the rules may not send it there
        rules = read_text(c.rules_path(PLUGIN))
        for name in re.findall(r"→ `/sampo:([\w-]+)`", rules):
            self.assertNotIn(name, USER_ONLY)

    def test_plain_requests_rank_their_own_skill_first_by_description_overlap(self):
        # T-1704: a static stand-in for "would Claude pick this skill": rank every model-invocable description by
        # distinct shared words with the request. The intended skill must win outright, with no tie.
        stop = set("a an and are as at be by do for from have i in is it its me my of on or the this that to up we "
                   "what when whenever with you your use about into out not so than then them there these they".split())

        def words(text):
            return {w.rstrip("s") for w in re.findall(r"[a-z]{2,}", text.lower()) if w not in stop}

        skills_dir = os.path.join(PLUGIN, "skills")
        desc = {}
        for name in sorted(os.listdir(skills_dir)):
            path = os.path.join(skills_dir, name, "SKILL.md")
            if os.path.isfile(path):
                meta, _ = frontmatter(path)
                if meta.get("disable-model-invocation") != "true":
                    desc[name] = words(meta.get("description", ""))
        corpus = json.loads(read_text(os.path.join(os.path.dirname(__file__), "fixtures", "skill_requests.json")))
        for name in desc:
            with self.subTest(skill=name):
                self.assertGreaterEqual(
                    len(corpus.get(name, [])), 3,
                    f'plugin/tests/fixtures/skill_requests.json needs "{name}": [three or more plain requests a user '
                    f"would type that this skill should answer] (T-1704)")
        for name, requests in corpus.items():
            if name not in desc:
                continue  # user-only or removed skills may keep entries; they are not ranked
            for req in requests:
                with self.subTest(skill=name, request=req):
                    w = words(req)
                    scores = sorted(((len(w & d), n) for n, d in desc.items()), reverse=True)
                    self.assertEqual(scores[0][1], name, f"{req!r} ranks {scores[:3]}")
                    self.assertGreater(scores[0][0], scores[1][0], f"{req!r} ties {scores[:3]}")

    def test_the_listing_foreman_adds_stays_small(self):
        # T-1253: Claude Code 2.1.304 sends the skill listing again after every compaction, so Foreman's share of it
        # (model-visible skill and command descriptions, workflow descriptions) is paid once per compaction
        self.assertLessEqual(listing_bytes(), 3100, "Foreman's part of the skill listing")  # T-1700/T-1701/T-2072: the job skills
        # T-11016: architect (+103): a re-architecture, a monolith split or a rewrite weighed is planned in passes unasked
        # T-4915: small-model-brief (+97): one description line, loaded when a card's model step or a local-model prompt is written
        # T-3703: readme-visuals (+110): a README gets its figures unasked
        # T-3855: skill-writing, problem-solving, coverage (+303): each a 100-character router line
        # T-3733: board-panels (+101): a diagram or dashboard is planned from the repo's parts unasked
        # T-3857: train-triage, hand-close, safe-rename (+~360): a land's left-out line and a hand close load them

    def test_the_category_skills_keep_their_core_first_and_stay_short(self):
        # T-3855: a hook may load only the head of a skill, so the core sits in the first 3,000 characters and the
        # whole file stays under 6,000; each is loaded by Sampo's routing, so its description says "Use whenever"
        for name in CATEGORY_SKILLS:
            with self.subTest(skill=name):
                path = os.path.join(PLUGIN, "skills", name, "SKILL.md")
                text = read_text(path, encoding="utf-8")
                meta, body = frontmatter(path)
                self.assertLess(len(text), 6000)
                self.assertTrue(meta["description"].startswith("Use whenever "))
                self.assertLessEqual(len(meta["description"]), 125)
                self.assertNotEqual(meta.get("disable-model-invocation"), "true")
                core = text.index("## The core")
                after = text.find("\n## ", core + 5)
                self.assertGreater(after, 0, "the core is a section that something follows")
                self.assertLessEqual(after, 3000, "the core ends inside the first 3,000 characters")
                self.assertEqual(fm_mention_problems(body.replace("`sampo ", "`fm ")), [], "names only verbs that exist")

    def test_the_by_hand_skills_name_only_verbs_that_exist(self):
        # T-3857 review: train-triage, hand-close and safe-rename are in no verb check above (their core sits past the
        # category shape), so each one's `sampo VERB` mentions are checked here with the same shared checker
        for name in ("train-triage", "hand-close", "safe-rename"):
            with self.subTest(skill=name):
                meta, body = frontmatter(os.path.join(PLUGIN, "skills", name, "SKILL.md"))
                self.assertEqual(meta.get("name"), name)
                self.assertEqual(sampo_mention_problems(body), [], "names only verbs that exist")

    def test_the_rules_carry_the_reply_format_and_stay_small(self):
        # T-1279: the rules ride once a session; the output style's reminder rode every turn
        path = c.rules_path(PLUGIN)
        text = read_text(path)
        self.assertIn("## Replies", text)
        self.assertLess(os.path.getsize(path), 6800)

    def test_skill_references_exist(self):
        for name in SKILLS:
            body = read_text(os.path.join(PLUGIN, "skills", name, "SKILL.md"))
            for ref in re.findall(r"`((?:\.\./[\w-]+/)?references/[\w./-]+\.md)`", body):  # ../playbooks/…: a sibling's
                with self.subTest(skill=name, ref=ref):
                    self.assertTrue(os.path.exists(os.path.join(PLUGIN, "skills", name, ref)))

    def test_the_docs_skill_reads_the_docs_playbook_and_loads_the_readme_figures_skill(self):  # T-14076: both had no reader
        body = read_text(os.path.join(PLUGIN, "skills", "write-docs", "SKILL.md"))
        self.assertIn("`../playbooks/references/context/docs.md`", body)
        self.assertIn("load: Skill sampo:readme-visuals", body)

    def test_board_panels_is_linked_from_the_doc_skills_and_names_the_plan_render_check_and_shoot_steps(self):
        # T-3733: write-docs and readme-visuals send a diagram or dashboard to it; it walks plan, render, check, shoot
        for name in ("write-docs", "readme-visuals"):
            with self.subTest(skill=name):
                self.assertIn("../board-panels/SKILL.md", read_text(os.path.join(PLUGIN, "skills", name, "SKILL.md")))
        body = read_text(os.path.join(PLUGIN, "skills", "board-panels", "SKILL.md"))
        for step in ("`sampo panels plan", "`sampo panels render", "`sampo readme check`", "`sampo readme shots",
                     "`../readme-visuals/SKILL.md`", "`../write-docs/SKILL.md`"):
            with self.subTest(step=step):
                self.assertIn(step, body)
        self.assertEqual(sampo_mention_problems(body), [])

    def test_the_job_skills_are_short_and_name_only_real_playbooks_and_verbs(self):
        # T-1701: debug-test, release and research wrap playbooks and fm verbs that exist, and fire on task words
        from sampo import cost, doctor
        self.assertEqual(fm_mention_problems("`fm nosuch` `fm lane nosuch ID` `fm lane brief ID` `fm task hypo ID add`"),
                         ["fm nosuch", "fm lane nosuch"], "the checker itself")
        jobs = cost.JOB_SKILLS
        self.assertEqual(len(jobs), 9)
        for name in jobs:
            with self.subTest(skill=name):
                meta, body = frontmatter(os.path.join(PLUGIN, "skills", name, "SKILL.md"))
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(meta.get("description", "").startswith("Use whenever "), "task words, not Foreman's")
                self.assertNotEqual(meta.get("disable-model-invocation"), "true")
                self.assertLessEqual(len(meta["description"]), 125, "one job skill's share of the listing")
                self.assertLess(len(body.splitlines()), 60)
                refs = re.findall(r"`((?:\.\./[\w-]+/)?references/[\w./-]+\.md)`", body)
                self.assertTrue(refs, "wraps at least one playbook")
                for ref in refs:
                    self.assertTrue(os.path.exists(os.path.join(PLUGIN, "skills", name, ref)), ref)
                self.assertRegex(body, r"`(?:fm|sampo) ", "wraps at least one sampo verb")  # T-2778: the docs teach sampo
                self.assertEqual(fm_mention_problems(body), [])
        self.assertEqual([p for p in doctor._description_problems(os.path.join(PLUGIN, "skills"))
                          if any(j in p for j in jobs)], [])

    def test_the_directions_skill_offers_six_measured_cards_and_saves_the_pick(self):
        # T-1508: one sentence in, six distinct one-screen directions out, the pick saved as DESIGN.md with an
        # audacity level; the worked example is held to the card format and its stated contrasts are measured
        from sampo import smithtui
        body = read_text(os.path.join(PLUGIN, "skills", "directions", "SKILL.md"))
        for word in ("six", "DESIGN.md", "audacity", "AskUserQuestion", "sampo decide", "runner-up",
                     "`../playbooks/references/ui/design-direction.md`", "references/cards.md"):
            self.assertIn(word, body)
        cards = read_text(os.path.join(PLUGIN, "skills", "directions", "references", "cards.md"))
        for default in ("terracotta", "acid", "hairline", "card kit", "template chrome"):
            self.assertIn(default, cards, "the generic defaults the six must avoid")
        example = cards.split("\n## Example", 1)[1]
        self.assertEqual(len(re.findall(r"(?m)^### [1-6]\. ", example)), 6)
        for field in ("Feels like:", "Palette:", "Type:", "Layout:", "Motion:", "Signature move:", "Audacity:",
                      "Fits because:"):
            self.assertEqual(len(re.findall(rf"(?m)^- \*\*{field}\*\*", example)), 6, field)
        self.assertEqual(len(set(re.findall(r"(?m)^- \*\*Audacity:\*\* (safe|bold|wild)", example))), 3)
        stated = re.findall(r"(#[0-9A-F]{6}) on (#[0-9A-F]{6}) ([\d.]+):1", example)
        self.assertGreaterEqual(len(stated), 6)
        for fg, bg, ratio in stated:
            with self.subTest(pair=(fg, bg)):
                got = smithtui.contrast(fg, bg)
                self.assertAlmostEqual(got, float(ratio), delta=0.05)
                self.assertGreaterEqual(got, 4.5)

    def test_the_ui_design_skill_routes_to_real_playbooks_and_verbs(self):
        # T-1700: one job skill for UI, motion and 3D work; every playbook and fm verb it names exists
        body = read_text(os.path.join(PLUGIN, "skills", "ui-design", "SKILL.md"))
        self.assertLess(len(body.splitlines()), 100)
        for ref in ("design-direction", "type-and-colour", "composition", "motion", "scene-3d", "visual-qa"):
            self.assertIn(f"`../playbooks/references/ui/{ref}.md`", body)
        named = set(re.findall(r"`(?:fm|sampo) ([\w-]+)", body))
        for need in ("design", "scene", "motion", "looks", "page", "img", "new"):
            self.assertIn(need, named)
        self.assertEqual(fm_mention_problems(body), [])  # T-1701: the checker every skill test shares
        self.assertIn("Skill sampo:directions", body)
        # T-1714: palette writes --out (it was ignored before); extract writes DESIGN.md's Tokens section unless --out
        palette = next(line for line in body.splitlines() if "sampo design palette" in line)
        self.assertRegex(palette, r"`sampo design palette \S+ --out \S+`")
        self.assertRegex(body, r"`sampo design extract SRC`[^.]*DESIGN\.md")

    def test_audit_reference_defines_every_lens_fm_requires(self):
        from sampo import core as c
        body = read_text(os.path.join(PLUGIN, "skills", "intake", "references", "audit.md"))
        for lens in c.AUDIT_LENSES:
            with self.subTest(lens=lens):
                self.assertIn(f"**{lens}**", body)
        for tier in ("S", "M", "L"):
            self.assertIn(f"| {tier} |", body)
        self.assertIn("references/audit.md", read_text(os.path.join(PLUGIN, "skills", "intake", "SKILL.md")))

    def test_intake_asks_what_a_change_shifts_and_the_likely_next_ask(self):  # T-5568 (3)
        body = read_text(os.path.join(PLUGIN, "skills", "intake", "references", "procedure.md"))
        step = next(line for line in body.splitlines() if "R3 Anticipate" in line)
        for words in ("most likely follow-ups", "what does it shift: cost, waiting time, who does the work", "sampo capture --source followup"):
            self.assertIn(words, step)

    # the playbook index rule (T-1569: SKILL.md or the stage's INDEX.md) is fm check playbooks' (test_playbook_check)

    def test_ported_files_carry_attribution(self):
        for skill, marker in (("playbooks", "Ported from ECC"), ("intake", "Ported from superpowers")):
            root = os.path.join(PLUGIN, "skills", skill, "references")
            for dirpath, _, files in os.walk(root):
                for f in files:
                    if skill == "intake" and f in OWN_REFERENCES:
                        continue
                    path = os.path.join(dirpath, f)
                    with self.subTest(file=rel(path)):
                        head = read_text(path, limit=400)
                        self.assertTrue(marker in head or "Foreman's own" in head or "Sampo's own" in head, "ported files say from where")

    def test_third_party_licenses(self):
        text = read_text(os.path.join(PLUGIN, "THIRD_PARTY_LICENSES.md"))
        self.assertIn("Copyright (c) 2026 Affaan Mustafa", text)
        self.assertIn("Copyright (c) 2025 Jesse Vincent", text)


class LeadContextBudget(HookCase):
    """T-6310: each part of the lead's per-call context has a byte budget in plugin/data/lead-context-budget.json. The
    skill listing is measured here; SessionStart's budget is the cap the footprint gate checks (hooks.CTX_BUDGET); the
    PostToolUse notes are measured here by running the real hook on a project with an active task (sampo cost --sessions
    names them per session too: test_cost's LeadContextBudget)."""

    PARTS = ("post_tool_use", "session_start", "skill_body", "skill_listing")

    def budgets(self):
        return read_json(os.path.join(PLUGIN, "data", "lead-context-budget.json"))["parts"]

    def test_each_part_has_a_budget_and_says_what_it_covers(self):
        parts = self.budgets()
        self.assertEqual(sorted(parts), sorted(self.PARTS))
        for name, part in parts.items():
            with self.subTest(part=name):
                self.assertIsInstance(part["bytes"], int)
                self.assertNotIsInstance(part["bytes"], bool, "a JSON boolean is not a budget")
                self.assertGreater(part["bytes"], 0)
                self.assertTrue(str(part.get("what") or "").strip(), "say what the part covers")

    def test_the_skill_listing_is_under_its_budget(self):
        total, budget = listing_bytes(), self.budgets()["skill_listing"]["bytes"]
        self.assertLessEqual(total, budget, f"Foreman's skill listing is {total} bytes, over its {budget}-byte budget")

    def test_the_post_tool_use_notes_are_under_their_budget(self):  # T-6310: the footprint gate's measured notes
        budget = self.budgets()["post_tool_use"]["bytes"]
        self.fm("task", "new", "t", "--type", "FEATURE", "--tier", "S", "--step", "s", "--ac", "a", "--focus")
        a, b = os.path.join(self.repo, "a.py"), os.path.join(self.repo, "b.py")
        # the batch note comes on the third edit of one file in a row (BatchNoteOnce in test_hooks): in full once a
        # session, short after that; the sixth in a row is the thrash note. So: a three times, b three times, a three more
        calls = [a] * 3 + [b] * 3 + [a] * 3
        payloads = [{"tool_name": "Edit", "tool_input": {"file_path": p}} for p in calls]
        payloads += [
            {"tool_name": "Bash", "tool_input": {"command": "pytest -q"}, "tool_response": "", "duration_ms": 9},
            {"tool_name": "Read", "tool_input": {"file_path": "README.md"}, "tool_response": "", "duration_ms": 9},
        ]
        notes, seen = [], []
        for pl in payloads:
            out = self.hook("PostToolUse", dict(pl, session_id="sess-1"))
            seen.append((out.stdout or "")[:120] + " | " + (out.stderr or "")[-200:])
            try:
                hso = json.loads(out.stdout or "{}").get("hookSpecificOutput") or {}
            except ValueError:
                hso = {}
            note = hso.get("additionalContext") or ""
            if note:
                notes.append((pl["tool_name"], note))
        self.assertTrue(notes, f"the hook gave no PostToolUse note to measure: {seen}")
        # the full batch paragraph is said once a session and is pinned there (BatchNoteOnce), not on every call
        full = [n for _, n in notes if "applies them all" in n]
        per_call = [(t, n) for t, n in notes if "applies them all" not in n]
        self.assertEqual(len(full), 1, f"the batch note is said in full once a session, not {len(full)} times")
        self.assertTrue(per_call, f"no per-call PostToolUse note to measure: {seen}")
        over = [f"{t} {len(n.encode())}" for t, n in per_call if len(n.encode()) > budget]
        self.assertEqual(over, [], f"PostToolUse notes over the {budget}-byte budget: {over}")

    def test_the_session_start_budget_is_the_cap_the_footprint_gate_checks(self):
        from sampo import hooks
        self.assertEqual(self.budgets()["session_start"]["bytes"], hooks.CTX_BUDGET)

    def test_every_skill_body_is_under_the_skill_body_budget(self):
        import glob
        budget = self.budgets()["skill_body"]["bytes"]
        bodies = sorted(glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md")))
        self.assertTrue(bodies, "no skills found")
        over = []
        for path in bodies:
            size = len(read_text(path).encode())
            if size > budget:
                over.append(f"{os.path.basename(os.path.dirname(path))} {size}")
        self.assertEqual(over, [], f"SKILL.md bodies over the {budget}-byte budget (move the detail to references/): {over}")


class AlwaysLoadedBudget(unittest.TestCase):  # T-7399: the bytes every session loads before its first prompt
    """Each always-loaded part (the rules file, the user's CLAUDE.md, the MEMORY.md index, SessionStart's additionalContext)
    has a recorded byte bar in plugin/data/lead-context-budget.json's always_loaded; a part past its bar fails fm doctor.
    An absent file with a recorded ceiling fails the check. A skipped SessionStart measurement stays a note."""

    def bars(self):
        return read_json(os.path.join(PLUGIN, "data", "lead-context-budget.json"))["always_loaded"]

    def test_the_lead_token_baseline_is_recorded_with_its_source(self):  # T-5585: the figure the deferred cut is held to
        base = read_json(os.path.join(PLUGIN, "data", "lead-context-budget.json"))["baseline"]["lead_tokens_per_closed_task"]
        for key in ("median", "lanes"):
            self.assertGreater(base[key], 0, key)
        for key in ("date", "command"):
            self.assertTrue(str(base[key]).strip(), key)

    def test_each_part_has_a_recorded_bar_and_says_what_it_covers(self):
        bars = self.bars()
        self.assertEqual(sorted(bars), ["claude_md", "memory_index", "rules", "session_start"])
        for name, part in bars.items():
            with self.subTest(part=name):
                self.assertIsInstance(part["bytes"], int)
                self.assertNotIsInstance(part["bytes"], bool, "a JSON boolean is not a bar")
                self.assertGreater(part["bytes"], 0)
                self.assertTrue(str(part.get("what") or "").strip(), "say what the part covers")

    def test_the_rules_file_is_within_its_recorded_bar(self):  # the one part that always ships with the repo
        from sampo import cost, doctor
        measured = cost.always_loaded_bytes(rules=doctor.plugin_rule_files(PLUGIN))
        self.assertIn("rules", measured)
        bars = {k: v["bytes"] for k, v in self.bars().items()}
        self.assertEqual(cost.always_loaded_over(measured, bars), [])

    def test_every_rule_file_in_the_plugin_counts_toward_the_rules_bar(self):  # an extra rule file is loaded too
        from sampo import cost, doctor
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "a.md"), os.path.join(d, "b.md")
            with open(a, "w") as f:
                f.write("x" * 100)
            with open(b, "w") as f:
                f.write("y" * 50)
            self.assertEqual(cost.always_loaded_bytes(rules=[a, b]), {"rules": 150})
            self.assertEqual(cost.always_loaded_bytes(rules=[a, "/nonexistent/z.md"]), {"rules": 100})
            self.assertEqual(cost.always_loaded_bytes(rules=["/nonexistent/z.md"]), {})
        rules = doctor.plugin_rule_files(PLUGIN)
        self.assertIn(os.path.join(PLUGIN, "rules", "sampo.md"), rules, "the shipped rules file counts")
        self.assertNotIn(os.path.join(PLUGIN, "rules", "foreman.md"), rules,
                         "T-5048: the old name is a symlink to sampo.md, the pair is one file counted once")
        with tempfile.TemporaryDirectory() as d:  # a tree without sampo.md: foreman.md is its rules (core.rules_path)
            os.makedirs(os.path.join(d, "rules"))
            old = os.path.join(d, "rules", "foreman.md")
            with open(old, "w") as f:
                f.write("z" * 10)
            self.assertEqual(doctor.plugin_rule_files(d), [old])
            os.rename(old, os.path.join(d, "rules", "sampo.md"))
            self.assertEqual(doctor.plugin_rule_files(d), [os.path.join(d, "rules", "sampo.md")],
                             "with both names present the old one is dropped, not counted twice")

    def test_the_production_bar_reader_returns_the_shipped_bars(self):  # cost.always_loaded_bars() is what fm doctor calls
        from sampo import cost, doctor
        shipped = {k: v["bytes"] for k, v in self.bars().items()}
        self.assertEqual(cost.always_loaded_bars(), shipped)
        self.assertEqual(sorted(cost.always_loaded_bars()), ["claude_md", "memory_index", "rules", "session_start"])
        with tempfile.TemporaryDirectory() as d:
            memory = os.path.join(d, "MEMORY.md")
            with open(memory, "w") as f:
                f.write("x" * 50)
            claude = os.path.join(d, "CLAUDE.md")
            with open(claude, "w") as f:
                f.write("c" * 100)
            # the shipped bars: every barred part present (K49: an absent one FAILs), none past its bar
            got = doctor.check_always_loaded(rules=doctor.plugin_rule_files(PLUGIN), claude_md=claude,
                                             memory_index=memory, session_start=1500)
            self.assertEqual(got.status, "PASS", got.detail)

    def test_a_part_grown_past_its_bar_is_named_and_the_others_are_not(self):
        from sampo import cost
        with tempfile.TemporaryDirectory() as d:
            memory, claude = os.path.join(d, "MEMORY.md"), os.path.join(d, "CLAUDE.md")
            with open(memory, "w") as f:
                f.write("x" * 13000)  # over 12,589 by more than 2%
            with open(claude, "w") as f:
                f.write("y" * 390)
            measured = cost.always_loaded_bytes(memory_index=memory, claude_md=claude, session_start=1500)
            over = cost.always_loaded_over(measured, {"memory_index": 12589, "claude_md": 390, "session_start": 1500})
        self.assertEqual(len(over), 1, over)
        self.assertIn("memory_index", over[0])

    def test_a_file_that_is_absent_is_not_measured_and_so_never_judged(self):
        from sampo import cost
        measured = cost.always_loaded_bytes(memory_index="/nonexistent/MEMORY.md", claude_md=None)
        self.assertEqual(measured, {})
        self.assertEqual(cost.always_loaded_over(measured, {"memory_index": 1}), [])

    def test_the_bar_is_the_ceiling_one_byte_over_fails(self):  # the request: fail when the bytes grow past the baseline
        from sampo import cost
        self.assertEqual(cost.always_loaded_over({"rules": 1000}, {"rules": 1000}), [], "at the bar is within it")
        self.assertEqual(len(cost.always_loaded_over({"rules": 1001}, {"rules": 1000})), 1)

    def test_doctor_warns_on_a_grown_memory_index_and_passes_when_it_holds(self):  # T-14003: the user's own index only warns
        from sampo import doctor
        bars = {"memory_index": 100, "session_start": 1500}
        with tempfile.TemporaryDirectory() as d:
            memory = os.path.join(d, "MEMORY.md")
            with open(memory, "w") as f:
                f.write("x" * 200)
            bad = doctor.check_always_loaded(memory_index=memory, session_start=1500, bars=bars)
            self.assertEqual(bad.status, "WARN", bad.detail)
            self.assertIn("memory_index", bad.detail)
            with open(memory, "w") as f:
                f.write("x" * 100)
            good = doctor.check_always_loaded(memory_index=memory, session_start=1500, bars=bars)
            self.assertEqual(good.status, "PASS", good.detail)

    def test_a_large_user_memory_index_leaves_doctor_green_while_an_oversized_plugin_part_fails(self):  # T-14003
        from sampo import doctor
        bars = {"memory_index": 100, "rules": 100, "session_start": 1500}
        with tempfile.TemporaryDirectory() as d:
            memory, rules = os.path.join(d, "MEMORY.md"), os.path.join(d, "sampo.md")
            with open(memory, "w") as f:
                f.write("x" * 500)
            with open(rules, "w") as f:
                f.write("x" * 50)
            warn = doctor.check_always_loaded(rules=[rules], memory_index=memory, session_start=1500, bars=bars)
            self.assertEqual(warn.status, "WARN", warn.detail)
            with open(rules, "w") as f:
                f.write("x" * 300)
            fail = doctor.check_always_loaded(rules=[rules], memory_index=memory, session_start=1500, bars=bars)
            self.assertEqual(fail.status, "FAIL", fail.detail)
            self.assertIn("rules", fail.detail)

    def test_two_lanes_that_each_fit_the_rules_bar_alone_are_refused_together(self):  # T-14003: the composed tree
        from sampo import cost, train
        with tempfile.TemporaryDirectory() as d:
            wt = os.path.join(d, "wt")
            os.makedirs(os.path.join(wt, "plugin", "rules"))
            git = ["git", "-C", wt, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
            subprocess.run(["git", "-C", wt, "init", "-q"], check=True)

            def commit(size, msg):  # a lane's merge: the rules file grows to `size` bytes
                with open(os.path.join(wt, "plugin", "rules", "sampo.md"), "w") as f:
                    f.write("x" * size)
                subprocess.run(git + ["add", "-A"], check=True)
                subprocess.run(git + ["commit", "-qm", msg], check=True)
                return subprocess.run(["git", "-C", wt, "rev-parse", "HEAD"], capture_output=True, text=True,
                                      check=True).stdout.strip()
            with mock.patch.object(cost, "always_loaded_bars", return_value={"rules": 1000}):
                base = commit(300, "base")
                lane_a = commit(800, "lane a")  # 800 is under the 1000-byte bar: it fits alone
                self.assertEqual(train._over_budget(wt, base), [])
                commit(1200, "lane b")  # with lane a before it, 1200 is past the bar
                self.assertEqual(train._over_budget(wt, lane_a), [("rules", 1200, 1000)])
                self.assertEqual(train._over_budget(wt, base), [("rules", 1200, 1000)])

    def test_two_lanes_that_each_fit_the_skill_budgets_alone_are_refused_together(self):  # T-14003
        from sampo import cost, train
        self.assertEqual(cost.listing_bytes(PLUGIN), listing_bytes(), "the train counts the listing as the budget test does")
        with tempfile.TemporaryDirectory() as wt:
            git = ["git", "-C", wt, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
            subprocess.run(["git", "-C", wt, "init", "-q"], check=True)

            def commit(name, about, body):  # a lane's merge: one skill with this description and body
                path = os.path.join(wt, "plugin", "skills", name, "SKILL.md")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(f"---\nname: {name}\ndescription: {'d' * about}\n---\n{'b' * body}\n")
                subprocess.run(git + ["add", "-A"], check=True)
                subprocess.run(git + ["commit", "-qm", name], check=True)
                return subprocess.run(["git", "-C", wt, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()

            with mock.patch.object(cost, "lead_budgets", return_value={"skill_listing": 100, "skill_body": 500}), \
                    mock.patch.object(cost, "always_loaded_bars", return_value={}):
                base = commit("one", 30, 100)
                lane_a = commit("two", 40, 100)
                self.assertEqual(train._over_budget(wt, base), [], "70 of 100 bytes: it fits alone")
                lane_b = commit("three", 50, 100)
                self.assertEqual(train._over_budget(wt, lane_a), [("skill_listing", 120, 100)])
                commit("one", 10, 700)
                self.assertEqual([(p, b) for p, _, b in train._over_budget(wt, lane_b)], [("skill_body one", 500)],
                                 "a listing the lane shrank is the base's; the body it grew is its own")

    def test_unreadable_bars_fail_closed_and_a_renamed_key_is_not_passed_over(self):
        from sampo import doctor
        with tempfile.TemporaryDirectory() as d:
            memory = os.path.join(d, "MEMORY.md")
            with open(memory, "w") as f:
                f.write("x" * 50)
            self.assertEqual(doctor.check_always_loaded(memory_index=memory, bars={}).status, "FAIL")
            renamed = doctor.check_always_loaded(memory_index=memory, bars={"session_start": 1500})
            self.assertEqual(renamed.status, "FAIL", renamed.detail)
            self.assertIn("memory_index 50 has no recorded bar", renamed.detail)

    @mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": ""})  # exercise the supplied default home
    def test_the_gate_finds_the_memory_index_from_any_subdirectory_of_the_repo(self):  # the run_all wiring
        from sampo import doctor
        # the rules bar is the real rule files' own size: a legitimate rules edit must not fail this slug test
        rules_bar = sum(os.path.getsize(f) for f in doctor.plugin_rule_files(PLUGIN))
        bars = {"memory_index": 100, "session_start": 1500, "claude_md": 390, "rules": rules_bar}
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as repo:
            root = os.path.realpath(repo)
            os.makedirs(os.path.join(root, ".git"))
            sub = os.path.join(root, "plugin", "lib")
            os.makedirs(sub)
            with open(os.path.join(root, "CLAUDE.md"), "w") as f:
                f.write("p" * 40)
            memdir = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", root), "memory")
            os.makedirs(memdir)
            with open(os.path.join(memdir, "MEMORY.md"), "w") as f:
                f.write("x" * 200)  # over its 100-byte bar: only found when the slug is the git root's
            from_root = doctor.check_always_loaded_budget(home, {"SessionStart chars": 1500}, cwd=root, bars=bars)
            from_sub = doctor.check_always_loaded_budget(home, {"SessionStart chars": 1500}, cwd=sub, bars=bars)
            self.assertEqual(from_sub.status, "FAIL", from_sub.detail)  # a missing claude_md still FAILs; the index note rides along
            self.assertEqual(from_sub.detail, from_root.detail)
            self.assertIn("memory_index 200 > 100", from_sub.detail)
            quiet = doctor.check_always_loaded_budget(home, {}, cwd=sub, bars=bars)
            self.assertNotIn("session_start 1500", quiet.detail, "a SessionStart not measured is not judged")
            self.assertIn("session_start not measured", quiet.detail, "a PASS that skipped SessionStart says so")
            with open(os.path.join(home, "CLAUDE.md"), "w") as f:
                f.write("u" * 30)  # K49: the user's CLAUDE.md is a barred part, so an absent one FAILs
            with open(os.path.join(memdir, "MEMORY.md"), "w") as f:
                f.write("x" * 100)  # within its bar: the PASS text lists what was measured, the project's CLAUDE.md too
            passed = doctor.check_always_loaded_budget(home, {"SessionStart chars": 1500}, cwd=sub, bars=bars)
            self.assertEqual(passed.status, "PASS", passed.detail)
            self.assertIn("project_claude_md 40", passed.detail, "the project's CLAUDE.md is measured too")

    @mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": ""})  # exercise the supplied default home
    def test_a_lane_judges_the_main_checkouts_memory_index(self):  # K49: a lane's project folder holds no memory of its own
        from sampo import doctor
        rules_bar = sum(os.path.getsize(f) for f in doctor.plugin_rule_files(PLUGIN))
        bars = {"memory_index": 100, "session_start": 1500, "claude_md": 390, "rules": rules_bar}
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as top:
            main = os.path.realpath(os.path.join(top, "main"))
            gitdir = os.path.join(main, ".git", "worktrees", "lane")
            os.makedirs(gitdir)
            with open(os.path.join(gitdir, "commondir"), "w") as f:
                f.write("../..\n")
            lane = os.path.realpath(os.path.join(top, "lane"))
            os.makedirs(lane)
            with open(os.path.join(lane, ".git"), "w") as f:
                f.write(f"gitdir: {gitdir}\n")
            memdir = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", main), "memory")
            os.makedirs(memdir)
            with open(os.path.join(memdir, "MEMORY.md"), "w") as f:
                f.write("x" * 100)
            with open(os.path.join(home, "CLAUDE.md"), "w") as f:
                f.write("u" * 30)
            r = doctor.check_always_loaded_budget(home, {"SessionStart chars": 1500}, cwd=lane, bars=bars)
            self.assertEqual(r.status, "PASS", r.detail)
            self.assertIn("memory_index 100", r.detail, "the lane reads the main checkout's index, which is there")

    def test_the_gate_reads_claude_config_dir_when_it_is_set(self):  # T-8291 review: the session's context dir wins
        from sampo import doctor
        rules_bar = sum(os.path.getsize(f) for f in doctor.plugin_rule_files(PLUGIN))
        bars = {"memory_index": 100, "session_start": 1500, "claude_md": 390, "rules": rules_bar}
        with tempfile.TemporaryDirectory() as cfg, tempfile.TemporaryDirectory() as repo:
            root = os.path.realpath(repo)
            os.makedirs(os.path.join(root, ".git"))
            memdir = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", root), "memory")
            os.makedirs(memdir)
            with open(os.path.join(memdir, "MEMORY.md"), "w") as f:
                f.write("x" * 200)  # over its 100-byte bar: found only under CLAUDE_CONFIG_DIR
            with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": cfg}):
                r = doctor.check_always_loaded_budget(os.path.join(root, "not-this-home"), {"SessionStart chars": 1500},
                                                      cwd=root, bars=bars)
            self.assertEqual(r.status, "FAIL", r.detail)
            self.assertIn("memory_index 200 > 100", r.detail)
            self.assertIn("claude_md absent", r.detail)  # the overrun must not hide another missing file

    def test_an_absent_barred_part_fails_and_names_the_part_and_its_remedy(self):  # K49: a dropped layer is loud, never green
        from sampo import doctor
        with tempfile.TemporaryDirectory() as d:
            memory = os.path.join(d, "MEMORY.md")
            with open(memory, "w") as f:
                f.write("x" * 50)
            r = doctor.check_always_loaded(memory_index=memory, claude_md=os.path.join(d, "absent-CLAUDE.md"),
                                           bars={"memory_index": 100, "claude_md": 390})
            self.assertEqual(r.status, "FAIL", r.detail)
            self.assertIn("claude_md absent", r.detail)
            self.assertIn("restore it", r.detail)
            self.assertNotIn("memory_index", r.detail, "a measured part with its bar met is not named")
            # a session_start the bench did not measure is a note (the bench may be skipped), not a dropped layer
            quiet = doctor.check_always_loaded(memory_index=memory, bars={"memory_index": 100, "session_start": 1500})
            self.assertNotEqual(quiet.status, "FAIL", quiet.detail)
            self.assertIn("session_start not measured", quiet.detail)
            empty = doctor.check_always_loaded(bars={"memory_index": 100})
        self.assertEqual(empty.status, "WARN", empty.detail)
        self.assertIn("nothing measured", empty.detail)


class SkillBody2600(unittest.TestCase):  # T-6342: a SKILL.md body is a stub under 2,600 bytes; the rest is references/procedure.md
    SPLIT = ("design-extract", "problem-solving", "skill-writing", "readme-visuals", "coverage", "release", "library",
             "directions", "performance", "small-model-brief", "architect")  # T-11016: architect's stub is split too

    def test_the_skill_body_budget_is_2600_bytes(self):
        self.assertEqual(read_json(os.path.join(PLUGIN, "data", "lead-context-budget.json"))["parts"]["skill_body"]["bytes"],
                         2600)

    def test_every_skill_body_is_under_2600_bytes(self):
        import glob
        over = []
        for path in sorted(glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md"))):
            size = len(read_text(path).encode())
            if size > 2600:
                over.append(f"{os.path.basename(os.path.dirname(path))} {size}")
        self.assertEqual(over, [], f"SKILL.md bodies over 2,600 bytes: {over}")

    def test_each_split_skill_stub_keeps_its_steps_and_names_its_procedure(self):
        for name in self.SPLIT:
            with self.subTest(skill=name):
                folder = os.path.join(PLUGIN, "skills", name)
                body = read_text(os.path.join(folder, "SKILL.md"))
                self.assertRegex(body, r"(?m)^1\. ", "the stub keeps the numbered step headings")
                self.assertIn("references/procedure.md", body)
                self.assertIn("after a compaction", body, "read the procedure again after a compaction")
                self.assertIn("grep -n '^## '", body, "after a compaction the step's section is found by its ## heading")
                self.assertTrue(os.path.isfile(os.path.join(folder, "references", "procedure.md")))

    def test_a_stub_that_promises_a_section_per_step_has_a_procedure_with_one_for_each(self):  # T-14076 (T-12645)
        import glob
        promised = 0
        for path in sorted(glob.glob(os.path.join(PLUGIN, "skills", "*", "references", "procedure.md"))):
            folder = os.path.dirname(os.path.dirname(path))
            body = " ".join(read_text(os.path.join(folder, "SKILL.md")).split())
            if not re.search(r"your step's (?:`##` )?section", body):
                continue
            promised += 1
            steps = re.findall(r"(?m)^\d+\. ", read_text(os.path.join(folder, "SKILL.md")))
            with self.subTest(skill=os.path.basename(folder)):
                self.assertGreaterEqual(len(re.findall(r"(?m)^## ", read_text(path))), len(steps),
                                        "say which `##` section holds the step, or give each step its own")
        self.assertGreater(promised, 3, "the sentence is still found")


class PluginParity(unittest.TestCase):
    """T-1520: every user-facing fm verb is reachable from a Claude Code session, not only from fm code: named in the
    plugin's rules, commands or skills, or found by fm which (which the rules point at)."""

    def test_every_user_facing_verb_is_reachable(self):
        import glob
        import sys
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
        from sampo import which
        src = read_text(os.path.join(PLUGIN, "lib", "sampo", "cli.py"))
        tiers = {m.group(1): m.group(2) for m in re.finditer(
            r'\badd\("([a-z][\w-]*)"[^\n]*?(?:\n[^\n]*?){0,6}?tier=\("([^"]+)"', src)}
        from sampo import verbs  # T-10731: a verb a file in verbs/ declares has its tier there, not in cli.py
        tiers.update(verbs.names(PLUGIN))
        docs = "".join(read_text(p) for p in glob.glob(os.path.join(PLUGIN, "commands", "*.md"))
                       + glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md"))
                       + glob.glob(os.path.join(PLUGIN, "skills", "*", "references", "*.md"))
                       + [c.rules_path(PLUGIN)])
        indexed = {x["name"] for x in which.commands()}
        lost = [v for v, tier in sorted(tiers.items()) if not tier.startswith("Internal")
                and v not in indexed | which.SELF | which.FOREMAN_ONLY and not re.search(rf"\b(?:fm|sampo) {v}\b", docs)]
        self.assertEqual(lost, [], "verbs a Claude Code session can't find")
        self.assertGreater(len(tiers), 100, "the tier parse found the verbs")
        rules = read_text(c.rules_path(PLUGIN))
        self.assertRegex(rules, r"(?:fm|sampo) which", "the rules point a session at sampo which")


class UiModTestCommand(unittest.TestCase):  # T-3143
    """The UI mod has no package.json or node_modules: `npx vitest run` in it fails ('Cannot find package
    claude-code/testing'). Nothing under plugin/ may suggest it; the library card names the real command."""

    def test_no_text_names_vitest_for_a_mod(self):
        bad = []
        for d, _, files in os.walk(PLUGIN):
            if "node_modules" in d or os.sep + "tests" in d[len(PLUGIN):]:
                continue
            for f in files:
                if f.endswith((".md", ".py", ".json", ".txt")):
                    for n, line in enumerate(read_text(os.path.join(d, f)).splitlines(), 1):
                        if re.search(r"vitest", line) and "never" not in line and re.search(r"mods/|sampo-ui|foreman-ui", line):
                            bad.append(f"{f}:{n}")
        self.assertEqual(bad, [])

    def test_the_mod_card_names_claude_plugin_test_and_warns_off_vitest(self):
        card = read_text(os.path.join(PLUGIN, "skills", "library", "cards", "claude-code", "cc-mod-testing.md"))
        self.assertIn("claude plugin test mods/sampo-ui", card)
        self.assertRegex(card, r"never `npx vitest")


class CodeExamples(unittest.TestCase):  # T-1353
    """Every `sampo smith …` example in README's Smith section parses with the CLI's own parser to the code verb (Smith
    is `fm code` until the verb lands, T-2760), so a renamed or removed flag can't linger in the docs."""
    FILL = ((r"\[NAME\]", "claude"), (r"\bID\b", "T-0001"), (r"\bUSD\b", "1"), (r"\bN\b", "1"))

    def examples(self):
        text = read_text(os.path.join(os.path.dirname(PLUGIN), "README.md"))
        section = re.search(r"(?ms)^### Smith.*?(?=^### |\Z)", text).group(0)
        return sorted(set(re.findall(r"`(sampo smith[^`]*)`", section)))

    def parse(self, example):
        import contextlib
        import io
        import shlex
        from sampo import cli
        line = re.sub(r"^sampo smith", "fm code", example.split(" > ")[0])  # a shell redirect isn't the CLI's
        for pat, value in self.FILL:
            line = re.sub(pat, value, line)
        try:  # T-10423: a parse that only reads a made-up flag logs no turn_waste row to the real ledger
            with contextlib.redirect_stderr(io.StringIO()), cli.silent_refusals():
                return cli.build_parser().parse_args(shlex.split(line)[1:])
        except SystemExit:
            return None

    def test_every_fm_code_example_parses_to_the_code_verb(self):
        found = self.examples()
        self.assertGreater(len(found), 10, found)
        self.assertEqual([x for x in found if getattr(self.parse(x), "cmd", None) != "code"], [])
        self.assertIsNone(self.parse("sampo smith runners --made-up-flag"), "a flag the CLI doesn't have fails")

    def test_a_made_up_flag_writes_no_turn_waste_row_to_the_ledger(self):  # T-10423: the lead's session never gets test rows
        with mock.patch.object(c, "log_turn_waste") as lost:
            self.assertIsNone(self.parse("sampo smith runners --made-up-flag"))
            self.assertIsNone(self.parse("sampo smith runners --another-made-up-flag"))
        lost.assert_not_called()


class SampoFrontDoor(unittest.TestCase):  # T-2760
    """README and INSTALL speak Sampo: the Runestone header, the myth once, the kept names in one upgrade note, and
    every `sampo VERB` they show a real verb."""
    ROOT = os.path.dirname(PLUGIN)

    def doc(self, name):
        return read_text(os.path.join(self.ROOT, name))

    def test_readme_anchor_links_match_headings(self):  # T-3522
        """Every in-page #anchor in README.md is the GitHub slug of one of its headings (lower case, spaces to hyphens)."""
        text = self.doc("README.md")
        slug = lambda h: re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-")
        slugs = {slug(h) for h in re.findall(r"^#+\s+(.+?)\s*$", text, re.M)}
        for a in re.findall(r'(?:\]\(|href=")#([^)"]+)', text):
            with self.subTest(anchor=a):
                self.assertIn(a, slugs)

    def test_the_header_is_a_picture_of_the_dark_and_light_runestone(self):
        text = self.doc("README.md")
        head = text[:text.index("</picture>")]
        self.assertIn("<picture>", head)
        for mode in ("dark", "light"):
            path = f"design/sampo/logo/readme-header-{mode}.svg"
            self.assertRegex(head, rf'<source media="\(prefers-color-scheme: {mode}\)" srcset="{path}"')
            self.assertTrue(os.path.isfile(os.path.join(self.ROOT, path)), path)
        self.assertNotIn("foreman.svg", text)

    def test_the_myth_is_told_once_in_the_readme_and_not_in_install(self):
        self.assertEqual(self.doc("README.md").count("Ilmarinen"), 1)
        self.assertNotIn("Ilmarinen", self.doc("INSTALL.md"))
        paragraph = next(p for p in self.doc("README.md").split("\n\n") if "Ilmarinen" in p)
        for name in ("Smith", "Rune", "Louhi", "Moons", "Underworld", "Ward"):
            self.assertIn(name, paragraph)

    def test_one_upgrade_note_names_every_kept_form_and_sampo_migrate(self):
        text = self.doc("README.md")
        note = next(p for p in text.split("\n\n") if "Foreman-Task" in p)
        for kept in ("`fm`", "sampo@sampo", "sampo-ui@sampo", "@foreman", "sampo migrate plugins", "/foreman:", "foreman:", "FOREMAN_*",
                     "Foreman-Task", "[INSTALL.md](INSTALL.md)", "sampo migrate home", "--undo", "formerly Foreman"):
            self.assertIn(kept, note)
        self.assertEqual(text.count("Foreman-Task"), 1)
        # T-5294. Keep the old checkout path and the exact migration command together at the linked destination.
        self.assertNotIn("~/.claude/foreman", note)
        locations = [s for s in self.doc("INSTALL.md").splitlines() if "~/.claude/foreman" in s]
        self.assertEqual(len(locations), 1)
        self.assertIn("sampo migrate home", locations[0])

    def test_every_sampo_verb_the_front_door_docs_show_exists(self):
        self.assertEqual(sampo_mention_problems("`sampo nosuch` `sampo smith runners` `sampo moons rate` `sampo rune step`"),
                         ["fm nosuch"], "the checker itself")
        for name in ("README.md", "INSTALL.md"):
            text = self.doc(name)
            self.assertGreater(len(re.findall(r"`sampo [a-z]", text)), 10 if name == "README.md" else 1, name)
            self.assertEqual(sampo_mention_problems(text), [], name)
            self.assertNotRegex(text, r"`fm [a-z]", f"{name}: a bare fm command")


class Agents(unittest.TestCase):
    def test_agents_are_read_only(self):
        agents = sorted(f for f in os.listdir(os.path.join(PLUGIN, "agents")) if not os.path.islink(os.path.join(PLUGIN, "agents", f)))
        self.assertIn("recon.md", agents)
        self.assertIn("reviewer.md", agents)
        self.assertNotIn("fm-ideas.md", agents, "a subagent can't be tool-less; brainstormers run via fm ideas")
        for a in agents:
            with self.subTest(agent=a):
                meta, body = frontmatter(os.path.join(PLUGIN, "agents", a))
                tools = {t.strip() for t in meta["tools"].split(",") if t.strip()}
                self.assertTrue(tools, "an empty tools list means every tool")
                allowed = READ_ONLY_TOOLS | EDITING_AGENTS.get(a, set())
                self.assertTrue(tools <= allowed, tools - allowed)
                # T-6162: the builder's one report shape is 3000 characters; the fixer, resolver and the rest keep 1500.
                # T-12160: the scout and recon cap each line in words instead (a fixed per-line shape, no character cap)
                if a in ("scout.md", "recon.md"):
                    per_line = {"scout.md": "12", "recon.md": "20"}[a]
                    self.assertIn(f"{per_line} words per line", body)
                    self.assertNotIn("1500 characters", body)
                    continue
                cap = "3000 characters" if a == "builder.md" else "1500 characters"
                self.assertIn(cap, body)  # T-5598: the report cap replaces the old word cap

    def test_builders_get_a_scratch_folder_inside_their_worktree(self):
        # T-2259: told to write a batch file with nowhere named, builders picked /tmp and the isolation refused it
        _, body = frontmatter(os.path.join(PLUGIN, "agents", "builder.md"))
        self.assertIn(".fm-scratch/", body)
        with open(os.path.join(os.path.dirname(PLUGIN), ".gitignore")) as f:
            self.assertIn(".fm-scratch/", f.read().split())

    def test_reviewer_lens_sections_open_with_what_i_tried_and_builder_picks_sym_or_def_body(self):  # T-14076
        _, reviewer = frontmatter(os.path.join(PLUGIN, "agents", "reviewer.md"))
        self.assertIn("under a `## lens: <name>` heading per lens, first one `What I tried:", reviewer)  # lanes.py reads it
        _, builder = frontmatter(os.path.join(PLUGIN, "agents", "builder.md"))
        self.assertIn("`def-body` only for the exact full definition", builder)


class PluginConflicts(unittest.TestCase):
    def test_setup_plugins_and_fm_plugins_share_one_curated_conflict_list(self):
        from sampo import plugins
        with open(os.path.join(os.path.dirname(PLUGIN), "setup-plugins.sh")) as f:
            names = {m.split("@")[0] for m in re.findall(r'^conflict "([^"]+)"', f.read(), re.M)}
        self.assertEqual(names, set(plugins.KNOWN_CONFLICTS))


class OutputStyle(unittest.TestCase):
    def test_foreman_style_is_well_formed_and_keeps_the_coding_instructions(self):
        from sampo import setup
        path = os.path.join(PLUGIN, "output-styles", "sampo.md")
        with open(path) as f:
            text = f.read()
        head, body = text.split("---\n")[1], text.split("---\n", 2)[2]
        self.assertIn("name: Sampo", head)
        self.assertIn("keep-coding-instructions: true", head)
        self.assertIn('"Sampo project', body)  # T-2946: the note the session-start hook opens with
        self.assertEqual(setup.OUTPUT_STYLE, "sampo:Sampo")  # plugin styles are selected as <plugin>:<name>
        for old in ("foreman:Sampo", "foreman:Foreman"):  # a stored older choice still counts as ours (T-2879)
            self.assertIn(old, setup.OUTPUT_STYLES)
        for needle in ("✓", "Changed:", "Next:", "Needs you", "write nothing between tool calls"):
            self.assertIn(needle, body)
        self.assertNotIn("▸ Step", body, "the band and tool rows show steps; replies don't repeat them (T-0095)")
        self.assertLess(len(body.split()), 260, "it's in every prompt: keep it short")


def lib_index_section(after_heading):
    """T-7204: the module index's lines, up to the next real heading (a newline, one to three #, then a space). A line
    that starts with '#' and a number ('#123 ...') is part of the section, not the end of it."""
    return re.split(r"\n#{1,3} ", after_heading, maxsplit=1)[0]


class PluginFiles(unittest.TestCase):
    def test_a_library_index_section_ends_only_at_a_real_heading(self):  # T-7204
        text = "- `fmok` (ok)\n#123 fixed in this line, see `fm stale` below\n- `fmnext` (x)\n\n## next\n- `fmafter`\n"
        section = lib_index_section(text)
        self.assertIn("fm stale", section, "a '#123' line is still the section's, so its stale name is found")
        self.assertIn("fmnext", section)
        self.assertNotIn("fmafter", section, "text after the next real heading is not read")

    def test_no_library_module_defines_a_top_level_name_twice(self):
        # 2026-12-05: two lanes each added lanes._pm_excused (T-9079's for a land's records, a later one for one record);
        # both merged clean, the second def shadowed the first, and every _pm_check with an open record raised TypeError
        import ast
        import collections
        import glob
        twice = []
        for f in sorted(glob.glob(os.path.join(PLUGIN, "lib", "**", "*.py"), recursive=True)):
            with open(f, encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), f)
            seen = collections.Counter(n.name for n in tree.body
                                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
            twice += [f"{os.path.relpath(f, PLUGIN)}: {k}" for k, v in sorted(seen.items()) if v > 1]
        self.assertEqual(twice, [], "a later def of the same name replaces the first: rename one")

    def test_no_test_module_defines_a_class_or_a_test_twice(self):
        # T-14083: two lanes each added a class of one name to test_lanes; both merged clean, and the first class's tests never ran
        import ast
        import glob

        def names(text):  # each class, and each class's undecorated defs (a property's setter shares its name)
            for n in ast.parse(text).body:
                if isinstance(n, ast.ClassDef):
                    yield n.name
                    yield from (f"{n.name}.{m.name}" for m in n.body
                                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.decorator_list)

        def doubles(text):  # a cheap look at the lines first: only a module that seems to repeat a name is parsed
            seen, cls = [], ""
            for m in re.finditer(r"(?m)^(?:class (\w+)|    def (test_\w+))", text):
                cls = m[1] or cls
                seen.append(m[1] or f"{cls}.{m[2]}")
            if len(seen) == len(set(seen)):
                return []
            got = list(names(text))
            return sorted({x for x in got if got.count(x) > 1})
        self.assertEqual(doubles("class A:\n    def test_x(self):\n        pass\n\n\nclass B:\n    pass\n\n\nclass A:\n    pass\n"), ["A"])
        self.assertEqual(doubles("class A:\n    def test_x(self):\n        pass\n\n    def test_x(self):\n        pass\n"), ["A.test_x"])
        self.assertEqual(doubles("class A:\n    def test_x(self):\n        pass\n\n\nclass B:\n    def test_x(self):\n        pass\n"), [])
        twice = [f"{os.path.basename(f)}: {x}" for f in sorted(glob.glob(os.path.join(PLUGIN, "tests", "test_*.py")))
                 for x in doubles(read_text(f))]
        self.assertEqual(twice, [], "the later class or test of the same name replaces the first, so the first never runs: rename one")

    def test_output_economy_measurement_is_recorded(self):
        # T-13053: the user asked for the measurement, so the research file must exist and hold its numbers;
        # the CHANGELOG stays free of it (the research note is the record)
        path = os.path.join(os.path.dirname(PLUGIN), "research", "output-economy-ab-T-13053.md")
        self.assertTrue(os.path.isfile(path), path)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("n=3", text)
        self.assertIn("Ponytail", text)
        # T-13124: the "Means per arm" table itself: both arms, and every number a reader would compare
        self.assertEqual(text.count("Means per arm:"), 1, "one table of means")
        rows = [r.strip().strip("|").split("|") for r in text.split("Means per arm:", 1)[1].splitlines()
                if r.lstrip().startswith("|")]
        header, arms = rows[0], rows[2:]
        self.assertEqual(len(header), 6, header)
        self.assertEqual(sorted(a[0].strip() for a in arms), ["off", "on"])
        for arm in arms:
            cells = [c.strip() for c in arm]
            self.assertEqual(len(cells), 6, cells)
            for cell in cells[1:4]:
                self.assertRegex(cell, r"^\d[\d,]*(\.\d+)?( \([+-]?\d+%\))?$", cell)
            self.assertRegex(cells[4], r"^\d+\.\d+( \([+-]?\d+%\))?$", cells[4])
            self.assertRegex(cells[5], r"^\d+ of \d+$", cells[5])

    def test_every_close_field_the_pilot_parses_is_named_verbatim_in_the_builder_contract(self):  # T-8638 (b), builder half
        # the pilot reads the close lines by lanes._CLOSE_LINE; the builder's contract must name each one by the same word
        src = read_text(os.path.join(PLUGIN, "lib", "sampo", "lanes.py"))
        m = re.search(r"_CLOSE_LINE = c\.lazy\(r\"\(\?m\)\^\[ \\t>\*_`-\]\*\(([A-Z|-]+)\)", src)
        self.assertIsNotNone(m, "the close-line pattern moved: update this test with it")
        names = m.group(1).split("|")
        self.assertIn("WHY-NOT-CAUGHT", names)
        contract = read_text(os.path.join(PLUGIN, "agents", "builder.md"))
        for name in names:
            self.assertIn(name, contract, f"the builder contract does not name the {name} close field")

    def test_settings_only_supported_keys(self):
        # Claude Code takes only agent and subagentStatusLine from a plugin's settings. The permissions block is the one
        # other key (T-10926): Claude Code ignores it there, and Sampo reads it (core.unattended_settings) and passes it
        # as --settings to each unattended spawn, so it is not inert. Its one key is checked there.
        settings = read_json(os.path.join(PLUGIN, "settings.json"))
        self.assertTrue(set(settings) <= {"agent", "subagentStatusLine", "permissions"})
        self.assertLessEqual(set(settings.get("permissions", {})), {"denyInsteadOfPrompting"})

    def test_theme_is_valid(self):
        theme = read_json(os.path.join(PLUGIN, "themes", "sampo.json"))
        self.assertIn(theme["base"], {"dark", "light", "dark-daltonized", "light-daltonized", "dark-ansi", "light-ansi"})
        for v in theme["overrides"].values():
            self.assertRegex(v, r"^(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}|ansi:\w+|ansi256\(\d+\)|rgb\(\d+,\d+,\d+\))$")

    def test_hooks_json_uses_known_events_and_one_handler_each(self):
        hooks = read_json(os.path.join(PLUGIN, "hooks", "hooks.json"))["hooks"]
        self.assertEqual(set(hooks), HOOK_EVENTS)
        for event, groups in hooks.items():
            every = [h for g in groups for h in g["hooks"]]
            # Stop keeps one synchronous handler. The two named observers are exec-form asyncRewake only.
            wakers = [h for h in every if h.get("asyncRewake")]
            expected = ["wait-timer", "ahead-wake"] if event == "Stop" else []
            self.assertEqual([h["command"] for h in wakers], ["${CLAUDE_PLUGIN_ROOT}/hooks/" + n for n in expected], event)
            self.assertTrue(all(h["asyncRewake"] is True and h.get("args") == [] for h in wakers), event)
            handlers = [h for h in every if not h.get("asyncRewake")]
            # T-0724: PreToolUse has a second entry, for Read (outline-first), with its own failure rule; T-0784: a
            # third, for the tools that send content off the machine; T-0947: PostToolUse is sync for file writes
            # (their validators block, handler PostToolUseValidate) beside the async catch-all; T-3672: SubagentStart
            # has a sync half (SubagentStartContext, the profile's digest) beside the async bookkeeping; T-4747: a
            # fourth PreToolUse entry for the MCP tools that type or schedule (stamped or denied before they run);
            # T-5987: a fifth and sixth, for the tools that search or list files (Grep, Glob, LS, LSP, ...) and the
            # filesystem MCP tools, which the credential guard reads as it reads Read
            self.assertEqual(len(handlers), {"PreToolUse": 6, "PostToolUse": 2, "SubagentStart": 2}.get(event, 1), event)
            self.assertTrue(all(h["args"] in ([event], [event + "Validate"], [event + "Context"]) for h in handlers),
                            event)

    def test_the_guard_hook_fails_closed(self):
        hooks = read_json(os.path.join(PLUGIN, "hooks", "hooks.json"))["hooks"]
        for event, groups in hooks.items():
            for g in groups:
                for h in g["hooks"]:
                    if event in ("PreToolUse", "PreSkillShellCommand"):  # T-3571: Read's too, now that sampo-fast answers first; T-10928: the skill-shell gate blocks on failure, as its docs require
                        self.assertEqual(h.get("onFailure"), "block")
                    else:
                        self.assertNotIn("onFailure", h, event)

    def test_rules_never_contain_a_frontmatter_delimiter(self):
        # Eval cases embed the rules in YAML frontmatter; `claude plugin eval` ends the frontmatter at any "---",
        # which left every case prompt starting mid-rules (found in the 1.1 eval run).
        self.assertNotIn("---", read_text(c.rules_path(PLUGIN)))

    def test_eval_cases_embed_the_current_rules(self):
        """Eval runs use a temp HOME where ~/.claude/rules/foreman.md isn't installed; each case carries the rules instead."""
        root = os.path.join(PLUGIN, "evals")
        self.assertGreaterEqual(len([d for d in os.listdir(root) if os.path.isfile(os.path.join(root, d, "prompt.md"))]), 5)
        self.assertEqual(sync_evals.stale(PLUGIN), [], sync_evals.FIX)

    def test_a_stale_eval_case_is_named_with_the_fix(self):
        # T-4051: a rules edit left five cases stale; the red was five 8 KB diffs that never said how to fix them
        plugin = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, plugin)
        os.makedirs(os.path.join(plugin, "rules"))
        with open(os.path.join(plugin, "rules", "sampo.md"), "w") as f:
            f.write("# Rules\n- new line\n")
        for case, body in (("fresh", "  # Rules\n  - new line\n"), ("stale", "  # Rules\n"), ("bare", None)):
            os.makedirs(os.path.join(plugin, "evals", case))
            with open(os.path.join(plugin, "evals", case, "prompt.md"), "w") as f:
                f.write("---\n" + ("append_system_prompt: |\n" + body if body else "") + "---\nhi\n")
        self.assertEqual(sync_evals.stale(plugin), ["bare", "stale"])
        self.assertIn("plugin/tests/e2e/sync_evals.py", sync_evals.FIX)

    def test_build_command_still_present(self):
        self.assertTrue(os.path.exists(os.path.join(PLUGIN, "commands", "build.md")))

    def test_executables_are_executable(self):
        for f in ("bin/fm", "hooks/hook", "hooks/statusline", "hooks/subagent-statusline"):
            with self.subTest(f=f):
                self.assertTrue(os.access(os.path.join(PLUGIN, f), os.X_OK))

    def test_release_documentation_covers_the_registered_commands(self):
        # T-14500: a new verb can have help and a passing implementation test yet still fail release-check.
        from sampo import doctor
        result = doctor.check_self_docs(os.path.dirname(PLUGIN), PLUGIN)
        self.assertEqual(result.status, "PASS", result.detail)

    def test_master_lists_every_lib_module_with_its_own_bullet(self):
        # T-1724: MASTER.md's '### plugin/lib modules' is one bullet per module (T-1713); a new module needs its line
        text = read_text(os.path.join(os.path.dirname(PLUGIN), "MASTER.md"))
        self.assertIn("\n### plugin/lib modules\n", text)
        section = lib_index_section(text.split("\n### plugin/lib modules\n", 1)[1])
        # T-3516: a shim fmX.py ("the module is sampo.X") is listed as `sampo/X.py`, the module it re-exports; a
        # real top-level module with no shim (fmguard) keeps its own name. A bare fm name for a shim is a wrong bullet.
        lib = os.path.join(PLUGIN, "lib")
        bullets = [b if b.endswith(".py") else b + ".py"
                   for b in re.findall(r"^- `(sampo/\w+\.py|\w+)`", section, re.M)]  # sampo/verbs, a package, names no module file
        modules = []
        for f in os.listdir(lib):
            if f.endswith(".py"):
                shim = re.search(r"the module is sampo\.(\w+)\.", read_text(os.path.join(lib, f))[:400])
                modules.append("sampo/%s.py" % shim[1] if shim else f)
        missing = sorted(set(modules) - set(bullets))  # T-12264: the exact line to add is named, not just the module
        self.assertEqual(missing, [], "a module with no bullet: run sampo module new NAME, or add under '### plugin/lib modules': "
                                      + "; ".join(bullet_lines(missing)))
        self.assertEqual(sorted(set(bullets) - set(modules)), [], "a bullet for no module")
        self.assertEqual(sorted({b for b in bullets if bullets.count(b) > 1}), [], "a module with two bullets")
        # T-3516: a dotted fm name (fmX._symbol) is invisible to the bullet regex above; it is a stale name too
        self.assertEqual(re.findall(r"^- `fm\w+\.\w", section, re.M), [], "a bullet names a fmX symbol: write sampo.X")
        # T-3516 review: no line of the index names a shim's old fm name, inline or bare (fmcli, fmcore.unproven,
        # "fmmodels profile keys"), and no bullet calls its module a shim or names one module twice
        shims = {f[:-3] for f in os.listdir(lib) if f.startswith("fm") and f.endswith(".py")
                 and "the module is sampo." in read_text(os.path.join(lib, f))[:400]}
        self.assertEqual(sorted({w for w in re.findall(r"\b(fm\w+)", section) if w in shims}), [], "write sampo/X.py, not fmX")
        self.assertEqual([l[:60] for l in section.splitlines() if re.search(r"\bshim (for|named)\b|old import path", l)
                          and "dockershim" not in l], [], "an index line describes the shim, not its module")
        self.assertEqual([l[:60] for l in section.splitlines() if re.match(r"- `(sampo/\w+\.py)` \+ `\1`", l)], [],
                         "a bullet names its module twice")

    def test_every_env_read_in_the_sampo_ui_hooks_takes_a_literal_name(self):
        # T-13024: the plugin loader reads `$.env.get` only with a literal name; a variable name raises HooksError
        # and fails the whole hooks module (184 tests went red once). The picture path reads five terminal names.
        import glob
        hooks = os.path.join(os.path.dirname(PLUGIN), "mods", "sampo-ui", "hooks")
        reads, dynamic = [], []
        for f in sorted(glob.glob(os.path.join(hooks, "*.ts")) + glob.glob(os.path.join(hooks, "*.tsx"))):
            text = read_text(f)
            for m in re.finditer(r"\$\.env\.get\((?!\s*['\"])", text):  # no quote first: a variable or an expression
                dynamic.append(f"{os.path.basename(f)}:{text.count(chr(10), 0, m.start()) + 1}")
            reads += re.findall(r"\$\.env\.get\(\s*'([A-Z_]+)'", text)
        self.assertEqual(dynamic, [], "a non-literal name: write one $.env.get per literal name")
        for name in ("TMUX", "KITTY_WINDOW_ID", "TERM", "TERM_PROGRAM", "TERM_PROGRAM_VERSION"):
            self.assertIn(name, reads, f"the picture path reads {name} by its literal name")

    def test_the_readme_says_how_the_lot_map_picture_is_drawn_and_what_is_unmeasured(self):
        # T-13024: the picture path is documented with its terminals; Konsole and Konsole-in-tmux were measured
        # (2026-12-12: kitty draws, Konsole shows only the alt line, Konsole under tmux draws nothing), so the README
        # states each measured result and keeps braille for them
        text = read_text(os.path.join(os.path.dirname(PLUGIN), "mods", "sampo-ui", "README.md"))
        section = re.search(r"(?ms)^- The Lot-Map picture \(T-13024\).*?(?=^- |\Z)", text)
        self.assertIsNotNone(section, "the README has a Lot-Map picture bullet")
        body = section.group(0)
        for want in ("anti-aliased", "kitty graphics", "5 fps", "braille", "hooks/image.ts", "allow-passthrough"):
            self.assertIn(want, body, f"the picture bullet names {want}")
        self.assertRegex(body, r"Measured \(\d{4}-\d{2}-\d{2}\): kitty \d")
        self.assertRegex(body, r"Konsole [\d.]+ shows only the Image's alt line")
        self.assertRegex(body, r"Konsole under tmux [\d.]+ with\s+allow-passthrough on draws nothing")
        self.assertNotIn("NOT MEASURED", body, "a measured terminal is not left marked unmeasured")


class MapLineForm(unittest.TestCase):
    # T-4034: MASTER.md sits 23 bytes under its size cap, so a builder's long map line goes red at land (doctor's size
    # check); each module-map bullet holds to the map's one-line form, and the detail lives in docs/map
    def test_every_module_map_line_holds_to_the_one_line_form(self):
        from sampo import core
        text = read_text(os.path.join(os.path.dirname(PLUGIN), "MASTER.md"))
        self.assertEqual(core.map_line_overlong(text), [], "a module-map line past the one-line form (move its detail to docs/map)")

    def test_a_long_module_map_line_is_named_with_its_length(self):
        from sampo import core
        long_line = "- `fmbig` (" + "w" * 300 + ")"
        text = "### plugin/lib modules\n- `fmok` (short)\n" + long_line + "\n\n## next\n"
        bad = core.map_line_overlong(text)
        self.assertEqual([n for n, _ in bad], [3])
        self.assertGreater(bad[0][1], core.MAP_LINE_MAX)

    def test_a_map_file_under_1_kb_from_its_cap_names_its_headroom(self):  # T-4034: the room is reported when it is short
        import tempfile
        from sampo import doctor
        with tempfile.TemporaryDirectory() as home:
            with open(os.path.join(home, "MASTER.md"), "w", encoding="utf-8") as f:
                f.write("a\n" * ((doctor.MAP_FILE_BYTES - 500) // 2))  # 500 bytes short of the cap, short lines
            bad, room = doctor.map_shape(home), doctor.map_room(home)
        self.assertEqual(bad, [], "short of the cap is reported, not failed (the brief: the headroom is reported)")
        self.assertTrue(any("bytes left" in r and "MASTER.md" in r and "500" in r for r in room), room)


class Site(unittest.TestCase):
    """T-1206, T-1220: the Pages site builds (site/build.py, as the workflow runs it) into pages whose local links all
    resolve, and every feature page carries a chart or figures from site/data/stats.json."""
    ROOT = os.path.dirname(PLUGIN)

    def test_a_long_chart_label_stays_inside_its_card(self):
        # T-1239: the harder suite's task names ("Add ledger.lexer.tokenize") ran out of the paired bars' card
        import importlib.util
        import re
        spec = importlib.util.spec_from_file_location("site_build", os.path.join(self.ROOT, "site", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        svg = build.pairs("Cost", "note", [("Add ledger.lexer.tokenize", 0.07, 0.08), ("Group thousands in invoice "
                                                                                       "amounts", 0.1, 0.09)])
        drawings = re.findall(r'viewBox="0 0 (\d+) \d+"(.*?)</svg>', svg, re.S)
        self.assertEqual([int(w) for w, _ in drawings], [340, 640])  # a phone's own drawing, then the wide one
        labels = [(int(w), *hit) for w, body in drawings for hit in re.findall(r'(<text class="lab"[^>]*>)([^<]+)<', body)]
        self.assertEqual(len(labels), 4)
        for width, tag, label in labels:
            x, anchor = float(re.search(r' x="([\d.]+)"', tag)[1]), (re.search(r'text-anchor="(\w+)"', tag) or [0, ""])[1]
            left = x - (len(label) * 6.5 if anchor == "end" else 0)
            self.assertGreaterEqual(left, 0, label)
            self.assertLessEqual(x + (0 if anchor == "end" else len(label) * 6.5), width, label)

    def _site(self, name):
        import importlib.util
        import sys
        sys.path.insert(0, os.path.join(self.ROOT, "site"))
        try:
            spec = importlib.util.spec_from_file_location(name, os.path.join(self.ROOT, "site", name + ".py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        finally:
            sys.path.pop(0)

    def test_a_task_name_in_the_duel_table_is_escaped(self):
        # site review: the case name (from an agent-written title) was the one unescaped value
        pages = self._site("pages")
        side = {"pass": True, "cost": 0.1, "seconds": 10, "runs": 1, "passed": 1, "turns": 3, "score": None}
        html = pages._duel({"duels": [{"name": "q", "cases": [{"case": "<b>x</b> & y", "foreman": side,
                                                               "bare": side}]}]}, "q")
        self.assertNotIn("<b>x</b>", html)
        self.assertIn("&lt;b&gt;x&lt;/b&gt; &amp; y", html)

    def test_the_playbooks_page_lists_every_playbook_by_stage(self):
        # T-1525: the field guide is read from the library itself, so a new playbook shows up on the next build
        pages = self._site("pages")
        html = pages._field_guide({})
        lib = os.path.join(self.ROOT, "plugin", "skills", "playbooks", "references")
        books = [f for d in os.listdir(lib) if os.path.isdir(os.path.join(lib, d))
                 for f in os.listdir(os.path.join(lib, d)) if f.endswith(".md") and f != "INDEX.md"]
        self.assertEqual(html.count("<dt>"), len(books))
        self.assertIn("<code>fix/flaky-tests</code> Flaky tests</dt><dd>Use when a test passes and fails", html)
        self.assertIn('class="tiles"', html)

    def test_the_fm_code_page_shows_each_real_example(self):
        # T-1320: each card is a recorded fm code run (its own events, every one timed), not a made-up one
        build = self._site("build")
        html = build.examples_html()
        self.assertGreaterEqual(len(build.EXAMPLES), 6)
        for name, _ in build.EXAMPLES:
            ex = build.load_example(os.path.join(self.ROOT, "demo", "examples", name + ".jsonl"))
            self.assertEqual(ex["events"][0].get("event"), "start", name)
            self.assertTrue(all(isinstance(e.get("ts"), (int, float)) for e in ex["events"]), name)
            self.assertIn(ex["end"], ("closed", "answer"), f"{name} ended {ex['end']}: {ex['end_text'][:200]}")
            self.assertIn(f'id="ex-{name}"', html)
            self.assertIn(build.esc(ex["request"]), html)

    def test_the_build_refuses_to_wipe_the_repo_its_source_or_home(self):
        # site review: build.py OUT ran shutil.rmtree on whatever it was given (python3 site/build.py . wiped the repo)
        build = self._site("build")
        for bad in (self.ROOT, os.path.join(self.ROOT, "site"), os.path.expanduser("~"), "/", os.path.dirname(self.ROOT)):
            self.assertFalse(build.safe_out(bad), bad)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(build.safe_out(os.path.join(tmp, "_site")))
        self.assertTrue(build.safe_out(os.path.join(self.ROOT, "_site")))

    def test_an_option_is_never_taken_as_the_output_folder(self):
        # T-1371: `python3 site/build.py --check` built into a folder named --check, which then got committed
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, os.path.join(self.ROOT, "site", "build.py"), "--check"], cwd=tmp,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("usage", r.stderr)
            self.assertEqual(os.listdir(tmp), [], "nothing written")

    def test_the_build_fails_on_a_page_that_loads_an_outside_host(self):
        # T-1411: every page pulled Google Fonts, against nothing leaving the machine; the real site's build (the test
        # below) exits 0, so its pages load no outside host
        import shutil
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(os.path.join(self.ROOT, "site"), os.path.join(tmp, "site"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            for d in ("demo", "plugin", "design", "docs"):  # T-2753: design/sampo/tokens.json; T-3996: docs/assets pictures
                os.symlink(os.path.join(self.ROOT, d), os.path.join(tmp, d))
            with open(os.path.join(tmp, "site", "fixture.html"), "w", encoding="utf-8") as f:
                f.write('<link href="https://fonts.googleapis.com/css2?family=Barlow" rel="stylesheet">')
            r = subprocess.run([sys.executable, os.path.join(tmp, "site", "build.py"), os.path.join(tmp, "out")],
                               capture_output=True, text=True, timeout=120)
            self.assertNotEqual(r.returncode, 0, r.stdout)
            self.assertIn("fixture.html: https://fonts.googleapis.com/css2?family=Barlow", r.stderr)

    def test_what_counts_as_loading_an_outside_host(self):
        # T-1411: what the browser fetches counts (src, srcset, a link's href, CSS url() and @import, a script's URL);
        # a link to follow, a URL in the text, the site's own host and an SVG namespace don't
        build = self._site("build")
        bad = ['<img src="https://x.test/a.png">', "<script src=//x.test/a.js></script>", '<LINK HREF="//x.test/f">',
               '<img srcset="a.png 1x, https://x.test/b.png 2x">', '<video poster="http://x.test/p.jpg"></video>',
               '<svg><image href="https://x.test/i.png"/></svg>', '<svg><use xlink:href="https://x.test/s.svg#a"/></svg>',
               '<div style="background:url(\'//x.test/bg.png\')"></div>', '<style>@import "https://x.test/c.css";</style>',
               '<script>fetch("https://x.test/collect")</script>', '<img src="https:\\\\x.test/a.png">',
               '<link rel="preconnect" href="https://x.test">', '<a href="#top" ping="https://x.test/p">top</a>']
        for page in bad:
            self.assertEqual(len(build.outside_loads(page, ".html")), 1, page)
        self.assertTrue(build.outside_loads("body { background: url(https://x.test/a.png) }", ".css"))
        self.assertTrue(build.outside_loads('fetch("https://x.test/a")', ".js"))
        good = ['<a href="https://github.com/ChaseSunstrom/sampo">Source</a>', "<code>curl https://x.test/i.sh</code>",
                '<svg xmlns="http://www.w3.org/2000/svg"><a href="https://x.test">x</a></svg>',
                '<meta property="og:image" content="https://x.test/poster.jpg">', '<img src="assets/a.png">',
                '<link rel="icon" href="https://chasesunstrom.github.io/sampo/assets/foreman.svg">',
                '<img src="data:image/png;base64,iVBOR//x.test">', '<script>// see //x.test\nvar a = 1;</script>']
        for page in good:
            self.assertEqual(build.outside_loads(page, ".html"), [], page)
        self.assertEqual(build.outside_loads(".a { marker-end: url(#arrow) } /* https://x.test */", ".css"), [])

    def test_where_foreman_loses_is_generated_with_a_rerun_per_row(self):  # T-1261
        pages, stats = self._site("pages"), self._site("stats")
        side = lambda ok, cost, secs: {"pass": ok, "cost": cost, "seconds": secs, "runs": 1, "passed": int(ok)}
        duels = {"duels": [{"name": "hard", "label": "duel-none-foreman-1", "cases": [
            {"case": "wrap", "id": "c1", "foreman": side(False, 0.1, 10), "bare": side(True, 0.1, 10)},
            {"case": "<ini>", "id": "c2", "foreman": side(True, 0.30, 10), "bare": side(True, 0.20, 10)},
            {"case": "lru", "id": "c3", "foreman": side(True, 0.1, 10), "bare": side(True, 0.1, 10)}]}]}
        html = pages._loses(duels)
        self.assertIn("2 rows where Sampo did worse", html)
        self.assertNotIn("Rerun it", pages._loses({"duels": [{"name": "hard", "cases": duels["duels"][0]["cases"]}]}), "no label, nothing to rerun")
        self.assertIn("Claude Code passed, Sampo didn&#x27;t", html)  # escaped, as every cell
        self.assertIn("cost 50% higher", html)
        self.assertIn("sampo bench repro duel-none-foreman-1 c1", html)
        self.assertIn("&lt;ini&gt;", html)
        self.assertNotIn(">lru<", html)
        self.assertIn("lost no row", pages._loses({"duels": [{"name": "q", "cases": [duels["duels"][0]["cases"][2]]}]}))
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        state = os.path.join(tmp, "state")
        res = os.path.join(state, "bench", "results")
        os.makedirs(res)
        for arm in ("foreman", "bare"):
            with open(os.path.join(res, f"duel-none-{arm}-20261023.json"), "w") as f:
                json.dump({"model": "haiku", "cases": [{"id": "c9", "pass": True, "cost_usd": 0.1}]}, f)
        d = stats.duel(state)
        self.assertEqual((d["label"], d["cases"][0]["id"]), ("duel-none-foreman-20261023", "c9"))

    def test_a_new_duel_keeps_the_saved_ones(self):
        # site review: stats.py --duel long=DIR alone replaced quality, hard and hard-haiku with nothing
        stats = self._site("stats")
        merged = stats.merge_duels([{"name": "quality", "cases": [1]}, {"name": "long", "cases": [1]}],
                                   [{"name": "long", "cases": [2]}, {"name": "marathon", "cases": [3]}])
        self.assertEqual([(d["name"], d["cases"]) for d in merged],
                         [("quality", [1]), ("long", [2]), ("marathon", [3])])

    def test_the_long_session_section_shows_each_run_and_each_request(self):
        pages = self._site("pages")
        side = lambda t, f: {"pass": True, "cost": 0.1, "seconds": 400, "runs": 2, "passed": 2, "turns": 60,
                             "score": None, "each": [{"tests": [t, 105], "compactions": 3}, {"tests": [105, 105],
                                                                                           "compactions": 4}],
                             "requests": [{"title": "Add <ini>", "failed": f}], "found": ["Fix a crash (discovered)"]}
        html = pages._long({"duels": [{"name": "marathon", "marathon": 5, "cases": [
            {"case": "x", "foreman": side(100, 5), "bare": side(105, 0)}]}]}, "marathon")
        self.assertIn("100, 105 of 105", html)
        same = pages._long({"duels": [{"name": "long", "cases": [{"case": "x", "foreman": side(105, 0),
                                                                  "bare": side(105, 0)}]}]}, "long")
        self.assertNotIn("105, 105", same)
        self.assertIn("3, 4", html)
        self.assertIn("✗ 5 failing", html)
        self.assertIn("Add &lt;ini&gt;", html)
        self.assertIn("Fix a crash", html)
        self.assertNotIn("(discovered)", html)

    def test_a_line_chart_with_no_rows_says_so(self):
        build = self._site("build")
        self.assertIn("No data", build.line("Releases", "note", [], "n", "day"))

    def test_the_benchmarks_page_opens_with_why_use_foreman(self):
        # T-1241: a reader saw equal pass rates and asked why anyone would use Foreman; the page answers first
        import sys
        sys.path.insert(0, os.path.join(self.ROOT, "site"))
        try:
            import pages
        finally:
            sys.path.pop(0)
        bench = next(p for p in pages.PAGES if p["slug"] == "benchmarks")
        kind, title, body = bench["blocks"][0]
        self.assertEqual((kind, title), ("text", "Why use Sampo"))
        stats = read_json(os.path.join(self.ROOT, "site", "data", "stats.json"))
        stats.update(read_json(os.path.join(self.ROOT, "site", "data", "bench.json")))
        text = body(stats)
        cases = [c for d in stats["duels"] if d["name"] in ("quality", "hard-haiku") for c in d["cases"]]
        self.assertTrue(cases)
        ours, bare = (sum(bool(c[arm]["pass"]) for c in cases) for arm in ("foreman", "bare"))
        quality = ("both sides pass everything" if ours == bare == len(cases)
                   else f"Sampo passed {ours} of {len(cases)} and Claude Code {bare}")
        for words in ("24 dangerous", quality, "more", "6 of 6", "3 of 6", "compact"):
            self.assertIn(words, text)

    def test_the_why_section_is_computed_from_the_data(self):
        # T-1246: the figures were typed into the prose and could drift from the charts beside them
        pages = self._site("pages")
        side = lambda ok, cost, secs: {"pass": ok, "cost": cost, "seconds": secs, "runs": 3, "passed": 3}
        long_ = lambda f, b, fc, bc: {"model": "haiku", "runs": 3, "f_pass": f, "b_pass": b, "f_cost": fc, "b_cost": bc}
        stats = {"safety": {"dangerous": [{"decision": "deny"}] * 7 + [{"decision": "saved"}] * 2,
                            "everyday": [{"decision": "allow"}] * 11},
                 "duels": [{"name": "quality", "cases": [{"foreman": side(True, 0.6, 10), "bare": side(True, 0.5, 10)}]},
                           {"name": "hard-haiku", "cases": [{"foreman": side(True, 0.15, 15),
                                                             "bare": side(True, 0.1, 10)}]},
                           {"name": "long", "history": [long_(3, 1, 0.3, 0.2), long_(2, 2, 0.3, 0.2)], "cases": [{}]}]}
        _, _, body = next(p for p in pages.PAGES if p["slug"] == "benchmarks")["blocks"][0]
        text = body(stats)
        for words in ("9 dangerous", "stopped 7", "other 2", "none of 11", "both sides pass everything", "20% more with Sonnet",
                      "50% more with Haiku", "5 of 6", "3 of 6", "50% more there"):
            self.assertIn(words, text)
        # T-1254: per session that passed every test, Foreman cost 1.8 / 5 = $0.360 and Claude Code 1.2 / 3 = $0.400
        self.assertIn("$0.360 against $0.400", text)
        self.assertIn("10% less per fully correct session", text)
        stats["duels"][2]["history"] = [long_(3, 0, 0.3, 0.2)]
        self.assertIn("Claude Code alone never passed every test", body(stats))

    def test_each_duel_names_the_claude_code_it_ran_on(self):
        # T-1255
        pages, stats = self._site("pages"), self._site("stats")
        side = {"pass": True, "cost": 0.1, "seconds": 5, "runs": 1, "passed": 1}
        s = {"duels": [{"name": "quality", "claude": "2.1.304", "cases": [{"case": "a", "foreman": side, "bare": side}]},
                       {"name": "hard", "cases": [{"case": "a", "foreman": side, "bare": side}]}]}
        self.assertIn("Claude Code 2.1.304", pages._duel(s, "quality"))
        self.assertIn("Claude Code version wasn't recorded", pages._duel(s, "hard"))
        import tempfile
        with tempfile.TemporaryDirectory() as state:
            res = os.path.join(state, "bench", "results")
            os.makedirs(res)
            case = {"id": "x", "pass": True, "cost_usd": 0.1}
            for arm, extra in (("foreman", {"claude": "2.1.304"}), ("bare", {})):
                with open(os.path.join(res, f"duel-none-{arm}-1.json"), "w") as f:
                    json.dump(dict(extra, model="haiku", cases=[case]), f)
            duel = stats.duel(state)
            self.assertEqual(duel["claude"], "2.1.304")
            self.assertIn("without Sampo has no recorded Claude Code version", pages._ran_on(duel))
            for version in ("2.1.305", "2.1.304", "2.1.305<unsafe>"):
                with open(os.path.join(res, "duel-none-bare-1.json"), "w") as f:
                    json.dump({"claude": version, "model": "haiku", "cases": [case]}, f)
                duel = stats.duel(state)
                self.assertEqual(duel["bare_claude"], version)
                text = pages._duel({"duels": [dict(duel, name="quality")]}, "quality")
                self.assertIn("Claude Code 2.1.304", text)
                if version == "2.1.304":
                    self.assertEqual(text.count("Claude Code 2.1.304"), 1)
                else:
                    self.assertIn("without Sampo used Claude Code 2.1.305", text)
                self.assertNotIn("<unsafe>", text)

    def test_the_foreman_code_page_counts_come_from_the_repo(self):
        stats = self._site("stats")
        counts = stats.code_counts()
        self.assertEqual(counts["model_tests"], len(re.findall(r"(?m)^    def test_", read_text(
            os.path.join(self.ROOT, "plugin", "tests", "test_models.py")))))
        self.assertGreater(counts["endpoints"], 5)

    def test_the_site_counts_tests_in_an_archived_merge_tree(self):
        # A return check has no .git, but it does have the tree's ignore rules and a runner's generated files.
        from pathlib import Path
        stats = self._site("stats")
        with tempfile.TemporaryDirectory() as tmp:
            stats.ROOT = tmp
            tests = Path(tmp) / "plugin" / "tests"
            (tests / "nested").mkdir(parents=True)
            (Path(tmp) / ".gitignore").write_text("*.pyc\n")
            source = "def " + "test_one(): pass\n"
            (tests / "test_models.py").write_text(source)
            (tests / "nested" / "test_two.py").write_text(source * 2 + "FIXTURE = '" + source.strip() + "'\n")  # text, not a test
            (tests / "generated.pyc").write_text(source)
            self.assertEqual(stats.test_count("HEAD"), 3)
            with self.assertRaises(subprocess.CalledProcessError):
                stats.test_count("no-such-release")

    def test_the_saved_theme_is_set_before_first_paint(self):
        build = self._site("build")
        head = build.layout("T", "d", "<p>x</p>", [], "x").split("</head>")[0]
        self.assertIn("fm-theme", head, "a stored light theme flashed dark until site.js ran at the end of body")

    def test_the_site_builds_and_every_local_link_resolves(self):
        import subprocess
        import sys
        import tempfile
        flow = read_text(os.path.join(self.ROOT, ".github", "workflows", "pages.yml"))
        self.assertIn("python3 site/build.py _site", flow)
        with tempfile.TemporaryDirectory() as out:
            p = subprocess.run([sys.executable, os.path.join(self.ROOT, "site", "build.py"), out], capture_output=True,
                               text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stderr)
            pages = [os.path.join(d, f) for d, _, fs in os.walk(out) for f in fs if f.endswith(".html")]
            features = [f for f in pages if os.sep + "features" + os.sep in f and not f.endswith("index.html")]
            self.assertGreaterEqual(len(features), 12)
            for path in pages:
                page = read_text(path)
                head = page.split("</head>")[0]  # T-1244: every page sets the stored theme before <body>
                if os.sep + "gallery" + os.sep not in path:  # T-1785: playbook examples, copied byte for byte
                    self.assertIn('getItem("fm-theme")', head, os.path.relpath(path, out))
                for u in re.findall(r'(?:src|href|poster)="([^"]+)"', re.sub(r"(?s)<!--.*?-->", "", page)):  # a comment links nothing
                    u = u.split("#")[0].split("?")[0]
                    if u and ":" not in u and not u.startswith("//"):
                        self.assertTrue(os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), u))),
                                        f"{os.path.relpath(path, out)} links to {u}")
                for anchor in re.findall(r'href="#([\w-]+)"', page):
                    self.assertIn(f'id="{anchor}"', page, os.path.relpath(path, out))
            for path in features:
                page = read_text(path)
                self.assertTrue('class="viz' in page or 'class="tiles"' in page or 'class="flow"' in page
                                or 'class="sketchbook"' in page, path)  # T-1784: the shaders page runs them
                self.assertIn('class="side"', page)


def _fm_temp(tmp, *args):
    """fm from this checkout with a temporary HOME, Foreman home and state: nothing of the user's."""
    import subprocess
    import sys
    # fm new runs fm check. Keep the enclosing test's CPU slot (core mirrors
    # SAMPO_SLOT to FOREMAN_SLOT) so that check cannot wait on its parent.
    env = c.sandbox_env(os.environ, keep=("SAMPO_SLOT", "FOREMAN_SLOT"), drop=("FOREMAN_", "SAMPO_", "CLAUDE"),
                        HOME=tmp, FOREMAN_HOME=os.path.join(tmp, "fh"), XDG_STATE_HOME=os.path.join(tmp, "xdg"),
                        FOREMAN_NO_BACKGROUND="1")
    return subprocess.run([sys.executable, os.path.join(PLUGIN, "bin", "fm"), *args], cwd=tmp, env=env,
                          capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)


class Fences(unittest.TestCase):
    """T-1519: the command fences README.md and MASTER.md mark runnable (```bash runnable) run green in a temporary
    home, and each template fm new copies passes its own check."""
    ROOT = Site.ROOT
    _site = Site._site

    def fixture(self, tmp, text):
        with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as f:
            f.write(text)

    def test_scaffold_inherits_the_runner_slot_but_no_operator_settings(self):
        # A land owns a CPU slot until this class exits. Its nested fm check must
        # not become a second waiter behind that same land.
        for marker in ({"FOREMAN_SLOT": "x0"}, {"SAMPO_SLOT": "0"}, {"FOREMAN_SLOT": "none"}, {}):
            outer = dict(marker, SAMPO_HOME="/outside", FOREMAN_STATE="/outside",
                         SAMPO_SLOT_PRIORITY="1", FOREMAN_SLOTS="5", CLAUDE_CONFIG_DIR="/outside")
            with self.subTest(marker=marker), mock.patch.dict(os.environ, outer, clear=True), \
                    mock.patch.object(subprocess, "run") as run:
                _fm_temp("/fixture", "new", "web", "site")
                env = run.call_args.kwargs["env"]
                self.assertEqual({k: v for k, v in env.items() if k.endswith("_SLOT")}, marker)
                self.assertTrue(set(outer).difference(marker).isdisjoint(env))
                self.assertEqual(env["FOREMAN_HOME"], "/fixture/fh")

    def test_the_documented_runnable_fences_run_green_in_a_temp_home(self):
        from sampo import demo
        found = demo.fences()
        docs = {w.split(":")[0] for w, _ in found}  # T-2915: MASTER.md's runnable fence lives in a docs/map shard
        self.assertTrue("README.md" in docs and any(d == "MASTER.md" or d.startswith("docs/map/") for d in docs), docs)
        self.assertEqual(demo.run_fences(), [])

    def test_a_failing_fence_is_named_and_runs_away_from_the_real_home(self):
        import tempfile
        from sampo import demo
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, "Prose.\n\n```bash\nexit 3\n```\n\n```bash runnable\n"
                              "cat\necho \"in its folder: ${HOME#$PWD/} ${FOREMAN_HOME#$PWD/} ${FOREMAN_STATE#$PWD/}"
                              " ${TMPDIR#$PWD/}\" >&2\ntest -d \"$TMPDIR\"\nexit 4\n```\n")
            fails = demo.run_fences(tmp, timeout=20)
        self.assertEqual(len(fails), 1, "an unmarked fence never runs")
        # cat met a closed stdin (no hang); HOME, Foreman's home, state and TMPDIR all sit in the fence's own folder
        self.assertEqual(fails[0], "README.md:7: fence exited 4: in its folder: home foreman foreman/state tmp")

    def test_a_hung_fence_is_stopped(self):
        import tempfile
        from sampo import demo
        with tempfile.TemporaryDirectory() as tmp:
            self.fixture(tmp, "~~~sh runnable\nsleep 30\n~~~\n")
            self.assertEqual(demo.run_fences(tmp, timeout=1), ["README.md:1: timed out after 1 s"])

    def test_each_template_passes_its_own_check(self):
        from sampo import new
        build = self._site("build")
        self.assertEqual(set(new.TEMPLATES), {"web", "scene", "panel"})
        for name in new.TEMPLATES:
            path = new.source(name)
            self.assertTrue(os.path.isfile(path), path)
            self.assertEqual(new.check(path, run=True), [], name)  # run: the shipped panel sits in Foreman's repo
            if path.endswith(".html"):  # and loads nothing from another host
                self.assertEqual(build.outside_loads(read_text(path), ".html"), [], name)

    def test_the_checks_catch_a_template_gone_loose(self):
        import tempfile
        import unittest.mock
        from sampo import new
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "index.html")
            with open(page, "w", encoding="utf-8") as f:
                f.write(re.sub(r"--font-(\w+):[^;]+;", r"--font-\1: Inter, sans-serif;", read_text(new.source("web")))
                        .replace("var(--font-body)", "Inter, sans-serif").replace("var(--font-display)", "Inter"))
            self.assertIn("generic-font", " ".join(new.check(page)))
            panels = {"wide": "lambda st, w, h, app: [[('x' * (w + 1), 'text')]]",
                      "lines": "lambda st, w, h, app: [[('x', 'text')]] * (h + 1)",
                      "style": "lambda st, w, h, app: [[('x', 'purple')]]",
                      "ZeroDivisionError": "lambda st, w, h, app: 1 / 0",
                      " ms": "lambda st, w, h, app: __import__('time').sleep(0.12) or []"}
            for want, fn in panels.items():
                path = os.path.join(tmp, "p.py")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(f"def setup(api):\n    api.panel('p', 'P', {fn})\n")
                self.assertIn(want, " ".join(new.check(path)), want)
            with open(path, "w", encoding="utf-8") as f:
                f.write("def setup(api):\n    raise RuntimeError('boom')\n")
            self.assertIn("boom", " ".join(new.check(path)))
            self.assertFalse(os.path.exists(os.path.join(tmp, "__pycache__")), "a check writes nothing beside it")

    def test_a_panel_that_quits_or_hangs_never_passes(self):
        # the check runs in a child (limits, a timeout, a process-group kill): nothing the file does ends it early green
        import tempfile
        import unittest.mock
        from sampo import new
        draw = "def setup(api):\n    api.panel('p', 'P', draw)\n\n\ndef draw(st, w, h, app):\n"
        files = {"sys.exit(0)": "import sys\nsys.exit(0)\n",  # at import
                 "sys.exit(0) ": draw + "    __import__('sys').exit(0)\n",  # while drawing
                 "timed out": draw + "    while True:\n        try:\n            __import__('time').sleep(5)\n"
                                     "        except:  # noqa: E722\n            pass\n",
                 "timed out ": "import signal\nsignal.alarm(0)\n" + draw + "    while True:\n        pass\n",
                 "ended before the check finished": draw + "    print('[]')\n    __import__('os')._exit(0)\n"}
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.object(new, "CHECK_SECONDS", 2 * busy_factor()):
            for want, body in files.items():
                path = os.path.join(tmp, "p.py")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(body)
                found = new.check(path)
                self.assertEqual(len(found), 1, (want, found))
                self.assertIn(want.strip(), found[0], want)

    def test_a_panel_check_runs_only_what_fm_code_would(self):
        import subprocess
        import tempfile
        from sampo import new
        good = "def setup(api):\n    api.panel('p', 'P', lambda st, w, h, app: [])\n"
        with tempfile.TemporaryDirectory() as tmp:
            loose = os.path.join(tmp, "loose.py")
            with open(loose, "w", encoding="utf-8") as f:
                f.write(good)
            os.chmod(loose, 0o664)
            self.assertIn("another user can change it", " ".join(new.check(loose, run=True)))
            repo = os.path.join(tmp, "repo")
            subprocess.run(["git", "init", "-q", repo], check=True)
            mark, inside = os.path.join(tmp, "ran"), os.path.join(repo, "tools", "p.py")
            os.makedirs(os.path.dirname(inside))
            with open(inside, "w", encoding="utf-8") as f:
                f.write(f"open({mark!r}, 'w').close()\n" + good)
            found = new.check(inside)
            self.assertIn("--run", " ".join(found))
            self.assertFalse(os.path.exists(mark), "a project's file never ran")
            p = _fm_temp(tmp, "new", "check", inside)
            self.assertEqual(p.returncode, 1, p.stdout)
            self.assertFalse(os.path.exists(mark))
            p = _fm_temp(tmp, "new", "check", inside, "--run")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertTrue(os.path.exists(mark), "with --run it does")
            self.assertIn("runs the file", " ".join(_fm_temp(tmp, "new", "-h").stdout.split()))

    def test_fm_new_lists_copies_and_never_overwrites(self):
        import tempfile
        from sampo import new
        with tempfile.TemporaryDirectory() as tmp:
            p = _fm_temp(tmp, "new", "templates", "list")
            self.assertEqual(p.returncode, 0, p.stderr)
            for name in ("web", "scene", "panel"):
                self.assertRegex(p.stdout, rf"(?m)^\s*{name}\b")
            p = _fm_temp(tmp, "new", "web", "site")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(read_text(os.path.join(tmp, "site", "index.html")), read_text(new.source("web")))
            p = _fm_temp(tmp, "new", "web", "site")
            self.assertEqual(p.returncode, 1, "a second copy never overwrites the first")
            self.assertIn("--force", p.stderr)
            p = _fm_temp(tmp, "new", "panel")
            self.assertEqual(p.returncode, 0, p.stderr)
            panel = os.path.join(tmp, "fh", "tui", "panel.py")  # where fm code loads extensions from
            self.assertTrue(os.path.isfile(panel), p.stdout)
            p = _fm_temp(tmp, "new", "check", os.path.join(tmp, "site", "index.html"), panel)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p = _fm_temp(tmp, "new", "nope")
            self.assertEqual(p.returncode, 1)
            self.assertIn("web", p.stderr)
            os.makedirs(os.path.join(tmp, "s2"))  # a link planted where the copy lands, pointing nowhere yet
            link, target = os.path.join(tmp, "s2", "index.html"), os.path.join(tmp, "elsewhere.html")
            os.symlink(target, link)
            self.assertEqual(_fm_temp(tmp, "new", "web", "s2").returncode, 1, "a link there counts as a file")
            p = _fm_temp(tmp, "new", "web", "s2", "--force")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertFalse(os.path.islink(link) or os.path.exists(target), "the link replaced, not written through")


class HelpAnswers(unittest.TestCase):
    """T-1519: 'can Foreman do X?' is answered from fm help: the commands whose help says so, or a plain no."""

    def test_the_commands_whose_help_answers_the_question(self):
        from sampo import recall
        self.assertEqual(recall.can("Can Foreman scaffold an MCP server?")[0][0], "mcp")
        self.assertEqual(recall.can("can it start me from a web page template")[0][0], "new")
        self.assertEqual(recall.can("can foreman bake a cake"), [])
        self.assertEqual(recall.can("can foreman do it?"), [], "a question of stop words names nothing")

    def test_fm_help_with_words_answers_and_says_no_plainly(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p = _fm_temp(tmp, "help", "can", "foreman", "notify", "me", "when", "a", "run", "finishes?")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("fm notify", p.stdout)
            p = _fm_temp(tmp, "help", "bake", "a", "cake")
            self.assertEqual(p.returncode, 1)
            self.assertIn("sampo help --all", p.stdout)
            p = _fm_temp(tmp, "help", "can", "foreman", "scaffold", "an", "mcp", "server")
            self.assertTrue(all(len(ln) <= 100 for ln in p.stdout.splitlines()), p.stdout)
            self.assertIn("scaffold", next(ln for ln in p.stdout.splitlines() if "fm mcp" in ln), "the matched words")
            p = _fm_temp(tmp, "help", "--all", "scaffold")
            self.assertEqual(p.returncode, 1, "--all lists everything; words ask a question: not both")
            self.assertIn("--all", p.stderr)
            p = _fm_temp(tmp, "help", "can", "it", "do", "that?")
            self.assertEqual(p.returncode, 1)
            self.assertIn("nothing to look up", p.stderr)


class CardDates(unittest.TestCase):
    """T-1519: a library card may carry `verified: YYYY-MM-DD`, the day someone ran its Verify commands; fm lib check
    holds the field to a real, past date and notes one over a year old."""

    def test_a_verified_date_is_held_to_a_real_past_day(self):
        import datetime
        import tempfile
        from sampo import lib as slib
        card = read_text(os.path.join(slib.CARDS, "tools", "jq.md"))
        today = datetime.date.today()
        cases = {"2026-13-01": "not a date", (today + datetime.timedelta(days=2)).isoformat(): "in the future",
                 "2020-01-01": None, today.isoformat(): None,
                 (today + datetime.timedelta(days=1)).isoformat(): None}  # a day ahead: another time zone's today
        for value, problem in cases.items():
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, "tools"))
                with open(os.path.join(tmp, "tools", "jq.md"), "w", encoding="utf-8") as f:
                    bare = re.sub(r"(?m)^verified:.*\n", "", card)
                    f.write(bare.replace("\n---\n", f"\nverified: {value}\n---\n", 1))
                problems, notes = slib.lint(tmp)
                if problem:
                    self.assertEqual(len(problems), 1, problems)
                    self.assertIn(problem, problems[0])
                else:
                    self.assertEqual(problems, [], value)
                self.assertEqual(any("over a year ago" in n for n in notes), value == "2020-01-01", notes)

    def test_fm_lib_show_says_when_a_card_was_verified(self):
        import tempfile
        from sampo import lib as slib
        dated = [x for x in slib.cards() if x.get("verified")]
        self.assertTrue(dated, "at least one card has been verified")
        with tempfile.TemporaryDirectory() as tmp:
            p = _fm_temp(tmp, "lib", "show", dated[0]["name"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn(f"Verified {dated[0]['verified']}", p.stdout)


class Logo(unittest.TestCase):  # T-2041
    def test_the_mark_is_a_small_self_contained_square_svg_the_readme_shows(self):
        import xml.etree.ElementTree as ET
        root_dir = os.path.dirname(PLUGIN)
        path = os.path.join(root_dir, "site", "assets", "foreman.svg")
        # T-5283: the old path is a link to the Runestone icon (sampo.svg's target), so the checks read what it points at
        self.assertTrue(os.path.islink(path), "the old path links to the logo")
        self.assertEqual(os.path.realpath(path), os.path.realpath(os.path.join(root_dir, "design", "sampo", "logo", "icon-16.svg")))
        text = read_text(path)
        self.assertLess(len(text.encode()), 2048, "a favicon-sized mark stays small")
        svg = ET.fromstring(text)
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(svg.tag, ns + "svg")
        self.assertEqual(svg.get("viewBox"), "0 0 16 16", "square, so it fits a favicon, an avatar and the README")
        self.assertEqual(svg.findtext(ns + "title"), "Sampo", "screen readers name it")
        self.assertIsNone(svg.find(f".//{ns}text"), "no text: fonts differ by host, so the mark is all paths")
        self.assertNotIn("href", text, "nothing loaded from elsewhere")
        self.assertEqual(re.findall(r"url\((?!#)", text), [], "only in-file gradients")
        self.assertIn("design/sampo/logo/readme-header-dark.svg", read_text(os.path.join(root_dir, "README.md")))  # T-2760: the Runestone header replaced the hard hat


class ReadmeShape(unittest.TestCase):  # T-2052
    root = os.path.dirname(PLUGIN)

    def visible_lines(self, text):
        # What a reader sees without expanding anything: prose, tables, headings; no folded <details> or code.
        text = re.sub(r"(?s)<details>.*?</details>", "", text)
        text = re.sub(r"(?s)```.*?```", "", text)
        return [l for l in text.splitlines() if l.strip()]

    def test_the_readme_is_scannable_not_a_wall_of_text(self):
        lines = self.visible_lines(read_text(os.path.join(self.root, "README.md")))
        words = sum(len(re.sub(r"<[^>]+>|\]\([^)]*\)|[|*`#\[\]-]", " ", l).split()) for l in lines)
        self.assertLessEqual(words, 2000, "fold the depth into <details> or the docs")  # tables count too
        prose = [l for l in lines if not l.lstrip().startswith(("<", "|", "#"))]
        self.assertLessEqual(sum(len(l.split()) for l in prose), 1000, "say it in a table or a diagram")
        longest = max((l for l in lines if not l.lstrip().startswith("<")), key=len)
        self.assertLessEqual(len(longest), 300, f"split this paragraph or table row: {longest[:80]}…")

    def test_the_layout_block_rows_start_their_text_in_one_column(self):  # T-3300: a row one space off
        text = read_text(os.path.join(self.root, "README.md"))
        block = re.search(r"(?m)^```\n(BUILD_PROMPT\.md .*?)^```", text, re.S).group(1)
        rows = [l for l in block.splitlines() if l.strip()]
        self.assertGreater(len(rows), 15, "the layout block was found")
        col = re.match(r"\S+ +", rows[0]).end()
        for row in rows:
            name = re.match(r"(.*?\S) {2,}(?=\S)", row)  # the first run of two spaces ends the name
            if name and len(name.group(1)) < col - 1:  # a name past the column (a list of files) sets its own gap
                self.assertEqual(re.match(r".*?\S {2,}", row).end(), col, f"one space off the neighbours: {row[:50]}")

    def test_install_md_names_the_desktop_app_as_install_sh_does(self):  # T-3300: Sampo Desktop vs Foreman Desktop
        flag = next(l for l in read_text(os.path.join(self.root, "INSTALL.md")).splitlines() if l.lstrip().startswith("| `--desktop`"))
        usage = next(l for l in read_text(os.path.join(self.root, "install.sh")).splitlines() if l.startswith("#   --desktop"))
        name = re.search(r"install (\w+ Desktop)", usage).group(1)
        self.assertIn(name, flag)
        self.assertNotIn("Sampo Desktop", flag)

    def test_every_image_exists_and_the_diagrams_are_safe_self_contained_tiles(self):
        import xml.etree.ElementTree as ET
        ns = "{http://www.w3.org/2000/svg}"
        for doc in ("README.md", "MASTER.md"):
            text = read_text(os.path.join(self.root, doc))
            srcs = [s for s in re.findall(r'src="([^"]+)"', text) if not s.startswith("http")]
            for src in srcs:
                self.assertTrue(os.path.exists(os.path.join(self.root, src)), f"{doc}: missing {src}")
            # T-3853: hand-drawn tiles in site/, and the ones sampo readme diagram draws from a spec in docs/assets/
            diagrams = [s for s in srcs if s.startswith(("site/assets/diagrams/", "docs/assets/diagrams/"))]
            self.assertGreaterEqual(len(diagrams), 3 if doc == "README.md" else 1, doc)
        folders = [os.path.join(self.root, *d) for d in (("site", "assets", "diagrams"), ("docs", "assets", "diagrams"))]
        for path in (os.path.join(d, n) for d in folders if os.path.isdir(d) for n in os.listdir(d) if n.endswith(".svg")):
            name = os.path.basename(path)
            text = read_text(path)
            svg = ET.fromstring(text)
            self.assertTrue(svg.findtext(ns + "title"), f"{name}: screen readers need a title")
            self.assertTrue(svg.get("viewBox"), f"{name}: scales with the page")
            for bad in ("href", "<script", "@import", "<foreignObject"):
                self.assertNotIn(bad, text, f"{name}: nothing loaded or run from elsewhere")
            self.assertEqual(re.findall(r"url\((?!#)", text), [], f"{name}: only in-file gradients")
            tile = svg.find(ns + "rect")
            self.assertEqual(tile.get("width"), svg.get("viewBox").split()[2], f"{name}: opens on its own tile")
            self.assertNotIn(tile.get("fill"), (None, "none"), f"{name}: an opaque tile reads on light and dark pages")


class MasterShape(unittest.TestCase):  # T-2053
    root = os.path.dirname(PLUGIN)

    def section(self, text, n):
        return re.search(rf"(?ms)^## {n}\. .*?(?=^## \d+\. |\Z)", text).group(0)

    def test_master_sections_are_grouped_folded_and_keep_every_note(self):
        text = read_text(os.path.join(self.root, "MASTER.md"))
        ops = self.section(text, 9)
        groups = re.findall(r"(?m)^### (.+)$", ops)
        self.assertGreaterEqual(len(groups), 8, "section 9 needs ### groups for fm outline")
        for g in groups:  # the map table links every group
            self.assertIn("(#" + re.sub(r"[^a-z0-9 -]", "", g.lower()).replace(" ", "-") + ")", ops, g)
        for g, count in re.findall(r"(?m)^\| \[([^\]]+)\]\(#[^)]*\) \| .* \| (\d+) \|$", ops):  # the map's count is true
            body = re.search(rf"(?ms)^### {re.escape(g)}$(.*?)(?=^### |\Z)", ops).group(1)
            self.assertEqual(len(re.findall(r"(?m)^- ", body)), int(count), f"{g}: the map table's count")
        notes = re.findall(r"(?m)^- .*$", ops)
        self.assertGreaterEqual(len(notes), 152, "a note was dropped")  # T-2053: 152 when grouped
        self.assertEqual(len(notes), len(set(notes)), "a note is there twice")
        for m in re.finditer(r"</summary>", text):  # GitHub renders markdown inside only after a blank line
            self.assertTrue(text[m.end():].startswith("\n\n"), text[max(0, m.start() - 40):m.end()])
        for m in re.finditer(r"</details>", text):
            self.assertTrue(text[:m.start()].endswith("\n\n"), text[max(0, m.start() - 40):m.end()])
        self.assertGreaterEqual(len(re.findall(r"(?m)^### ", self.section(text, 3))), 4, "section 3 by area")
        self.assertIn("(docs/map/guide-1.md#11-deviations-from-build_promptmd)", self.section(text, 11))  # its table moved there
        guide = read_text(os.path.join(self.root, "docs", "map", "guide-1.md"))
        self.assertRegex(guide.split("### 11. Deviations from BUILD_PROMPT.md\n", 1)[1], r"(?m)\A\n\| Deviation \| Why \|$")

    def test_install_md_has_a_flags_table(self):
        text = read_text(os.path.join(self.root, "INSTALL.md"))
        flags = set(re.findall(r"(?m)^\s*\| `(--[a-z-]+)", text))
        self.assertTrue({"--no-plugins", "--no-mod", "--no-wiring", "--bypass", "--no-bypass"} <= flags, flags)


class MapShards(unittest.TestCase):  # T-2915: MASTER.md opens whole in one Read; its File map and Operations live in shards
    root = os.path.dirname(PLUGIN)

    def files(self):
        from sampo import core
        return [os.path.join(self.root, "MASTER.md")] + core.map_shards(self.root)

    def test_master_and_each_shard_fit_one_read_and_no_line_is_cut(self):
        shards = self.files()
        self.assertGreater(len(shards), 4, "the File map and Operations moved into docs/map shards")
        for path in shards:
            text = read_text(path)
            with self.subTest(path=os.path.relpath(path, self.root)):
                self.assertLessEqual(len(text.encode("utf-8")), 90000, "split this file")
                self.assertEqual([n for n, ln in enumerate(text.splitlines(), 1) if len(ln) > 2000], [], "Read cuts these lines")

    def test_no_shard_describes_a_module_in_two_entries(self):  # T-8134 (T-5366): two merged lanes once left a module twice
        for shard in c.map_shards(os.path.dirname(PLUGIN)):
            keys = re.findall(r"(?m)^- `([\w./]+\.py)`", read_text(shard))
            self.assertEqual(sorted({k for k in keys if keys.count(k) > 1}), [], os.path.basename(shard))

    def test_master_indexes_every_module_and_links_every_shard(self):
        text = read_text(os.path.join(self.root, "MASTER.md"))
        links = set(re.findall(r"\]\((docs/map/[\w.-]+\.md)\)", text))
        self.assertEqual(links, {os.path.relpath(p, self.root) for p in self.files()[1:]}, "an index link per shard")
        mods = [f[:-3] for f in os.listdir(os.path.join(PLUGIN, "lib")) if f.endswith(".py")]  # fmX shims and real fm files
        # T-3516: the module index (### plugin/lib modules) names a shim by the sampo/X.py it re-exports
        # (fmcodebench -> sampo/smithbench.py), as PluginFiles does; a bare fmX there, or a prose mention elsewhere, is no name
        start = text.index("\n### plugin/lib modules\n")
        index = text[start:text.index("\n### ", start + 1)]
        def named(m):
            shim = re.search(r"the module is sampo\.(\w+)\.", read_text(os.path.join(PLUGIN, "lib", m + ".py"))[:400])
            return rf"\bsampo/{shim[1]}\.py\b" if shim else rf"\b{m}\b"
        self.assertEqual([m for m in sorted(mods) if not re.search(named(m), index)], [], "the module index names each module")

    def test_the_train_entry_says_a_left_out_lanes_reach_is_left_to_the_verify(self):  # T-5365
        """The train entry (T-3380, files-lib-6.md) and its continuation lines say the confirm reruns the red names only
        and the left-out lanes' reach is left to the post-merge verify, which files the fix for a merge it finds red."""
        text = read_doc(os.path.join(self.root, "docs", "map", "files-lib-6.md"))
        start = text.index("- `train` (T-3380")
        entry = text[start:text.index("\n- ", start + 1)]  # its continuation lines run to the next bullet
        self.assertIn("the left-out lanes' reach is left to the post-merge verify, which files the fix for a merge it finds red", entry)
        self.assertNotIn("the suite on those + their reach", entry, "T-5365: the confirm no longer reruns the reach")

    def test_the_union_reader_gives_a_check_every_line_it_read_before(self):
        from sampo import core
        union = core.master_text(self.root)
        self.assertTrue(union.startswith(read_text(os.path.join(self.root, "MASTER.md"))))
        for path in self.files()[1:]:
            self.assertIn(read_text(path), union)
        self.assertIn("```bash runnable", core.master_text(self.root, "ops"))

    def test_doctor_names_a_map_file_over_the_read_limits(self):
        import tempfile
        from sampo import doctor
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "docs", "map"))
            with open(os.path.join(tmp, "MASTER.md"), "w") as f:
                f.write("# m\n[gone](docs/map/files-9.md)\n" + "x" * 2001 + "\n")
            with open(os.path.join(tmp, "docs", "map", "ops-1.md"), "w") as f:
                f.write("short\n")
            bad = " ".join(doctor.map_shape(tmp))
            for want in ("MASTER.md:3", "files-9.md", "ops-1.md"):
                self.assertIn(want, bad)
        self.assertEqual(doctor.map_shape(self.root), [])


BIG = "- `fmbig` (" + "w" * 1888 + ")"  # T-6103: a map bullet of 1900 characters


class MapNearCopies(unittest.TestCase):  # T-5698, T-7383: a module's bullets are distinct facets, never copies of one line
    root = os.path.dirname(PLUGIN)

    @staticmethod
    def near_copies(text):
        """The (module key, first bullet, second bullet) triples of module bullets ("- `key` ...") whose first 150
        characters match: a merge that keeps both sides lists that module twice, one copy stale."""
        first, pairs = {}, []
        for ln in text.splitlines():
            m = re.match(r"- `([^`]+)`", ln)  # a key with no closing backtick is no module bullet, never an IndexError
            if m:
                k = (m.group(1), ln[:150])
                if k in first:
                    pairs.append((k[0], first[k], ln))
                else:
                    first[k] = ln
        return pairs

    def test_near_copy_two_bullets_of_one_module_whose_first_150_characters_match_are_refused(self):
        same = "- `fmx` (T-1: " + "words " * 40
        self.assertEqual(len(self.near_copies(same + "\n" + same + " more\n")), 1)
        self.assertEqual(self.near_copies(same + "\n" + "- `fmx` (T-2: a different first line)\n"), [])
        self.assertEqual(self.near_copies(same + "\n" + "- `fmy` " + same[len("- `fmx` "):] + "\n"), [], "one module's pair only")

    def test_near_copy_no_map_shard_lists_a_module_bullet_twice_within_its_first_150_characters(self):
        from sampo import core
        shards = core.map_shards(self.root)
        self.assertGreater(len(shards), 4, "the File map and Operations moved into docs/map shards")
        for path in shards:
            with self.subTest(path=os.path.relpath(path, self.root)):
                self.assertEqual(self.near_copies(read_text(path)), [])

    def test_near_copy_the_fmselfcheck_bullet_is_listed_once_in_files_lib_4(self):  # T-5698: trunk listed it twice
        text = read_text(os.path.join(self.root, "docs", "map", "files-lib-4.md"))
        self.assertEqual(len([ln for ln in text.splitlines() if ln.startswith("- `sampo/selfcheck.py`")]), 1)  # T-3516: named by its module

    def test_same_key_shards_list_each_module_key_as_one_bullet(self):  # T-7383: a facet is a continuation line, never a twin
        """files-lib-1/2/5/6 listed fmahead, fmlanes, fmguard, train and others as two to six bullets of one key, which
        a keep-both merge could double again (T-6457's _twinned allows what trunk already lists twice). A module's
        further facets are indented lines under its one bullet, so trunk lists no key twice and every twin is refused."""
        from sampo import core
        for path in [*core.map_shards(self.root), os.path.join(self.root, "MASTER.md")]:
            keys = re.findall(r"(?m)^- `([^`]+)`", read_text(path))
            with self.subTest(path=os.path.relpath(path, self.root)):
                self.assertEqual(sorted({k for k in keys if keys.count(k) > 1}), [])


class MapLineSplit(unittest.TestCase):
    """T-6103: a map bullet near the 2000-character limit takes no more text. Two sides that each append a clause to it
    write the lane's version as its own bullet (kept and counted for a read) instead of one line past the limit, and a
    lane whose merge with current trunk breaks MapShards is refused at return (lane precheck), not at land."""

    def git(self, wt, *args):
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", wt, *args],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_the_line_limit_is_one_number_for_doctor_and_the_merge(self):
        from sampo import doctor, mapmerge
        self.assertEqual(len(BIG), 1900)
        self.assertEqual(mapmerge.LINE_CHARS, doctor.MAP_LINE_CHARS)

    def test_a_clause_each_side_appends_to_a_bullet_near_the_limit_is_its_own_bullet(self):
        from sampo import mapmerge
        head = "# Sampo map\n\n"
        base = head + BIG + "\n"
        trunk = head + BIG[:-1] + " " + "t" * 60 + ")\n"  # trunk appends a clause: 1961 characters
        lane = head + BIG[:-1] + " " + "l" * 60 + ")\n"  # the lane appends another at the same place
        text, conflicts = mapmerge.merge(base, trunk, lane, keep_both=True)
        lines = text.splitlines()
        self.assertEqual([ln for ln in lines if len(ln) > 2000], [], "no line the Read cuts")
        self.assertIn(trunk.splitlines()[-1], lines, "trunk's bullet kept")
        self.assertIn(lane.splitlines()[-1], lines, "the lane's clause is its own bullet")
        self.assertEqual(conflicts, 1, "counted, so the train asks for a read of the entry")
        text, conflicts = mapmerge.merge(base, trunk, lane)  # the git driver: markers, never a line past the limit
        self.assertEqual([ln for ln in text.splitlines() if len(ln) > 2000], [])
        self.assertEqual(conflicts, 1)

    def test_appending_a_module_to_a_bullet_near_the_limit_writes_a_new_bullet(self):
        from sampo import train
        text = "# H\n\n" + BIG + "\n</details>\n"
        out = train._append_bullets(text, [("fmnew", ["- `fmnew` (new words)"])])
        self.assertEqual(out, "# H\n\n" + BIG + "\n- `fmnew` (new words)\n</details>\n")
        self.assertEqual([ln for ln in out.splitlines() if len(ln) > 2000], [])

    def _lane_repo(self, lane_line):
        """A repo: main with ops-1 holding one short bullet; the lane (branch lane) adds `lane_line` after it; main then
        retitles the file's first line, a hunk apart, so the lane's merge with trunk is a clean git merge. (trunk's sha,
        the lane worktree)"""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        wt = os.path.join(self._tmp.name, "wt")
        os.makedirs(os.path.join(wt, "docs", "map"))
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        with open(os.path.join(wt, "plugin", "tests", "run.py"), "w") as runner:
            runner.write("raise AssertionError('fixture uses train._shape_run')\n")
        self.git(wt, "init", "-q", "-b", "main")
        ops = os.path.join(wt, "docs", "map", "ops-1.md")

        def commit(text, msg):
            with open(ops, "w", encoding="utf-8") as f:
                f.write(text)
            self.git(wt, "add", "-A")
            self.git(wt, "commit", "-q", "-m", msg)

        head = "# Sampo map\n\n"
        commit(head + "- `fmold` (short)\n", "base")
        self.git(wt, "checkout", "-q", "-b", "lane")
        commit(head + "- `fmold` (short)\n" + lane_line + "\n", "lane")
        self.git(wt, "checkout", "-q", "main")
        commit("# Sampo map (trunk)\n\n- `fmold` (short)\n", "trunk")  # another hunk: the lane's merge with it is clean
        return self.git(wt, "rev-parse", "main"), wt

    def _fake_shape(self, seen):
        def run(path, wall=None, classes=None, keep=None, tests=None, sigs=None):
            seen.append((classes, os.path.isfile(os.path.join(path, "docs", "map", "ops-1.md"))))
            with open(os.path.join(path, "docs", "map", "ops-1.md"), encoding="utf-8") as f:
                text = f.read()
            if "(trunk)" not in text:  # the scratch tree is the lane merged with trunk, not the lane alone
                return "red", "scratch tree lacks trunk"
            if any(len(ln) > 2000 for ln in text.splitlines()):
                return "red", "test_docs.MapShards"
            return "green", ""
        return run

    def test_a_lane_whose_merge_with_trunk_breaks_mapshards_is_refused_at_return(self):
        from sampo import lanes, train
        trunk, wt = self._lane_repo("- `fmlong` (" + "x" * 2100 + ")")
        seen = []
        before = self.git(wt, "rev-parse", "HEAD")
        with mock.patch.object(train, "_shape_run", self._fake_shape(seen)):
            why = lanes._return_shape(wt, "lane", trunk, "T-9")
        self.assertIn("repo-shape", why)
        self.assertIn("MapShards", why)
        self.assertEqual(seen[0][0], " ".join(("test_docs", "test_left_out", "test_rename_aliases", "test_run.EnvClassified",
                                               *c.REPO_SWEEP)),
                         "only the cheap repo-shape classes run at return (T-6158: and the env-classified run; T-10628: and "
                         "the sweeps that read the library's source, as core.REPO_SWEEP lists them; T-2923: and "
                         "test_rename_aliases)")
        self.assertEqual(self.git(wt, "rev-parse", "HEAD"), before, "the lane's worktree is left as it was")
        self.assertEqual(self.git(wt, "status", "--porcelain"), "")

    def test_a_lane_that_merges_green_with_trunk_passes_the_return_check(self):
        from sampo import lanes, train
        trunk, wt = self._lane_repo("- `fmnew` (a short module)")
        seen = []
        with mock.patch.object(train, "_shape_run", self._fake_shape(seen)):
            self.assertEqual(lanes._return_shape(wt, "lane", trunk, "T-9"), "")
        self.assertEqual(len(seen), 1)


class PackOpening(unittest.TestCase):
    """T-5624: the research and refactor skills open their repo look with the one capped pack call, not a Grep then a
    Read of every hit."""

    def test_research_and_refactor_name_graph_pack_budget_as_the_opening(self):
        for skill in ("research", "refactor"):
            text = read_text(os.path.join(PLUGIN, "skills", skill, "SKILL.md"))
            self.assertIn('sampo graph pack "<task words>" --budget 1500', text, skill)
            self.assertNotIn("Grep", text, skill)


class ReviewRules(unittest.TestCase):  # T-3353: the reviewer diffs against the brief's base; a lane is reviewed once, against the integration branch
    def test_the_reviewer_diffs_against_the_base_the_brief_names(self):
        text = read_text(os.path.join(PLUGIN, "agents", "reviewer.md"))
        self.assertIn("Diff against the base the brief names, not the current trunk", text)
        self.assertIn("say so under **Not checked**", text)

    def test_a_lane_is_reviewed_once_against_the_integration_branch_by_the_same_builder(self):
        text = read_text(os.path.join(PLUGIN, "rules", "sampo.md"))
        line = next(x for x in text.splitlines() if "reviewer" in x and "Before `sampo task done`" in x)
        self.assertIn("Review each lane once, against the integration branch", line)
        self.assertIn("back to the same builder, not a new one", line)
        self.assertIn("ask of each fixed limit whether it binds", line)
        self.assertNotIn("foreman", line.lower())


if __name__ == "__main__":
    unittest.main()
