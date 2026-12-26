"""T-14556: the scratch cap must hold this repo's own archive. Trunk's archive passed the old 200 MB cap (288 MB on
2026-12-16), so every strict plain merge was cut and parked red_after_merge. The tripwire below fails before the repo
outgrows the cap again; the refusal test is the failure path: a base past the cap is still refused."""
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from helpers import LIB  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import redfirst

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TAR_HEADER = 1024  # a tar header and its padding per file, a safe over-estimate of git archive's bytes


def _repo_archive_sizes(root):
    """Return payload bytes and estimated tar bytes from HEAD without reading blob contents."""
    out = subprocess.run(["git", "-C", root, "ls-tree", "-r", "-l", "HEAD"], check=True, capture_output=True,
                         text=True).stdout
    sizes = [int(meta.split()[3]) for meta in (line.split("\t", 1)[0] for line in out.splitlines())
             if meta.split()[1] == "blob"]
    payload = sum(sizes)
    return payload, payload + TAR_HEADER * len(sizes)


class ScratchCapHoldsTheRepo(unittest.TestCase):
    def test_the_default_cap_holds_this_repos_archive_with_headroom(self):
        self.assert_archive_fits(ROOT)

    def assert_archive_fits(self, root):  # edge: the repo outgrew the cap once already
        payload, estimate = _repo_archive_sizes(root)
        # _archive allows headers and padding. _extract limits the sum of file sizes independently.
        self.assertLess(payload, redfirst.ARCHIVE_MAX,
                        f"scratch payload of {payload} bytes leaves no headroom for extraction")
        cap = redfirst.ARCHIVE_MAX + redfirst.TAR_SLACK
        self.assertLess(estimate, cap, f"the repo's archive (~{estimate >> 20} MB) is at or past the scratch cap "
                                       f"({cap >> 20} MB): every strict merge is cut and parked; raise ARCHIVE_MAX")

    def test_tar_padding_cannot_hide_an_oversized_payload(self):
        with tempfile.TemporaryDirectory(prefix="fm-cap-") as root:
            git = ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
            subprocess.run(["git", "init", "-q", root], check=True)
            with open(os.path.join(root, "data"), "wb") as stream:
                stream.write(b"x" * 10_001)
            subprocess.run([*git, "add", "data"], check=True)
            subprocess.run([*git, "commit", "-qm", "payload"], check=True)
            with mock.patch.object(redfirst, "ARCHIVE_MAX", 10_000), mock.patch.object(redfirst, "TAR_SLACK", 64 << 10):
                archive = redfirst._archive(root, "HEAD", redfirst.RUN_S)
                with tempfile.TemporaryDirectory() as dest, self.assertRaisesRegex(ValueError, "scratch cap"):
                    redfirst._extract(archive, dest)
                with self.assertRaisesRegex(AssertionError, "payload"):
                    self.assert_archive_fits(root)

    def test_a_base_past_the_cap_is_still_refused(self):  # failure: the cap still cuts an archive that is too big
        with tempfile.TemporaryDirectory(prefix="fm-cap-") as d:
            git = ["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
            subprocess.run(["git", "init", "-q", d], check=True)
            with open(os.path.join(d, "big.bin"), "wb") as f:
                f.write(b"x" * 100_000)
            subprocess.run([*git, "add", "big.bin"], check=True)
            subprocess.run([*git, "commit", "-q", "-m", "big"], check=True)
            with mock.patch.object(redfirst, "ARCHIVE_MAX", 10_000), mock.patch.object(redfirst, "TAR_SLACK", 0):
                with self.assertRaises(ValueError):
                    redfirst._archive(d, "HEAD", redfirst.RUN_S)
            self.assertIsNotNone(redfirst._archive(d, "HEAD", redfirst.RUN_S), "the same base fits the default cap")


if __name__ == "__main__":
    unittest.main()
