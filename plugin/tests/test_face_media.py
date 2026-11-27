"""T-5283 (child c3 of T-4331, The face): the logo and media claims stay current. The mod's pane mark and the statusline
MARK draw the anvil-stone glyphs of design/sampo/logo/pane-glyph.txt; every svg in site/assets outside diagrams/ is a link
into design/sampo/logo; every other site/assets file is kept by the Design rule (a logo link, a font licence beside its
font, or named by its path); and each N-second length README.md states for live.mp4 and the tour is within 5 s of
demo/live.cast and of the tour's own length (smithtui's TOUR_RUN, TOUR_GAP and TOUR_HOLD)."""
import json
import os
import re
import unittest

from helpers import PLUGIN, read_text

from sampo import smithtui

ROOT = os.path.dirname(PLUGIN)
LOGO = os.path.join(ROOT, "design", "sampo", "logo")
ASSETS = os.path.join(ROOT, "site", "assets")
FONT_EXT = (".woff2", ".woff", ".ttf", ".otf")
TOLERANCE = 5.0


def mod_dir():
    """The mod that draws the pane: sampo-ui when present, else its old name foreman-ui."""
    for name in ("sampo-ui", "foreman-ui"):
        path = os.path.join(ROOT, "mods", name)
        if os.path.isdir(path):
            return path
    raise AssertionError("no mods/sampo-ui or mods/foreman-ui")


def pane_glyphs():
    """(rest, turn) from pane-glyph.txt: the rest glyph, and the glyphs of the turn cycle in order."""
    rest = turn = None
    for line in read_text(os.path.join(LOGO, "pane-glyph.txt")).splitlines():
        if line.startswith("rest:"):
            rest = line.split(":", 1)[1].strip()
        elif line.startswith("turn:"):
            turn = line.split(":", 1)[1].split()
    assert rest and turn, "pane-glyph.txt names no rest or turn glyphs"
    return rest, turn


def is_logo_link(path):
    """A symlink whose target sits in design/sampo/logo: the one home of the Runestone files."""
    return os.path.islink(path) and os.path.realpath(path).startswith(os.path.realpath(LOGO) + os.sep)


def font_key(name):
    """A licence or font name reduced to its family letters: OFL-martianmono.txt and MartianMono-normal.woff2 agree."""
    base = os.path.splitext(name)[0]
    if base.lower().startswith("ofl-"):
        base = base[4:]
    return re.sub(r"[^a-z]", "", base.lower())


def site_assets():
    """Every file under site/assets outside diagrams/, as (path relative to site/assets, absolute path)."""
    found = []
    for root, dirs, files in os.walk(ASSETS):
        if root == ASSETS:
            dirs[:] = [d for d in dirs if d != "diagrams"]
        for name in files:
            path = os.path.join(root, name)
            found.append((os.path.relpath(path, ASSETS), path))
    return sorted(found)


def named_elsewhere_corpus():
    """Text that may name a site asset by its path: site source (outside site/assets), README.md and MASTER.md.
    Test files are not part of it: a test that mentions a path in a comment or string would keep an unused asset."""
    paths = [os.path.join(ROOT, "README.md"), os.path.join(ROOT, "MASTER.md")]
    for root, dirs, files in os.walk(os.path.join(ROOT, "site")):
        if root == ASSETS or root.startswith(ASSETS + os.sep):
            dirs[:] = []
            continue
        if root == os.path.join(ROOT, "site"):
            dirs[:] = [d for d in dirs if d != "assets"]
        paths += [os.path.join(root, f) for f in files]
    texts = []
    for path in paths:
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="ignore") as f:
                texts.append(f.read())
    return "\n".join(texts)


def named_by_path(rel, corpus):
    """True when the corpus names the file as assets/NAME or site/assets/NAME (a bare file name does not count)."""
    return re.search(r"(?:^|[^\w./-])(?:site/)?assets/" + re.escape(rel) + r"(?![\w.-])", corpus) is not None


def kept_by_design_rule(rel, path, files_in_dir, corpus):
    name = os.path.basename(rel)
    if is_logo_link(path):
        return True
    if name.lower().endswith(FONT_EXT):
        licences = [f for f in files_in_dir if f.startswith("OFL-") and f.endswith(".txt")]
        if any(font_key(lic) and font_key(lic) in font_key(name) for lic in licences):
            return True
    if name.startswith("OFL-") and name.endswith(".txt"):
        fonts = [f for f in files_in_dir if f.lower().endswith(FONT_EXT)]
        if any(font_key(name) and font_key(name) in font_key(f) for f in fonts):
            return True
    return named_by_path(rel, corpus)


class PaneGlyph(unittest.TestCase):
    def test_pane_mark_uses_pane_glyphs(self):
        rest, turn = pane_glyphs()
        src = read_text(os.path.join(mod_dir(), "hooks", "kit.ts"))
        lines = [ln for ln in src.splitlines() if ln.lstrip().startswith("export const paneMark")]
        self.assertEqual(len(lines), 1, "kit.ts names one paneMark")
        glyphs = re.findall(r"'(\S)'", lines[0])
        self.assertEqual(set(glyphs), {rest, *turn}, "paneMark draws only the pane-glyph.txt glyphs")
        m = re.search(r"\?\s*'(\S)'\s*:\s*'(\S)'", lines[0])
        self.assertIsNotNone(m, "paneMark has the moving and the rest branch")
        self.assertEqual(m.group(1), turn[-1], "a moving frame draws the struck band")
        self.assertEqual(m.group(2), rest, "a still pane draws the rest anvil-stone")

    def test_statusline_mark_uses_the_rest_glyph(self):
        rest, _ = pane_glyphs()
        src = read_text(os.path.join(ROOT, "plugin", "hooks", "statusline"))
        m = re.search(r'^MARK = "(\S) ?"', src, re.M)
        self.assertIsNotNone(m, "statusline names its MARK")
        self.assertEqual(m.group(1), rest, "the statusline MARK is the rest glyph")


class SiteAssets(unittest.TestCase):
    def test_svg_in_site_assets_links_the_logo(self):
        bad = [rel for rel, path in site_assets() if rel.lower().endswith(".svg") and not is_logo_link(path)]
        self.assertEqual(bad, [], "every svg in site/assets outside diagrams/ is a link into design/sampo/logo")

    def test_every_other_site_asset_is_kept_by_the_design_rule(self):
        corpus = named_elsewhere_corpus()
        assets = site_assets()
        bad = []
        for rel, path in assets:
            if rel.lower().endswith(".svg"):
                continue
            files_in_dir = os.listdir(os.path.dirname(path))
            if not kept_by_design_rule(rel, path, files_in_dir, corpus):
                bad.append(rel)
        self.assertEqual(bad, [], "each site/assets file is a logo link, a font with its licence, or named by its path")


class ReadmeLengths(unittest.TestCase):
    def cast_length(self):
        """The last event's time in demo/live.cast (asciinema v2: a header object, then [time, "o", data] lines)."""
        events = [ln for ln in read_text(os.path.join(ROOT, "demo", "live.cast")).splitlines() if ln.startswith("[")]
        return float(json.loads(events[-1])[0])

    def stated(self, marker):
        """The N of each README line naming `marker` with an N-second length."""
        found = []
        for line in read_text(os.path.join(ROOT, "README.md")).splitlines():
            m = re.search(r"(\d+)-second", line)
            if m and marker in line:
                found.append(int(m.group(1)))
        return found

    def test_live_mp4_length_is_the_cast_length(self):
        lengths = self.stated("live.mp4")
        self.assertTrue(lengths, "README.md states a length for live.mp4")
        cast = self.cast_length()
        for n in lengths:
            self.assertLessEqual(abs(n - cast), TOLERANCE, f"README says {n} s, demo/live.cast runs {cast:g} s")

    def test_tour_length_is_the_tour_run(self):
        lengths = self.stated("--tour")
        self.assertTrue(lengths, "README.md states a length for the tour")
        tour = len(smithtui.TOUR_RUN) * smithtui.TOUR_GAP + smithtui.TOUR_HOLD
        for n in lengths:
            self.assertLessEqual(abs(n - tour), TOLERANCE, f"README says {n} s, the tour runs {tour:g} s")


if __name__ == "__main__":
    unittest.main()
