"""T-1506: fm design lint flags the tells of generated design and craft slips in UI source. Each rule ships a slop and a
crafted fixture under fixtures/design/<rule>/: the slop's lines marked `expect` are exactly the rule's findings, and the
crafted twin draws no finding at all (precision first: a rule that can't be precise is left out)."""
import glob
import json
import os
import unittest

from helpers import ForemanTestCase, headless_chrome
from test_hooks import HookCase

from sampo import design

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "design")
SITE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "site")


def expected_lines(path):
    with open(path, encoding="utf-8") as f:
        return {i for i, line in enumerate(f, 1) if "expect" in line}


class Rules(ForemanTestCase):
    def test_every_rule_has_a_fixture_pair(self):
        self.assertEqual(sorted(os.listdir(FIX)), sorted(r["id"] for r in design.RULES))

    def test_slop_flagged_on_the_marked_lines(self):
        for rule in design.RULES:
            slops = glob.glob(os.path.join(FIX, rule["id"], "slop*"))
            self.assertTrue(slops, rule["id"])
            for path in slops:
                with self.subTest(path=os.path.relpath(path, FIX)):
                    found = [f for f in design.lint([path]) if f["rule"] == rule["id"]]
                    self.assertEqual({f["line"] for f in found}, expected_lines(path))
                    for f in found:
                        self.assertEqual(f["file"], path)
                        self.assertTrue(f["fix"] and f["why"])

    def test_crafted_twin_is_clean(self):
        for rule in design.RULES:
            crafted = glob.glob(os.path.join(FIX, rule["id"], "crafted*"))
            self.assertTrue(crafted, rule["id"])
            for path in crafted:
                with self.subTest(path=os.path.relpath(path, FIX)):
                    self.assertEqual(design.lint([path]), [])

    def test_rules_have_id_why_fix(self):
        for r in design.RULES:
            self.assertTrue(r["id"] and r["why"] and r["fix"], r)

    def test_verb_exits_1_with_rule_file_line_and_fix(self):
        slop = os.path.join(FIX, "img-alt", "slop.html")
        p = self.fm("design", "lint", slop, check=False)
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertIn(f"{slop}:5: img-alt", p.stdout)
        self.assertIn("fix:", p.stdout)
        data = json.loads(self.fm("design", "lint", slop, "--json", check=False).stdout)
        self.assertEqual(data["findings"][0]["rule"], "img-alt")

    def test_verb_clean_exits_0(self):
        p = self.fm("design", "lint", os.path.join(FIX, "img-alt", "crafted.html"))
        self.assertIn("clean", p.stdout)

    def test_missing_path_is_an_error_not_clean(self):
        p = self.fm("design", "lint", os.path.join(self.tmp, "nope"), check=False)
        self.assertEqual(p.returncode, 2)

    def test_help_lists_every_rule(self):
        out = self.fm("design", "--help").stdout
        for r in design.RULES:
            self.assertIn(r["id"], out)
            self.assertIn(r["why"], " ".join(out.split()))

    def test_a_worker_of_fm_code_may_run_it(self):
        p = self.fm("design", "lint", os.path.join(FIX, "img-alt", "crafted.html"), env={"FOREMAN_WORKER_OF": "run-1"})
        self.assertIn("clean", p.stdout)


class SarifOutput(ForemanTestCase):  # T-13048: the same findings as SARIF 2.1.0 and GitHub annotations for CI
    def slop(self):
        return os.path.join(FIX, "img-alt", "slop.html")

    def crafted(self):
        return os.path.join(FIX, "img-alt", "crafted.html")

    def test_sarif_is_2_1_0_with_one_result_per_finding(self):
        found = design.lint([self.slop()])
        self.assertTrue(found)
        log = design.sarif(found)
        self.assertEqual((log["version"], log["$schema"]), ("2.1.0", design.SARIF_SCHEMA))
        run = log["runs"][0]
        self.assertEqual(run["tool"]["driver"]["name"], "sampo design lint")
        self.assertEqual({r["id"] for r in run["tool"]["driver"]["rules"]}, {r["id"] for r in design.RULES})
        self.assertEqual(len(run["results"]), len(found))
        for f, res in zip(found, run["results"]):
            loc = res["locations"][0]["physicalLocation"]
            self.assertEqual((res["ruleId"], res["level"]), (f["rule"], "warning"))
            self.assertEqual(loc["region"]["startLine"], f["line"])
            self.assertEqual(loc["artifactLocation"]["uri"], design._uri(f["file"]))
            self.assertIn(f["fix"], res["message"]["text"])

    def test_sarif_round_trips_and_a_clean_tree_has_no_results(self):
        log = json.loads(json.dumps(design.sarif(design.lint([self.slop()]))))
        self.assertTrue(log["runs"][0]["results"])
        self.assertEqual(design.sarif(design.lint([self.crafted()]))["runs"][0]["results"], [])

    def test_uri_is_relative_and_posix(self):
        self.assertEqual(design._uri(self.slop()), os.path.relpath(self.slop()).replace(os.sep, "/"))

    def test_annotations_escape_the_workflow_command_syntax(self):
        found = [{"rule": "img-alt", "file": "a:b,c.html", "line": 3, "detail": "50% wide:\nnext, x", "fix": "alt it"}]
        (line,) = design.annotations(found)
        self.assertEqual(line, "::warning file=a%3Ab%2Cc.html,line=3,title=design lint img-alt::"
                               "50%25 wide:%0Anext, x — fix: alt it")

    def test_annotations_one_line_per_finding(self):
        found = design.lint([self.slop()])
        lines = design.annotations(found)
        self.assertEqual(len(lines), len(found))
        self.assertTrue(all(x.startswith("::warning file=") and ",line=" in x for x in lines))

    def test_cli_sarif_flag_prints_the_log_and_exits_1(self):
        p = self.fm("design", "lint", self.slop(), "--sarif", check=False)
        self.assertEqual(p.returncode, 1, p.stderr)
        log = json.loads(p.stdout)
        self.assertEqual(log["version"], "2.1.0")
        self.assertEqual(len(log["runs"][0]["results"]), len(design.lint([self.slop()])))

    def test_cli_clean_sarif_exits_0_with_no_results(self):
        p = self.fm("design", "lint", self.crafted(), "--sarif", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["runs"][0]["results"], [])

    def test_cli_annotations_flag(self):
        p = self.fm("design", "lint", self.slop(), "--annotations", check=False)
        self.assertEqual(p.returncode, 1, p.stderr)  # the test's cwd is not the checkout: compare the shape, not the URI
        lines = p.stdout.splitlines()
        self.assertEqual(len(lines), len(design.lint([self.slop()])))
        self.assertTrue(lines[0].startswith("::warning file=") and ",line=5," in lines[0], lines[0])

    def test_cli_sarif_and_annotations_together_is_an_error(self):
        p = self.fm("design", "lint", self.slop(), "--sarif", "--annotations", check=False)
        self.assertEqual(p.returncode, 2)


class AuditTells(ForemanTestCase):  # T-12161: the stock icon and the stock feature grid, and the review lens names them
    IDS = ("emoji-icon", "identical-card-grid", "stock-copy")

    def test_audit_tells_flag_marked_lines(self):
        for rid in self.IDS:
            for path in glob.glob(os.path.join(FIX, rid, "slop*")):
                with self.subTest(path=os.path.relpath(path, FIX)):
                    found = [f for f in design.lint([path]) if f["rule"] == rid]
                    self.assertEqual({f["line"] for f in found}, expected_lines(path))
            for path in glob.glob(os.path.join(FIX, rid, "crafted*")):
                with self.subTest(path=os.path.relpath(path, FIX)):
                    self.assertEqual(design.lint([path]), [])

    def test_review_lens_names_the_tells(self):
        root = os.path.dirname(os.path.dirname(HERE))
        for rel in ("plugin/agents/reviewer.md", "plugin/skills/ui-design/SKILL.md"):
            with open(os.path.join(root, rel), encoding="utf-8") as f:
                text = f.read()
            for rid in self.IDS:
                with self.subTest(file=rel, rule=rid):
                    self.assertIn(rid, text)


class Allow(ForemanTestCase):  # and the edges of what gets linted
    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_allow_with_a_reason_silences_one_finding(self):
        path = self.write("a.html", '<!-- design-lint: allow img-alt the caption below describes it -->\n'
                                    '<img src="a.png">\n<img src="b.png">\n')
        self.assertEqual([(f["rule"], f["line"]) for f in design.lint([path])], [("img-alt", 3)])

    def test_allow_on_the_same_line(self):
        path = self.write("a.html", '<img src="a.png"> <!-- design-lint: allow img-alt decorative in a figure -->\n')
        self.assertEqual(design.lint([path]), [])

    def test_allow_without_a_reason_does_not_silence(self):
        path = self.write("a.html", '<img src="a.png"> <!-- design-lint: allow img-alt -->\n')
        self.assertEqual([f["rule"] for f in design.lint([path])], ["img-alt"])

    def test_allow_names_its_rule(self):
        path = self.write("a.html", '<img src="a.png"> <!-- design-lint: allow flash not this one -->\n')
        self.assertEqual([f["rule"] for f in design.lint([path])], ["img-alt"])

    def test_directory_walk_skips_vendored_and_other_types(self):
        os.makedirs(os.path.join(self.tmp, "ui", "node_modules"))
        self.write(os.path.join("ui", "node_modules", "x.html"), '<img src="a.png">\n')
        self.write(os.path.join("ui", "x.py"), '<img src="a.png">\n')
        b = self.write(os.path.join("ui", "b.vue"), '<template><img src="a.png"></template>\n')
        self.assertEqual([f["file"] for f in design.lint([os.path.join(self.tmp, "ui")])], [b])


    def test_same_line_allow_covers_only_its_line(self):
        path = self.write("a.html", '<img src="a.png"> <!-- design-lint: allow img-alt decorative -->\n'
                                    '<img src="b.png">\n')
        self.assertEqual([(f["rule"], f["line"]) for f in design.lint([path])], [("img-alt", 2)])

    def test_fifo_and_device_link_neither_hang_nor_count(self):
        ui = os.path.join(self.tmp, "ui")
        os.makedirs(ui)
        os.mkfifo(os.path.join(ui, "pipe.css"))
        os.symlink("/dev/zero", os.path.join(ui, "zero.css"))
        self.write(os.path.join("ui", "a.css"), ".a { color: red; }\n")
        p = self.fm("design", "lint", ui, "--json")
        data = json.loads(p.stdout)
        self.assertEqual((data["files"], data["findings"]), (1, []))
        self.assertIn(os.path.join(ui, "zero.css"), [x["file"] for x in data["skipped"]])

    @unittest.skipIf(os.geteuid() == 0, "root reads everything")
    def test_unreadable_file_is_skipped_not_a_crash(self):
        path = self.write("b.css", ".b { color: red; }\n")
        self.write("a.css", ".a { color: red; }\n")
        os.chmod(path, 0)
        p = self.fm("design", "lint", self.tmp + "/a.css", path, "--json")
        self.assertEqual([x["file"] for x in json.loads(p.stdout)["skipped"]], [path])

    def test_a_brace_inside_a_string_doesnt_end_the_block(self):
        # T-1507 review: content: "}" closed @keyframes early, so its 50% frame fell outside and the flash went unseen
        path = self.write("a.css", '@keyframes blink { 0% { content: "}"; } 50% { opacity: 0; } }\n'
                                   ".alert { animation: blink .2s infinite; }\n"
                                   "@media (prefers-reduced-motion: reduce) { .alert { animation: none; } }\n"
                                   ".x { content: '{'; }\n@keyframes grow { to { width: 10px; } }\n")
        self.assertEqual(sorted((f["rule"], f["line"]) for f in design.lint([path])),
                         [("flash", 2), ("layout-animation", 5)])

    def test_the_same_file_twice_counts_once(self):
        path = self.write("a.css", "".join(f".c{i} {{ border-radius: 8px; }}\n" for i in range(3)))
        self.assertEqual(design.lint([path, path, os.path.join(self.tmp, ".", "a.css")]), [])

    def test_build_output_and_environments_are_skipped(self):
        for d in ("build", "out", "target", "venv", ".venv", "bower_components"):
            os.makedirs(os.path.join(self.tmp, d))
            self.write(os.path.join(d, "x.html"), '<img src="a">\n')
        self.write("ok.html", '<img src="a" alt="">\n')
        self.assertEqual(design.lint([self.tmp]), [])

    def test_file_count_is_capped(self):
        for n in range(3):
            self.write(f"{n}.html", '<img src="a">\n')
        old, design.MAX_FILES = design.MAX_FILES, 2
        try:
            found, linted, skipped, *_ = design.run([self.tmp])
        finally:
            design.MAX_FILES = old
        self.assertEqual((len(found), len(linted)), (2, 2))
        self.assertIn("over 2 files", skipped[0]["why"])

    def test_a_path_with_no_ui_files_exits_2(self):
        self.write("gen.py", "x = 1\n")
        p = self.fm("design", "lint", self.tmp, check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("no UI files under", p.stderr)

    def test_tailwind_font_sans_counts_unless_the_config_sets_fonts(self):
        self.write("a.html", '<body class="font-sans"></body>\n')
        self.assertEqual([f["rule"] for f in design.lint([self.tmp])], ["generic-font"])
        self.write("tailwind.config.js", "module.exports = { theme: { fontFamily: { sans: ['Brand'] } } };\n")
        self.assertEqual(design.lint([self.tmp]), [])

    def test_commented_reduced_motion_hook_does_not_count(self):
        path = self.write("a.tsx", "/* useReducedMotion */\n// prefers-reduced-motion\n"
                                   "const C = () => <div style={{ transition: 'transform .2s' }} />;\n")
        self.assertEqual([f["rule"] for f in design.lint([path])], ["reduced-motion"])

    def test_each_img_on_a_line_is_judged(self):
        path = self.write("a.html", '<img src="a.png" alt=""><img src="b.png">\n<img src="c.png" alt="c">\n')
        self.assertEqual([(f["rule"], f["line"]) for f in design.lint([path])], [("img-alt", 1)])

    def test_hostile_input_stays_linear(self):
        import time
        paths = [self.write("a.html", "<img {" * 50000 + "<style>" * 50000 + "<!--" * 50000),
                 self.write("b.css", "x{font:" + "1" * 200000 + "px a}" + "/*" * 50000),
                 self.write("c.css", "@keyframes k{" * 50000),
                 self.write("d.tsx", "className={`" * 40000 + "import {" * 40000 + "cn(" * 40000 +
                            "const X = () => { Math.random(); " * 2000 + "{" * 100000)]
        t = time.process_time()
        design.lint(paths)
        self.assertLess(time.process_time() - t, 5)  # CPU: in-process complexity bar

    def test_non_ui_files_are_not_linted(self):
        self.assertEqual(design.lint([self.write("gen.py", "x = Math.random()\n")]), [])

    def test_alt_in_a_value_is_not_an_alt(self):
        path = self.write("a.html", '<img src="alt.png" data-alt="x">\n')
        self.assertEqual([f["rule"] for f in design.lint([path])], ["img-alt"])


class UnusedTokens(ForemanTestCase):
    """T-1874: fm design lint names the DESIGN.md tokens no linted file uses; report only."""

    def put(self, name, text):
        path = os.path.join(self.repo, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_lint_names_tokens_no_linted_file_uses_and_keeps_its_exit(self):
        rows = "".join(f"| `--{n}` | colour | `#112233` | `#445566` |\n" for n in
                       ("surface", "text", "color-brand", "spare", "color-ghost", "text-2"))
        self.put("DESIGN.md", "# App\n\n## Tokens\n\n| Token | Kind | Light | Dark |\n|---|---|---|---|\n" + rows)
        self.put("ui/app.css", ":root { --surface: #fff; --spare: #000; --text-2: #333; }\n"
                               "body { background: var(--surface); color: var( --text , #111); }\n")
        self.put("ui/App.jsx", 'export const A = () => <b className="bg-brand md:text-brand/50">hi</b>;\n')
        r = self.fm("design", "lint", "ui")
        self.assertEqual(r.returncode, 0, r.stdout)  # report only: a clean lint stays clean
        self.assertIn("DESIGN.md: 3 token(s) unused in the 2 file(s) linted: --spare, --color-ghost, --text-2",
                      r.stdout)  # a definition isn't a use; --text isn't --text-2; bg-brand uses --color-brand
        d = json.loads(self.fm("design", "lint", "ui", "--json").stdout)
        self.assertEqual(d["unused_tokens"], ["--spare", "--color-ghost", "--text-2"])
        self.put("ui/more.css", "a { color: var(--spare); border-color: var(--text-2) }\n")
        self.put("ui/tailwind.config.js", "module.exports = {theme: {colors: {ghost: 'hsl(var(--color-ghost))'}}}\n")
        self.assertNotIn("unused", self.fm("design", "lint", "ui").stdout)
        mine = self.put("elsewhere/TOKENS.md", "# Mine\n\n## Tokens\n\n| Token | Kind | Light | Dark |\n|---|---|---|---|\n"
                                               "| `--only` | colour | `#000000` | `#ffffff` |\n")
        self.assertIn("TOKENS.md: 1 token(s) unused", self.fm("design", "lint", "ui", "--tokens", mine).stdout)
        os.remove(os.path.join(self.repo, "DESIGN.md"))
        self.assertNotIn("token(s)", self.fm("design", "lint", "ui").stdout)  # no DESIGN.md: nothing said
        self.put("DESIGN.md", "# App\n\n## Direction\n\nquiet\n")
        self.assertNotIn("token(s)", self.fm("design", "lint", "ui").stdout)  # no ## Tokens: nothing said
        r = self.fm("design", "lint", "ui", "--tokens", os.path.join(self.repo, "DESIGN.md"), check=False)
        self.assertEqual((r.returncode, "--tokens:" in r.stderr, "Traceback" in r.stderr), (2, True, False), r.stderr)

    def test_unused_tokens_reads_tailwind_theme_names_and_breakpoints(self):
        texts = ['<div class="md:flex rounded-xl font-display max-sm:hidden">', ".a{color:var(--x)} .b{--y: 1px}"]
        self.assertEqual(design.unused_tokens(["--breakpoint-md", "--radius-xl", "--font-display", "--x", "--y",
                                                 "--breakpoint-lg", "--shadow-xl", "--breakpoint-sm"], texts),
                         ["--y", "--breakpoint-lg"])  # rounded-xl ends -xl, so --shadow-xl reads as used (the ceiling)


class EditHook(HookCase):  # T-13049: an agent's edit of a UI file gets its lint findings back in the hook output
    def setUp(self):
        super().setUp()
        self.fm("init")

    def edit(self, rel, text, tool="Write", sid=None):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        payload = {"tool_name": tool, "tool_input": {"file_path": path}, "tool_response": {}}
        if sid:
            payload["session_id"] = sid
        out = self.hook("PostToolUseValidate", payload).stdout
        return (json.loads(out).get("hookSpecificOutput") or {}).get("additionalContext", "") if out.strip() else ""

    def test_a_finding_in_the_edited_file_comes_back_as_one_line(self):
        note = self.edit("ui/hero.html", "<main>\n  <img src=\"hero.png\">\n</main>\n")
        lines = [x for x in note.splitlines() if "img-alt" in x]
        self.assertEqual(len(lines), 1, note)
        self.assertIn("ui/hero.html:2: img-alt", lines[0])
        self.assertIn("fix:", lines[0])

    def test_a_clean_file_says_nothing_about_design(self):
        note = self.edit("ui/hero.html", "<main>\n  <img src=\"hero.png\" alt=\"The hero\">\n</main>\n")
        self.assertNotIn("design lint", note)
        self.assertNotIn("img-alt", note)

    def test_a_file_that_is_not_ui_is_not_linted(self):
        note = self.edit("tools/gen.py", "<img src=\"x.png\">\n")  # not a UI extension: no lint, no note
        self.assertNotIn("img-alt", note)

    def test_edit_and_multiedit_of_a_ui_file_get_the_lint_back_too(self):
        for tool in ("Edit", "MultiEdit"):  # each tool the hook routes gets the same note, not only Write
            note = self.edit("ui/" + tool + ".html", "<main>\n  <img src=\"hero.png\">\n</main>\n", tool=tool)
            self.assertIn("ui/" + tool + ".html:2: img-alt", note, tool)

    def test_more_than_five_findings_show_five_and_count_the_rest(self):
        note = self.edit("ui/many.html", "<main>\n" + "  <img src=\"a.png\">\n" * 6 + "</main>\n")
        self.assertEqual(len([x for x in note.splitlines() if "img-alt" in x]), 5, note)
        self.assertIn("found 6 issue(s)", note)
        self.assertIn("(and 1 more)", note)

    def test_the_same_findings_are_said_once_per_session(self):
        page = "<main>\n  <img src=\"hero.png\">\n</main>\n"
        self.assertIn("img-alt", self.edit("ui/dedupe.html", page, sid="sess-design-1"))
        self.assertNotIn("img-alt", self.edit("ui/dedupe.html", page, sid="sess-design-1"))  # said earlier: not again
        self.assertIn("img-alt", self.edit("ui/dedupe.html", page))  # no session id: nothing to dedupe against

    def test_a_font_token_defined_in_a_sibling_stylesheet_is_not_a_generic_font(self):
        app = "export const A = () => <p className=\"font-sans\">hi</p>;\n"
        self.assertIn("generic-font", self.edit("bare/App.jsx", app))  # control: alone, font-sans is the system face
        self.edit("ui/theme.css", ":root { --font-sans: \"Geist\", sans-serif; }\n")  # a sibling in the same folder
        self.assertNotIn("generic-font", self.edit("ui/App.jsx", app))


class Site(unittest.TestCase):
    def test_foremans_own_site_is_clean(self):
        found = design.lint([SITE])
        self.assertEqual(found, [], "\n".join(design.render(found)))


class OverflowGate(ForemanTestCase):
    """T-13050: fm design overflow PAGE measures the page's scrollWidth against its viewport at 360, 768, 1024 and
    1440 px, one pass or fail line each, and exits 1 naming the widths that overflow; no browser: not run, exit 2."""

    def setUp(self):
        super().setUp()
        if not headless_chrome():
            self.skipTest("no headless Chromium (FOREMAN_CHROME, chrome-headless-shell or Playwright's download)")

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_an_overflow_at_360_fails_the_gate_and_names_the_widths(self):
        page = self.write("wide.html", '<!doctype html><meta name="viewport" content="width=device-width">'
                                       '<div style="width: 800px">wider than a tablet</div>')
        p = self.fm("design", "overflow", page, check=False)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("✗ 360 px", p.stdout)
        self.assertIn("✗ 768 px", p.stdout)
        self.assertIn("✓ 1024 px", p.stdout)
        self.assertIn("✓ 1440 px", p.stdout)
        self.assertIn("overflow gate: FAIL at 360, 768 px", p.stdout)

    def test_a_fluid_page_passes_at_every_width(self):
        page = self.write("fluid.html", '<!doctype html><meta name="viewport" content="width=device-width">'
                                        '<p style="max-width: 100%; overflow-wrap: anywhere">text</p>')
        p = self.fm("design", "overflow", page, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        for w in (360, 768, 1024, 1440):
            self.assertIn(f"✓ {w} px", p.stdout)
        self.assertIn("overflow gate: pass at 360, 768, 1024, 1440 px", p.stdout)

    def test_an_empty_slot_cut_text_and_overlapping_text_fail_the_gate(self):  # T-3755 (T-8134)
        head = ('<!doctype html><meta name="viewport" content="width=device-width"><style>body { margin: 8px }'
                '.g { display: grid; grid-template-columns: 1fr 1fr; gap: 8px } .c { width: 80px; overflow: hidden; white-space: nowrap }'
                '.on { position: relative; top: -20px }</style>')
        clean = ('<div class="g"><p>Tests</p><p>Lanes</p></div><div class="g" data-empty-ok><p>One</p></div>'
                 '<div class="g"><p style="grid-column: 1 / 3">Wide</p></div><p>Some <b>bold</b> words</p>'
                 '<details><summary>More</summary><p>closed</p></details>'
                 '<p class="c" style="text-overflow: ellipsis" title="a long title, shown whole on hover">a long title, shown whole</p>'
                 '<div data-cut-ok><p class="c">a ticker that runs out of its box on purpose</p></div>')
        p = self.fm("design", "overflow", self.write("clean.html", head + clean), check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        for name, body, said in (("slot", '<div class="g" id="stats"><p>Lanes</p><p>Builds</p><p>Tests</p></div>',
                                  "div#stats: nothing in row 2, column 2 of its grid"),
                                 ("cut", '<p class="c">a sentence far too long for it</p>', 'p.c: its text is cut ("a sentence'),
                                 ("over", '<div>First line</div><div class="on">Second line</div>', "their texts overlap")):
            with self.subTest(name):
                p = self.fm("design", "overflow", self.write(name + ".html", head + clean + body), check=False)
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertIn(said, p.stdout)
                self.assertIn("overflow gate: FAIL at 360, 768, 1024, 1440 px", p.stdout)
                self.assertEqual(p.stdout.count("\n    "), 4, "one flaw at each width, nothing else")

    def test_flaws_past_the_first_twenty_are_counted(self):
        body = '<style>p { width: 40px; overflow: hidden; white-space: nowrap }</style>' + '<p>far too long for its box</p>' * 23
        p = self.fm("design", "overflow", self.write("many.html", "<!doctype html>" + body), check=False)
        self.assertIn("\n    and 3 more\n", p.stdout)

    def test_no_browser_is_not_run_not_clean(self):
        page = self.write("any.html", "<p>text</p>")
        p = self.fm("design", "overflow", page, check=False, env={"FOREMAN_CHROME": "none"})
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("not run", p.stdout + p.stderr)
        self.assertNotIn("overflow gate: pass", p.stdout)


class EditLint(ForemanTestCase):  # T-13105: an edit lints the edited file alone, with its folder's stylesheets as context
    def tree(self, files):
        for rel, text in files.items():
            path = os.path.join(self.tmp, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        return self.tmp

    def test_only_the_edited_file_is_reported(self):
        slop = ".card { transition: transform .2s ease; }\n"
        root = self.tree({"ui/card/Card.css": slop, "ui/card/Other.css": slop})
        found = design.lint_edit(os.path.join(root, "ui/card/Card.css"), root)
        self.assertTrue(found, "the edited file's motion with no reduced path is a finding")
        self.assertEqual({os.path.basename(f["file"]) for f in found}, {"Card.css"})

    def test_a_reduced_motion_path_in_a_parent_folder_counts(self):  # the context a sibling-only lint missed
        slop = ".card { transition: transform .2s ease; }\n"
        root = self.tree({"ui/card/Card.css": slop})
        self.assertTrue(design.lint_edit(os.path.join(root, "ui/card/Card.css"), root))
        root = self.tree({"ui/theme.css": "@media (prefers-reduced-motion: reduce) { .x { transition: none; } }\n"})
        self.assertEqual(design.lint_edit(os.path.join(root, "ui/card/Card.css"), root), [],
                         "the parent folder's stylesheet is read as context")

    def test_context_stops_at_the_project_root_and_the_cap(self):
        files = {f"ui/f{n}.css": "a { color: red; }\n" for n in range(design.CONTEXT_MAX + 5)}
        files["ui/card.css"] = ".card { transition: transform .2s ease; }\n"
        root = self.tree(files)
        self.tree({"outside.css": "@media (prefers-reduced-motion: reduce) { .x { transition: none; } }\n"})
        found = design.lint_edit(os.path.join(root, "ui/card.css"), os.path.join(root, "ui"))  # root = ui: not above it
        self.assertTrue(found, "a reduced path outside the project root is not context")


if __name__ == "__main__":
    unittest.main()
