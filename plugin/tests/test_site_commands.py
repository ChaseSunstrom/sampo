"""T-5282: the site's commands and links resolve. One fresh build goes to a temp folder; then:
every `sampo` / `fm` command in a code or pre element of a built page parses with test_docexamples.check; every README
link under the published site URL names a built file, and its #anchor an id in that file; every built html page is
features/SLUG of a PAGES slug or one of PAGE_KINDS, so a new kind of page fails here until it is named below."""
import fnmatch
import html
import os
import re
import unittest

from helpers import PLUGIN, SampoTestCase, built_site, read_text
from test_docexamples import check
from test_site_build import site

ROOT = os.path.dirname(PLUGIN)
SITE_URL = "https://chasesunstrom.github.io/sampo/"  # where the README points readers
# the built html pages that are not features/SLUG: the landing, the features index, the genesis page, the cards and works pages, the
# generated case studies (stories/*) and the copied playbook examples (gallery/*). Paths relative to the build folder.
PAGE_KINDS = ("index.html", "features/index.html", "genesis/index.html", "cards.html", "works.html", "stories/*.html", "gallery/*.html",
              "gallery/effects/*.html")  # T-11714: T-7902's effect templates
ELEMENT = re.compile(r"(?is)<(code|pre)\b[^>]*>(.*?)</\1>")
TAG = re.compile(r"<[^>]+>")
COMMAND = re.compile(r"^\s*(?:\$ )?(?:env\s+(?:\w+=\S*\s+)+)?((?:sampo|fm)\b.*)$")  # env X=1 sampo ...
SEGMENT = re.compile(r"\s(?:&&|\|\||;)\s")  # cd demo && sampo ...: each part is a command of its own
LINK = re.compile(re.escape(SITE_URL) + r"[^\s)\"'<>]*")


def commands(page: str):
    """Each sampo / fm command in a code or pre element of one page, entities decoded."""
    for _, body in ELEMENT.findall(page):
        for line in html.unescape(TAG.sub("", body)).splitlines():
            for part in SEGMENT.split(line):
                m = COMMAND.match(part)
                if m:
                    yield m.group(1).rstrip()


def command_problems(page: str):
    """(command, what the CLI says) for each command the CLI rejects in one page."""
    return [(cmd, finding) for cmd in commands(page) for finding in check(cmd)]


def link_problems(readme: str, built: str):
    """(link, why) for each README link under SITE_URL that the build does not serve: a file that is not built, or an
    #anchor that no id in that file carries."""
    out = []
    for link in sorted(set(LINK.findall(readme))):
        path, _, anchor = link[len(SITE_URL):].partition("#")
        path = path or "index.html"
        if path.endswith("/"):
            path += "index.html"
        target = os.path.join(built, path)
        if not os.path.isfile(target):
            out.append((link, f"no built file {path}"))
        elif anchor and not re.search(r"""\sid=["']%s["']""" % re.escape(anchor), read_text(target)):
            out.append((link, f"no id {anchor} in {path}"))
    return out


def page_problems(pages, slugs):
    """Each built html page (relative path) that is neither features/SLUG for a PAGES slug nor one of PAGE_KINDS."""
    out = []
    for rel in pages:
        if rel.startswith("features/") and rel[len("features/"):-len(".html")] in slugs:
            continue
        # a kind's * matches one name in its folder, never a page one folder further down (fnmatch's * crosses "/")
        if any(os.path.dirname(rel) == folder and fnmatch.fnmatch(os.path.basename(rel), name)
               for folder, _, name in (kind.rpartition("/") for kind in PAGE_KINDS)):
            continue
        out.append(rel)
    return out


class SiteCommands(SampoTestCase):  # its own FOREMAN_HOME: a bad command is a friction vote the CLI logs
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.out = built_site()  # T-14897: the one shared build, read only
        cls.pages = sorted(os.path.relpath(os.path.join(dp, n), cls.out)
                           for dp, _, names in os.walk(cls.out) for n in names if n.endswith(".html"))
        cls.texts = {rel: read_text(os.path.join(cls.out, rel)) for rel in cls.pages}
        cls.slugs = {p["slug"] for p in site("pages").PAGES}
        cls.readme = read_text(os.path.join(ROOT, "README.md"))

    def test_commands_in_pages_parse(self):
        found = [(rel, cmd, why) for rel in self.pages for cmd, why in command_problems(self.texts[rel])]
        self.assertEqual(found, [])
        seen = sum(len(list(commands(self.texts[rel]))) for rel in self.pages)
        self.assertGreater(seen, 100, "the pages show too few commands: the check is looking at nothing")

    def test_readme_links_resolve(self):
        links = sorted(set(LINK.findall(self.readme)))
        self.assertGreater(len(links), 0, "the README links no site page: the check is looking at nothing")
        self.assertEqual(link_problems(self.readme, self.out), [])

    def test_every_page_is_a_slug_or_a_kind(self):
        self.assertIn("works.html", self.pages, "the project gallery is linked from the navigation")
        self.assertEqual(page_problems(self.pages, self.slugs), [])

    def test_seeded_faults_fail(self):
        """The checks bite: a made-up flag, a made-up page, and a made-up anchor each fail."""
        self.assertTrue(command_problems("<pre>sampo code --no-such-flag</pre>"))
        self.assertTrue(command_problems("<code>sampo bogusverb</code>"))
        self.assertTrue(command_problems("<pre>cd demo && sampo bogusverb</pre>"))
        self.assertTrue(link_problems(f"[x]({SITE_URL}features/no-such-page.html)", self.out))
        self.assertTrue(link_problems(f"[x]({SITE_URL}features/code.html#no-such-anchor)", self.out))
        self.assertTrue(page_problems(self.pages + ["features/planted.html"], self.slugs))
        self.assertTrue(page_problems(self.pages + ["gallery/sub/planted.html"], self.slugs))
