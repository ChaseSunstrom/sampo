"""T-3529: the user's private terms (host globs or plain words) live only in the state folder, outside every repo:
sampo private add|rm|list keeps them, never printing or logging one in clear, and core.redact_local (the .sampo
mirror's last pass) writes <host> or <private> in their place."""
import hashlib
import ipaddress
import json
import os
import re
import socket
import subprocess
import tempfile
import unittest

from helpers import PRIVATE_TERMS, PRIVATE_TERMS_REAL, ForemanTestCase, lib_trees, read_text

from sampo import core as c
from sampo import profile

HOST = "*.home.example-private.test"  # made-up values: never a real private domain in a test
WORD = "wombatcorp"


class PrivateTerms(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_home_behind_a_link_is_masked_under_each_of_its_names(self):
        """A home outside /home and /Users is known by its name alone, and a unit's HOME is the folder itself (factory/serve.py)."""
        from types import SimpleNamespace
        from unittest import mock
        real, link = os.path.join(self.tmp, "disk", "me"), os.path.join(self.tmp, "data")
        os.makedirs(real)
        os.symlink(os.path.join(self.tmp, "disk"), link)
        linked = os.path.join(link, "me")
        account = (SimpleNamespace(pw_dir=linked), None)
        self.addCleanup(c._HOME_NAMES.clear)
        for home in (linked, real):
            with self.subTest(home=home), mock.patch.dict(os.environ, HOME=home), mock.patch.object(c, "_account", return_value=account):
                c._HOME_NAMES.clear()
                self.assertEqual(c.redact_local(f"cp {linked}/a.txt {real}/b.txt {real}ow/c", terms=()), f"cp ~/a.txt ~/b.txt {real}ow/c")

    def test_add_list_rm_keep_terms_in_the_state_folder_and_never_print_or_log_them(self):
        said = self.fm("private", "add", HOST).stdout + self.fm("private", "add", "WombatCorp").stdout
        path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        self.assertTrue(path.startswith(os.path.join(self.home, "state") + os.sep), path)
        self.assertEqual(c.private_terms(), sorted([HOST, WORD]), "kept lowercased")
        self.assertEqual(os.stat(path).st_mode & 0o077, 0, "only the user reads the file")
        listed = self.fm("private", "list").stdout  # not a terminal: a count and digests, never the terms
        ledger = read_text(os.path.join(c.find_project(self.repo).dir, "ledger.jsonl"))
        for text in (said, listed, ledger):
            self.assertNotIn("example-private", text)
            self.assertNotIn(WORD, text.lower())
        self.assertIn("2 private terms", listed)
        self.assertIn(hashlib.sha256(WORD.encode()).hexdigest()[:8], ledger, "a digest and a count are logged")
        self.assertIn('"count": 2', ledger)
        self.fm("private", "rm", "WOMBATCORP")
        self.assertEqual(c.private_terms(), [HOST])
        self.assertNotEqual(self.fm("private", "rm", "not-there", check=False).returncode, 0)
        for bad in ("*", "*.x", "a\nb"):
            self.assertNotEqual(self.fm("private", "add", bad, check=False).returncode, 0, repr(bad))
        self.assertEqual(c.private_terms(), [HOST])

    def test_add_and_rm_rebuilds_the_profile_and_the_linked_rules_at_once(self):
        # T-4819: a term already written into the profile and into a linked AGENTS.md or GEMINI.md is replaced by
        # <private> by the add itself, not at the next rebuild; rm puts the word back; a rebuild that fails never
        # fails the add. Every path is a temp folder: the test's HOME, CLAUDE_CONFIG_DIR and CODEX_HOME.
        cc, codex, home = (os.path.join(self.tmp, n) for n in ("cc", "codex", "home"))
        os.makedirs(os.path.join(home, ".gemini"))
        os.makedirs(codex)
        env = {"CLAUDE_CONFIG_DIR": cc, "CODEX_HOME": codex, "HOME": home, "LOGNAME": "alice", "USER": "alice"}
        profile_dir = os.path.join(c.state_dir(), "profile")
        os.makedirs(profile_dir)
        with open(os.path.join(profile_dir, "seed.md"), "w") as f:  # the user's own line, the word not yet private
            f.write(f"- The user keeps the lab notes at {WORD} office.\n")
        profile_md = os.path.join(profile_dir, "profile.md")
        rules = {"codex": os.path.join(codex, "AGENTS.md"), "gemini": os.path.join(home, ".gemini", "GEMINI.md")}
        self.fm("profile", "rebuild", env=env)
        for tool in rules:
            self.fm("profile", "link", tool, env=env)
        for path in (profile_md, *rules.values()):
            self.assertIn(WORD, read_text(path), path)
        self.fm("private", "add", WORD, env=env)
        for path in (profile_md, *rules.values()):
            self.assertNotIn(WORD, read_text(path).lower(), path)
            self.assertIn("<private>", read_text(path), path)
        self.fm("private", "rm", WORD, env=env)
        for path in (profile_md, *rules.values()):
            self.assertIn(WORD, read_text(path).lower(), f"rm lets the word back in at once: {path}")
        os.remove(profile_md)  # a rebuild that cannot write: the add still stands and says so on stderr
        os.makedirs(profile_md)
        got = self.fm("private", "add", "otherword", env=env)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertIn("profile", got.stderr)
        self.assertNotIn("otherword", got.stdout + got.stderr)
        self.assertIn("otherword", c.private_terms())

    def test_private_list_tells_an_absent_list_from_an_unreadable_one(self):  # T-4785 (d)
        path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        if os.path.exists(path):
            os.unlink(path)
        self.assertEqual(c.private_list(), ([], "none"), "no file: none set")
        # T-4785 review: a list that is there but holds no usable term is not "no list": the user meant to set terms
        for text in ("[]", '["", "   "]', '["ab", "*.x", "a b"]'):
            with open(path, "w") as f:
                f.write(text)
            self.assertEqual(c.private_list(), ([], "empty"), text)
            self.assertEqual(c.private_terms(), [], text)
        with open(path, "w") as f:
            json.dump([WORD], f)
        self.assertEqual(c.private_list(), ([WORD], "ok"))
        for text in ("{not json", '{"a": 1}', '"text"'):
            with open(path, "w") as f:
                f.write(text)
            self.assertEqual(c.private_list(), ([], "unreadable"), text)
            with self.assertRaises(c.PrivateTermsUnreadable):  # T-4804: private_terms raises, never [] for a damaged list
                c.private_terms()
        os.unlink(path)
        os.mkdir(path)  # a directory where the file should be: an OS error that is not "absent"
        try:
            self.assertEqual(c.private_list(), ([], "unreadable"))
        finally:
            os.rmdir(path)

    def test_list_and_add_say_when_the_list_can_t_be_read(self):  # T-4785 (d): not "0 private terms", not a silent replace
        path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        with open(path, "w") as f:
            f.write("{not json")
        # T-4804 (supersedes the replace): list and add refuse; a damaged list is never overwritten with one term
        for args in (("private", "list"), ("private", "add", WORD)):
            r = self.fm(*args, check=False)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("cannot be read", r.stderr)
            self.assertNotIn("0 private terms", r.stdout)
        with open(path) as f:
            self.assertEqual(f.read(), "{not json", "the damaged list is left as it was")

    def test_redact_local_writes_host_for_a_matching_host_and_private_for_a_word(self):
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            json.dump([HOST, WORD, "*", "ab", "*.x"], f)  # a hand-edited term that would match everything is left out
        self.assertEqual(c.private_terms(), [HOST, WORD])
        cases = {
            "GET http://llm.home.example-private.test:8080/v1 ok": "GET http://<host>:8080/v1 ok",
            "ssh alice@Jarvis.HOME.example-private.test now.": "ssh <host> now.",
            "the apex home.example-private.test too": "the apex <host> too",
            "WombatCorp's box": "<private>'s box",
            "nothome.example-private.testing and wombatcorpx stay": "nothome.example-private.testing and wombatcorpx stay",
        }
        for raw, want in cases.items():
            self.assertEqual(c.redact_local(raw), want, raw)
        self.assertTrue(c.has_private("see llm.home.example-private.test"))
        self.assertFalse(c.has_private("see <host>"))
        self.assertTrue(c.has_private("a wombatcorp here", ["WOMBATCORP"]), "terms passed in, any case")
        os.remove(os.path.join(c.state_dir(), c.PRIVATE_TERMS))
        self.assertEqual(c.redact_local("llm.home.example-private.test"), "llm.home.example-private.test")


class LocalRedactsSecrets(unittest.TestCase):
    def test_text_for_a_public_copy_loses_its_secrets_too(self):  # T-14434: redact_local never called redact
        token = "ghp_" + "a1B2" * 9  # made up here: no scanner takes this file for one that holds a token
        for terms in ((), ["wombatcorp"]):
            out = c.redact_local(f"push with {token} from /home/someone/x at wombatcorp", terms)
            self.assertNotIn(token, out)
            self.assertIn("~/x", out)
            self.assertEqual(c.redact_local(out, terms), out, "a second pass changes nothing")
            self.assertEqual(c.redact_local(c.redact(f"key {token}"), terms), c.redact(f"key {token}"))
        plain = "def f(token):\n    return token.strip()\n"
        self.assertEqual(c.redact_local(plain, ()), plain)


DAMAGE = ("dir", "json", "object", "bytes", "mode", "empty", "blank", "mixed", "dangling")  # T-4804: the ways the list
# exists and can't be read as terms (a truncated file is empty or blank; a dangling symlink is a path that is not absent)
STRICT = {"sync.py", "readme.py", "rune.py", "release.py", "train.py", "profile.py", "draft.py",  # leave the machine, land
          "map.py", "second.py",  # T-14768: maps and raw requests shared with children require strict local redaction
          "connectors/http.py",  # _check_request_text refuses before transport if the list is unreadable
          "eco.py", "pr.py",  # T-5288: a ticket comment and a PR comment are outward text, redacted strictly before the send
          "friction.py",  # strict already (its failure lines stay local); classified here so the inventory is complete
          "custompanels.py",  # a project panel def is written into the repo's file: add() refuses one that names this machine
                              # through redact_local, so an unreadable list must refuse too (a user's def is never checked)
          "cli.py", "cost.py", "recall.py", "lanes.py", "evolve.py",  # T-5033: cli.py: the CHANGELOG line of a close, cost.py:
          # fm export's AGENTS.md, recall.py: the lessons' rule files, lanes.py and evolve.py: their commit messages
          # in the repo or another agent's context, or write the list (draft.py: the plan committed to a branch, T-4817)
          "edit.py", "series.py", "lanepilot.py",  # edits, series input and recovery messages land in the repo
          "fastmerge.py",  # Quick merge records the close refusal on the brief only after strict redaction.
          "big.py", "smith.py",  # T-5033: the merge commit message of a land, the finish commit message of a lane
          "live.py", "boardkit.py", "panelfeed.py", "modkit.py",  # exported drawings and feeds require the private list
          "panelhtml.py", "panels.py", "wardhead.py",  # T-5033: a panel file's text, a plan written with --out: both written into the repo
          "worksgrow.py",  # `works export DIR` writes the grown works out of the machine: redact_local first, strict
          "cardauthor.py",  # refuse an unsafe card export before staging source files and the manifest
          "callcards.py", "cardmine.py",  # Smith examples and shared card requests must pass strict private-term screening
          "workset.py",  # embedded source can leave the checkout in the builder prompt, require strict screening
          "session.py", "factory/agent.py",
          "hitl.py",  # T-10555: an ask leaves over a channel: redact_local before the send, and an unreadable list sends none
          "forge.py",  # T-8907: a PR/MR request's title and body go to the forge: redact_local before the send  # a session file redacted with the strict reading; the factory agent's request body
          # T-6772: files written where the user's --out says, or in the project: redact_local before each write
          "design.py", "extras.py", "integrations.py", "marks.py", "motion.py", "scene.py", "stories.py", "taste.py",
          "which.py",  # T-6001: an unreadable list raises, so the shelf of learned fixes is named as failed, never shown
          "custompanels.py"}  # a panel def's first string is redact_local'd before the preview is written into the repo
STRICT |= {"checkwriter.py"}  # a check a model wrote is committed to the lane: refused when redact_local would change it
STRICT |= {"ideas.py"}  # T-6004: the night's grounding note, which a synced project keeps beside the repo: not written with an unreadable list
LENIENT = {"blocked.py", "board.py", "watch.py", "hooks.py", "repeats.py", "steermeter.py",
           "checkrun.py"}  # local display (checkrun.py: what a check's run printed, in a refusal on this machine): they call
# private_terms_lenient / redact_display, never the strict reading
STRICT_IN_LENIENT = {("repeats.py", "file"), ("repeats.py", "draft"),  # forge's and the playbook's drafts go to the repo
                     ("repeats.py", "_all_walk"), ("repeats.py", "capture"),  # T-6388: the project names and the tasks filed from transcripts go to the repo
                     ("repeats.py", "red"),  # T-3859: the routine briefs skeleton (SKILL.json) is written to move into the repo: strict
                     ("repeats.py", "file_scripts")}  # T-3935: repeats --scripts files a task per script family: a brief, strict
FIXED_LINE = "the private-term list exists but cannot be read"
# (file, function) of a strict read under an except that goes on without a `raise`; each reviewed (T-4804):
REVIEWED_CARRY_ON = {
    ("fastmerge.py", "_close_merged"),  # Merge landed. Replace only the unreadable reason with the fixed marker.
    ("checkwriter.py", "before_builder"),  # answers "busy" with the fixed line: no call is paid and no builder starts
    ("checkwriter.py", "place"),  # raises PolicyError with the fixed line: the check is not put on the lane
    ("hitl.py", "run_tick"),  # the send was refused before it left (deliver screens the text before any channel); stderr gets the error's type only
    ("callcards.py", "example_call"),  # withhold the entire example when the inputs cannot be screened
    ("cli.py", "_scan_local"),  # fixed diagnostic before reading source or sending a model request
    ("lanepilot.py", "_drain_escalation"),  # refuses before the attempt stamp, merge or paid fix
    ("big.py", "_resume_changelog"),  # reject reuse of an uncheckable staged release note
    ("lanes.py", "_base_test_example"),  # omit the example completely when screening fails
    ("modkit.py", "view"),  # withhold the cached UI drawings on a redaction failure
    ("live.py", "_recent_jobs"),  # suppress ended summaries when terms are unreadable
    ("live.py", "_project_jobs"),  # unreadable terms suppress the entire job list before reading names or reasons
    ("wardhead.py", "tighten"),         # unreadable list: logged, the rules' allow stands, nothing scored
    ("wardhead.py", "capture_task"),    # no read: subprocess.run shares a name with this module's strict run(); a failed capture is None
    ("profile.py", "leaks"),            # the unreadable list is its own leak kind, never a clean scan
    ("profile.py", "unreadable"),       # returns True: the callers withhold
    ("readme.py", "_route"),            # records a distinct 'private_list: unreadable' status and writes nothing
    ("readme.py", "_shoot"),            # T-6692: the records file is not written, a note says why (sampo doctor); the shots stand
    # T-10555, T-10556: deliver reads the list before its first channel, so with an unreadable one nothing leaves; the held
    # line then names the error's class alone
    ("hitl.py", "_notify_decision"), ("hitl.py", "ask_away"), ("hitl.py", "ask_follow_up"),
    # the stream's thread: a frame that will not build is not published, and the next tick tries again
    ("live.py", "_tick"),
    ("readme.py", "check"),            # a check, not a write: flags the file 'not scanned'
    ("release.py", "_private_hits"),    # _err(...) raises the refusal; nothing is pushed
    ("release.py", "private_lines"),    # a local diagnostic (line numbers): {} without the list
    ("train.py", "_run"),               # prints one fixed note; every lane is then held by the merge scan
    ("cli.py", "_changelog_line"),      # T-5033: the task is done by now: says so on stderr, writes no line, a retry adds it
    ("evolve.py", "_evolve_msg"),       # T-5033: the commit message drops the model's reason, keeps the target's name
    ("lanes.py", "_merge_msg"),         # T-5033: the merge message drops the title: "Merge T-NNNN: title withheld", nothing private
    ("lanes.py", "_patch_msg"),         # T-6470: a patch lane's commit drops the title the same way: "T-NNNN title withheld"
    ("train.py", "_model_note"),        # T-5859: None refuses the proposal or its scratch commit and rolls it back
    ("train.py", "_merge_msg"),         # T-5033: the same, in the train's scratch merge
    ("cli.py", "_task_each"),          # says each refusal (the fixed line) and exits 1; its verbs write nothing to the repo
    ("factory/agent.py", "tick"),      # post() reads the list before any send: an unreadable list raises there, tick logs
                                       # "report failed" and posts nothing; the next tick tries again (fail closed, nothing sent)
    # T-5033: each handler below takes the unreadable list as a fixed line or skips the step; nothing unredacted is written
    # after the failed read
    ("big.py", "_merge"),               # the merge commit's message falls back to "Merge T-NNNN: title withheld": no title written
    ("lanes.py", "add_trailers"),       # returns False: no trailers are added (the close asks for them, as before)
    ("panelhtml.py", "write"),          # the page is not written: the fixed line goes into `failed`
    # T-6772: --out's text is redacted before the file is opened: the error is the fixed line on stderr, exit 2, no file
    ("design.py", "_design_tokens"), ("design.py", "cmd_design"), ("motion.py", "cmd_motion"), ("scene.py", "cmd_scene"),
    ("live.py", "_commit_rows"),        # unreadable terms: no commitments row at all
}


class Unreadable(ForemanTestCase):
    """T-4804: a list that exists and can't be read is not 'no terms': the source says so, what leaves the machine or
    lands in the repository refuses with one fixed line (never a term, a path or the file's content), and what only
    decorates local output says once and goes on."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.path = os.path.join(c.state_dir(), c.PRIVATE_TERMS)

    def damage(self, how):
        if os.path.lexists(self.path):
            os.chmod(self.path, 0o600) if os.path.isfile(self.path) else None
            os.remove(self.path) if not os.path.isdir(self.path) else os.rmdir(self.path)
        if how == "dir":
            os.mkdir(self.path)
        elif how == "dangling":
            os.symlink(os.path.join(self.tmp, "no-such-list.json"), self.path)
        else:
            body = {"json": b'["wombat', "object": b'{"a": 1}', "bytes": b"\xff\xfe\x00 not utf-8", "mode": b'["wombatcorp"]',
                    "empty": b"", "blank": b"  \n", "mixed": b'["wombatcorp", 3]'}[how]
            with open(self.path, "wb") as f:
                f.write(body)
            if how == "mode":
                os.chmod(self.path, 0)
                if os.access(self.path, os.R_OK):  # root reads anything
                    self.skipTest("this user reads a mode-0 file")

    def test_the_source_raises_on_an_unreadable_list_and_returns_none_only_for_absent_or_empty(self):
        for body in (None, "[]", '["ab"]'):  # no terms: a missing path, a literal empty list, only too-short entries
            if os.path.lexists(self.path):
                os.remove(self.path)
            if body is not None:
                with open(self.path, "w") as f:
                    f.write(body)
            self.assertEqual(c.private_terms(), [], repr(body))
        for how in DAMAGE:
            with self.subTest(how=how):
                self.damage(how)
                with self.assertRaises(c.PrivateTermsUnreadable) as e:
                    c.private_terms()
                self.assertIsInstance(e.exception, ValueError, "every boundary that catches ValueError holds it")
                self.assertEqual(str(e.exception), c.PRIVATE_UNREADABLE)
                self.assertIn(FIXED_LINE, c.PRIVATE_UNREADABLE)
                for text in (str(e.exception), repr(e.exception)):
                    self.assertNotIn(self.path, text)
                    self.assertNotIn("wombat", text)

    def test_unreadable_list_never_attaches_the_decoder_document_or_path_to_its_error(self):
        for how in ("json", "bytes", "dangling", "dir"):
            with self.subTest(how=how):
                self.damage(how)
                with self.assertRaises(c.PrivateTermsUnreadable) as caught:
                    c.private_terms()
                self.assertEqual(str(caught.exception), c.PRIVATE_UNREADABLE)
                self.assertIsNone(caught.exception.__cause__)
                self.assertIsNone(caught.exception.__context__)

    def test_a_failed_close_after_valid_json_still_refuses_the_read(self):
        from unittest import mock
        stream = mock.mock_open(read_data='["sample.example.invalid"]')
        stream.return_value.__exit__.side_effect = OSError("read failed on close")
        state = c.state_dir()
        with mock.patch("builtins.open", stream), self.assertRaises(c.PrivateTermsUnreadable) as caught:
            c.private_terms(state)
        self.assertIsNone(caught.exception.__context__)

    def test_the_lenient_reading_returns_none_and_says_once(self):
        import contextlib
        import io
        self.damage("json")
        err = io.StringIO()
        c._PRIVATE_SAID.clear()
        with contextlib.redirect_stderr(err):
            self.assertEqual(c.private_terms_lenient(), [])
            self.assertEqual(c.redact_display("a http://10.1.2.3/x"), "a http://<host>/x", "the rest still redacts")
            self.assertEqual(c.private_terms_lenient(), [])
        self.assertEqual(err.getvalue().count("could not be read"), 1, err.getvalue())
        self.assertNotIn("wombat", err.getvalue())
        self.assertNotIn(self.path, err.getvalue())

    def test_a_readable_list_reads_the_same_everywhere(self):
        with open(self.path, "w") as f:
            json.dump([HOST, WORD], f)
        self.assertEqual(c.private_terms(), [HOST, WORD])
        self.assertEqual(c.private_terms_lenient(), [HOST, WORD])
        self.assertEqual(c.redact_display("WombatCorp here"), "<private> here")
        self.assertEqual(c.redact_local("WombatCorp here"), "<private> here")

    def test_redact_local_and_has_private_do_not_pass_text_through_on_an_unreadable_list(self):
        self.damage("json")
        with self.assertRaises(c.PrivateTermsUnreadable):
            c.redact_local("wombatcorp at 10.0.0.1")
        with self.assertRaises(c.PrivateTermsUnreadable):
            c.has_private("wombatcorp")
        self.assertEqual(c.redact_local("wombatcorp", ["wombatcorp"]), "<private>", "terms passed in: no read, no refusal")
        self.assertTrue(c.has_private("wombatcorp", ["wombatcorp"]))

    def test_a_term_that_straddles_the_cut_leaves_no_head_in_a_public_message(self):
        from sampo import evolve, lanes, train
        with open(self.path, "w") as f:
            json.dump([WORD], f)
        msg = evolve._evolve_msg("T-1", "a" * 95 + " wombatcorp tail")  # the 100-character cut lands inside the term
        self.assertNotIn("wom", msg, msg)
        self.assertNotIn("wombat", msg, msg)
        b = type("B", (), {"id": "T-0001", "title": "wombatcorp"})()
        self.assertNotIn("wombat", lanes._patch_msg(b))
        self.damage("json")
        self.assertTrue(lanes._patch_msg(b).startswith("T-0001 title withheld\n"), lanes._patch_msg(b))
        for fn in (lanes._merge_msg, train._merge_msg):  # unreadable: the subject keeps "Merge T-NNNN:" so the landing is seen
            got = fn(b)
            self.assertTrue(got.startswith("Merge T-0001: "), got)
            self.assertNotIn("wombat", got, got)

    def test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so(self):
        self.damage("json")
        for args in (("add", "wombatcorp"), ("rm", "wombatcorp"), ("list",)):
            got = self.fm("private", *args, check=False)
            self.assertNotEqual(got.returncode, 0, args)
            self.assertIn(FIXED_LINE, got.stdout + got.stderr, args)
            self.assertNotIn("Traceback", got.stderr)
            with open(self.path, "rb") as f:
                self.assertEqual(f.read(), b'["wombat', "the damaged file is the user's to repair: left as it is")

    def test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept(self):
        for how in ("empty", "blank", "mixed", "dangling"):
            with self.subTest(how=how):
                self.damage(how)
                before = os.readlink(self.path) if how == "dangling" else read_text(self.path)
                got = self.fm("private", "add", "newcorp", check=False)
                self.assertNotEqual(got.returncode, 0)
                self.assertIn(FIXED_LINE, got.stdout + got.stderr)
                self.assertEqual(os.readlink(self.path) if how == "dangling" else read_text(self.path), before)

    def test_entries_unusable_are_counted_and_said_not_silently_dropped(self):
        import contextlib
        import io
        from sampo import doctor
        with open(self.path, "w") as f:  # too short, too short, and one with a space (private_ok drops all three)
            json.dump(["ab", "x", "two words here", WORD], f)
        self.assertEqual(c.private_terms(), [WORD], "a term that matches everything never counts")
        self.assertEqual(c.private_short(), 3)
        err = io.StringIO()
        c._PRIVATE_SAID.clear()
        with contextlib.redirect_stderr(err):
            c.private_terms_lenient()
            c.private_terms_lenient()
        self.assertEqual(err.getvalue().count("unusable"), 1, err.getvalue())
        self.assertIn("3 entries in the private-term list are unusable", err.getvalue())
        self.assertNotIn("too short", err.getvalue(), "a spaced entry is not too short")
        self.assertNotIn(WORD, err.getvalue())
        r = doctor.check_private_terms()
        self.assertEqual(r.status, "WARN")
        self.assertIn("3 entries in the private-term list are unusable", r.detail)
        with open(self.path, "w") as f:  # a non-empty list with no usable entry is not 'no list'
            json.dump(["ab"], f)
        r = doctor.check_private_terms()
        self.assertEqual(r.status, "WARN")
        self.assertIn("no usable term", r.detail)
        with open(self.path, "w") as f:
            json.dump([WORD], f)
        self.assertEqual((c.private_short(), doctor.check_private_terms().status), (0, "PASS"))

    def test_a_directory_in_place_of_the_list_is_refused_not_replaced(self):
        self.damage("dir")
        got = self.fm("private", "add", "wombatcorp", check=False)
        self.assertNotEqual(got.returncode, 0)
        self.assertTrue(os.path.isdir(self.path))

    def test_doctor_names_an_unreadable_list_and_passes_a_readable_or_absent_one(self):
        from sampo import doctor
        self.assertEqual(doctor.check_private_terms().status, "PASS", "absent")
        with open(self.path, "w") as f:
            json.dump([WORD], f)
        self.assertEqual(doctor.check_private_terms().status, "PASS", "readable")
        self.damage("object")
        r = doctor.check_private_terms()
        self.assertEqual(r.status, "FAIL")
        self.assertIn("cannot be read", r.detail)
        self.assertNotIn(self.path, r.detail)

    def test_the_genesis_export_refuses_and_writes_nothing(self):
        from sampo import rune
        p = c.find_project(self.repo)
        out = os.path.join(self.tmp, "site-genesis")
        os.makedirs(out)
        self.damage("json")
        with self.assertRaises(c.PrivateTermsUnreadable):
            rune.export(p, out)
        self.assertEqual(os.listdir(out), [])

    def test_local_readers_go_on_with_an_unreadable_list(self):
        self.damage("json")
        self.assertEqual(self.fm("status", check=False).returncode, 0)
        self.assertEqual(c.redact_display("a http://10.1.2.3/x"), "a http://<host>/x")

    def test_the_profile_is_withheld_not_cleared_when_the_list_is_unreadable(self):
        # T-4804 review: the profile reaches SessionStart and SubagentStart context, builder briefs, the MCP tool and the
        # codex/gemini rules files: with a damaged list nothing could be redacted, so it is a leak, never a clean scan
        from unittest import mock
        from sampo import profile
        cc = os.path.join(self.tmp, "cc")
        os.makedirs(cc)
        codex = os.path.join(self.tmp, "codex")  # the rules file lands here, never in the real home
        os.makedirs(codex)
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": cc, "CODEX_HOME": codex}):
            os.makedirs(profile.folder(), exist_ok=True)
            with open(os.path.join(profile.folder(), "seed.md"), "w") as f:
                f.write("- Keep replies short and quiet.\n")
            self.assertEqual(profile.rebuild()["items"], 1)
            built = read_text(profile.path())
            self.assertIn("Keep replies", profile.digest())
            self.assertEqual(profile.check(), [])
            self.assertEqual(profile.withheld(), "")
            self.damage("json")
            self.assertEqual(profile.leaks("plain text"), [profile.UNREADABLE_KIND])
            self.assertEqual((profile.digest(), profile.digest(short=True), profile.full(), profile.note(short=True)),
                             ("",) * 4)
            self.assertEqual(profile.note(), profile.WITHHELD, "a session start says why, in one fixed line")
            self.assertEqual(profile.check(), [profile.WITHHELD])
            self.assertEqual(profile.withheld(), profile.WITHHELD)
            self.assertNotIn(self.path, profile.WITHHELD)
            with self.assertRaises(c.PrivateTermsUnreadable):
                profile.scrub("plain text")
            os.remove(profile.path())
            with self.assertRaises(c.PrivateTermsUnreadable):
                profile.rebuild()
            self.assertFalse(os.path.exists(profile.path()), "a profile built under a damaged list is never written")
            with open(profile.path(), "w") as f:
                f.write(built)
            with self.assertRaises(c.PolicyError) as e:
                profile.link("codex")
            self.assertIn(profile.WITHHELD, str(e.exception))
            for how in ("dir", "blank"):
                self.damage(how)
                self.assertEqual(profile.full(), "", how)
            os.remove(self.path) if not os.path.isdir(self.path) else os.rmdir(self.path)
            self.assertIn("Keep replies", profile.digest(), "repaired: handed out again")

    def test_unreadable_terms_withhold_optional_examples_and_refuse_staged_notes(self):
        from unittest import mock
        from sampo import big, lanes
        source = "class Target:\n    def test_two(self): return helper()\n"
        def example():
            with mock.patch.object(c, "read_meta", return_value={"sensitive": False}), \
                    mock.patch.object(c, "_git", side_effect=["100644 blob abc 54\ttest_mod.py\0", source]):
                return lanes._base_test_example(object(), self.repo, "HEAD", "test_mod.py", "", {"helper"}, 400)
        self.assertIn("class Target", example())
        self.damage("json")
        self.assertEqual(example(), "")
        with mock.patch.object(big, "_g", return_value=mock.Mock(returncode=1)) as git:
            self.assertFalse(big._resume_changelog(object(), "base", "stage", "note"))
            self.assertEqual(git.call_count, 1, "stop before reading the prepared note")

    def test_model_merge_needs_readable_terms_before_proposing_and_before_commit(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import train
        path = f"plugin/lib/sampo/{WORD}.py"
        trial = SimpleNamespace(returncode=0, stdout="a" * 40 + "\0")
        task = SimpleNamespace(id="T-1", title=WORD)

        def attempt(damage_during=False):
            def propose(*args):
                if damage_during:
                    self.damage("json")
                return {path: b"new"}
            run = SimpleNamespace(down=False, left=120, project=object(), base="base", propose=mock.Mock(side_effect=propose))
            with (mock.patch.object(train.hunkmerge, "profile", return_value="local"),
                  mock.patch.object(train, "_trial_merge", return_value=trial),
                  mock.patch.object(train, "_small_conflicts", return_value={path: "conflict"}),
                  mock.patch.object(train, "_write_plain", return_value=True),
                  mock.patch.object(train, "_git", side_effect=lambda wt, cmd, *a: SimpleNamespace(returncode=int(cmd == "commit"))) as git):
                self.assertIsNone(train._model_merge(run, self.repo, task, "prior", "lane", [path], (), [], {}, {}, None))
            self.assertEqual([call.args[1] for call in git.call_args_list[-2:]], ["reset", "clean"])
            return run.propose.call_count, [call.args for call in git.call_args_list if call.args[1] == "commit"]

        self.damage("json")
        self.assertEqual(attempt(), (0, []), "no proposal or commit with an unreadable list")
        os.remove(self.path)
        self.assertEqual(attempt(damage_during=True), (1, []), "do not reuse the earlier reading")
        with open(self.path, "w") as f:
            json.dump([WORD], f)
        calls, commits = attempt()
        self.assertEqual((calls, len(commits)), (1, 1))
        self.assertIn("<private>.py", commits[0][-1])
        self.assertNotIn(WORD, commits[0][-1])
        self.assertNotIn(WORD, commits[0][-3])

    def test_inventory_keeps_both_kinds_and_reports_a_missing_reviewed_module(self):
        import ast
        trees = [("sampo/hooks.py", ast.parse("c.private_terms()")),
                 ("sampo/cli.py", ast.parse("c.redact_display(text)")),
                 ("sampo/new.py", ast.parse("c.has_private(body)"))]
        seen, bad, carry, missing = _reader_inventory(iter(trees))
        self.assertEqual(seen, {"hooks.py", "cli.py", "new.py"})
        self.assertEqual(len(bad), 2)
        self.assertIn("train.py", missing)
        self.assertFalse({"hooks.py", "cli.py"} & missing)

    def test_a_new_reader_of_the_list_must_be_classified(self):
        # T-4804: the silent [] of an unreadable list failed open in 15 readers; a file that reads the list takes a side.
        # An AST walk over every file under plugin/lib: attribute references, aliases (from … import x as y), getattr
        # by name and any use of the list's file name count, not only a call spelled c.private_terms(
        seen, bad, carry, missing = _reader_inventory(lib_trees())
        self.assertEqual(sorted(missing), [], "a reviewed file disappeared")
        known = STRICT | LENIENT | {"core.py", "doctor.py"}  # doctor reports the unreadable list: it catches it by name
        self.assertEqual(sorted(seen - known), [], "classify it: strict (refuse) or lenient (redact_display), then list it here")

        self.assertEqual(bad, [], "classify each read: a display reader is lenient, a strict one never takes the lenient reading")
        self.assertEqual(sorted(carry - REVIEWED_CARRY_ON), [], "a strict read under an except that carries on: re-raise "
                         "PrivateTermsUnreadable first, or review it into REVIEWED_CARRY_ON (file, function)")
        self.assertEqual(sorted(REVIEWED_CARRY_ON - carry), [], "reviewed, but no longer there: drop it from the list")

    def test_only_an_immediate_unconditional_detached_refusal_ends_the_handler(self):
        import ast

        def carry(handler, follow):
            src = ("def publish():\n    bad = None\n    try:\n        terms = c.private_terms()\n"
                   f"    except ValueError as exc:\n        {handler}\n    {follow}\n    publish_file()")
            return _read_findings({"module.py": ast.parse(src)}, set(), {"module.py"})[1]

        handler = 'bad = f"unreadable {exc}"'
        refusal = "if bad is not None:\n        raise ValueError(bad)"
        self.assertEqual(carry(handler, refusal), set())
        for assign, check in ((handler, "if other is not None:\n        raise ValueError(bad)"),
                              (handler, "if bad is None:\n        raise ValueError(bad)"),
                              ("bad = None", refusal), (handler, "write()\n    " + refusal),
                              (handler, "if bad is not None:\n        if flag: raise ValueError(bad)"),
                              ('bad = f"{write()}"', refusal)):
            self.assertEqual(carry(assign, check), {("module.py", "publish")}, (assign, check))

    def test_the_tripwire_sees_a_read_through_an_import_alias(self):
        # T-4804 round 3: `from sampo.core import private_terms as pt` then pt() is the same read; the walk resolves the alias
        import ast
        lenient_bad = ast.parse("from sampo.core import private_terms as pt\n\ndef show():\n    return pt()\n")
        bad, _ = _read_findings({"x.py": lenient_bad}, {"x.py"}, set())
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("x.py:4", bad[0])
        explicit = ast.parse("from sampo.core import redact_local as rl\n\ndef show(terms):\n    return rl('t', terms)\n")
        self.assertEqual(_read_findings({"x.py": explicit}, {"x.py"}, set()), ([], set()), "terms given: no read of the list")
        strict_catch = ast.parse(
            "from sampo.core import private_terms as pt\n\ndef export():\n    try:\n        return pt()\n    except ValueError:\n"
            "        return []\n")
        bad, carry = _read_findings({"y.py": strict_catch}, set(), {"y.py"})
        self.assertEqual((bad, carry), ([], {("y.py", "export")}), "a strict read through the alias under a carrying handler")
        lenient_in_strict = ast.parse("from sampo.core import redact_display as rd\n\ndef f(t):\n    return rd(t)\n")
        bad, _ = _read_findings({"z.py": lenient_in_strict}, set(), {"z.py"})
        self.assertEqual(len(bad), 1, bad)
        mixed = ast.parse("from sampo.core import redact_local as rl\n\ndef file(b):\n    return rl(b)\n")
        self.assertEqual(_read_findings({"repeats.py": mixed}, {"repeats.py"}, set(), {("repeats.py", "file")})[0], [],
                         "a reviewed strict function inside a display file")


def _reader_inventory(trees):
    """Check every module, retaining findings and names only. Strictness is local to each file."""
    import ast
    readers = {"private_terms", "private_terms_lenient", "redact_local", "redact_display", "has_private"}
    names = readers | {"PRIVATE_TERMS"}

    def touches(tree):
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr in names or isinstance(n, ast.Name) and n.id in names:
                return True
            if isinstance(n, ast.ImportFrom) and any(a.name in names for a in n.names):
                return True
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and (
                    n.value in names or len(n.value) < 60 and "private-terms" in n.value):  # getattr(c, "…"), a path
                return True
        return False

    seen, bad, carry, missing = set(), [], set(), STRICT | LENIENT
    for rel, tree in trees:
        name = rel.removeprefix("sampo/")
        if touches(tree):
            seen.add(name)
        if name in STRICT or name in LENIENT:
            missing.discard(name)
            errors, continued = _read_findings({name: tree}, LENIENT & {name}, STRICT & {name})
            bad.extend(errors)
            carry.update(continued)
        del tree
    return seen, sorted(bad), carry, missing


def _detached_refusal(node, handler, parents):
    """T-9983: a handler stores only a diagnostic, followed immediately by a guaranteed raise outside
    the handler. A check on another name, an intervening statement or a conditional raise cannot count."""
    import ast
    body = getattr(parents.get(node), "body", None)
    if node.finalbody or len(handler.body) != 1 or not isinstance(body, list) or node not in body:
        return False
    assign = handler.body[0]
    if not (isinstance(assign, ast.Assign) and len(assign.targets) == 1 and isinstance(assign.targets[0], ast.Name)
            and isinstance(assign.value, ast.JoinedStr) and all(isinstance(t, (ast.JoinedStr, ast.FormattedValue,
                ast.Name, ast.Attribute, ast.Load, ast.Constant)) for t in ast.walk(assign.value))):
        return False
    following = body[body.index(node) + 1:]
    if not following or not isinstance(following[0], ast.If) or not isinstance(following[0].body[0], ast.Raise):
        return False
    test = following[0].test
    return (isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
            and test.left.id == assign.targets[0].id and test.left.id != handler.name
            and len(test.ops) == 1 and isinstance(test.ops[0], ast.IsNot)
            and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value is None)


def _read_findings(trees, lenient, strict, strict_ok=None):
    """T-4804: what an AST walk finds about each file's reads of the private-term list. trees: {file: ast}. Returns
    (the display readers that read it strictly or the strict ones that take the lenient reading, as 'file:line: …'; the
    (file, function) pairs where a strict read sits under an except that goes on without a raise). An import alias
    (from sampo.core import private_terms as pt) is resolved to the name it stands for, so pt() counts as a read.
    strict_ok: (file, function) pairs inside a display file that write to the repo and so read strictly (T-4817)."""
    import ast
    strict_ok = STRICT_IN_LENIENT if strict_ok is None else strict_ok
    direct, lenient_names = ("private_terms", "redact_local", "has_private"), ("redact_display", "private_terms_lenient")
    bad, carry = [], set()
    for f in sorted(set(lenient) | set(strict)):
        tree = trees[f]
        alias = {a.asname: a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names if a.asname}
        parents = {ch: n for n in ast.walk(tree) for ch in ast.iter_child_nodes(n)}

        def called(n):
            fn = n.func
            return fn.attr if isinstance(fn, ast.Attribute) else alias.get(fn.id, fn.id) if isinstance(fn, ast.Name) else ""

        def explicit(n):  # redact_local / has_private given the terms to use: no read of the list
            return called(n) in ("redact_local", "has_private") and (len(n.args) >= 2 or any(k.arg == "terms" for k in n.keywords))

        def enclosing(node):
            while node in parents and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                node = parents[node]
            return node if node in parents or isinstance(node, ast.FunctionDef) else None

        def fname(node):
            e = enclosing(node)
            return e.name if e is not None else ""

        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        if f in lenient:
            for n in calls:
                if called(n) in direct and not explicit(n) and (f, fname(n)) not in strict_ok:
                    bad.append(f"{f}:{n.lineno}: a display reader is lenient (redact_display, or terms from "
                               "private_terms_lenient)")
            scope = [n for n in calls if (f, fname(n)) in strict_ok]  # the reviewed strict functions: direct reads only
            strict_fns = {fname(n) for n in scope if called(n) in direct and not explicit(n)}
        else:
            for n in ast.walk(tree):
                if isinstance(n, ast.Attribute) and n.attr in lenient_names or isinstance(n, ast.ImportFrom) and any(
                        a.name in lenient_names for a in n.names):
                    bad.append(f"{f}:{n.lineno}: a strict reader never takes the lenient reading")
            scope = calls
            # T-5033: a reviewed carry-on function catches the unreadable list itself and never raises it, so its callers
            # cannot carry on with it: it does not make them strict (name-based spread would reach the whole land path)
            absorbed = {fn for g, fn in REVIEWED_CARRY_ON if g == f}
            strict_fns = {fname(n) for n in calls if called(n) in direct and not explicit(n) and fname(n)} - absorbed
            while True:  # a helper that calls a strict helper is strict too (sync._version reads it for _stamps)
                more = {fname(n) for n in calls if called(n) in strict_fns and fname(n)} - strict_fns - absorbed
                if not more:
                    break
                strict_fns |= more
        for n in scope:
            if not (called(n) in strict_fns or called(n) in direct and not explicit(n)):
                continue
            child, par = n, parents.get(n)
            while par is not None:  # each try whose body holds this strict read
                if isinstance(par, ast.Try) and any(child is s for s in par.body):
                    named = lambda h: {x.id if isinstance(x, ast.Name) else x.attr for x in ast.walk(h.type)  # noqa: E731
                                       if isinstance(x, (ast.Name, ast.Attribute))} if h.type else {"*"}
                    for i, h in enumerate(par.handlers):
                        if any("PrivateTermsUnreadable" in named(g) and any(isinstance(x, ast.Raise) for x in ast.walk(g))
                               for g in par.handlers[:i]):
                            break  # an earlier handler re-raises it: the broad ones after it never see it
                        if (named(h) & {"*", "ValueError", "Exception", "BaseException", "PrivateTermsUnreadable"}
                                and not any(isinstance(x, ast.Raise) for x in ast.walk(h))
                                and not _detached_refusal(par, h, parents)):
                            carry.add((f, fname(child)))
                child, par = par, parents.get(par)
    return bad, carry


class TrackedTree(unittest.TestCase):
    def test_no_tracked_file_holds_a_private_term(self):
        # T-4096: a test carried the JARVIS login for 9 h until fm ship's scan refused it (T-3931); the tracked tree is
        # scanned here, so a gate run before any merge finds it. The term itself is never printed
        if not PRIVATE_TERMS_REAL:  # T-4100: CI has only the made-up term, which these tests use on purpose
            self.skipTest("no private term is configured here (sampo private add)")
        root = os.path.dirname(c.PLUGIN_ROOT)
        needles = sorted({max(t.removeprefix("*.").split("*"), key=len) for t in PRIVATE_TERMS})
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:  # 0600, so no term shows in ps as argv
            f.write("\n".join(needles) + "\n")
            f.flush()
            r = subprocess.run(["git", "-C", root, "grep", "-l", "-z", "-I", "-i", "-F", "-f", f.name],
                               capture_output=True, text=True, timeout=300)
        self.assertIn(r.returncode, (0, 1), "git grep failed")
        hits = [p for p in r.stdout.split("\0") if p and c.has_private(read_text(os.path.join(root, p)), PRIVATE_TERMS)]
        self.assertEqual(hits, [], "these tracked files name one of the user's private terms (sampo private list)")

    def test_no_plugin_file_names_the_login_as_a_path_an_account_or_a_quoted_value(self):  # T-12597: a plain word is not private
        from sampo import profile
        logins = profile._logins()
        if not logins:
            self.skipTest("no login name to check here")
        account = profile._login_re(logins)  # /home/NAME, ~NAME, user@host, a repo owner
        quoted = re.compile(r"""(?i)["'](?:%s)["']""" % "|".join(map(re.escape, logins)))  # who="NAME": an identity value
        root = os.path.dirname(c.PLUGIN_ROOT)
        listed = subprocess.run(["git", "-C", root, "ls-files", "-z", "--", "plugin"], capture_output=True, text=True,
                                timeout=300)
        self.assertEqual(listed.returncode, 0, "git ls-files failed")
        hits = []
        for p in listed.stdout.split("\0"):
            if not p:
                continue
            with open(os.path.join(root, p), encoding="utf-8", errors="replace") as f:  # binary files too
                text = f.read()
            if account.search(text) or quoted.search(text):
                hits.append(p)
        self.assertEqual(hits, [], "these tracked plugin files name the login as a path, an account or a quoted value")

    def test_no_tracked_file_holds_a_machine_name(self):  # T-12259: derived at run time, so a new box is covered too
        names, gaps = profile.machine_names()
        if os.environ.get("GITHUB_ACTIONS") == "true":  # as T-4100 above: a hosted runner's 10.x network holds the made-up addresses here; its names are looked for
            names["subnet"], names["login"] = [], [x for x in names["login"] if x != "runner"]  # (fixtures quote traces of such a runner)
        if gaps:  # a box without ip (macOS, a slim container) cannot be scanned for its routes: said, as the other sources are
            self.skipTest("these sources could not be read here, so the scan is incomplete: " + ", ".join(gaps))
        hits = tracked_machine_hits(os.path.dirname(c.PLUGIN_ROOT), names)
        self.assertEqual(hits, [], machine_message(hits))

    def test_a_hyphenated_hostname_adds_no_common_word_as_a_name(self):  # T-12259: build-01 must not make 'build' a private name
        from unittest import mock
        with mock.patch.object(profile.socket, "gethostname", return_value="build-01"):
            names, _ = profile.machine_names()
        self.assertEqual(names["hostname"], ["build-01"])


class LoginWords(ForemanTestCase):  # T-13551: a login is private as a home-path part, user@host or a repo owner, never as a word
    def test_a_login_is_flagged_in_its_three_account_forms_and_not_as_a_plain_word(self):
        from unittest import mock
        from sampo import profile
        with mock.patch.object(profile, "_logins", return_value=["quill"]):
            for form in ("ssh quill@jarvis-box", "cd /home/quill/work", "git clone github.com/quill/repo", "cd ~quill/notes"):
                self.assertIn("login", profile.leaks(form), form)
            prose = "the quill pen is sharp, and quill ink dries fast"
            self.assertNotIn("login", profile.leaks(prose), "the same word in prose is not a login")
            self.assertNotIn("quill", profile.scrub("cd /home/quill/work ssh quill@jarvis-box", deep=False), "scrubbed")
            self.assertEqual(profile.scrub(prose, deep=False), prose)


class MachineNames(unittest.TestCase):  # T-12259: the names of this machine are read at run time and never written down
    def test_a_fixture_repo_with_this_machines_hostname_fails_the_check_and_the_message_omits_it(self):
        host = socket.gethostname()
        with tempfile.TemporaryDirectory() as d:  # a throwaway repo: the hostname lives only in this temp file
            subprocess.run(["git", "-C", d, "init", "-q"], check=True)
            with open(os.path.join(d, "test_leak.py"), "w", encoding="utf-8") as f:
                f.write(f'HOST = "{host}"\n')
            subprocess.run(["git", "-C", d, "add", "test_leak.py"], check=True)
            hits = tracked_machine_hits(d)
        self.assertEqual(hits, ["test_leak.py:1"])
        message = machine_message(hits)
        self.assertIn("a private machine name", message)
        self.assertIn("test_leak.py:1", message)
        self.assertNotIn(host, message)

    def test_machine_names_reads_hostname_subnets_ssh_hosts_and_login_at_run_time(self):
        names, gaps = profile.machine_names()
        self.assertIn(socket.gethostname().lower(), names["hostname"])
        self.assertEqual(names["login"], profile._logins(), "the login names are the ones the profile already reads")
        routes = "default via 203.0.113.1 dev eth0\n198.51.100.0/24 dev enp3s0 proto kernel src 198.51.100.10\n" \
                 "172.17.0.0/16 dev docker0 proto kernel\n172.18.0.0/16 dev br-1a2b3c proto kernel\n"  # made-up (RFC 5737)
        self.assertEqual(profile._subnets_from(routes), [profile.ipaddress.ip_network("198.51.100.0/24")],
                         "the LAN subnet only: no default route, no docker or bridge network")
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "config")
            with open(cfg, "w", encoding="utf-8") as f:
                f.write("Host *\n  ServerAliveInterval 30\nHost alpha-box beta\n  HostName 10.9.9.9\n"
                        "Host ab !odd-one\n")
            self.assertEqual(profile._ssh_hosts(cfg), ["alpha-box", "beta"], "no wildcards, no negations, 3+ characters")
            with self.assertRaises(OSError):  # an absent ssh config is no Host names (machine_names), not a silent []
                profile._ssh_hosts(os.path.join(d, "absent"))
        self.assertTrue(names["subnet"] or "the routing table (ip -4 route)" in gaps, "no subnet read, and it is said")

    def test_machine_names_source_holds_no_literal_value(self):
        with open(profile.__file__, encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn(socket.gethostname(), src, "the hostname is read at run time, never written in the module")

    def test_machine_name_lines_matches_whole_words_and_lan_addresses_only(self):
        names = {"hostname": ["fixture-box"], "ssh host": ["alpha-box"], "login": ["tester"],
                 "subnet": ["198.51.100.0/24"]}
        text = ("the fixture-box row\nfixture-boxes are not it\nssh to alpha-box now\ncd /home/TESTER/notes\n"
                "from 198.51.100.7 on the LAN\n198.51.101.7 is outside\nversion 1.2.3.4 is not in it\n"
                "a testerkit or a plain tester word is not the login\n")
        self.assertEqual(profile.machine_name_lines(text, names), [1, 3, 4, 5],
                         "whole words, any case, and an address inside the subnet; a login only in an account form")
        self.assertEqual(profile.machine_name_lines("nothing here", {}), [], "no names, no hits")


def tracked_machine_hits(root, names=None):
    """T-12259: 'path:line' for each tracked text file under root that holds a machine name (hostname, ssh Host name,
    login as whole words, or an address in a LAN subnet). The names themselves are never returned."""
    names = profile.machine_names()[0] if names is None else names
    # a git grep prefilter (superset: fixed strings, any case) picks the candidate files; profile.machine_name_lines
    # then decides each line, as the user's own terms are decided. The needles go in a 0600 temp file, not argv.
    needles = sorted({w for kind in ("hostname", "ssh host", "login") for w in names.get(kind, [])})
    for net in names.get("subnet", []):  # a subnet's leading octets: every address in it starts with them
        octets = str(ipaddress.ip_network(net).network_address).split(".")
        needles.append(".".join(octets[:max(1, ipaddress.ip_network(net).prefixlen // 8)]) + ".")
    if not needles:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
        f.write("\n".join(sorted(set(needles))) + "\n")
        f.flush()
        grep = subprocess.run(["git", "-C", root, "grep", "-l", "-z", "-I", "-i", "-F", "-f", f.name],
                              capture_output=True, text=True, timeout=120)
    if grep.returncode not in (0, 1):
        raise AssertionError("git grep failed for the machine-name prefilter")
    out = []
    for rel in (p for p in grep.stdout.split("\0") if p):
        with open(os.path.join(root, rel), "rb") as f:
            raw = f.read()
        if b"\0" in raw:  # a binary file is not scanned as text
            continue
        out += [f"{rel}:{n}" for n in profile.machine_name_lines(raw.decode("utf-8", "replace"), names)]
    return out


def machine_message(hits):
    """T-12259: the failure text for machine-name hits: the fixed phrase and file:line only, never the name."""
    return "a private machine name is in: " + ", ".join(hits) if hits else ""

