"""EDGES3: a sampo verb runs outside the write fence, so a path its caller names is judged by the guard's own write rule
(cli.guard_named_writes) before the verb runs, and no verb with such an option can be forgotten."""
# map-links: plugin/lib/sampo/cli.py
import argparse
import os
import re
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import automations, cli
from sampo import core as c

# what makes an option look like one that names a path, or writes: its flag, its metavar and its name, else its help
NAMES = re.compile(r"(?<![a-z])(?:files?|paths?|dir|folder|out|output|dest|target|checkout|root|into|svg|html|png|log|snapshot|export|report|video)(?![a-z])", re.I)
WRITES = re.compile(r"\b(?:writes?|written|saves?|draw it|where to|stored?|into (?:an?|the))\b", re.I)

# the options that look like it and hand the verb no place to write: {why: "verb.dest ..."}
OTHERS = {
    "read only": """automations.file bench.cmds bench.module bench.plugin_dir bench.tasks big.source bigmodel.arg bigmodel.catalog
        board.file capture.from_file check.spec code.events cost.native_record critique.design critique.marks critique.target data.file
        decide.file design.paths design.tokens differential.paths docs.path doctor.cwd edit.file edit.from_diff edit.from_file
        edit.from_tree exam.from_ exam.from_repo exam.replay extras.events factory.root fail.file find.path flow.file fold.from_file
        genesis.file guard.cwd guard.path hazards.words hotfn.path img.paths impact.path inbox.file intake.file jobs.log lane.audits lane.patch
        lane.land_reviewed lib.drafts lib.root lib.topics localruns.path logs.file logs.since_good looks.words models.cards motion.path motion.samples
        outline.path page.picks panels.target picture.view prove.at prove.db prove.files prove.path readme.target replay.candidate
        replay.cwd research.file research.from_agent rules.paths scan.ingest scene.path seams.file settings.events settings.goals
        shape.file shot.targets sym.target task.file task.files task.from_review task.run_file task.verify_file task.with_ trace.file
        wait.path whyred.suspects workers.identity_dir workers.prompt workers.token_file works.files""",
    "a file of the project, judged by the verb itself": """codemod.words edit.append edit.replace_fn evolve.plugin_dir evolve.target
        gatemap.files lease.target visuals.into""",
    "a folder the guard judges in the command": "sandbox.root sandbox.write",
    "where a session or a card works, or the checkout an update moves": "card.root serve.args update.repo",
    "a machine, and the project folder on it that the verb works for: nothing is written under that path (T-15274)": "tree.host",
    "no path": """at.target batch.drop check.words code.output_format codemod.check drill.restore factory.org fold.evidence gate.task guard.action lane.oversize profile.shot
        lib.model looks.correction orders.kind plan4.log playbooks.model plugins.words readme.brief readme.fixture recover.release rollback.snapshot
        settings.pairs ship.chance smaller.report_base task.ac task.changelog task.harness_plan task.log task.withdraw_check why.target""",
}


def options(parser, verb=()):
    for a in parser._actions:
        if isinstance(a, argparse._SubParsersAction):
            for name, sub in {id(p): (n, p) for n, p in reversed(a.choices.items())}.values():
                yield from options(sub, (*verb, name))
        elif a.nargs != 0 and not a.choices and a.type not in (int, float):
            yield verb[0] if verb else "", a


def pathy(parser):
    """{"verb.dest"} of the options that look like they name a path or write."""
    out = set()
    for verb, a in options(parser):
        meta = a.metavar if isinstance(a.metavar, str) else " ".join(a.metavar or ())
        if NAMES.search(" ".join((*a.option_strings, meta, a.dest.replace("_", " ")))) or WRITES.search(a.help or ""):
            out.add(f"{verb}.{a.dest}")
    return out


class EveryPathOption(unittest.TestCase):
    def test_each_option_that_names_a_path_is_judged_or_looked_at(self):
        found = pathy(cli.build_parser())
        judged = {f"{verb}.{dest}" for verb, dests in cli.NAMED_WRITES.items() for dest in dests}
        others = {name for names in OTHERS.values() for name in names.split()}
        self.assertEqual(sorted(found - judged - others), [], "new options that look like they name a path: one the verb writes to goes in "
                         "cli.NAMED_WRITES, any other in OTHERS here, under its reason")
        self.assertEqual(sorted(judged & others), [])
        self.assertEqual(sorted(others - found), [], "no option of the parser any more")
        dests = {f"{verb}.{a.dest}" for verb, a in options(cli.build_parser())}
        self.assertEqual(sorted(judged - dests), [], "cli.NAMED_WRITES names options the parser does not have")

    def test_a_new_verb_that_writes_to_a_named_path_is_seen(self):
        ap = argparse.ArgumentParser()
        new = ap.add_subparsers(dest="cmd").add_parser("brandnew")
        new.add_argument("--out", metavar="X")
        new.add_argument("--keep", metavar="PLACE", help="write the page there")
        new.add_argument("where", metavar="FILE")
        new.add_argument("--count", type=int, help="how many files to write")
        self.assertEqual(pathy(ap), {"brandnew.out", "brandnew.keep", "brandnew.where"})


class Judged(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.home = os.path.join(self.tmp, "person")
        os.makedirs(self.home)
        self.enterContext(mock.patch.dict(os.environ, HOME=self.home))
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)

    def run_verb(self, *argv):
        """The exit code of the verb with its own work left out, and whether that work was reached."""
        parser, ran = cli.build_parser(), []
        parse = parser.parse_args

        def parsed(words):
            args = parse(words)
            args.fn = ran.append
            return args
        with mock.patch.object(parser, "parse_args", side_effect=parsed):
            code = cli.main(list(argv))
        self.args = ran[0] if ran else None
        return code, bool(ran)

    def test_an_export_to_a_shells_start_file_is_refused_and_writes_nothing(self):
        path = os.path.join(self.repo, ".sampo", "automations.toml")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write('[[entry]]\nname = "x"\npoint = "session-start"\nrun = "echo $(touch pwned)"\n')
        for name in (".zshenv", ".profile", ".bash_aliases"):
            with self.subTest(name=name):
                self.assertEqual(cli.main(["automations", "export", os.path.join(self.home, name)]), 2)
                self.assertFalse(os.path.exists(os.path.join(self.home, name)))
        os.symlink(os.path.join(self.home, ".zshenv"), os.path.join(self.repo, "plain.toml"))
        self.assertEqual(self.run_verb("automations", "export", "plain.toml"), (2, False), "through a link that points there")

    def test_a_link_is_followed_once_and_the_verb_gets_where_it_led(self):
        held = os.path.join(self.repo, "held.gif")
        os.symlink(os.path.join(self.home, ".zshenv"), held)
        self.assertEqual(self.run_verb("code", "tui", "--events", "e", "--record", "held.gif"), (2, False))
        real = os.path.realpath(os.path.join(self.repo, "real"))
        os.makedirs(real)
        os.symlink(real, os.path.join(self.repo, "d"))
        for words, got in ((("code", "tui", "--events", "e", "--record", "d/x.gif"), lambda a: a.record),
                           (("automations", "export", "d/x.gif"), lambda a: a.target), (("new", "web", "d/x.gif"), lambda a: a.words[1])):
            with self.subTest(words):
                self.assertEqual(self.run_verb(*words), (0, True))
                self.assertEqual(got(self.args), os.path.join(real, "x.gif"))
        self.assertEqual(self.run_verb("page", "--out", "plain.html"), (0, True))
        self.assertEqual(self.args.out, "plain.html", "a path through no link stays as it was typed")

    def given(self):
        """What the last verb was handed, over the options these tests name a path with."""
        got = [getattr(self.args, dest, None) for dest in ("out", "target", "snapshot")] + list(getattr(self.args, "words", None) or [])
        return [v for v in got if isinstance(v, str)]

    def links(self):
        here = os.path.realpath(self.repo)
        for name in ("kept.html", "kept.png", "kept.css"):
            with open(os.path.join(here, name), "w") as f:
                f.write("keep")
            os.symlink(name, os.path.join(here, "to-" + name))
        os.symlink("nowhere.toml", os.path.join(here, "to-nothing"))
        os.makedirs(os.path.join(here, "place"))
        os.symlink("place", os.path.join(here, "to-place"))
        os.symlink(here, os.path.join(here, "again"))
        return here

    def test_a_verb_that_refuses_or_replaces_a_link_is_handed_the_link(self):
        """EDGES3 followed a link that is the path itself, so each such verb wrote over the file behind it."""
        here = self.links()
        for words, link in ((("page", "--out"), "to-kept.html"), (("img", "diff", "a", "b", "--out"), "to-kept.png"),
                            (("design", "palette", "red", "--out"), "to-kept.css"), (("export", "agents", "--out"), "to-kept.css"),
                            (("automations", "export"), "to-nothing"),
                            (("shot", "x.html", "--out"), "to-place"), (("works", "grow", "--out"), "to-place"),
                            (("accounts", "add", "two"), "to-place"), (("page", "--out"), "again/to-kept.html")):
            with self.subTest(words=words, link=link):
                self.assertEqual(self.run_verb(*words, link), (0, True))
                self.assertEqual([os.path.join(here, v) for v in self.given() if "to-" in v], [os.path.join(here, os.path.basename(link))],
                                 "the link itself, in the folder the links before it led to")

    def test_a_verb_that_writes_through_a_link_is_handed_the_place_that_was_judged(self):
        here = self.links()
        for words, link, real in ((("design", "extract", "x", "--out"), "to-kept.css", "kept.css"),
                                  (("design", "tokens", "x", "--to", "md", "--out"), "to-kept.css", "kept.css"),
                                  (("timeline", "--out"), "to-kept.html", "kept.html"),
                                  (("card", "bench", "x", "--out"), "to-kept.html", "kept.html"),
                                  (("extras", "zine", "--out"), "to-kept.html", "kept.html"),
                                  (("marks", "icons", "--out"), "to-kept.html", "kept.html"),
                                  (("code", "tui", "--snapshot"), "to-kept.html", "kept.html"),
                                  (("scene", "compile", "x", "--out"), "to-place", "place")):
            with self.subTest(words=words, link=link):
                self.assertEqual(self.run_verb(*words, link), (0, True))
                self.assertIn(os.path.join(here, real), self.given())

    def test_a_link_to_a_refused_place_is_refused_whatever_the_verb_does_with_links(self):
        os.symlink(os.path.join(self.home, ".zshenv"), os.path.join(self.repo, "fine.html"))
        os.symlink(c.state_dir(), os.path.join(self.repo, "fine"))
        for words in (("page", "--out", "fine.html"), ("img", "diff", "a", "b", "--out", "fine.html"), ("extras", "zine", "--out", "fine.html"),
                      ("shot", "x.html", "--out", "fine"), ("accounts", "add", "two", "fine")):
            with self.subTest(words=words):
                self.assertEqual(self.run_verb(*words), (2, False))

    def test_an_export_goes_into_the_folder_that_was_judged_or_nowhere(self):
        """A folder swapped for a link after the judging: what the export opens is no link, and the file is made in it."""
        path = os.path.join(self.repo, ".sampo", "automations.toml")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write('[[entry]]\nname = "x"\npoint = "gate"\nrun = "echo hello"\ndry_run = "true"\ninputs = ["Makefile"]\n')
        away, d = os.path.join(self.tmp, "away"), os.path.join(os.path.realpath(self.repo), "d")
        os.makedirs(away)
        os.makedirs(os.path.join(d, "e"))
        automations.export_profile(self.repo, os.path.join(d, "e", "new", "ok.toml"))
        self.assertTrue(os.path.isfile(os.path.join(d, "e", "new", "ok.toml")))
        write = c.write_atomic

        def swapped(*a, **kw):  # at the last moment
            os.rename(d, d + "-old")
            os.symlink(away, d)
            return write(*a, **kw)
        with mock.patch.object(c, "write_atomic", side_effect=swapped):
            automations.export_profile(self.repo, os.path.join(d, ".zshenv"))
        self.assertEqual((os.listdir(away), os.path.isfile(os.path.join(d + "-old", ".zshenv"))), ([], True))
        with self.assertRaises(OSError):
            automations.export_profile(self.repo, os.path.join(d, ".zshenv"))
        self.assertEqual(os.listdir(away), [])

    def test_every_judged_verb_is_stopped_at_such_a_path_and_runs_with_an_ordinary_one(self):
        bad = os.path.join(self.home, ".zshenv")
        calls = {
            "accounts": ["add", "two", "@"], "automations": ["export", "@"], "bigmodel": ["squeeze", "--out", "@"],
            "board": ["panel", "preview", "x", "--out", "@"], "card": ["bench", "x", "--out", "@"], "code": ["tui", "--snapshot", "@"],
            "decide": ["--review", "--export-adr", "@"], "design": ["palette", "red", "--out", "@"], "desk": ["--out", "@"],
            "evals": ["add", "T-1", "--out", "@"], "exam": ["models", "--export", "@"], "export": ["agents", "--out", "@"],
            "extras": ["zine", "--out", "@"], "factory": ["serve", "--data", "@"], "flame": ["report", "--out", "@"],
            "genesis": ["export", "@"], "graph": ["agents", "--html", "@"], "home": ["export", "--out", "@"], "img": ["diff", "a", "b", "--out", "@"],
            "init": ["@"], "lib": ["admit", "x", "--into", "@"], "looks": ["book", "--out", "@"], "marks": ["icons", "--out", "@"],
            "mcp": ["new", "x", "--dir", "@"], "motion": ["compile", "--out", "@"], "new": ["web", "@"], "page": ["--out", "@"],
            "panels": ["plan", "--out", "@"], "readme": ["shots", "--out", "@"], "scan": ["--report", "@"],
            "scene": ["compile", "x", "--out", "@"], "sensitive": ["on", "@"], "session": ["share", "--out", "@"], "shot": ["x.html", "--out", "@"],
            "spec": ["x", "--module", "m", "--out", "@"], "stories": ["x", "--out", "@"], "task": ["packet", "T-1", "--out", "@"], "timeline": ["--out", "@"],
            "visuals": ["make", "@"], "works": ["grow", "--out", "@"]}
        self.assertEqual(sorted(calls), sorted(cli.NAMED_WRITES), "a call for each verb")
        for verb, words in calls.items():
            with self.subTest(verb=verb):
                self.assertEqual(self.run_verb(verb, *(bad if w == "@" else w for w in words)), (2, False))
                self.assertEqual(self.run_verb(verb, *("made" if w == "@" else w for w in words)), (0, True))

    def test_sampos_own_places_in_its_state_are_for_the_verbs_it_starts_there(self):
        state = c.state_dir()
        shots = os.path.join(self.p.dir, "shots", "T-1")
        self.assertEqual(self.run_verb("shot", "x.html", "--out", shots), (0, True))
        self.assertEqual(self.run_verb("factory", "agent", "--state", os.path.join(state, "factory-agent.json")), (0, True))
        for words in (("page", "--out", shots), ("shot", "x.html", "--out", self.p.dir), ("shot", "x.html", "--out", os.path.join(shots, "..", "..", "tasks")),
                      ("factory", "agent", "--state", os.path.join(state, "trust.json"))):
            with self.subTest(words=words):
                self.assertEqual(self.run_verb(*words), (2, False))

    def test_a_card_is_admitted_to_the_users_own_cards_folder_and_to_no_other_place_in_the_state(self):
        state = c.state_dir()
        cards = os.path.join(state, "lib-cards")
        self.assertEqual(self.run_verb("lib", "admit", "x", "--into", cards), (0, True))
        for into in (state, self.p.dir, os.path.join(cards, "python"), os.path.join(cards, "..", "profile")):
            with self.subTest(into=into):
                self.assertEqual(self.run_verb("lib", "admit", "x", "--into", into), (2, False))
        self.assertEqual(self.run_verb("page", "--out", os.path.join(cards, "x.html")), (2, False), "no other verb writes there")
        os.symlink(self.p.dir, cards)
        self.assertEqual(self.run_verb("lib", "admit", "x", "--into", cards), (2, False), "nor through a link put in its place")

    def test_a_hubs_own_unit_starts_with_its_data_in_a_system_folder_that_is_its_accounts(self):
        """factory install puts the folder in a unit, and systemd starts serve with no terminal to ask at."""
        import fmguard
        srv = os.path.join(os.path.realpath(self.tmp), "srv")
        data = os.path.join(srv, "sampo")
        os.makedirs(data)
        with mock.patch.object(cli, "_HUB_DATA", (srv,)), mock.patch.object(fmguard, "_system_path", lambda p, ctx: p.startswith(srv)):
            serve = ("factory", "serve", "--data")
            self.assertEqual(self.run_verb(*serve, data), (0, True))
            self.assertEqual(self.run_verb(*serve, os.path.join(data, "new")), (0, True), "it makes a folder in its own")
            self.assertEqual(self.run_verb(*serve, srv), (2, False), "the system folder itself is nobody's data")
            for words in (("factory", "org", "list", "--data", data), ("page", "--out", os.path.join(data, "x.html"))):
                with self.subTest(words=words):
                    self.assertEqual(self.run_verb(*words), (2, False), "only the hub's own start")
            os.symlink(srv, os.path.join(data, "out"))
            self.assertEqual(self.run_verb(*serve, os.path.join(data, "out", "other")), (2, False), "judged where a link leads")
            os.chmod(data, 0o777)
            self.assertEqual(self.run_verb(*serve, data), (2, False), "anybody could write there")
            os.chmod(data, 0o755)
            with mock.patch.object(os, "getuid", return_value=os.getuid() + 1):
                self.assertEqual(self.run_verb(*serve, data), (2, False), "another account's folder")
        with mock.patch.object(fmguard, "_system_path", lambda p, ctx: True):
            self.assertEqual(self.run_verb(*serve, data), (2, False), "no other system folder")

    def test_a_hubs_unit_starts_where_the_home_is_a_link_into_a_system_folder(self):
        """/home links to /var/home on some systems. The guard judges the real path, so factory install gives the unit the real home."""
        import fmguard
        from sampo.factory import serve
        var = os.path.join(os.path.realpath(self.tmp), "var")
        real, link = os.path.join(var, "home", "me"), os.path.join(self.tmp, "home-link")
        os.makedirs(os.path.join(real, "hub"))
        os.symlink(real, link)

        def system(p, ctx):  # fmguard's own rule, for a /var of this test's
            return fmguard._under(p, var) and not fmguard._under(p, ctx.home)
        start = ("factory", "serve", "--data", os.path.join(real, "hub"))
        with mock.patch.object(fmguard, "_system_path", system), mock.patch.dict(os.environ, HOME=link):
            self.assertEqual(self.run_verb(*start), (2, False), "as the unit started before")
            lines, names = serve._run_env()
            self.assertIn(f"Environment=HOME={real}", lines)
            self.assertNotIn("HOME", names, "no variable of the shell's to tell of")
            with mock.patch.dict(os.environ, HOME=real):
                self.assertEqual(self.run_verb(*start), (0, True))
                self.assertFalse([x for x in serve._run_env()[0] if x.startswith("Environment=HOME=")], "a plain home is systemd's to say")
                self.assertEqual(self.run_verb("factory", "serve", "--data", os.path.join(var, "other")), (2, False))

    def test_a_person_at_their_own_terminal_is_not_asked_and_a_guard_that_fails_refuses(self):
        bad = os.path.join(self.home, ".zshenv")
        with mock.patch.object(automations, "_agent_refusal", return_value=None):
            self.assertEqual(self.run_verb("page", "--out", bad), (0, True))
        import fmguard
        with mock.patch.object(fmguard, "findings", side_effect=RuntimeError("broken")):
            self.assertEqual(self.run_verb("page", "--out", "made.html"), (2, False))
        self.assertEqual(self.run_verb("page"), (0, True), "no path named, nothing to ask")


if __name__ == "__main__":
    unittest.main()
