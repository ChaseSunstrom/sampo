"""Shared fixtures for the sampo big plan tests (T-7290): a parent big task, open children to adopt, and a plan file."""
import json
import os

from helpers import ForemanTestCase

from sampo import core as c

DESIGN = "interface: parse(text) -> list of dicts, in lib/parser.py\ndecision: one parser for every block\n"
BREAKDOWN = ("[c1] Parser\ntype: FEATURE\ntier: M\nfiles: lib/parser.py\ncovers: 1\n"
             "criterion: the parser reads one block :: grep -q parse lib/parser.py\nstep: write parse()\n")
INTEGRATION = "criterion: parse and run work together :: grep -q together lib/runner.py\ncovers: 2, 3\n"
SECTIONS = {"Design": DESIGN, "Breakdown": BREAKDOWN, "Integration": INTEGRATION}


class BigPlanCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def newid(self):
        return "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def parent(self, tier="XL", title="Rework everything"):
        """An open big task with three criteria, its tier set as the CLI checks it (part A owns the literals)."""
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "L", "--ac", "first thing :: true",
                "--step", "write the plan")
        tid = self.newid()
        for n in range(2, 4):
            self.fm("task", "ac", tid, "add", f"criterion {n} :: true")
        b = self.brief(tid)
        b.meta["tier"] = tier
        c.save_brief(self.p, b)
        return tid

    def kid(self, title, tier="S", n=1):
        """An open, planned child task with criteria and a scope, so adopt accepts it under any big tier."""
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", f"lib/kid{n}.py",
                "--ac", f"kid {n} works :: grep -q works lib/kid{n}.py", "--step", "make it work")
        tid = self.newid()
        b = self.brief(tid)
        b.meta["tier"] = tier
        c.save_brief(self.p, b)
        return tid

    def plan_file(self, sections, adopt=(), name="plan.json"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({**sections, "adopt": list(adopt)}, f)
        return path

    def check(self, tid):
        r = self.fm("big", "check", tid, "--json", check=False)
        return r.returncode, json.loads(r.stdout)
