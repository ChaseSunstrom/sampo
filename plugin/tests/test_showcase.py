"""T-10144: docs/showcase/showcase.html, the one-page scroll showcase of Sampo's whole architecture and pipeline. One
self-contained file, hand-written and checked in; this module is its drift test: a verb, a feature group, a module it
names or a count that the tree no longer matches turns it red, so the page stays complete without a build step.
The numbers it shows are counts read from the tree (the test allows a stated drift, never a number above the tree's);
no latency is asserted, and the page labels the one hook line it carries a budget, not a measurement."""
import functools
import getpass
import http.server
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request

from helpers import PLUGIN, devtools, headless_chrome, polls

sys.path.insert(0, os.path.join(PLUGIN, "lib"))

ROOT = os.path.dirname(PLUGIN)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import showcase_counts  # noqa: E402  T-14628: the numbers' script; the page is its output
from showcase_counts import tree_counts  # noqa: E402
PAGE = os.path.join(ROOT, "docs", "showcase", "showcase.html")
LOGO = os.path.join(ROOT, "design", "sampo", "logo", "mark-animated.svg")
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"

GROUPS = ("core-loop", "multi-machine", "organization", "command-index")
FEATURES = {  # the sub-sections of each group the request names, one id each
    "multi-machine": ("machine-identity", "fleet-claims", "serve-remote", "session-bus", "repo-sync", "session-list"),
    "organization": ("share-lessons", "private-terms", "sensitive-repos", "agent-integrations", "mcp-server",
                     "budgets"),
}
# a count the page shows -> (the tree's value, the share of it the page may trail by before the page is stale)
TOLERANCE = {"tasks": 0.25, "modules": 0.10, "verbs": 0.10, "tests": 0.10, "hooks": 0.0}


def page():
    with open(PAGE, encoding="utf-8") as f:
        return f.read()


def verbs():
    """Every name `sampo help --all` lists: each command in its tier, then the Sampo names (aliases)."""
    from sampo import cli
    cli.build_parser()
    names = [n for _, row in cli.HELP_TIERS for n in row.split()]
    return names, list(cli.RENAMES)


class Shape(unittest.TestCase):
    def test_one_self_contained_page_with_one_outside_script(self):
        text = page()
        self.assertTrue(text.lstrip().lower().startswith("<!doctype html>"))
        outside = set(re.findall(r"""(?:src|href|action)\s*=\s*["'](https?:[^"']+)""", text))
        outside |= set(re.findall(r"""url\(\s*["']?(https?:[^)"']+)""", text)) | set(re.findall(r"""@import\s+["']?(https?:[^;"']+)""", text))
        self.assertEqual(outside - {MERMAID}, set(), "the page links nothing outside itself but the pinned mermaid script")
        self.assertEqual(text.count(MERMAID), 1, "mermaid loads from the one pinned jsdelivr URL, once")
        self.assertNotRegex(text, r"<link[^>]+rel=[\"']?stylesheet", "inline CSS only")

    def test_a_section_for_each_feature_group_and_each_feature(self):
        text = page()
        ids = re.findall(r"""<(?:section|article)\b[^>]*\bid="([^"]+)""", text)
        for group in GROUPS:
            self.assertEqual(ids.count(group), 1, f"one section with id={group}")
        for group, feats in FEATURES.items():
            body = re.search(rf'<section\b[^>]*id="{group}".*?</section>', text, re.S).group(0)
            for feat in feats:
                self.assertEqual(len(re.findall(rf'<article\b[^>]*id="{feat}"', body)), 1, f"{group} holds one article #{feat}")

    def test_every_verb_help_all_lists_is_in_the_command_index(self):
        text = page()
        index = re.search(r'<section\b[^>]*id="command-index".*?</section>', text, re.S).group(0)
        listed = set(re.findall(r'data-verb="([^"]+)"', index))
        names, aliases = verbs()
        self.assertGreater(len(names), 150)
        self.assertEqual(sorted(set(names) - listed), [], "a verb sampo help --all lists is missing from the index: add it")
        self.assertEqual(sorted(set(aliases) - listed), [], "a Sampo name (alias) is missing from the index")
        self.assertEqual(sorted(listed - set(names) - set(aliases)), [], "the index names a verb help --all no longer lists")

    def test_command_index_lists_each_command_once_in_its_help_tier(self):
        from sampo import cli
        names, aliases = verbs()
        index = page().split('id="command-index"', 1)[1].split("</section>", 1)[0]
        self.assertCountEqual(re.findall(r'data-verb="([^"]+)"', index), names + aliases)
        self.assertIn(f"All {len(names)} commands", index)
        for title, row in cli.HELP_TIERS:
            with self.subTest(tier=title):
                group = index.split(f"<h3>{title} <small>", 1)[1].split("</ul>", 1)[0]
                self.assertCountEqual(re.findall(r'data-verb="([^"]+)"', group), row.split())

    def test_every_module_and_pipeline_stage_the_page_names_exists(self):
        text = page()
        mods = set(re.findall(r'data-module="([^"]+)"', text))
        self.assertGreater(len(mods), 12, "the page names the modules each feature lives in")
        for m in sorted(mods):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "lib", "sampo", m + ".py")), f"data-module={m}: no such module")
        stages = set(re.findall(r'data-stage="([^"]+)"', text))
        self.assertGreaterEqual(len(stages), 6, "the pipeline's stages are named")
        code = ""
        for name in ("lanes.py", "core.py"):
            with open(os.path.join(PLUGIN, "lib", "sampo", name), encoding="utf-8") as f:
                code += f.read()
        for s in sorted(stages):
            self.assertIn(s, code, f"data-stage={s}: lanes.py and core.py never name it")

    def test_every_diagram_keeps_its_source_in_a_visible_pre(self):
        text = page()
        figs = re.findall(r'<figure class="diagram"[^>]*>(.*?)</figure>', text, re.S)
        self.assertGreaterEqual(len(figs), 8, "a diagram or more per feature group")
        for fig in figs:
            src = re.search(r'<pre class="mermaid-src">(.*?)</pre>', fig, re.S)
            self.assertTrue(src, "each diagram's source stays in a pre for when the script fails")
            self.assertRegex(src.group(1).strip(), r"^(flowchart|sequenceDiagram|stateDiagram-v2|graph)\b")
        self.assertNotRegex(text, r"mermaid-src\{[^}]*display:\s*none", "the fallback is visible until a diagram is drawn")

    def test_the_logo_is_the_repos_animated_mark_and_motion_is_kept_in_bounds(self):
        text = page()
        with open(LOGO, encoding="utf-8") as f:
            logo = f.read().strip()
        self.assertIn(logo, text, "design/sampo/logo/mark-animated.svg inlined verbatim")
        self.assertRegex(text, r"@media\s*\(prefers-reduced-motion:\s*reduce\)")
        css = "".join(re.findall(r"<style>(.*?)</style>", text.replace(logo, ""), re.S))
        blurred = [m.group(1).strip() for m in re.finditer(r"([^{}]+)\{[^{}]*backdrop-filter", css)]
        self.assertTrue(blurred)
        for sel in blurred:
            self.assertRegex(sel, r"\.glass\b", f"backdrop-filter only on the hero and the cards (.glass), not {sel!r}")

    def test_the_footer_pins_the_commit_and_calls_the_numbers_a_local_sample(self):
        text = page()
        foot = re.search(r"<footer\b.*?</footer>", text, re.S).group(0)
        self.assertRegex(foot, r"\b[0-9a-f]{7,12}\b")
        self.assertRegex(foot, r"\b20\d\d-\d\d-\d\d\b")
        self.assertIn("local sample, not a guarantee", foot)

    def test_the_hook_line_is_the_benchmarks_budget_not_a_measurement(self):
        with open(os.path.join(PLUGIN, "tests", "bench_hooks.py"), encoding="utf-8") as f:
            budget = int(re.search(r'BUDGET_MS = \{"default": (\d+)', f.read()).group(1))
        m = re.search(r'data-budget-ms="(\d+)"', page())
        self.assertTrue(m, "the numbers panel carries the hook budget")
        self.assertEqual(int(m.group(1)), budget, "the page's hook budget is bench_hooks.py's default")


class NumbersAndPrivate(unittest.TestCase):
    def test_a_stale_copy_refreshed_by_the_script_matches_the_tree(self):  # T-14628: the script, not a hand edit, sets them
        stale = re.sub(r'(data-count="\w+"[^>]*>)[\d,]+<', r"\g<1>1<", page())
        tree = tree_counts()
        fresh = showcase_counts.refresh(stale, tree)
        shown = {k: int(v.replace(",", "")) for k, v in re.findall(r'data-count="(\w+)"[^>]*>([\d,]+)<', fresh)}
        self.assertEqual(shown, tree)
        # its numbers may lag the tree by TOLERANCE (the next test): an exact page went red with every close that added a task
        own = {k: int(v.replace(",", "")) for k, v in re.findall(r'data-count="(\w+)"[^>]*>([\d,]+)<', page())}
        self.assertEqual(showcase_counts.refresh(page(), own), page(), "the committed page is written as the script writes it")

    def test_numbers_and_private_counts_match_the_tree(self):
        text = page()
        tree = tree_counts()
        shown = {k: int(v.replace(",", "")) for k, v in re.findall(r'data-count="(\w+)"[^>]*>([\d,]+)<', text)}
        self.assertEqual(sorted(shown), sorted(TOLERANCE), "the numbers panel shows each count once")
        for key, now in tree.items():
            self.assertLessEqual(shown[key], now, f"{key}: the page claims {shown[key]}, the tree has {now}")
            self.assertGreaterEqual(shown[key], now * (1 - TOLERANCE[key]),
                                    f"{key}: the page says {shown[key]}, the tree has {now}: refresh the page's number")

    def test_numbers_and_private_scan_finds_no_personal_text(self):
        text = page()
        words = ["Sunstrom", "ChaseSunstrom"]
        for cmd in (("git", "config", "user.name"), ("git", "config", "user.email")):
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            words += [w for w in r.stdout.strip().replace("@", " ").split() if len(w) > 3]
        try:
            user = getpass.getuser()
            if user not in ("runner", "root"):  # a CI or system account names nobody, and the page says "task runner"
                words.append(user)
        except (KeyError, OSError):
            pass
        host = socket.gethostname().split(".")[0]
        if len(host) > 3 and host.lower() not in ("localhost", "sampo"):
            words.append(host)
        low = text.lower()
        for w in words:
            if len(w) > 3:
                self.assertNotIn(w.lower(), low, "a personal name, user name or host name is on the page")
        self.assertNotRegex(text, r"/(?:home|Users|root)/[\w.-]+", "no home path")
        self.assertNotRegex(text, r"[A-Za-z]:\\Users\\", "no windows home path")
        self.assertNotRegex(text, r"[\w.+-]+@[\w-]+(?:\.[A-Za-z]{2,})+", "no email address (the pinned mermaid@11.4.1 version is not one)")
        self.assertNotRegex(text, r"github\.com/\w", "no repository owner's profile or repo URL")


class Renders(unittest.TestCase):
    """The page in a headless Chromium at 1280 and 400 px, dark and light: no sideways scroll and every diagram drawn.
    mermaid is fetched once into a temp dir and a temp copy of the page points at it (the checked-in page keeps the
    pinned CDN URL); a frame at each width serves the page from 127.0.0.1, so the 400 px layout is a real 400 px viewport."""

    @classmethod
    def setUpClass(cls):
        cls.browser = headless_chrome()
        if not cls.browser:
            raise unittest.SkipTest("no headless Chromium (FOREMAN_CHROME, chrome-headless-shell or Playwright's download)")
        cls.tmp = tempfile.mkdtemp()
        try:
            with urllib.request.urlopen(MERMAID, timeout=60) as r:
                lib = r.read()
        except OSError as e:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest(f"mermaid could not be fetched from {MERMAID}: {e!r}") from None
        with open(os.path.join(cls.tmp, "mermaid.min.js"), "wb") as f:
            f.write(lib)
        with open(os.path.join(cls.tmp, "showcase.html"), "w", encoding="utf-8") as f:
            f.write(page().replace(MERMAID, "mermaid.min.js"))
        for width in (1280, 400):
            with open(os.path.join(cls.tmp, f"frame-{width}.html"), "w", encoding="utf-8") as f:
                f.write(f'<!doctype html><body style="margin:0"><iframe src="showcase.html" width="{width}" height="1000" '
                        'style="border:0;display:block"></iframe></body>')
        handler = functools.partial(_Quiet, directory=cls.tmp)
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)

    PROBE = """(() => {
      const f = document.querySelector('iframe'), d = f.contentDocument;
      if (!d || !d.body || !d.documentElement) return null;
      const de = d.documentElement, vw = de.clientWidth, figs = [...d.querySelectorAll('figure.diagram')];
      const drawn = figs.filter(x => x.dataset.state === 'drawn' && x.querySelector('.drawn svg'));
      const wide = [...d.body.querySelectorAll('*')].filter(e => !e.closest('.drawn, .scroll, svg, pre')
        && e.getBoundingClientRect().right > vw + 1).slice(0, 5).map(e => e.tagName + '.' + e.className);
      const bg = getComputedStyle(d.body).backgroundColor.match(/\\d+/g).slice(0, 3).map(Number);
      return { vw, scrollW: de.scrollWidth, figs: figs.length, drawn: drawn.length,
               failed: figs.filter(x => x.dataset.state === 'failed').length, wide,
               dark: f.contentWindow.matchMedia('(prefers-color-scheme: dark)').matches,
               luma: (0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2]) / 255,
               sections: d.querySelectorAll('section[id]').length };
    })()"""

    def look(self, width, scheme):
        def done(got):
            s = got[-1]
            return bool(s) and s["figs"] > 0 and s["drawn"] + s["failed"] == s["figs"]
        try:
            got = devtools(self.browser, f"http://127.0.0.1:{self.server.server_address[1]}/frame-{width}.html",
                           tempfile.mkdtemp(dir=self.tmp), "", [("prefers-color-scheme", scheme)], polls(), self.PROBE,
                           until=done)
        except (EOFError, BrokenPipeError, FileNotFoundError, PermissionError) as e:  # a root sandbox, no libs
            self.skipTest(f"{self.browser} didn't take DevTools over a pipe: {e!r}")
        self.assertTrue(got and got[-1], f"the page never loaded at {width} px")
        return got[-1]

    def test_renders_at_1280_and_400_px_in_dark_and_light_with_no_sideways_scroll_and_every_diagram_drawn(self):
        for width in (1280, 400):
            for scheme in ("dark", "light"):
                with self.subTest(width=width, scheme=scheme):
                    s = self.look(width, scheme)
                    self.assertTrue(width - 24 <= s["vw"] <= width, f"the frame is {width} px wide less a scrollbar: {s['vw']}")
                    self.assertGreaterEqual(s["figs"], 8)
                    self.assertEqual((s["failed"], s["drawn"]), (0, s["figs"]), f"every mermaid block drawn: {s}")
                    self.assertLessEqual(s["scrollW"], s["vw"], f"no horizontal scroll: {s['scrollW']} > {s['vw']} ({s['wide']})")
                    self.assertEqual(s["wide"], [], "no element pokes out of the viewport")
                    self.assertEqual(s["dark"], scheme == "dark")
                    self.assertTrue(s["luma"] < 0.25 if scheme == "dark" else s["luma"] > 0.75, f"the {scheme} theme is applied: {s['luma']:.2f}")
                    self.assertGreaterEqual(s["sections"], 4)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == "__main__":
    unittest.main()
