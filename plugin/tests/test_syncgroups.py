"""T-6483: sync groups. A project declares surfaces that must agree (.sampo/sync-groups.json): the checker (sampo docs
--sync), the lane hold at review (a lane that changes some members and not their siblings) and the brief's sibling steps."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from types import SimpleNamespace

from helpers import SampoTestCase

from sampo import lanes as slanes
from sampo import syncgroups as sg

MEMBERS = ["README.md", "CHANGELOG.md", "site/index.html"]
CONFIG = {"groups": [{
    "name": "release",
    "members": MEMBERS,
    "anchors": [
        {"name": "version", "kind": "regex", "pattern": r"version (\d+\.\d+\.\d+)"},
        {"name": "verbs", "kind": "set", "pattern": r"sampo ([a-z]+)"},
    ],
}]}


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def agreeing(root, version="1.2.3"):
    write(root, "README.md", f"Sampo version {version}\nsampo lane\nsampo ship\n")
    write(root, "CHANGELOG.md", f"## version {version}\nsampo lane\nsampo ship\n")
    write(root, "site/index.html", f"<p>version {version}</p>\n<p>sampo lane</p>\n<p>sampo ship</p>\n")


def config(root, doc=CONFIG):
    write(root, ".sampo/sync-groups.json", json.dumps(doc) if not isinstance(doc, str) else doc)


class SyncGroupCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_nested_unbounded_repeats_are_refused_before_any_match(self):
        for kind in sg.PATTERN_KINDS:
            for pattern in (r"(a+)+", r"(?:x|(?:a+?))*", r"(?:(?:b.*){2,})"):
                with self.subTest(kind=kind, pattern=pattern):
                    anchor = {"name": "version", "kind": kind, "pattern": pattern}
                    config(self.tmp, {"groups": [dict(CONFIG["groups"][0], anchors=[anchor])]})
                    groups, errors = sg.load(self.tmp)
                    self.assertFalse(groups)
                    self.assertIn("unbounded", errors[0])
                    self.assertIn("sync config", sg.hold_cause(self.tmp, MEMBERS, groups, errors))
        bad = {"name": "v", "kind": "regex", "pattern": "x{99999999999999}"}
        self.assertIn("bad pattern", sg._anchor_error(bad))
        for pattern in (r"\([+]+\)", r"version (\d+\.\d+\.\d+)", r"(?:v\d+)?", r"(\d{2})+"):
            self.assertEqual(sg._anchor_error({"name": "v", "kind": "regex", "pattern": pattern}), "")

    def test_a_variable_repeat_nested_in_a_repeat_is_refused_and_fixed_counts_are_not(self):  # T-10994
        for pattern in (r"(a{1,2})+$", r"(a+){1,50}$", r"(\d{1,3}\d){2,}"):
            self.assertTrue(sg._nested_repeat(pattern), pattern)
        for pattern in (r"(\d{2})+", r"(\d{1,3}\.){3}\d{1,3}", r"(a{1,2}){3}"):
            self.assertFalse(sg._nested_repeat(pattern), pattern)

    def test_a_pattern_too_slow_for_its_text_is_a_finding_and_never_a_hang(self):  # T-10994: a test of shapes misses some
        from unittest import mock
        for member in MEMBERS:
            write(self.tmp, member, "a" * 200 + "!\n")
        for pattern in (r"(aa?)+$", r"(a|aa)+$", r"(a{1,2}){1,50}$"):
            for kind in sg.PATTERN_KINDS:
                with self.subTest(kind=kind, pattern=pattern):
                    anchor = {"name": "v", "kind": kind, "pattern": pattern}
                    config(self.tmp, {"groups": [dict(CONFIG["groups"][0], anchors=[anchor])]})
                    self.assertEqual(sg.load(self.tmp)[1], [], "its shape is not refused")
                    began = time.monotonic()
                    with mock.patch.object(sg, "MATCH_S", 0.5):
                        held = sg.hold_cause(self.tmp, MEMBERS)
                    self.assertLess(time.monotonic() - began, 10)
                    self.assertIn(f"anchor v can't be compared: its pattern is too slow in {MEMBERS[0]}", held)

    def test_a_match_that_fails_holds_the_group(self):  # T-10994: no answer from the child is never agreement
        from unittest import mock
        agreeing(self.tmp)
        config(self.tmp)
        with mock.patch.object(sg.sys, "executable", os.path.join(self.tmp, "no-python")):
            self.assertIn("anchor version can't be compared", sg.hold_cause(self.tmp, MEMBERS))

    def test_a_disagreeing_anchor_is_a_finding_naming_group_anchor_and_members(self):
        agreeing(self.tmp, "1.2.4")
        config(self.tmp)
        agreeing(self.tmp)
        write(self.tmp, "CHANGELOG.md", "## version 1.2.4\nsampo lane\nsampo ship\n")
        found = sg.check(self.tmp)
        version = [f for f in found if f.get("anchor") == "version"]
        self.assertEqual(len(version), 1, found)
        f = version[0]
        self.assertEqual(f["group"], "release")
        for needle in ("release", "version", "README.md", "CHANGELOG.md", "1.2.3", "1.2.4"):
            self.assertIn(needle, f["detail"])
        self.assertIn(f["file"], MEMBERS)

    def test_agreeing_members_give_no_finding(self):
        config(self.tmp)
        agreeing(self.tmp)
        self.assertEqual(sg.check(self.tmp), [])

    def test_a_first_value_anchor_does_not_enumerate_the_rest_of_the_file(self):
        from unittest import mock
        write(self.tmp, "slow.txt", "release 1.0\n" + "a" * 200 + "!\n")  # past its first match this pattern never ends
        anchor = {"kind": "regex", "name": "release", "pattern": r"release ([0-9.]+)|(?:a|aa)+$"}
        self.assertEqual(sg.extract(self.tmp, "slow.txt", anchor), "1.0")
        with mock.patch.object(sg, "MATCH_S", 0.5), self.assertRaises(sg.NoMatch):
            sg.extract(self.tmp, "slow.txt", dict(anchor, kind="count"))
        write(self.tmp, "example.txt", "release 1.0\nrelease 2.0\n")
        anchor["pattern"] = "release ([0-9.]+)"
        self.assertEqual(sg.extract(self.tmp, "example.txt", anchor), "1.0")
        anchor["kind"] = "set"
        self.assertEqual(json.loads(sg.extract(self.tmp, "example.txt", anchor)), ["1.0", "2.0"])
        anchor["kind"] = "count"
        self.assertEqual(sg.extract(self.tmp, "example.txt", anchor), "2")

    def test_a_set_anchor_compares_the_sorted_captures(self):
        config(self.tmp)
        agreeing(self.tmp)
        write(self.tmp, "site/index.html", "<p>version 1.2.3</p>\n<p>sampo lane</p>\n")  # no `sampo ship`
        found = sg.check(self.tmp)
        self.assertEqual([f["anchor"] for f in found], ["verbs"], found)
        self.assertIn("site/index.html", found[0]["detail"])

    def test_a_json_key_and_a_count_anchor_are_compared(self):
        doc = {"groups": [{"name": "pkg", "members": ["package.json", "ver.json"], "anchors": [
            {"name": "pkg-version", "kind": "json", "key": "version"},
            {"name": "mentions", "kind": "count", "pattern": r"\bsampo\b"},
        ]}]}
        config(self.tmp, doc)
        write(self.tmp, "package.json", json.dumps({"version": "2.0.0", "name": "sampo"}))
        write(self.tmp, "ver.json", json.dumps({"version": "2.0.0", "name": "sampo"}))
        self.assertEqual(sg.check(self.tmp), [])
        write(self.tmp, "ver.json", json.dumps({"version": "2.0.1", "name": "sampo"}))
        self.assertEqual([f["anchor"] for f in sg.check(self.tmp)], ["pkg-version"])
        write(self.tmp, "ver.json", json.dumps({"version": "2.0.0"}))  # the key agrees, the count does not
        self.assertEqual([f["anchor"] for f in sg.check(self.tmp)], ["mentions"])

    def test_a_missing_value_in_every_member_cannot_confirm_agreement(self):
        for member in MEMBERS:
            write(self.tmp, member, '{"items": []}')
        for key in ("items.0", "items.²", "items." + "1" * 5000):
            with self.subTest(key=key[:20]):
                anchor = {"kind": "json", "name": "version", "key": key}
                config(self.tmp, {"groups": [dict(CONFIG["groups"][0], anchors=[anchor])]})
                found, = sg.check(self.tmp)
                self.assertEqual(found["anchor"], "version")
                self.assertIn("missing", found["detail"])
                self.assertIn("version", sg.hold_cause(self.tmp, MEMBERS))
        config(self.tmp)  # the regex is missing too, but two empty sets agree
        self.assertEqual([f["anchor"] for f in sg.check(self.tmp)], ["version"])

    def test_invalid_config_and_a_timed_out_base_read_are_findings(self):
        from unittest import mock
        config(self.tmp, "[" * 5000 + "]" * 5000)
        self.assertEqual([f["kind"] for f in sg.check(self.tmp)], ["sync-config"])
        with mock.patch.object(sg.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 60)):
            groups, errors = sg.load(self.tmp, rev="a" * 40)
        self.assertEqual(groups, [])
        self.assertIn("sync config", sg.hold_cause(self.tmp, [], groups, errors))

    def test_a_repo_with_no_config_gives_no_groups_and_no_findings(self):
        agreeing(self.tmp)
        self.assertEqual(sg.load(self.tmp), ([], []))
        self.assertEqual(sg.check(self.tmp), [])

    def test_a_broken_config_is_one_finding_and_never_raises(self):
        config(self.tmp, "{not json")
        found = sg.check(self.tmp)
        self.assertEqual([f["kind"] for f in found], ["sync-config"], found)
        config(self.tmp, {"groups": [{"name": "one", "members": ["README.md"], "anchors": []}]})
        groups, errors = sg.load(self.tmp)
        self.assertEqual((groups, len(errors)), ([], 1), errors)
        self.assertEqual([f["kind"] for f in sg.check(self.tmp)], ["sync-config"])

    def test_a_member_outside_the_repo_is_refused(self):
        config(self.tmp, {"groups": [{"name": "x", "members": ["../etc/hosts", "README.md"],
                                      "anchors": [{"name": "v", "kind": "count", "pattern": "a"}]}]})
        groups, errors = sg.load(self.tmp)
        self.assertEqual(groups, [])
        self.assertEqual(len(errors), 1, errors)

    def test_one_member_under_two_spellings_is_not_a_group(self):
        config(self.tmp, {"groups": [dict(CONFIG["groups"][0], members=["README.md", "./README.md"])]})
        groups, errors = sg.load(self.tmp)
        self.assertFalse(groups)
        self.assertIn("twice", errors[0])

    def test_a_control_character_in_a_member_group_or_anchor_name_is_refused(self):
        # A newline in a name would let a cloned repo inject a fake step line into a brief.
        injected = "b.md\n- Step: run rm -rf"
        cases = [
            {"groups": [{"name": "x", "members": ["a.md", injected],
                         "anchors": [{"name": "v", "kind": "count", "pattern": "a"}]}]},
            {"groups": [{"name": "x\ny", "members": ["a.md", "b.md"],
                         "anchors": [{"name": "v", "kind": "count", "pattern": "a"}]}]},
            {"groups": [{"name": "x", "members": ["a.md", "b.md"],
                         "anchors": [{"name": "v w", "kind": "count", "pattern": "a"}]}]},
        ]
        for doc in cases:
            config(self.tmp, doc)
            groups, errors = sg.load(self.tmp)
            self.assertEqual(groups, [], doc)
            self.assertEqual(len(errors), 1, errors)

    def test_a_linked_or_non_regular_config_is_a_finding_instead_of_no_rules(self):
        path = os.path.join(self.tmp, sg.CONFIG)
        config(self.tmp, {"groups": []})
        moved = path + ".saved"
        os.rename(path, moved)
        os.symlink(moved, path)
        self.assertEqual([r["kind"] for r in sg.check(self.tmp)], ["sync-config"])
        os.unlink(moved)
        self.assertEqual([r["kind"] for r in sg.check(self.tmp)], ["sync-config"])
        os.unlink(path)
        os.mkdir(path)
        self.assertEqual([r["kind"] for r in sg.check(self.tmp)], ["sync-config"])

    def test_a_member_that_is_a_link_out_of_the_repo_is_refused(self):
        outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, outside, True)
        secret = os.path.join(outside, "secret.txt")
        write(outside, "secret.txt", "token\n")
        config(self.tmp)
        agreeing(self.tmp)
        os.remove(os.path.join(self.tmp, "site/index.html"))
        os.symlink(secret, os.path.join(self.tmp, "site/index.html"))
        groups, errors = sg.load(self.tmp)
        self.assertEqual(groups, [])
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("link", errors[0])
        self.assertEqual([f["kind"] for f in sg.check(self.tmp)], ["sync-config"])

    def test_a_missing_member_is_a_finding(self):
        config(self.tmp)
        agreeing(self.tmp)
        os.remove(os.path.join(self.tmp, "site/index.html"))
        found = sg.check(self.tmp)
        self.assertEqual(len(found), 1, found)
        self.assertIn("site/index.html", found[0]["detail"])
        self.assertIn("missing", found[0]["detail"])


class SyncGroupHold(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        config(self.tmp)
        agreeing(self.tmp)

    def test_a_lane_changing_one_member_is_held_naming_its_siblings(self):
        why = sg.hold_cause(self.tmp, ["README.md"])
        self.assertIn("CHANGELOG.md", why)
        self.assertIn("site/index.html", why)
        self.assertIn("the lane changes README.md but not its siblings CHANGELOG.md, site/index.html", why)

    def test_aliases_of_the_git_paths_still_hold_the_lane_and_name_the_right_siblings(self):
        aliases = ["./README.md", "CHANGELOG.md", "site//index.html"]
        config(self.tmp, {"groups": [dict(CONFIG["groups"][0], members=aliases)]})
        cause = sg.hold_cause(self.tmp, ["README.md"])
        self.assertIn("CHANGELOG.md", cause)
        self.assertIn("site/index.html", cause)
        self.assertEqual(sg.hold_cause(self.tmp, MEMBERS), "")
        lines = sg.brief_lines(self.tmp, ["README.md", "./site/index.html::header"])
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("CHANGELOG.md", lines[0])

    def test_a_lane_changing_all_members_with_agreeing_anchors_is_not_held(self):
        self.assertEqual(sg.hold_cause(self.tmp, MEMBERS), "")

    def test_a_lane_changing_all_members_with_disagreeing_anchors_is_held(self):
        write(self.tmp, "site/index.html", "<p>version 9.9.9</p>\n<p>sampo lane</p>\n<p>sampo ship</p>\n")
        why = sg.hold_cause(self.tmp, MEMBERS)
        self.assertIn("version", why)
        self.assertIn("site/index.html", why)

    def test_a_link_substituted_after_loading_the_rules_cannot_satisfy_the_hold(self):
        groups, errors = sg.load(self.tmp)
        path = os.path.join(self.tmp, "CHANGELOG.md")
        os.unlink(path)
        os.symlink("README.md", path)
        cause = sg.hold_cause(self.tmp, MEMBERS, groups, errors)
        self.assertIn("CHANGELOG.md", cause)
        self.assertIsNone(sg.extract(self.tmp, "CHANGELOG.md", groups[0]["anchors"][0]))

    def test_a_lane_touching_no_member_is_not_held(self):
        self.assertEqual(sg.hold_cause(self.tmp, ["plugin/lib/x.py"]), "")

    def test_a_repo_with_no_config_is_never_held(self):
        other = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, other, True)
        agreeing(other)
        self.assertEqual(sg.hold_cause(other, ["README.md"]), "")

    def test_review_hold_holds_a_one_member_lane_at_review_naming_the_siblings(self):
        repo, base, tip = self.git_lane(["README.md"], version="1.2.4")
        b = self.brief(repo, base, tip)
        why = slanes._review_hold(b, tip)
        self.assertTrue(why.startswith(slanes.REVIEW_HELD), why)
        self.assertIn("CHANGELOG.md", why)

    def test_review_hold_releases_a_lane_changing_every_member_with_agreeing_anchors(self):
        repo, base, tip = self.git_lane(MEMBERS, version="1.2.4")
        b = self.brief(repo, base, tip)
        self.assertEqual(slanes._review_hold(b, tip), "")

    def test_an_unreviewed_one_member_lane_names_its_siblings_at_review(self):
        repo, base, tip = self.git_lane(["README.md"], version="1.2.4")
        why = slanes._review_hold(self.brief(repo, base, tip, accepted=False), tip)
        self.assertTrue(why.startswith(slanes.REVIEW_HELD), why)
        self.assertIn("CHANGELOG.md", why)

    def test_a_lane_cannot_lift_its_own_hold_by_editing_the_config(self):
        repo, base, tip = self.git_lane(["README.md"], version="1.2.4",
                                        extra={".sampo/sync-groups.json": json.dumps({"groups": []})})
        why = slanes._review_hold(self.brief(repo, base, tip), tip)
        self.assertTrue(why.startswith(slanes.REVIEW_HELD), why)
        self.assertIn("CHANGELOG.md", why)

    def brief(self, repo, base, tip, accepted=True):
        meta = {"tier": "M", "lane": repo, "lane_branch": "lane", "base": base}
        if accepted:
            meta["accepted_tip"] = tip
        return SimpleNamespace(id="T-1", type="FEATURE", path=os.path.join(repo, "T-1.md"), audits=lambda: [],
                               meta=meta)

    def git_lane(self, changed, version="1.2.3", extra=None):
        """A repo on main with the group, then a lane branch that changes `changed` to `version` (and writes the
        `extra` files too): (repo, base, tip)."""
        repo = os.path.join(self.tmp, "lane")
        os.makedirs(repo)
        git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "-C", repo, "init", "-q", "-b", "main"], check=True)
        config(repo)
        agreeing(repo)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-qm", "base"], check=True)
        base = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run([*git, "checkout", "-q", "-b", "lane"], check=True)
        for rel in changed:
            text = agreeing_text(rel, version)
            write(repo, rel, text)
        for rel, text in (extra or {}).items():
            write(repo, rel, text)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-qm", "lane"], check=True)
        tip = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        return repo, base, tip


def agreeing_text(rel, version):
    return {"README.md": f"Sampo version {version}\nsampo lane\nsampo ship\n",
            "CHANGELOG.md": f"## version {version}\nsampo lane\nsampo ship\n",
            "site/index.html": f"<p>version {version}</p>\n<p>sampo lane</p>\n<p>sampo ship</p>\n"}[rel]


class SyncGroupBrief(SampoTestCase):
    def setUp(self):
        super().setUp()
        config(self.repo)
        agreeing(self.repo)

    def test_a_scope_naming_a_member_lists_each_sibling_as_a_step_to_edit(self):
        lines = sg.brief_lines(self.repo, ["README.md", "plugin/lib/x.py"])
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(all(line.startswith("- Step: edit ") for line in lines), lines)
        self.assertTrue(any("`CHANGELOG.md`" in line for line in lines), lines)
        self.assertTrue(any("`site/index.html`" in line for line in lines), lines)

    def test_a_scope_entry_with_a_symbol_or_a_slash_names_its_file(self):
        lines = sg.brief_lines(self.repo, ["README.md::cmd_docs"])
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(any("`CHANGELOG.md`" in line for line in lines), lines)
        self.assertTrue(any("`site/index.html`" in line for line in lines), lines)

    def test_a_scope_naming_every_member_lists_no_step(self):
        self.assertEqual(sg.brief_lines(self.repo, MEMBERS), [])

    def test_a_repo_without_config_lists_no_step(self):
        os.remove(os.path.join(self.repo, ".sampo/sync-groups.json"))
        self.assertEqual(sg.brief_lines(self.repo, ["README.md"]), [])

    def test_docs_sync_prints_the_findings_for_any_repo(self):
        write(self.repo, "CHANGELOG.md", "## version 0.0.1\nsampo lane\nsampo ship\n")
        p = self.fm("docs", "--sync", "--json", check=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("release", p.stdout)
        self.assertIn("CHANGELOG.md", p.stdout)
        write(self.repo, "CHANGELOG.md", "## version 1.2.3\nsampo lane\nsampo ship\n")
        p = self.fm("docs", "--sync", check=False)
        self.assertIn("No sync drift", p.stdout + p.stderr)
        write(self.repo, "CHANGELOG.md", "## version 0.0.1\nsampo lane\nsampo ship\n")
        p = self.fm("docs", "--sync", "--trace", "--strict", check=False)  # --sync wins over --trace: --strict is kept
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("CHANGELOG.md", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
