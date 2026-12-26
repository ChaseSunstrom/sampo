"""T-4221 (big tiers part B, T-4219): a big task (XL, HUGE, GIANT) cannot start until its brief holds a full plan whose
structure code checks (sampo big check), and sampo big expand turns the Breakdown into child tasks, idempotently."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
# map-links: plugin/lib/sampo/bigview.py plugin/lib/sampo/kinds.py
import json

from helpers import ForemanTestCase

from sampo import big
from sampo import core as c

DESIGN = ("The parser reads blocks. interface: parse(text) -> list of dicts, in lib/parser.py\n"
          "The runner calls parse. interface: run(blocks) -> int, in lib/runner.py\n"
          "Nothing outside lib/ may change.\n")
C1 = ("[c1] Parser\ntype: FEATURE\ntier: M\nfiles: lib/parser.py, tests/test_parser.py\ncovers: 1\n"
      "criterion: the parser reads one block :: grep -q parse lib/parser.py\nstep: write parse() in lib/parser.py\n")
C2 = ("[c2] Runner\ntype: FEATURE\ntier: S\nfiles: lib/runner.py\ncovers: 2\n"
      "criterion: the runner returns a status :: grep -q run lib/runner.py\n")
C3 = ("[c3] Wire them\ntype: FEATURE\ntier: S\nfiles: lib/parser.py\nafter: c1, c2\ncovers: 3\n"
      "criterion: wired :: grep -q wire lib/parser.py\nstep: wire parse into run\n")
INTEGRATION = "criterion: parse and run work together :: grep -q together lib/runner.py\n"


def breakdown(*blocks):
    return "\n".join(blocks)


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def make(self, tier="XL", acs=3, title="Rework everything"):
        args = ["task", "new", title, "--type", "FEATURE", "--tier", "L", "--ac", "first thing :: true",
                "--step", "write the plan, expand it, land the children"]
        r = self.fm(*args)
        tid = "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))
        for n in range(2, acs + 1):
            self.fm("task", "ac", tid, "add", f"criterion {n} :: true")
        b = c.find_brief(self.p, tid)
        b.meta["tier"] = tier  # part A owns the tier literals the CLI checks
        c.save_brief(self.p, b)
        return tid

    def plan(self, tid, bd=None, design=DESIGN, integration=INTEGRATION):
        for name, text in (("Design", design), ("Breakdown", bd), ("Integration", integration)):
            if text is not None:
                self.fm("task", "set", tid, "--section", name, "--text", text)

    def good(self, tid, **kw):
        self.plan(tid, breakdown(C1, C2, C3), **kw)

    def check(self, tid):
        r = self.fm("big", "check", tid, "--json", check=False)
        return r.returncode, json.loads(r.stdout)

    def problems(self, tid):
        return [f"{x['block']}: {x['problem']}" for x in self.check(tid)[1]["problems"]]

    def kids(self, tid):
        return sorted((b for b in c.load_briefs(self.p) if b.meta.get("parent") == tid), key=lambda b: b.id)


class Check(Base):
    def test_check_a_good_plan_passes_and_gives_the_waves(self):
        tid = self.make()
        self.good(tid)
        code, data = self.check(tid)
        self.assertEqual((code, data["problems"], data["ok"]), (0, [], True))
        self.assertEqual(data["waves"], [["c1", "c2"], ["c3"]])

    def test_check_an_uncovered_criterion_names_it(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2, C3.replace("covers: 3\n", "")))
        code, _ = self.check(tid)
        self.assertEqual(code, 1)
        self.assertTrue(any("criterion 3" in x for x in self.problems(tid)), self.problems(tid))

    def test_check_integration_may_cover_a_criterion(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2, C3.replace("covers: 3\n", "")), integration=INTEGRATION + "covers: 3\n")
        self.assertEqual(self.problems(tid), [])

    def test_check_a_plan_whose_covers_all_sit_in_integration_is_named(self):
        tid = self.make()
        bd = breakdown(C1.replace("covers: 1\n", ""), C2.replace("covers: 2\n", ""), C3.replace("covers: 3\n", ""))
        self.plan(tid, bd, integration=INTEGRATION + "covers: 1, 2, 3\n")
        self.assertTrue(any(x.startswith("Breakdown:") and "no child covers" in x for x in self.problems(tid)),
                        self.problems(tid))

    def test_check_a_child_check_that_reaches_a_service_or_reads_state_is_named(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2.replace("grep -q run lib/runner.py", "kubectl get pods"), C3))
        self.assertTrue(any(x.startswith("c2:") and "reaches a live service" in x for x in self.problems(tid)),
                        self.problems(tid))
        self.plan(tid, breakdown(C1, C2.replace("grep -q run lib/runner.py", "grep -q run .sampo/tasks.json"), C3))
        self.assertTrue(any(x.startswith("c2:") and "reads Sampo's state" in x for x in self.problems(tid)),
                        self.problems(tid))

    def test_check_a_child_above_m_is_named(self):
        tid = self.make()
        self.plan(tid, breakdown(C1.replace("tier: M", "tier: L"), C2, C3))
        self.assertTrue(any(x.startswith("c1:") and "above M" in x for x in self.problems(tid)), self.problems(tid))

    def test_check_a_cycle_and_an_unknown_after_key(self):
        tid = self.make()
        self.plan(tid, breakdown(C1 + "after: c3\n", C2, C3))
        self.assertTrue(any("cycle" in x and "c1" in x and "c3" in x for x in self.problems(tid)), self.problems(tid))
        self.plan(tid, breakdown(C1, C2, C3.replace("after: c1, c2", "after: c1, c9")))
        self.assertTrue(any(x.startswith("c3:") and "c9" in x for x in self.problems(tid)), self.problems(tid))

    def test_check_a_file_shared_in_one_wave_is_a_problem_and_ordering_fixes_it(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2.replace("lib/runner.py", "lib/parser.py"), C3))
        got = self.problems(tid)
        self.assertTrue(any("lib/parser.py" in x and "c1" in x and "c2" in x for x in got), got)
        self.plan(tid, breakdown(C1, C2.replace("lib/runner.py", "lib/parser.py") + "after: c1\n", C3))
        self.assertEqual(self.problems(tid), [])

    def test_check_a_child_needs_a_criterion_that_can_fail(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2.replace("criterion: the runner returns a status :: grep -q run lib/runner.py\n", ""), C3))
        self.assertTrue(any(x.startswith("c2:") and "no criterion" in x for x in self.problems(tid)), self.problems(tid))
        self.plan(tid, breakdown(C1, C2.replace("grep -q run lib/runner.py", "true"), C3))
        self.assertTrue(any(x.startswith("c2:") and "can't fail" in x for x in self.problems(tid)), self.problems(tid))
        self.plan(tid, breakdown(C1, C2.replace(" :: grep -q run lib/runner.py", ""), C3))
        self.assertTrue(any(x.startswith("c2:") and "verify" in x for x in self.problems(tid)), self.problems(tid))

    def test_check_design_and_integration_must_be_filled(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2, C3), design="", integration="")
        got = self.problems(tid)
        self.assertTrue(any(x.startswith("Design:") for x in got), got)
        self.assertTrue(any(x.startswith("Integration:") for x in got), got)
        self.plan(tid, None, integration="covers: 3\n")  # a covers line is no criterion
        self.assertTrue(any(x.startswith("Integration:") and "criterion" in x for x in self.problems(tid)))

    def test_check_the_size_of_the_tier_is_a_warning_naming_the_tier_that_fits(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2.replace("covers: 2", "covers: 2, 3"), ))
        code, data = self.check(tid)
        self.assertEqual(code, 0, data)
        self.assertTrue(any("2 children" in w["problem"] and "L" in w["fix"] for w in data["warnings"]), data["warnings"])

    def test_check_a_malformed_line_names_the_line(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2 + "colour: red\n", C3))
        got = self.problems(tid)
        self.assertTrue(any("colour" in x and "c2" in x for x in got), got)
        self.plan(tid, breakdown("stray words\n" + C1, C2, C3))
        self.assertTrue(any("stray words" in x for x in self.problems(tid)))


class Plan(Base):
    def test_plan_writes_the_skeleton_once_and_never_over_a_filled_section(self):
        tid = self.make()
        r = self.fm("big", "plan", tid)
        b = c.find_brief(self.p, tid)
        for name in ("Design", "Breakdown", "Integration"):
            self.assertIn(name, [h.strip() for h, _ in b.sections])
        self.assertIn("[c1]", b.section("Breakdown"))  # the guide shows one block
        self.assertIn("sampo big check", r.stdout)
        self.assertIn("covered", r.stdout)  # the checks that will be applied
        self.plan(tid, breakdown(C1, C2, C3))
        self.fm("big", "plan", tid)
        self.assertIn("[c3]", c.find_brief(self.p, tid).section("Breakdown"))
        self.assertEqual(big.parse_blocks(c.find_brief(self.p, tid).section("Breakdown"))[1], [])

    def test_plan_of_an_unfilled_skeleton_is_still_a_problem(self):
        tid = self.make()
        self.fm("big", "plan", tid)
        got = self.problems(tid)
        self.assertTrue(any(x.startswith("Breakdown:") for x in got), got)
        self.assertTrue(any(x.startswith("Design:") for x in got), got)

    def test_plan_refuses_a_task_that_is_not_big(self):
        tid = self.make(tier="M")
        r = self.fm("big", "plan", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("XL", r.stdout + r.stderr)


class Gate(Base):
    def refused(self, tid):
        r = self.fm("focus", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        return r.stdout + r.stderr

    def test_gate_refuses_a_big_task_with_no_plan_naming_the_verbs(self):
        tid = self.make()
        out = self.refused(tid)
        self.assertIn(f"sampo big check {tid}", out)
        self.assertIn("Breakdown", out)

    def test_gate_refuses_an_uncovered_criterion(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2, C3.replace("covers: 3\n", "")))
        self.assertIn("criterion 3", self.refused(tid))

    def test_gate_refuses_a_child_above_m(self):
        tid = self.make()
        self.plan(tid, breakdown(C1.replace("tier: M", "tier: L"), C2, C3))
        self.assertIn("above M", self.refused(tid))

    def test_gate_refuses_a_cycle(self):
        tid = self.make()
        self.plan(tid, breakdown(C1 + "after: c3\n", C2, C3))
        self.assertIn("cycle", self.refused(tid))

    def test_gate_refuses_a_file_shared_in_a_wave(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2.replace("lib/runner.py", "lib/parser.py"), C3))
        self.assertIn("lib/parser.py", self.refused(tid))

    def test_gate_shows_three_problems_and_counts_the_rest(self):
        tid = self.make()
        self.plan(tid, breakdown(C1.replace("tier: M", "tier: L"), C2.replace("lib/runner.py", "lib/parser.py"), C3),
                  design="", integration="")
        out = self.refused(tid)
        self.assertRegex(out, r"\(\+\d+ more\)")

    def test_gate_passes_a_good_plan_and_next_says_focus(self):
        tid = self.make()
        self.good(tid)
        self.assertEqual([g for g in c.plan_gaps(c.find_brief(self.p, tid)) if "plan" in g], [])
        # a big tier is at least L (T-4220): the reading and the risks are still its own sections, and it waits for a yes;
        # its Design is its approach, never asked for twice
        gaps = c.plan_gaps(c.find_brief(self.p, tid))
        self.assertTrue(any(g.startswith("Interpretation") for g in gaps), gaps)  # T-4492: the shape follows the name
        self.assertFalse(any(g.startswith("Approach") for g in gaps), gaps)
        self.assertTrue(any(g.startswith("approval") for g in gaps), gaps)
        self.fm("task", "set", tid, "--section", "Interpretation", "--text",
                "Reading 1: rework all three parts. Reading 2: only the parser; ruled out, the criteria name all three.")
        self.fm("task", "set", tid, "--section", "Risks and rollback", "--text", "a child breaks main: revert its merge")
        self.fm("task", "set", tid, "--section", "Build vs reuse", "--text", "reuses the parser; nothing else fits")
        self.fm("task", "set", tid, "approved=true")
        self.fm("focus", tid)
        self.assertEqual(c.find_brief(self.p, tid).status, "active")

    def test_gate_next_says_to_write_the_full_plan(self):
        tid = self.make()
        out = c.next_action(c.find_brief(self.p, tid))
        self.assertIn(f"write the full plan: sampo big plan {tid}", out)

    def test_gate_leaves_s_m_and_l_alone(self):
        for tier in ("S", "M", "L"):
            tid = self.make(tier=tier)
            self.assertEqual([g for g in c.plan_gaps(c.find_brief(self.p, tid)) if "full plan" in g], [], tier)


class Expand(Base):
    def test_expand_makes_the_children_with_links_order_scope_and_criteria(self):
        tid = self.make()
        self.good(tid)
        data = json.loads(self.fm("big", "expand", tid, "--json").stdout)
        kids = self.kids(tid)
        self.assertEqual(len(kids), 3)
        by = {k.title: k for k in kids}
        k1, k2, k3 = by["Parser"], by["Runner"], by["Wire them"]
        self.assertEqual(data["created"], {"c1": k1.id, "c2": k2.id, "c3": k3.id})
        self.assertEqual((k1.meta["parent"], k1.tier, k1.type, k1.status), (tid, "M", "FEATURE", "planned"))
        self.assertEqual(k1.meta["scope"], ["lib/parser.py", "lib/runner.py"][:0] + ["lib/parser.py", "tests/test_parser.py"])
        self.assertEqual(k3.meta["depends_on"], sorted([k1.id, k2.id]))
        self.assertEqual(k1.meta["depends_on"], [])
        self.assertEqual([a.n for a in k1.acceptance()], [1])
        self.assertEqual(dict(k1.verify_cmds())[1], "grep -q parse lib/parser.py")
        self.assertEqual([s.text for s in k1.steps()], ["write parse() in lib/parser.py"])
        self.assertTrue(k2.steps(), "a block with no step lines still gets one")
        interp = k1.section("Interpretation")
        self.assertIn("parse(text) -> list of dicts", interp)  # the Design's interface line that names its file
        self.assertNotIn("run(blocks)", interp)
        parent = c.find_brief(self.p, tid)
        self.assertEqual(sorted(parent.meta["depends_on"]), sorted(k.id for k in kids))
        rec = parent.section("Children")
        self.assertIn(f"c1 → {k1.id}", rec)
        self.assertIn(f"c3 → {k3.id}", rec)

    def test_expand_children_can_be_focused_and_inherit_context_and_source(self):
        tid = self.make()
        self.good(tid)
        b = c.find_brief(self.p, tid)
        b.set_section("Raw request", "> FEATURE: rework\n> CONTEXT: the old way is gone\n> MUST: keep the API\n> NEVER: touch lib/old.py\n")
        c.save_brief(self.p, b)
        self.fm("big", "expand", tid)
        k1 = next(k for k in self.kids(tid) if k.title == "Parser")
        raw = k1.section("Raw request")
        for line in ("CONTEXT: the old way is gone", "MUST: keep the API", "NEVER: touch lib/old.py"):
            self.assertIn(line, raw)
        self.assertEqual(k1.meta["source"], c.find_brief(self.p, tid).meta["source"])
        self.assertEqual([g for g in c.plan_gaps(k1)], [])

    def test_expand_a_medium_child_with_no_step_line_names_its_files_and_can_be_focused(self):  # T-8920
        tid = self.make()
        self.good(tid)
        self.plan(tid, breakdown(C1.replace("step: write parse() in lib/parser.py\n", ""), C2, C3))
        self.fm("big", "expand", tid)
        k1 = next(k for k in self.kids(tid) if k.title == "Parser")
        self.assertIn("(in lib/parser.py, tests/test_parser.py)", k1.steps()[0].text)
        self.assertEqual([g for g in c.plan_gaps(k1)], [])

    def test_expand_a_second_run_makes_nothing(self):
        tid = self.make()
        self.good(tid)
        self.fm("big", "expand", tid)
        before = [k.id for k in self.kids(tid)]
        data = json.loads(self.fm("big", "expand", tid, "--json").stdout)
        self.assertEqual(data["created"], {})
        self.assertEqual([k.id for k in self.kids(tid)], before)
        self.assertEqual(len([b for b in c.load_briefs(self.p)]), 4)

    def test_expand_dry_run_creates_nothing(self):
        tid = self.make()
        self.good(tid)
        r = self.fm("big", "expand", tid, "--dry-run")
        self.assertEqual(self.kids(tid), [])
        self.assertIn("c1", r.stdout)
        self.assertEqual(c.find_brief(self.p, tid).section("Children").strip(), "")

    def test_expand_an_edited_breakdown_adds_only_the_new_block(self):
        tid = self.make()
        self.good(tid)
        self.fm("big", "expand", tid)
        before = {k.id for k in self.kids(tid)}
        c4 = ("[c4] Docs\ntype: FEATURE\ntier: S\nfiles: docs/x.md\nafter: c3\ncovers: 1\n"
              "criterion: documented :: grep -q docs docs/x.md\n")
        self.plan(tid, breakdown(C1, C2, C3, c4))
        data = json.loads(self.fm("big", "expand", tid, "--json").stdout)
        self.assertEqual(list(data["created"]), ["c4"])
        new = [k for k in self.kids(tid) if k.id not in before]
        self.assertEqual(len(new), 1)
        k3 = next(k for k in self.kids(tid) if k.title == "Wire them")
        self.assertEqual(new[0].meta["depends_on"], [k3.id])
        self.assertIn(new[0].id, c.find_brief(self.p, tid).meta["depends_on"])

    def test_expand_refuses_to_drop_a_child_that_has_started(self):
        tid = self.make()
        self.good(tid)
        self.fm("big", "expand", tid)
        k2 = next(k for k in self.kids(tid) if k.title == "Runner")
        k2.meta["status"] = "active"
        c.save_brief(self.p, k2)
        self.plan(tid, breakdown(C1, C3.replace("after: c1, c2", "after: c1").replace("covers: 3", "covers: 2, 3")))
        r = self.fm("big", "expand", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(k2.id, r.stdout + r.stderr)
        self.assertIn("c2", r.stdout + r.stderr)

    def test_expand_a_dropped_child_that_never_started_is_named_not_destroyed(self):
        tid = self.make()
        self.good(tid)
        self.fm("big", "expand", tid)
        k2 = next(k for k in self.kids(tid) if k.title == "Runner")
        self.plan(tid, breakdown(C1, C3.replace("after: c1, c2", "after: c1").replace("covers: 3", "covers: 2, 3")))
        r = self.fm("big", "expand", tid)
        self.assertIn(k2.id, r.stdout)
        self.assertEqual(c.find_brief(self.p, k2.id).status, "planned")

    def test_expand_a_changed_block_of_an_existing_child_is_reported(self):
        tid = self.make()
        self.good(tid)
        self.fm("big", "expand", tid)
        self.plan(tid, breakdown(C1.replace("covers: 1", "covers: 1\ncriterion: more :: grep -q more lib/parser.py"), C2, C3))
        r = self.fm("big", "expand", tid)
        self.assertIn("changed", r.stdout)

    def test_expand_refuses_while_check_has_problems(self):
        tid = self.make()
        self.plan(tid, breakdown(C1, C2))
        r = self.fm("big", "expand", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("criterion 3", r.stdout + r.stderr)
        self.assertEqual(self.kids(tid), [])

    def scoped(self, *scope):
        tid = self.make()
        b = c.find_brief(self.p, tid)
        b.meta["scope"] = list(scope)
        c.save_brief(self.p, b)
        self.good(tid)
        return tid

    def test_children_cover_expand_refuses_a_parent_file_no_block_names(self):  # T-8994
        tid = self.scoped("lib/parser.py", "lib/runner.py", "lib/extra.py")
        r = self.fm("big", "expand", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("lib/extra.py", r.stdout + r.stderr, "the refusal names the uncovered file")
        self.assertEqual(self.kids(tid), [], "a refused expand makes no child")

    def test_children_cover_a_bare_glob_files_token_is_refused_not_taken_as_covering_every_file(self):  # T-8994 review
        tid = self.scoped("lib/parser.py", "lib/runner.py", "lib/extra.py")
        self.plan(tid, breakdown(C1.replace("files: lib/parser.py, tests/test_parser.py", "files: *"), C2, C3))
        r = self.fm("big", "expand", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("files token '*'", r.stdout + r.stderr, "the plan check names the bare glob")
        self.assertEqual(self.kids(tid), [], "a refused expand makes no child")

    def test_children_cover_expand_with_every_parent_file_in_a_block_makes_the_children(self):  # T-8994
        tid = self.scoped("lib/parser.py", "lib/runner.py", "tests/")
        r = self.fm("big", "expand", tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.kids(tid)), 3)

    def test_children_cover_a_second_expand_of_made_children_is_not_refused(self):  # T-8994: an in-flight parent keeps working
        tid = self.scoped("lib/parser.py", "lib/runner.py")
        self.fm("big", "expand", tid)
        b = c.find_brief(self.p, tid)
        b.meta["scope"] = ["lib/parser.py", "lib/runner.py", "lib/extra.py"]
        c.save_brief(self.p, b)
        r = self.fm("big", "expand", tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


MILESTONES = ("[m1] Parsing lands\ntier: XL\noutcome: the parser exists and reads every block\ncovers: 1\n\n"
              "[m2] Running lands\ntier: HUGE\noutcome: blocks run end to end\nafter: m1\ncovers: 2, 3\n")


class ExpansionCriteria(Base):
    def test_expanding_61_rows_retains_eight_distinct_description_command_pairs_once_in_order(self):
        tid = self.make()
        # Same requirement with different commands, and same command for different requirements.
        pairs = [(f"parser case {i // 2}", f"grep -q token{i % 2} lib/parser.py") for i in range(8)]
        rows = "".join(f"criterion: {text} :: {cmd}\n" for text, cmd in (pairs * 8)[:61])
        block = C1.partition("criterion:")[0] + rows
        self.plan(tid, breakdown(block, C2, C3))
        self.fm("big", "expand", tid)
        kid = next(k for k in self.kids(tid) if k.title == "Parser")
        self.assertEqual(len(kid.verify_cmds()), 8)
        self.assertEqual([(c.strip_verify(a.text), c.verify_of(a.text)) for a in kid.acceptance()], pairs)
        self.assertEqual(self.fm_json("big", "expand", tid)["created"], {})
        self.assertEqual(len(self.kids(tid)), 3)

    def test_milestone_keeps_parent_numbering_and_coalesces_only_identical_pairs(self):
        tid = self.make(tier="GIANT")
        parent = c.find_brief(self.p, tid)
        parent.add_ac("criterion 2", "true")
        c.save_brief(self.p, parent)
        self.plan(tid, MILESTONES.replace("covers: 2, 3", "covers: 2, 3, 4"))
        self.fm("big", "expand", tid)
        kid = next(k for k in self.kids(tid) if k.title == "Running lands")
        self.assertEqual([c.strip_verify(a.text) for a in kid.acceptance()], ["criterion 2", "criterion 3"])
        self.assertEqual([a.n for a in c.find_brief(self.p, tid).acceptance()], [1, 2, 3, 4])


class Giant(Base):
    def test_giant_check_passes_with_outline_only_milestones(self):
        tid = self.make(tier="GIANT")
        self.plan(tid, MILESTONES)
        code, data = self.check(tid)
        self.assertEqual((code, data["problems"]), (0, []), data)
        self.assertEqual(data["waves"], [["m1"], ["m2"]])

    def test_giant_a_milestone_must_be_xl_or_huge(self):
        tid = self.make(tier="GIANT")
        self.plan(tid, MILESTONES.replace("tier: XL", "tier: M"))
        self.assertTrue(any(x.startswith("m1:") and "XL or HUGE" in x for x in self.problems(tid)), self.problems(tid))

    def test_T4304_expand_says_milestones_and_children_in_the_plural_by_count(self):
        tid = self.make(tier="GIANT")
        self.plan(tid, MILESTONES)
        self.assertIn("made 2 milestones,", self.fm("big", "expand", tid).stdout)
        tid = self.make()
        self.good(tid)
        self.assertIn("made 3 children,", self.fm("big", "expand", tid).stdout)

    def test_giant_expands_to_milestone_children_whose_plans_come_later(self):
        tid = self.make(tier="GIANT")
        self.plan(tid, MILESTONES)
        data = json.loads(self.fm("big", "expand", tid, "--json").stdout)
        kids = {k.title: k for k in self.kids(tid)}
        m1, m2 = kids["Parsing lands"], kids["Running lands"]
        self.assertEqual((m1.tier, m2.tier, m1.status, m2.status), ("XL", "HUGE", "planned", "planned"))
        self.assertEqual(m2.meta["depends_on"], [m1.id])
        self.assertEqual(data["created"], {"m1": m1.id, "m2": m2.id})
        self.assertIn("the parser exists and reads every block", m1.section("Interpretation") + m1.section("Raw request"))
        for m in (m1, m2):
            self.assertEqual(m.section("Breakdown").strip(), "")  # its own plan is written when it starts
            self.assertEqual(m.meta["parent"], tid)
        # not startable until its own full plan is written
        r = self.fm("focus", m1.id, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"sampo big check {m1.id}", r.stdout + r.stderr)
        self.assertIn(f"write the full plan: sampo big plan {m1.id}", c.next_action(m1))
        # a second run makes none
        self.assertEqual(json.loads(self.fm("big", "expand", tid, "--json").stdout)["created"], {})


def block(key, files, tier="S", after="", covers="1", extra=""):
    return (f"[{key}] Block {key}\ntier: {tier}\nfiles: {files}\n" + (f"after: {after}\n" if after else "")
            + f"covers: {covers}\ncriterion: ok :: grep -q x {key}.py\n{extra}")


class Overlap(Base):
    """The review of T-4221: what counts as one shared file, and which pairs the check looks at."""

    def test_T4304_index_limits_checks_for_disjoint_files_and_globs_in_one_source_tree(self):
        from unittest import mock
        for prefix in ("", "src/"):
            blocks = [{"key": f"k{i}", "after": [], "files": [f"{prefix}pkg{i}/a.py", f"{prefix}pkg{i}/src/*.py"]}
                      for i in range(199)]
            blocks.append({"key": "kx", "after": [], "files": [prefix + "pkg7/"]})
            calls = 0

            def counted(f, g):
                nonlocal calls
                calls += 1
                return check(f, g)
            check = big._clash
            with mock.patch.object(big, "_clash", counted):
                problems = big._shared(blocks)
            self.assertEqual([p["block"] for p in problems], ["k7"])
            self.assertIn("kx", problems[0]["problem"])
            self.assertLess(calls, 2000)

    def test_T4304_index_agrees_with_ordered_pairwise_clashes(self):
        paths = [".", "./src", "src//a.py", "src/./a.py", "src/dir/z", "src/dir", "src/[ab].py", "s*/dir/*",
                 "**/z", "src/a?", "src/?/*.py", "src/*.py", "*", "other/**", "other/Y", "other/y"]
        blocks = [{"key": f"k{i}", "after": [], "files": [path]} for i, path in enumerate(paths)]
        expected = [(f"k{i}", f"k{j}") for i, left in enumerate(paths)
                    for j, right in enumerate(paths) if j > i and big._clash(left, right)]
        self.assertEqual([(p["block"], p["problem"].split(" with ")[-1].split(":")[0])
                          for p in big._shared(blocks)], expected)

    def shared(self, tid, a, b):
        return [x for x in self.problems(tid) if "c1" in x and "c2" in x and ("share" in x or "overlap" in x)]

    def test_gate_clash_counts_a_directory_a_normalised_path_and_a_glob(self):
        for a, b in (("lib/", "lib/a.py"), ("lib//a.py", "lib/a.py"), ("./lib/a.py", "lib/a.py"), ("lib/*.py", "lib/a.py"),
                     ("lib/a.py", "lib/a.py"), ("lib/sub/..", "lib/a.py")):
            self.assertTrue(big._clash(a, b) and big._clash(b, a), (a, b))
        for a, b in (("lib/a.py", "lib/ab.py"), ("lib/a", "lib/ab/x.py"), ("Lib/", "lib/a.py"), ("lib/*.py", "lib/a.txt")):
            self.assertFalse(big._clash(a, b) or big._clash(b, a), (a, b))

    def test_T14866_clash_matches_globs_segment_by_segment_with_double_stars(self):
        for a, b in (("plugin/*/a.py", "plugin/lib/*.py"), ("**/x.py", "plugin/lib/x.py"), ("plugin/**", "plugin/lib/a/b.py"),
                     ("*.py", "a*"), ("a*.py", "*b.py"), ("lib/[ab]*.py", "lib/a*.py")):
            self.assertTrue(big._clash(a, b) and big._clash(b, a), (a, b))
        for a, b in (("a*", "b*"), ("*.py", "*.js"), ("lib/*.py", "src/*.py"), ("lib/*/x.py", "lib/*/y.py"),
                     ("lib/a*", "lib/*b/x"), ("a/**/x", "b/x"), ("lib/*.py", "lib/a.txt")):
            self.assertFalse(big._clash(a, b) or big._clash(b, a), (a, b))

    def test_gate_a_directory_and_a_file_in_it_are_shared_in_one_wave(self):
        tid = self.make()
        self.plan(tid, breakdown(block("c1", "lib/", covers="1"), block("c2", "lib/a.py", covers="2"),
                                 block("c3", "x.py", covers="3", after="c1, c2")))
        got = self.shared(tid, "c1", "c2")
        self.assertTrue(any("lib/" in x and "lib/a.py" in x for x in got), self.problems(tid))

    def test_gate_a_glob_and_a_double_slash_are_shared_too(self):
        tid = self.make()
        for a, b in (("lib/*.py", "lib/a.py"), ("lib//a.py", "lib/a.py")):
            self.plan(tid, breakdown(block("c1", a, covers="1"), block("c2", b, covers="2"),
                                     block("c3", "x.py", covers="3", after="c1, c2")))
            self.assertTrue(self.shared(tid, a, b), (a, b, self.problems(tid)))

    def test_gate_a_pair_in_different_waves_with_no_path_between_them_is_shared(self):
        tid = self.make()
        self.plan(tid, breakdown(block("c1", "f.py", covers="1"), block("c2", "g.py", covers="2"),
                                 block("c3", "f.py", covers="3", after="c2")))
        got = [x for x in self.problems(tid) if "c1" in x and "c3" in x and "f.py" in x]
        self.assertTrue(got, self.problems(tid))
        self.assertIn("after", [y["fix"] for y in self.check(tid)[1]["problems"] if "c3" in y["problem"]][0])

    def test_gate_a_path_between_them_in_either_direction_or_through_a_third_is_not_shared(self):
        tid = self.make()
        self.plan(tid, breakdown(block("c1", "f.py", covers="1"), block("c2", "g.py", covers="2", after="c1"),
                                 block("c3", "f.py", covers="3", after="c2")))
        self.assertEqual(self.problems(tid), [])
        self.plan(tid, breakdown(block("c1", "f.py", covers="1", after="c3"), block("c2", "g.py", covers="2"),
                                 block("c3", "f.py", covers="3", after="c2")))
        self.assertEqual(self.problems(tid), [])


class Comments(Base):
    def test_gate_an_inline_comment_is_stripped_from_the_value_lines_only(self):
        blocks, errs = big.parse_blocks("[c1] T\ntype: FEATURE   # the parent's\ntier: M   # S or M\nfiles: a.py, b.py  # two\n"
                                        "after: c0  # first\ncovers: 1, 2  # both\ncriterion: x :: grep -q '#' f  # keep\n"
                                        "step: do a # b\n")
        self.assertEqual(errs, [])
        x = blocks[0]
        self.assertEqual((x["type"], x["tier"], x["files"], x["after"], x["covers"]),
                         ("FEATURE", "M", ["a.py", "b.py"], ["c0"], [1, 2]))
        self.assertEqual(x["criteria"][0][1], "grep -q '#' f  # keep")
        self.assertEqual(x["steps"], ["do a # b"])
        self.assertEqual(big.parse_blocks("[c1] T\ntier:   # S or M\n")[0][0]["tier"], "")

    def test_gate_a_plan_with_the_docstring_comments_passes(self):
        tid = self.make()
        self.plan(tid, breakdown(C1.replace("tier: M", "tier: M   # S or M"), C2, C3.replace("after: c1, c2", "after: c1, c2  # first")))
        self.assertEqual(self.problems(tid), [])

    def test_gate_a_files_token_with_parentheses_a_root_or_dots_is_named(self):
        for tok in ("(lib/a.py)", "/etc/passwd", "../x.py", "lib/../x.py"):
            blocks, errs = big.parse_blocks(f"[c1] T\nfiles: ok.py, {tok}\n")
            self.assertTrue(any(tok in e["problem"] and e["block"] == "c1" for e in errs), (tok, errs))
        self.assertEqual(big.parse_blocks("[c1] T\nfiles: lib/a.py, lib/*.py\n")[1], [])


class Resume(Base):
    """expand after a hard kill: the child carries its own plan key, so a rerun finds what was made."""

    def run_expand(self, tid, dry=False):
        import contextlib
        import io
        from types import SimpleNamespace
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            big.task_expand(self.p, SimpleNamespace(id=tid, dry_run=dry, json=True))
        return json.loads(buf.getvalue())

    def test_T4304_a_sibling_waits_on_the_new_id_of_a_child_made_again_not_the_old(self):
        import os
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        by_title = {k.title: k for k in self.kids(tid)}
        c1_old, c3 = by_title["Parser"], by_title["Wire them"]
        self.assertIn(c1_old.id, c3.meta["depends_on"])
        os.remove(c1_old.path)
        data = self.run_expand(tid)
        c1_new = data["created"]["c1"]
        c3 = c.find_brief(self.p, c3.id)
        self.assertIn(c1_new, c3.meta["depends_on"])
        self.assertNotIn(c1_old.id, c3.meta["depends_on"])

    def test_T4304_a_dry_run_says_a_lost_children_record_would_be_rewritten(self):
        import os
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        k2 = next(k for k in self.kids(tid) if k.title == "Runner")
        os.remove(k2.path)
        self.assertEqual(self.run_expand(tid, dry=True)["lost"], {"c2": k2.id})
        text = self.fm("big", "expand", tid, "--dry-run").stdout
        self.assertIn(f"{k2.id} was deleted: its Children line would be rewritten", text)
        self.assertIn(k2.id, c.find_brief(self.p, tid).section("Children"))  # and the dry run wrote nothing

    def test_T4304_interruption_between_replacement_and_rewiring_is_retryable(self):
        import os
        from unittest import mock
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        parser, runner, wire = self.kids(tid)
        wire.meta["depends_on"].append("T-9910")  # unrelated manual prerequisite
        c.save_brief(self.p, wire)
        os.remove(parser.path)
        with mock.patch.object(big, "_wire_late", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.run_expand(tid)
        data = self.run_expand(tid)
        self.assertEqual(data["created"], {})
        new_id = data["existing"]["c1"]
        self.assertNotEqual(new_id, parser.id)
        self.assertCountEqual(c.find_brief(self.p, wire.id).meta["depends_on"], [runner.id, new_id, "T-9910"])
        self.assertNotIn(parser.id, c.find_brief(self.p, tid).meta["depends_on"])
        self.assertEqual(self.run_expand(tid)["late"], {})

    def test_T4304_dry_run_reports_a_child_whose_parent_record_was_lost(self):
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        b = c.find_brief(self.p, tid)
        b.set_section("Children", "")
        c.save_brief(self.p, b)
        report = self.run_expand(tid, dry=True)
        self.assertEqual(report["restored"], report["existing"])
        self.assertIn("would be restored", self.fm("big", "expand", tid, "--dry-run").stdout)
        self.assertFalse(c.find_brief(self.p, tid).section("Children").strip())

    def test_expand_a_kill_after_two_children_leaves_a_rerun_the_rest_to_make(self):
        from unittest import mock
        tid = self.make()
        self.good(tid)
        real, n = big._make, []

        def dies(*a, **kw):
            if len(n) == 2:
                raise KeyboardInterrupt("killed")
            n.append(1)
            return real(*a, **kw)
        with mock.patch.object(big, "_make", dies), mock.patch.object(big, "_write_children", lambda *a, **k: None):
            with self.assertRaises(KeyboardInterrupt):
                self.run_expand(tid)
        self.assertEqual(len(self.kids(tid)), 2)
        self.assertEqual(c.find_brief(self.p, tid).section("Children").strip(), "")  # the parent's record never came
        data = self.run_expand(tid)
        self.assertEqual(list(data["created"]), ["c3"])
        self.assertEqual(len(self.kids(tid)), 3)
        self.assertEqual(sorted(k.title for k in self.kids(tid)), ["Parser", "Runner", "Wire them"])
        parent = c.find_brief(self.p, tid)
        self.assertEqual(sorted(parent.meta["depends_on"]), sorted(k.id for k in self.kids(tid)))
        self.assertEqual(self.run_expand(tid)["created"], {})

    def test_expand_a_lost_children_record_is_rebuilt_from_the_children_not_made_again(self):
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        before = [k.id for k in self.kids(tid)]
        b = c.find_brief(self.p, tid)
        b.set_section("Children", "")
        b.meta["depends_on"] = []
        c.save_brief(self.p, b)
        data = self.run_expand(tid)
        self.assertEqual(data["created"], {})
        self.assertEqual(sorted(data["existing"].values()), before)
        self.assertEqual([k.id for k in self.kids(tid)], before)
        parent = c.find_brief(self.p, tid)
        self.assertEqual(sorted(parent.meta["depends_on"]), before)
        self.assertIn(f"c1 → {before[0]}", parent.section("Children"))

    def test_expand_a_child_with_a_deleted_brief_is_made_again_and_the_parent_follows(self):
        import os
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        k2 = next(k for k in self.kids(tid) if k.title == "Runner")
        os.remove(k2.path)
        data = self.run_expand(tid)
        self.assertEqual(list(data["created"]), ["c2"])
        new = data["created"]["c2"]
        self.assertNotEqual(new, k2.id)
        parent = c.find_brief(self.p, tid)
        self.assertNotIn(k2.id, parent.meta["depends_on"])
        self.assertIn(new, parent.meta["depends_on"])
        self.assertNotIn(k2.id, parent.section("Children"))
        self.assertEqual(len(self.kids(tid)), 3)
        self.assertEqual(self.run_expand(tid)["created"], {})

    def test_expand_the_child_carries_its_plan_key_and_signature(self):
        tid = self.make()
        self.good(tid)
        self.run_expand(tid)
        for k in self.kids(tid):
            self.assertTrue(k.meta.get("big_key") and k.meta.get("big_sig"), k.meta)


class Hint(Base):
    def test_plan_hint_names_the_real_task_id(self):
        tid = self.make()
        out = self.fm("big", "plan", tid).stdout
        self.assertIn(f"sampo task set {tid} --section Breakdown", out)
        self.assertNotIn("task set ID", out)


class Bounds(Base):
    def test_a_breakdown_past_the_block_cap_is_one_problem_not_a_quadratic_walk(self):
        tid = self.make()
        blocks = "".join(f"[k{i}] Block {i}\ntier: S\nfiles: f{i}.py\ncovers: 1\ncriterion: ok :: grep -q x f{i}.py\n\n"
                         for i in range(big.MAX_BLOCKS + 5))
        self.plan(tid, blocks)
        self.assertTrue(any("more than" in x for x in self.problems(tid)), self.problems(tid))


class Promote(Base):
    """T-6655 (T-4219 part A's intake words and the L that is really an XL): the user's own `XL:` / `HUGE:` / `GIANT:`
    prefix sets the guessed tier, and an L whose Breakdown lists more than 2 child-sized parts is told to become an XL."""

    def test_promote_a_leading_tier_word_with_a_colon_sets_the_guess(self):
        for text, tier in (("XL: rework the land and the train", "XL"), ("huge: every surface gets a panel", "HUGE"),
                           ("  Giant : a programme of five milestones", "GIANT"),
                           ("XL: migrate the auth schema", "XL")):  # the word wins over the L words
            self.assertEqual(c.guess_tier("FEATURE", text), tier, text)

    def test_promote_the_word_inside_a_sentence_changes_nothing(self):
        for text, tier in (("a huge log file fills the disk", "M"), ("the XL size of the button is wrong", "M"),
                           ("fix the giant: label", "M"), ("Huge refactor of the cache", "M"),
                           ("export the XL: column", "M")):
            self.assertEqual(c.guess_tier("FEATURE", text), tier, text)

    def test_promote_an_l_with_three_parts_is_told_to_become_an_xl(self):
        tid = self.make("L")
        self.plan(tid, breakdown(C1, C2, C3))
        gaps = c.plan_gaps(c.find_brief(self.p, tid))
        self.assertTrue(any("tier=XL" in g and "3" in g for g in gaps), gaps)

    def test_promote_an_l_with_two_parts_or_none_is_left_alone(self):
        tid = self.make("L")
        self.assertFalse(any("tier=XL" in g for g in c.plan_gaps(c.find_brief(self.p, tid))))
        self.plan(tid, breakdown(C1, C2))
        self.assertFalse(any("tier=XL" in g for g in c.plan_gaps(c.find_brief(self.p, tid))))

    def test_promote_an_xl_and_a_started_l_are_not_told(self):
        tid = self.make("XL")
        self.good(tid)
        self.assertFalse(any("tier=XL" in g for g in c.plan_gaps(c.find_brief(self.p, tid))))
        lid = self.make("L")
        self.plan(lid, breakdown(C1, C2, C3))
        b = c.find_brief(self.p, lid)
        b.meta["plan0_at"] = c.now()  # started: not re-gated
        c.save_brief(self.p, b)
        self.assertFalse(any("tier=XL" in g for g in c.plan_gaps(c.find_brief(self.p, lid))))


class TiersSingleSource(ForemanTestCase):
    """T-4299: the big tiers are core's one constant; big.py and bigview.py hold no copy of the names or of is_big."""

    def test_big_tiers_single_source(self):
        import inspect
        import re
        import types

        from sampo import bigview
        self.assertFalse(hasattr(big, "big_tiers"), "big.py keeps its own big_tiers next to core's BIG_TIERS")
        self.assertFalse(hasattr(big, "is_big"), "big.py keeps its own is_big next to core's")
        self.assertEqual([t for t in c.TIERS if c.is_big(types.SimpleNamespace(tier=t))], list(c.BIG_TIERS))
        for mod in (big, bigview):
            src = inspect.getsource(mod)
            self.assertIsNone(re.search(r"[\"']XL[\"'],\s*[\"']HUGE[\"'],\s*[\"']GIANT[\"']", src),
                              f"{mod.__name__} spells the big-tier set itself")
            self.assertNotIn("def big_tiers", src, f"{mod.__name__} keeps its own big_tiers")
