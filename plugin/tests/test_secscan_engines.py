"""T-10525 (part 2 of T-6956): the security scan engine registry. Seven pinned, optional engines; each runs only in a trusted
tree (or a sandbox) through find's runner in Sampo's minimal environment; `sampo scan --full` and `--changed` feed the
findings ledger. A fake engine script on PATH stands in for every real one: no engine, no network."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase, git_repo

from sampo import secscan as s

ENGINE_NAMES = {"opengrep", "semgrep", "osv-scanner", "gitleaks", "trivy", "bandit", "gosec", "brakeman"}


def sarif(*hits, name="Semgrep OSS"):
    rule = {"id": "py.eval", "shortDescription": {"text": "Detected eval"}, "defaultConfiguration": {"level": "error"},
            "properties": {"tags": ["CWE-95: Eval Injection"]}}
    results = [{"ruleId": "py.eval", "level": "error", "message": {"text": f"eval() in {f}"},
                "locations": [{"physicalLocation": {"artifactLocation": {"uri": f}, "region": {"startLine": line}}}]}
               for f, line in hits]
    return json.dumps({"version": "2.1.0", "runs": [{"tool": {"driver": {"name": name, "rules": [rule]}}, "results": results}]})


def fake_engine(bindir, name, out, log, version="1.0.0", env_log=None, exit_code=0):
    """An executable `name` that answers its version flag and otherwise logs its argv (and env names) and prints `out`."""
    path = os.path.join(bindir, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"#!{sys.executable}\nimport json, os, sys\n"
                f"if sys.argv[1:] in (['--version'], ['version'], ['-version']):\n    print({version!r}); sys.exit(0)\n"
                f"open({log!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
                + (f"open({env_log!r}, 'w').write(json.dumps(sorted(os.environ)))\n" if env_log else "")
                + f"sys.stdout.write({out!r})\nsys.exit({exit_code})\n")
    os.chmod(path, 0o755)
    return path


class EngineCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.tmp, "bin")
        self.pdir = os.path.join(self.tmp, "state")
        self.log = os.path.join(self.tmp, "engine.log")
        os.makedirs(self.bin)
        os.makedirs(self.pdir)
        self.root = os.path.realpath(git_repo(self.tmp, "tree"))
        for rel, text in (("app/a.py", "eval(x)\n"), ("app/b.py", "eval(y)\n")):
            os.makedirs(os.path.dirname(os.path.join(self.root, rel)), exist_ok=True)
            with open(os.path.join(self.root, rel), "w", encoding="utf-8") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.root, "add", "."], check=True)
        subprocess.run(["git", "-C", self.root, "commit", "-qm", "two files"], check=True)
        patch = mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ.get("PATH", "")})
        patch.start()
        self.addCleanup(patch.stop)
        trusted = mock.patch("sampo.prove.trusted", return_value=True)
        trusted.start()
        self.addCleanup(trusted.stop)

    def calls(self):
        try:
            with open(self.log, encoding="utf-8") as f:
                return [json.loads(x) for x in f if x.strip()]
        except OSError:
            return []

    def ledger(self):
        return s.load(s.ledger_path(self.pdir))

    def touch(self, rel, text="eval(z)\n"):
        with open(os.path.join(self.root, rel), "w", encoding="utf-8") as f:
            f.write(text)


class EngineRegistry(EngineCase):
    def test_registry_lists_every_engine_pinned_and_optional(self):
        self.assertEqual({r["name"] for r in s.ENGINES}, ENGINE_NAMES)
        for r in s.ENGINES:
            self.assertTrue(r["optional"], r["name"])
            self.assertRegex(r["pin"], r"^\d+\.\d+\.\d+$", r["name"])
            self.assertEqual(r["argv"][0], r["name"])
            self.assertIn("sarif", " ".join(r["argv"]).lower(), f"{r['name']} must ask for SARIF")

    def test_registry_a_missing_engine_is_one_note_never_a_failure(self):
        with mock.patch.dict(os.environ, {"PATH": self.bin}):  # no engine installed at all
            rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual(rep["ran"], [])
        missing = [n for n in rep["notes"] if "is not installed" in n]
        # the five rows any tree selects (bandit, gosec and brakeman need their own manifests): one note each
        self.assertEqual(sorted(n.split()[0] for n in missing), ["gitleaks", "opengrep", "osv-scanner", "semgrep", "trivy"])
        self.assertEqual(rep["findings"], [])
        self.assertEqual(self.ledger()["findings"], {})

    def test_registry_a_manifest_selects_its_engines(self):
        self.touch("go.mod", "module x\n")
        with mock.patch.dict(os.environ, {"PATH": self.bin}):
            rep = s.run_engines(self.pdir, self.root, "full")
        text = "\n".join(rep["notes"])
        self.assertIn("gosec is not installed", text)
        self.assertNotIn("brakeman", text, "no Gemfile: the row is not selected")
        self.assertNotIn("bandit", text, "no python manifest: the row is not selected")

    def test_registry_semgrep_steps_aside_for_opengrep(self):
        for name in ("opengrep", "semgrep"):
            fake_engine(self.bin, name, sarif(("app/a.py", 1)), self.log, version={"opengrep": "1.0.0", "semgrep": "1.100.0"}[name])
        rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual([r["engine"] for r in rep["ran"]], ["opengrep"])

    def test_registry_a_version_that_is_not_the_pin_is_a_note_and_still_runs(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log, version="9.9.9")
        rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual([r["engine"] for r in rep["ran"]], ["opengrep"])
        self.assertTrue(any("9.9.9 is not the pinned 1.0.0" in n for n in rep["notes"]), rep["notes"])

    def test_registry_an_engine_that_prints_no_sarif_is_a_note_and_proves_nothing_gone(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log)
        s.run_engines(self.pdir, self.root, "full")
        fake_engine(self.bin, "opengrep", "boom: not json\n", self.log, exit_code=2)
        rep = s.run_engines(self.pdir, self.root, "full")
        self.assertTrue(any("no SARIF" in n for n in rep["notes"]), rep["notes"])
        self.assertEqual(rep["fixed"], 0)
        self.assertEqual([r["fixed_at"] for r in self.ledger()["findings"].values() if "fixed_at" in r], [])


class EngineTrust(EngineCase):
    def test_trust_an_untrusted_tree_runs_no_engine(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log)
        with mock.patch("sampo.prove.trusted", return_value=False):
            rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual((rep["ran"], self.calls(), self.ledger()["findings"]), ([], [], {}))
        self.assertEqual(rep["notes"], [s.UNTRUSTED])

    def test_trust_a_sandbox_runs_without_the_users_yes(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log)
        with mock.patch("sampo.prove.trusted", return_value=False):
            rep = s.run_engines(self.pdir, self.root, "full", sandbox=True)
        self.assertEqual([r["engine"] for r in rep["ran"]], ["opengrep"])

    def test_trust_the_engine_gets_sampos_minimal_environment(self):
        env_log = os.path.join(self.tmp, "env.json")
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log, env_log=env_log)
        with mock.patch.dict(os.environ, {"AWS_SECRET_ACCESS_KEY": "x", "FOREMAN_HOME": self.home, "GITHUB_TOKEN": "y"}):
            s.run_engines(self.pdir, self.root, "full")
        with open(env_log, encoding="utf-8") as f:
            names = set(json.load(f))
        self.assertEqual(names & {"AWS_SECRET_ACCESS_KEY", "FOREMAN_HOME", "GITHUB_TOKEN"}, set())
        self.assertIn("PATH", names)

    def test_trust_an_engine_inside_the_tree_is_never_run(self):
        inside = os.path.join(self.root, "tools")
        os.makedirs(inside)
        fake_engine(inside, "opengrep", sarif(("app/a.py", 1)), self.log)
        with mock.patch.dict(os.environ, {"PATH": inside}):
            rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual((rep["ran"], self.calls()), ([], []))


class EngineModes(EngineCase):
    def test_modes_full_scans_the_whole_tree_and_feeds_the_ledger(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1), ("app/b.py", 1)), self.log)
        rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual(rep["ran"], [{"engine": "opengrep", "findings": 2, "exit": 0, "ok": True}])
        self.assertEqual(rep["counts"]["new"], 2)
        rows = self.ledger()["findings"].values()
        self.assertEqual({r["file"] for r in rows}, {"app/a.py", "app/b.py"})
        self.assertEqual({r["engine"] for r in rows}, {"opengrep"}, "findings carry the registry's name")
        (argv,) = self.calls()
        self.assertEqual(argv[-1], ".")
        self.assertNotIn("{targets}", argv)

    def test_modes_changed_limits_the_run_to_changed_files(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1), ("app/b.py", 1)), self.log)
        self.touch("app/a.py", "eval(changed)\n")
        self.touch("app/new.py", "eval(new)\n")
        rep = s.run_engines(self.pdir, self.root, "changed")
        (argv,) = self.calls()
        self.assertEqual(sorted(argv[argv.index("auto") + 1:]), ["app/a.py", "app/new.py"], "only the changed files are scanned")
        self.assertNotIn(".", argv[argv.index("auto") + 1:])
        self.assertEqual({r["file"] for r in self.ledger()["findings"].values()}, {"app/a.py"},
                         "the engine also named b.py: it did not change, so it is not kept")
        self.assertEqual(rep["mode"], "changed")

    def test_modes_changed_with_nothing_changed_runs_nothing(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log)
        rep = s.run_engines(self.pdir, self.root, "changed")
        self.assertEqual((rep["ran"], self.calls()), ([], []))
        self.assertTrue(any("no changed files" in n for n in rep["notes"]))

    def test_modes_changed_filters_an_engine_that_cannot_take_targets(self):
        fake_engine(self.bin, "osv-scanner", sarif(("app/a.py", 1), ("app/b.py", 1), name="osv-scanner"), self.log, version="2.0.0")
        self.touch("app/b.py", "eval(changed)\n")
        s.run_engines(self.pdir, self.root, "changed")
        (argv,) = self.calls()
        self.assertEqual(argv[-1], ".", "osv-scanner scans the tree: the filter does the narrowing")
        self.assertEqual({r["file"] for r in self.ledger()["findings"].values()}, {"app/b.py"})

    def test_modes_changed_outside_a_git_tree_is_refused_with_the_way_forward(self):
        plain = os.path.join(self.tmp, "plain")
        os.makedirs(plain)
        with self.assertRaises(s.ScanError) as e:
            s.run_engines(self.pdir, plain, "changed")
        self.assertIn("--full", str(e.exception))

    def test_modes_a_finding_the_next_full_scan_no_longer_reports_is_fixed_and_a_return_reopens_it(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1), ("app/b.py", 1)), self.log)
        s.run_engines(self.pdir, self.root, "full")
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1)), self.log)
        rep = s.run_engines(self.pdir, self.root, "full")
        self.assertEqual(rep["fixed"], 1)
        led = self.ledger()
        gone = {r["file"] for r in led["findings"].values() if r.get("fixed_at")}
        self.assertEqual(gone, {"app/b.py"})
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1), ("app/b.py", 1)), self.log)
        s.run_engines(self.pdir, self.root, "full")
        self.assertFalse(any(r.get("fixed_at") for r in self.ledger()["findings"].values()))
        self.assertEqual([x["mode"] for x in self.ledger()["scans"]], ["full"] * 3, "each scan is one history record")

    def test_modes_a_changed_scan_only_closes_findings_in_the_files_it_looked_at(self):
        fake_engine(self.bin, "opengrep", sarif(("app/a.py", 1), ("app/b.py", 1)), self.log)
        s.run_engines(self.pdir, self.root, "full")
        fake_engine(self.bin, "opengrep", sarif(), self.log)  # nothing is reported any more
        self.touch("app/a.py", "clean\n")
        rep = s.run_engines(self.pdir, self.root, "changed")
        self.assertEqual(rep["fixed"], 1)
        self.assertEqual({r["file"] for r in self.ledger()["findings"].values() if r.get("fixed_at")}, {"app/a.py"})

    def test_modes_the_cli_has_full_and_changed(self):
        from sampo import cli
        ap = cli.build_parser()
        self.assertTrue(ap.parse_args(["scan", "--full"]).full)
        self.assertTrue(ap.parse_args(["scan", "--changed"]).changed)


if __name__ == "__main__":
    unittest.main()
