"""T-10349 and T-4097: the site names Sampo's whole command surface, and every README feature has a place on it.

T-10349: the site names Sampo's whole command surface, not only the loop.

Every verb `sampo help --all` lists is named on a built features page ("sampo VERB" in the page's text, or under one of
its other names: `sampo ward` is `sampo guard`) or sits in EXCLUDED below with the reason it has no page. The exclusions
are checked both ways: a verb that is no longer in the CLI, or that a page now names, must leave the table, so the table
only shrinks as pages are added. The machines-and-teams group (fleet, machine, sync, share, bus, claude, serve, ship,
triage) is named on its own pages, each command on them is a real one (its flags and its subcommand exist in
`sampo VERB -h`), and the features index has a filter box that is hidden until its script runs, so with scripts off every
link stays visible. The build goes to a temp folder once; the CLI is read through its own `help` and `-h`, and the
module skips where it can't run."""
import html
import os
import re
import subprocess
import sys
import tempfile
import unittest

from helpers import PLUGIN, ForemanTestCase, built_site, read_text
from test_site_build import site

ROOT = os.path.dirname(PLUGIN)
CLI = os.path.join(PLUGIN, "bin", "sampo")
GROUP = "Machines and teams"
NINE = ("fleet", "machine", "sync", "share", "bus", "claude", "serve", "ship", "triage")
ALSO = ("mcp", "lsp", "agents", "session", "projects")  # the sessions page names these too

# reason -> the verbs it covers: why no features page names them (each verb is under one reason)
EXCLUDED = {
    "the operator's own test boxes, added once per machine; the Lanes page tells test runs on other boxes in prose":
        "workers",
    "run by the shell's tab completion or by install.sh, never typed by a person":
        "install-user complete",
    "a step of the task loop; the Planning, Proof and Lanes pages tell the loop in prose, not verb by verb":
        "next clauses intake batch checkpoint do resume relate state log big blocked tidy round rollback gates gate lease",
    "UI and picture tooling for the look checks; the Gallery and Shaders pages show its output, not its verbs":
        "img design shot critique motion stories flow marks extras readme panels",
    "a read-only instrument for reading code, logs or history; `sampo help` lists them and no page needs each one":
        "thoughts help repro demo show flakes explain sub surprise vetoes rule todo dojo snapshots outline impact "
        "shape map secrets quiet audit second research mission ideas landscape deps oracle pr export data fail logs sym "
        "rules trace whyred bisect record graph spec rewrite move card differential limits orphans plan4",
    "the Ward's own settings and the switches around it, each a one-line setting beside its feature page":
        "compact-output init adopt inbox autonomy drive posture trust standing board approve-reads contract mandate "
        "cpu profile targets risk hotfn seams home notify models keeper wiring plugins docs fsck drill migrate "
        "spar update headroom control verify-ledger outbound sandbox automations connect instructions",
    "the installer's own undo, in the Internal help tier beside install-user: no page needs it":
        "uninstall-user",
    "a step of shipping Sampo itself, for whoever works on its source":
        "release-check canary ci-watch dev procs",
    "a plain bulk rename across the repo's tracked text, or a new module's scaffold, beside the Smith page's edit tools":
        "codemod module",
    "a planner or report, not a page (bigmodel fits a model to the box and reads only; hazards reads the ledger; steward sorts titles; scan "
    "ingests and suppresses in the findings ledger): `sampo help` lists them and no page needs each one":
        "bigmodel hazards scan steward",
    "the local index of every record Sampo keeps, mined to rank what to improve in Sampo itself; no page shows its figures":
        "annals",
    "a report that reads the record to tune Sampo; the Judgment and Decisions pages show what it measures":
        "lens away tripwire scorecard cost burden dream repeats misses steers concerns ahead measure friction gatemap kickoff "
        "taste looks evals replay fold evolve trial chores usage",
    "a surface for watching or driving Sampo that the Panel and Smith pages show, not by its verb":
        "panes status page pulse jobs recover ui timeline draft orders glance desk conductor localruns pipewatch",
}


def visible(page: str) -> str:
    page = re.sub(r"(?is)<(script|style|svg|noscript)\b.*?</\1>|<!--.*?-->", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def run_cli(*args):
    with tempfile.TemporaryDirectory() as home:  # a hermetic home: the help text needs no project or state
        env = {**os.environ, "HOME": home, "XDG_STATE_HOME": os.path.join(home, "s"), "XDG_CONFIG_HOME": os.path.join(home, "c")}
        return subprocess.run([sys.executable, CLI, *args], capture_output=True, text=True, timeout=120, env=env,
                              cwd=home)


class SiteFeatures(ForemanTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.out = built_site()  # T-14897: the one shared build, read only
        feats = os.path.join(cls.out, "features")
        cls.raw = {n[:-5]: read_text(os.path.join(feats, n)) for n in sorted(os.listdir(feats)) if n.endswith(".html")}
        cls.text = {slug: visible(raw) for slug, raw in cls.raw.items() if slug != "index"}
        cls.index = cls.raw["index"]
        cls.verbs, cls.aliases = cls.read_verbs()

    @staticmethod
    def read_verbs():
        """(the verbs `sampo help --all` lists, verb -> its other names from the 'Sampo names' list)."""
        if not os.path.isfile(CLI):
            raise unittest.SkipTest("plugin/bin/sampo is absent")
        p = run_cli("help", "--all")
        if p.returncode != 0 or "Every task" not in p.stdout:
            raise unittest.SkipTest("sampo help --all did not run: " + p.stderr[-200:])
        body, _, names = p.stdout.partition("Sampo names")
        verbs = re.findall(r"(?m)^  ([a-z][a-z0-9-]*)(?: {1,}.*)?$", body)  # T-10349: a 14-letter verb has one space (help pads to 15)
        aliases = {}
        for alias, target in re.findall(r"(?m)^  ([a-z]+) {2,}fm ([a-z-]+)", names):
            aliases.setdefault(target, []).append(alias)
        return verbs, aliases

    def named_on(self, verb):
        """The feature pages that name `sampo VERB` (or one of its other names) in their text."""
        names = "|".join(re.escape(n) for n in [verb, *self.aliases.get(verb, ())])
        found = re.compile(r"(?<![\w-])(?:sampo|fm) (?:" + names + r")(?![\w-])")
        return sorted(slug for slug, text in self.text.items() if found.search(text))

    def excluded(self):
        return {v: why for why, vs in EXCLUDED.items() for v in vs.split()}

    def test_every_verb_is_named_on_a_page_or_excluded_with_a_reason(self):
        out = self.excluded()
        loose = [v for v in self.verbs if not self.named_on(v) and v not in out]
        self.assertEqual(loose, [], "a verb `sampo help --all` lists is on no features page and has no exclusion: name it "
                                    "on a page in site/pages.py, or add it to EXCLUDED with its reason")

    def test_the_exclusion_table_only_holds_real_verbs_no_page_names(self):
        every = [v for vs in EXCLUDED.values() for v in vs.split()]
        self.assertEqual(sorted(every), sorted(set(every)), "a verb in two reasons")
        for why in EXCLUDED:
            self.assertGreater(len(why.split()), 5, "an exclusion needs its reason in words")
        for verb in every:
            with self.subTest(verb=verb):
                self.assertIn(verb, self.verbs, "no longer a verb: drop it from EXCLUDED")
                self.assertEqual(self.named_on(verb), [], "a page names it now: drop it from EXCLUDED")

    def test_sessions_explains_the_limits_of_the_roles_report(self):
        self.assertIn("sessions", self.named_on("roles"))
        self.assertIn("sampo roles --json", self.text["sessions"])
        self.assertIn("availability and approvals", self.text["sessions"])

    def test_the_drive_page_names_the_session_review_command(self):
        self.assertIn("oversee", self.verbs)
        self.assertIn("drive", self.named_on("oversee"))

    def test_the_nine_verbs_are_each_named_on_a_page(self):
        for verb in NINE + ALSO:
            with self.subTest(verb=verb):
                self.assertIn(verb, self.verbs)
                self.assertTrue(self.named_on(verb), f"`sampo {verb}` is on no features page")

    def group_slugs(self):
        by = {name: slugs for name, _, slugs in site("build").GROUPS}
        self.assertIn(GROUP, by, "the features index needs a group for the multi-machine and team features")
        return by[GROUP]

    def test_the_group_has_pages_the_index_links_and_the_nine_verbs_live_in_it(self):
        slugs = self.group_slugs()
        self.assertGreaterEqual(len(slugs), 2)
        self.assertIn(f"{GROUP}</h2>", self.index)
        for slug in slugs:
            with self.subTest(page=slug):
                self.assertIn(f'href="{slug}.html"', self.index)
                self.assertIn(slug, self.raw, "the page is not built")
        for verb in NINE:
            with self.subTest(verb=verb):
                self.assertTrue(set(self.named_on(verb)) & set(slugs), f"`sampo {verb}` is on no page of the {GROUP} group")

    def test_the_group_pages_carry_only_real_commands(self):
        # The hermetic help for a verb is identical across examples in this test. Check every line.
        usage_by_verb = {}
        checked = 0
        for slug in self.group_slugs():
            spans = re.findall(r"(?s)<code>(.*?)</code>|<pre>(.*?)</pre>", self.raw[slug])
            lines = [ln for a, b in spans for ln in html.unescape(re.sub(r"<[^>]+>", "", a or b)).splitlines()]
            for line in lines:
                line = line.strip().removeprefix("$ ").strip()
                if not re.match(r"sampo [a-z]", line):
                    continue
                with self.subTest(page=slug, command=line):
                    checked += 1
                    words = line.split()
                    self.assertIn(words[1], self.verbs, "not a Sampo verb")
                    verb = words[1]
                    if verb not in usage_by_verb:
                        result = run_cli(verb, "-h")
                        self.assertEqual(result.returncode, 0, result.stderr)
                        usage_by_verb[verb] = result.stdout
                    usage = usage_by_verb[verb]
                    for flag in re.findall(r"(?<![\w-])(--[a-z][\w-]*)", line):
                        self.assertIn(flag, usage, f"`sampo {words[1]} -h` has no {flag}")
                    positional = usage.partition("positional arguments:")[2].partition("options:")[0]
                    choices = re.findall(r"\{([^}]*)\}", positional)
                    sub = words[2] if len(words) > 2 and re.fullmatch(r"[a-z][a-z-]*", words[2]) else None
                    if sub and choices:
                        self.assertTrue(any(sub in c.split(",") for c in choices),
                                        f"`sampo {words[1]} -h` has no {sub!r} among {choices}")
        self.assertGreaterEqual(checked, 8, "the group's pages should show real commands")

    def test_the_claim_tiles_are_the_timings_claims_py_enforces(self):
        src = read_text(os.path.join(PLUGIN, "lib", "sampo", "claims.py"))
        want = [int(re.search(rf"^{k} = (\d+) \* 60$", src, re.M).group(1)) for k in ("TTL", "RENEW_EVERY", "SLACK")]
        tiles = re.findall(r"<span>([^<]*minutes)</span><strong>(\d+)</strong>", self.raw["fleet"])
        self.assertEqual([int(n) for _, n in tiles], want, tiles)

    def test_the_group_pages_name_no_person_host_or_home_path(self):
        for slug in self.group_slugs():
            raw = self.raw[slug]
            with self.subTest(page=slug):
                self.assertNotRegex(raw, r"/home/|/Users/|\.local/|@[\w-]+\.(?:com|net|org|io)\b")
                self.assertNotIn(os.path.expanduser("~"), raw)

    def test_the_index_has_a_filter_box_that_scripts_off_never_sees(self):
        self.assertRegex(self.index, r'<input[^>]*type="search"[^>]*id="ffilter"|<input[^>]*id="ffilter"[^>]*type="search"')
        self.assertRegex(self.index, r'<label[^>]*for="ffilter"')
        box = re.search(r'(?s)<div class="ffilter"[^>]*>', self.index)
        self.assertIsNotNone(box, "the box's wrapper")
        self.assertIn(" hidden", box.group(0), "scripts off: the box is not shown, since it would do nothing")
        self.assertRegex(self.index, r'role="status"')
        links = re.findall(r'<a href="[^"/]+\.html"[^>]*>', self.index)
        self.assertEqual(len(links), sum(len(slugs) for _, _, slugs in site("build").GROUPS), "one link per grouped page")
        self.assertFalse([a for a in links if "hidden" in a], "every link is visible before the script runs")
        js = read_text(os.path.join(ROOT, "site", "site.js"))
        self.assertIn("ffilter", js)
        self.assertNotRegex(js[js.index("ffilter"):], r"https?:|fetch\(|XMLHttpRequest|import\(")

    def test_the_filter_script_hides_a_group_whose_rows_all_miss(self):
        js = read_text(os.path.join(ROOT, "site", "site.js"))
        part = js[js.index("ffilter"):]
        for needle in (".fgroup", ".frows", "hidden", "input"):
            self.assertIn(needle, part, f"the filter script should use {needle}")


# T-4097: every feature the README names has a place on the built site, and the multi-machine side is in both.
# The feature names are read out of the README itself (the Features table, the lead-ins under "Where you see it", the
# "Every harness" headings); each must have a place here (a features page and a marker that page shows, which the
# README's own entry also carries); a new README feature with no place fails by name. The multi-machine and
# organization capabilities each have a heading on the one machines page and a mark in the README's feature row, and
# the page says plainly what does not exist at the organization level.
import shutil

from helpers import read_text
from test_site_hero import ROOT, build_copy

README = os.path.join(ROOT, "README.md")
THIS_FILE = os.path.abspath(__file__)

# README feature name -> (the features page that carries it, a mark the README's entry and that page both show)
PLACE = {
    # the Features table
    "Plans": ("planning", "sampo queue"),
    "Knows your stack": ("cards", "sampo lib"),
    "Verifies": ("proof", "sampo check"),
    "Shows what happened": ("review", "sampo tour"),
    "Runs unattended": ("drive", "sampo night"),
    "Learns a fix once": ("learning", "sampo fix list"),
    "Changes many spots": ("tools", "sampo edit"),
    "Improves itself": ("learning", "/sampo:improve"),
    "Proves migrations, data and releases": ("proof", "sampo prove --migration"),
    "Runs incidents": ("self-running", "sampo capture --incident"),
    "Checks infra files": ("proof", "sampo prove --infra"),
    "Finds problems unasked": ("initiative", "sampo find"),
    "Improves itself, per aspect": ("kalevala", "sampo kalevala status"),
    "Stays light": ("speed", "sampo doctor"),
    "Runs on every machine": ("machines", "sampo projects"),
    # the lead-ins under "Where you see it"
    "In Claude Code": ("panel", "sampo-ui"),
    "In a terminal": ("panel", "sampo smith"),
    "Everywhere else": ("panel", "sampo mcp"),
    "In the browser": ("panel", "sampo factory install"),
    "Other agents": ("panel", "sampo agents install"),
    "MCP": ("panel", "sampo mcp"),
    "Knowledge out": ("tools", "sampo recall --export-rules"),
    "Desktop app": ("machines", "Sampo Desktop"),
    # the headings under "Every harness"
    "Headless on a server": ("drive", "sampo serve"),
    "Smith: any model, Sampo's loop": ("code", "sampo smith"),
    "Model layer: models advise, proof decides": ("model-layer", "models advise"),
}

# the multi-machine and organization capabilities: heading on the machines page -> a mark the page shows under it and
# the README's "Runs on every machine" row also carries
MACHINES = {
    "Devices over ssh": "over ssh",
    "Remote Control on a server": "sampo serve",
    "Headless runs": "sampo run",
    "Every project on a machine": "sampo projects",
    "Fixes that travel with the repo": ".sampo/fixes.md",
    "Claims across machines": "sampo fleet",
    "Lessons shared between projects": "sampo share",
    "Teams and organizations": "no accounts",
}


def readme_section(text, heading, level="##"):
    m = re.search(rf"(?m)^{level} {re.escape(heading)}[^\n]*\n(.*?)(?=^{level} |\Z)", text, re.S)
    return m.group(1) if m else ""


def readme_features(text):
    """{name: the README text of that feature} for the three places the user's question names."""
    found = {}
    for row in re.findall(r"(?m)^\| \*\*(.+?)\*\* \|(.*)$", readme_section(text, "Features")):
        found[row[0]] = row[1]
    seen = readme_section(text, "Where you see it")
    seen = re.sub(r"(?s)<details>\s*<summary><b>The sampo-ui mod in detail</b></summary>.*?</details>", "", seen)
    for name, body in re.findall(r"(?m)^\*\*([^*]+?)[.:]?\*\*[.:]?(.*)$", seen):
        found[name] = body
    harness = readme_section(text, "Every harness: headless, other agents and Smith")
    for name, body in re.findall(r"(?ms)^### (.+?)\n(.*?)(?=^### |\Z)", harness):
        found[name] = f"{name}\n{body}"
    return found


def plain(page):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def identity():
    """The git identity of whoever builds this, as lowercase terms that must never show in the page or here: each
    email, each two-word name whole, and its last word. A one-word name (a bot's) is no one's name, so it is left out."""
    out = subprocess.run(["git", "log", "-1", "--format=%an%n%ae%n%cn%n%ce"], capture_output=True, text=True, cwd=ROOT)
    cfg = [subprocess.run(["git", "config", k], capture_output=True, text=True, cwd=ROOT).stdout for k in ("user.name", "user.email")]
    terms = set()
    for line in (s.strip().lower() for s in out.stdout.splitlines() + cfg):
        if "@" in line:
            terms.add(line)
        elif len(line.split()) >= 2:
            terms.update({line, line.split()[-1]})
    return {t for t in terms if len(t) >= 5}


PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|/home/\w+|/Users/\w+|[A-Za-z]:\\Users|\b\d{1,3}(?:\.\d{1,3}){3}\b|"
                 r"\b[\w-]+\.(?:local|lan|internal|home|corp|ts\.net)\b")


class HeroMotion(unittest.TestCase):
    def test_the_landing_glint_is_decorative_and_cannot_intercept_a_click(self):
        page = read_text(os.path.join(ROOT, "site", "index.html"))
        block = page.split('<section class="hero"', 1)[1].split('</section>', 1)[0]
        self.assertEqual(block.count('class="hero-sheen" aria-hidden="true"'), 1)
        css = read_text(os.path.join(ROOT, "site", "forge.css"))
        self.assertRegex(css, r"\.hero-sheen\{[^}]*pointer-events:none")
        self.assertIn(".forge .hero-sheen{display:none}", css, "never add a grid item with scripting or motion off")
        self.assertIn(".hero-copy > .rise.in", css)

    def test_motion_is_finite_tokened_and_opted_in_on_both_surfaces(self):
        for path, gate in (("site/forge.css", ".anim .forge .hero-sheen"),
                           ("plugin/web/live/live.css", '[data-motion="full"] .bar::after')):
            text = read_text(os.path.join(ROOT, path))
            start = re.search(r"@media\s*\(prefers-reduced-motion:\s*no-preference\)", text)
            self.assertIsNotNone(start)
            rule = text.split(gate + "{", 1)
            self.assertEqual(len(rule), 2)
            self.assertGreater(len(rule[0]), start.end())
            body = rule[1].partition("}")[0]
            self.assertIn("animation:hero-sheen var(--dur-", body)
            self.assertNotIn("infinite", body)
            self.assertNotIn("#", body)
            self.assertIn("@keyframes hero-sheen", text)
        self.assertIn("animation:hero-arrive var(--dur-", read_text(os.path.join(ROOT, "site", "forge.css")))


class Places(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        r = build_copy(cls.tmp)
        if r.returncode:
            raise AssertionError(r.stdout + r.stderr)
        cls.out = os.path.join(cls.tmp, "out")
        cls.readme = read_text(README)
        cls.found = readme_features(cls.readme)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def page(self, slug):
        path = os.path.join(self.out, "features", f"{slug}.html")
        self.assertTrue(os.path.isfile(path), f"the built site has no features/{slug}.html")
        return plain(read_text(path))

    def test_every_readme_feature_has_a_place_here(self):
        missing = sorted(set(self.found) - set(PLACE))
        self.assertEqual(missing, [], "a README feature with no place in PLACE: give it a page and a mark, or a page "
                                      "in site/pages.py")
        stale = sorted(set(PLACE) - set(self.found))
        self.assertEqual(stale, [], "PLACE names a feature the README no longer has")

    def test_every_feature_is_on_its_page_and_in_the_readme_with_the_same_mark(self):
        index = read_text(os.path.join(self.out, "features", "index.html"))
        for name, (slug, mark) in sorted(PLACE.items()):
            with self.subTest(feature=name):
                self.assertIn(mark, self.found.get(name, ""), f"the README's entry for {name!r} lacks {mark!r}")
                self.assertIn(mark, self.page(slug), f"features/{slug}.html lacks {mark!r}, the mark of {name!r}")
                self.assertIn(f'href="{slug}.html"', index, f"the features index does not link {slug}")

    def test_the_machines_page_has_a_heading_for_each_capability(self):
        page = read_text(os.path.join(self.out, "features", "machines.html"))
        heads = [html.unescape(h) for h in re.findall(r"<h2>(.*?)</h2>", page)]
        text = plain(page)
        for head, mark in MACHINES.items():
            with self.subTest(capability=head):
                self.assertIn(head, heads)
                self.assertIn(mark, text)

    def test_the_readme_feature_row_names_each_capability(self):
        row = self.found.get("Runs on every machine", "")
        self.assertTrue(row, "the README's Features table has no 'Runs on every machine' row")
        for head, mark in MACHINES.items():
            with self.subTest(capability=head):
                self.assertIn(mark, row)

    def test_the_organization_level_says_plainly_what_does_not_exist(self):
        text = self.page("machines")
        for fact in ("no accounts", "no central server", "git remote"):
            self.assertIn(fact, text)
        self.assertNotRegex(text, r"(?i)enterprise|single sign-on|\bSSO\b", "an organization feature Sampo does not have")

    def test_the_new_text_names_no_person_host_or_home_path(self):
        who = identity()
        row = self.found.get("Runs on every machine", "")
        for label, text in (("machines page", self.page("machines")), ("README row", row),
                            ("this test", read_text(THIS_FILE))):
            with self.subTest(text=label):
                for hit in PII.findall(text):
                    self.fail(f"{label} holds {hit!r}")
                low = text.lower()
                for term in sorted(who):
                    self.assertNotRegex(low, rf"(?<![\w@]){re.escape(term)}(?![\w])", f"{label} names someone")


class Parse(unittest.TestCase):
    def test_the_three_places_are_read_out_of_the_readme(self):
        text = ("## Features\n\n| | a | b |\n|---|---|---|\n| **Plans** | x | `sampo queue` |\n\n## Where you see it\n\n"
                "**In Claude Code**, the mod.\n\n<details>\n<summary><b>The sampo-ui mod in detail</b></summary>\n\n"
                "**The card.** x\n\n</details>\n\n**Other agents:** `sampo agents install`\n\n"
                "## Every harness: headless, other agents and Smith\n\n### Headless on a server\n\nbody\n\n## Next\n")
        self.assertEqual(sorted(readme_features(text)), ["Headless on a server", "In Claude Code", "Other agents", "Plans"])

    def test_the_real_readme_yields_the_names_the_user_asked_about(self):
        found = readme_features(read_text(README))
        self.assertGreaterEqual(len(found), 25, sorted(found))
        for name in ("Plans", "Stays light", "In Claude Code", "Desktop app", "Headless on a server"):
            self.assertIn(name, found)


if __name__ == "__main__":
    unittest.main()
