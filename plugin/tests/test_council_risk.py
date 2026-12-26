"""T-5208: advisory classification of literal strings. No shell, git, network or model is used."""
import unittest
from unittest import mock

import helpers  # noqa: F401  adds plugin/lib
import fmguard
from sampo import councilrisk


class CouncilRisk(unittest.TestCase):
    def check(self, expected, *examples):
        with mock.patch("subprocess.Popen", side_effect=AssertionError("classification must not start a process")):
            for cmd in examples:
                with self.subTest(cmd=cmd):
                    self.assertEqual(councilrisk.risky(cmd), expected)

    def test_publish_uses_the_guards_live_table(self):
        for name, verbs in fmguard._PUBLISH.items():
            for verb in verbs:
                self.check("outward", f"{name} {verb} fixture")
        with mock.patch.dict(fmguard._PUBLISH, {"fixture": ["ship now"]}):
            self.check("outward", "fixture ship now")
        self.check("outward", "python3 -m twine upload dist/*", "vercel --prod")
        self.check(None, "npm publish --dry-run", "cargo build", "gh release view", "fixture ship now")

    def test_git_mutation_and_recursive_deletion(self):
        self.check("destructive", "rm -fr build", "/bin/rm --recursive a", "git -C repo reset --hard HEAD",
                   "git clean -xdf", "git checkout HEAD -- src", "git restore src", "git restore -SW .",
                   "git push --force-with-lease origin feature", "git push origin +HEAD:feature", "git push -uf origin test")
        self.check("outward", "git -c key=value push", "git push --tags")
        self.check(None, "git push --dry-run", "git reset --soft HEAD~", "git clean -ndf", "git checkout feature",
                   "git restore --staged x", "rm -- -rf", "rm temp", "git log --oneline", "git show HEAD:thing")

    def test_forge_network_and_transfer(self):
        self.check("outward", "gh pr merge 1", "glab mr create", "gh -R org/repo issue comment 1",
                   "gh api repos/test -f note=hello", "gh api -XPATCH repos/test", "curl -sS -XPOST example.invalid",
                   "curl -fsSX PATCH example.invalid", "curl -sSd note example.invalid", "curl --data-raw=abc example.invalid",
                   "curl -F file=@fixture example.invalid", "wget --post-file=x url",
                   "wget --method=PUT url", "scp ./file host:target", "rsync -a user@host:/src ./", "ssh -p 2222 host true")
        self.check(None, "gh pr list", "glab issue view 2", "gh api /user", "gh api --method GET /repos",
                   "curl -G -d q=v example.invalid", "curl -fsSL example.invalid", "curl --request GET example.invalid", "wget -q url",
                   "rsync -a a b", "scp a b", "ssh -V", "ssh -G example.invalid", "rsync -an a host:b")

    def test_sql_and_plain_quoted_data(self):
        self.check("destructive", "DROP TABLE demo", "mysql -e 'truncate table old_rows'",
                   "echo 'DROP TABLE demo' | psql", "psql -d fixture -c 'SELECT 1; DROP TABLE demo'", "sqlite3 fixture.db 'DROP INDEX old_idx;'")
        self.check(None, "psql -c 'select 1'", "echo 'DROP TABLE demo'", "printf '%s' 'git push && rm -r x'",
                   "echo npm publish", "grep -r 'rm -r' .", "git status # git push", "", None)

    def test_nested_wrappers_and_destructive_precedence(self):
        self.check("outward", "A=1 env B=2 timeout 20 npm publish", "sudo -u test sh -lc 'git push'",
                   "git status && gh issue create", "true || cargo publish", "echo x | xargs twine upload",
                   "ls\n git push", 'echo "$(git push)"')
        self.check("destructive", "git push && rm -rf build", "sh -c 'git restore .; git push'", "env X=y sudo rm -R bin")
        self.check(None, "echo '$(git push)'", "env FOO=x sh -c 'git diff && git status'")
