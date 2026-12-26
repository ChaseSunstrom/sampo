"""T-2673: a list fmcli cuts at N says how many it left out. c.more() is the helper; the scan fails on any
join(...[:N]) in fmcli with no 'more', 'left out' or 'len(' on its line, the one before or the two after,
unless the line says `# not a list: <why>`."""
import glob
import hashlib
import os
import re
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c

LIBDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib")


def file_sites(text):
    """T-10737: only the findings depend on content. A rename must still report the current file name."""
    lines = text.split("\n")
    out = []
    for i, line in enumerate(lines):
        if "join(" not in line or not re.search(r"join\(.*\[:[0-9]+\]\)", line) or "# not a list:" in line:
            continue
        near = " ".join(lines[max(0, i - 1):i + 3])
        if not any(k in near for k in ("more(", "left out", "len(")):
            out.append((i + 1, line.strip()[:120]))
    return tuple(out)


_SITES = {}  # one test process only. Never accept findings from disk.


def silent_sites():
    out = []
    for f in sorted(glob.glob(os.path.join(LIBDIR, "fm*.py")) + glob.glob(os.path.join(LIBDIR, "sampo", "*.py"))):
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        key = hashlib.sha256(text.encode()).digest()
        if key not in _SITES:
            _SITES[key] = file_sites(text)
        for n, line in _SITES[key]:
            out.append("%s:%d: %s" % (os.path.basename(f), n, line))
    return out


class ScanCache(unittest.TestCase):
    def test_unchanged_content_scanned_once_and_new_findings_never_skipped(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d, mock.patch(__name__ + ".LIBDIR", d), \
                mock.patch(__name__ + ".file_sites", wraps=file_sites) as scan, mock.patch.dict(_SITES, clear=True):
            a = Path(d) / "fma.py"
            a.write_text("join(xs[:2])", encoding="utf-8")
            self.assertEqual(silent_sites(), ["fma.py:1: join(xs[:2])"])
            a.rename(Path(d) / "fmb.py")
            self.assertEqual(silent_sites(), ["fmb.py:1: join(xs[:2])"])
            self.assertEqual(scan.call_count, 1)
            a.write_text("join(xs[:3])", encoding="utf-8")
            self.assertEqual(silent_sites(), ["fma.py:1: join(xs[:3])", "fmb.py:1: join(xs[:2])"])
            self.assertEqual(scan.call_count, 2)


class LeftOut(ForemanTestCase):
    def test_more_cut_and_whole(self):
        self.assertEqual(c.more([1, 2, 3], 2, "--all"), ([1, 2], "1 left out (--all)"))
        self.assertEqual(c.more([1, 2, 3], 1), ([1], "2 left out"))
        self.assertEqual(c.more([1, 2], 2, "--all"), ([1, 2], ""))
        self.assertEqual(c.more([], 0), ([], ""))

    def test_joinmore(self):
        self.assertEqual(c.joinmore(["a", "b", "c"], 2), "a, b, 1 left out")
        self.assertEqual(c.joinmore(["a", "b"], 2, "; "), "a; b")
        self.assertEqual(c.joinmore(iter("abc"), 1, " · ", "--all"), "a · 2 left out (--all)")
        self.assertEqual(c.joinmore([], 3), "")

    def test_the_scan_closes_the_files_it_reads(self):
        """T-4852: the scan reads about two hundred lib files; each is closed, so a run prints no ResourceWarning."""
        import gc
        import warnings
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            silent_sites()
            gc.collect()
        self.assertEqual([str(w.message) for w in seen if issubclass(w.category, ResourceWarning)], [])

    def test_no_silent_cut_in_fmcli(self):
        self.assertEqual(silent_sites(), [])


if __name__ == "__main__":
    unittest.main()
