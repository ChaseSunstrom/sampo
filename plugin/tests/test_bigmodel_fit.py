"""T-10495 (child 1 of T-3011): sampo bigmodel fit is a pure planner: for each catalog model on a box (VRAM, RAM) it says
fits-whole, expert-offload (dense and shared weights on the GPU, routed experts split between spare VRAM and RAM, GB each
side) or cannot-serve, with a bandwidth-bound tokens per second. It loads and pulls nothing."""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase, SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import bigmodel as bm  # noqa: E402

BOX = dict(vram_gb=16.0, ram_gb=60.0)  # the box this task is about
FIXTURE = [
    {"name": "moe-120b", "total_b": 117, "active_b": 5.1, "experts": 128, "experts_active": 4, "layers": 36, "bits": 4.25},
    {"name": "moe-80b", "total_b": 80, "active_b": 3, "experts": 512, "experts_active": 10, "layers": 48, "bits": 4},
    {"name": "dense-12b", "total_b": 12, "active_b": 12, "experts": 0, "experts_active": 0, "layers": 40, "bits": 4},
    {"name": "moe-400b", "total_b": 400, "active_b": 17, "experts": 128, "experts_active": 1, "layers": 48, "bits": 4},
    {"name": "dense-70b", "total_b": 70, "active_b": 70, "experts": 0, "experts_active": 0, "layers": 80, "bits": 4},
]


def plan(name, **kw):
    m = next(x for x in bm.check_catalog(FIXTURE) if x["name"] == name)
    return bm.plan(m, **{**BOX, **kw})


def write_catalog(directory):
    path = os.path.join(directory, "cat.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(FIXTURE, f)
    return path


class Plan(SampoTestCase):
    def test_120b_moe_is_expert_offload_with_gb_each_side(self):
        r = plan("moe-120b")
        self.assertEqual(r["verdict"], "expert-offload")
        total = 117 * 4.25 / 8
        self.assertAlmostEqual(r["gpu_gb"] + r["ram_gb"], total, places=1)  # every byte lives somewhere
        self.assertLessEqual(r["gpu_gb"], 16 - bm.RESERVE_GB + 1e-6)  # the context reserve stays free
        self.assertLessEqual(r["ram_gb"], 60 - bm.RAM_RESERVE_GB + 1e-6)
        self.assertGreater(r["ram_gb"], 0)
        self.assertGreater(r["tok_s"], 0)

    def test_80b_moe_is_expert_offload(self):
        r = plan("moe-80b")
        self.assertEqual(r["verdict"], "expert-offload")
        self.assertAlmostEqual(r["gpu_gb"] + r["ram_gb"], 40, places=1)

    def test_12b_dense_fits_whole_on_the_gpu(self):
        r = plan("dense-12b")
        self.assertEqual(r["verdict"], "fits-whole")
        self.assertAlmostEqual(r["gpu_gb"], 6.0, places=1)
        self.assertEqual(r["ram_gb"], 0)
        self.assertAlmostEqual(r["tok_s"], bm.VRAM_BW_GBS / 6.0, places=0)  # all of it read once per token

    def test_oversized_cannot_serve_and_says_why(self):
        r = plan("moe-400b")  # 200 GB of weights on a 60 GB RAM + 16 GB VRAM box
        self.assertEqual(r["verdict"], "cannot-serve")
        self.assertIn("GB", r["why"])
        self.assertNotIn("tok_s", r)

    def test_dense_over_vram_is_cannot_serve_not_an_expert_plan(self):
        r = plan("dense-70b")  # no experts to put in RAM
        self.assertEqual(r["verdict"], "cannot-serve")
        self.assertIn("dense", r["why"])

    def test_slower_ram_slows_an_offload_plan_but_not_a_whole_fit(self):
        fast, slow = plan("moe-120b", ram_bw=80.0), plan("moe-120b", ram_bw=20.0)
        self.assertGreater(fast["tok_s"], slow["tok_s"])
        self.assertEqual(plan("dense-12b", ram_bw=80.0)["tok_s"], plan("dense-12b", ram_bw=20.0)["tok_s"])

    def test_more_vram_moves_experts_off_the_ram_side(self):
        small, big = plan("moe-120b", vram_gb=16.0), plan("moe-120b", vram_gb=24.0)
        self.assertLess(big["ram_gb"], small["ram_gb"])
        self.assertGreater(big["tok_s"], small["tok_s"])

    def test_more_ram_is_the_difference_between_offload_and_cannot_serve(self):
        self.assertEqual(plan("moe-120b", ram_gb=40.0)["verdict"], "cannot-serve")
        self.assertEqual(plan("moe-120b", ram_gb=60.0)["verdict"], "expert-offload")

    def test_bits_override_changes_the_footprint(self):
        self.assertEqual(plan("dense-12b", bits=16)["verdict"], "cannot-serve")  # 24 GB, dense: no experts to offload

    def test_a_shared_part_that_overflows_the_gpu_is_cannot_serve(self):
        r = plan("moe-120b", vram_gb=bm.RESERVE_GB + 0.5)  # shared weights are ~1.5 B params, ~0.8 GB
        self.assertEqual(r["verdict"], "cannot-serve")
        self.assertIn("shared", r["why"])

    def test_a_box_without_room_after_the_reserve_never_goes_negative(self):
        for r in (plan("dense-12b", vram_gb=0.5), plan("moe-80b", vram_gb=0, ram_gb=1)):
            self.assertEqual(r["verdict"], "cannot-serve")

    def test_every_number_is_finite(self):
        for m in bm.check_catalog(FIXTURE):
            r = bm.plan(m, **BOX)
            for k in ("gpu_gb", "ram_gb", "tok_s", "total_gb"):
                if k in r:
                    self.assertTrue(math.isfinite(r[k]), (m["name"], k))


class Catalog(SampoTestCase):
    def test_the_default_catalog_is_valid_and_has_each_kind(self):
        got = {bm.plan(m, **BOX)["verdict"] for m in bm.catalog()}
        self.assertEqual(got, {"fits-whole", "expert-offload", "cannot-serve"})

    def test_the_shipped_moe_entries_are_expert_offload_on_this_box(self):
        by = {m["name"]: bm.plan(m, **BOX) for m in bm.catalog()}
        self.assertEqual(by["gpt-oss-120b"]["verdict"], "expert-offload")
        self.assertEqual(by["qwen3-next-80b-a3b"]["verdict"], "expert-offload")
        self.assertEqual(by["mistral-nemo-12b"]["verdict"], "fits-whole")

    def test_a_catalog_entry_with_a_tiny_rate_is_refused(self):
        bad = dict(FIXTURE[0], bits=5e-324)
        with self.assertRaises(ValueError):
            bm.check_catalog([bad])

    def test_bad_entries_are_refused_by_name(self):
        bad = [
            {"name": "x", "total_b": 10, "active_b": 20, "experts": 0, "experts_active": 0, "layers": 1, "bits": 4},
            {"name": "x", "total_b": -1, "active_b": 1, "experts": 0, "experts_active": 0, "layers": 1, "bits": 4},
            {"name": "x", "total_b": float("inf"), "active_b": 1, "experts": 0, "experts_active": 0, "layers": 1, "bits": 4},
            {"name": "x", "total_b": 10, "active_b": 2, "experts": 4, "experts_active": 8, "layers": 1, "bits": 4},
            {"name": "x", "total_b": 10, "active_b": 2, "experts": 4, "experts_active": 2, "layers": 1, "bits": 0},
            {"name": "x", "total_b": 10, "active_b": 2, "experts": 4, "experts_active": 2, "layers": 1},
            {"name": "", "total_b": 10, "active_b": 2, "experts": 4, "experts_active": 2, "layers": 1, "bits": 4},
            {"name": "x", "total_b": True, "active_b": 2, "experts": 4, "experts_active": 2, "layers": 1, "bits": 4},
            {"name": "x", "total_b": 10 ** 400, "active_b": 1, "experts": 0, "experts_active": 0, "layers": 1, "bits": 4},
            {"name": "x", "total_b": 100, "active_b": 2, "experts": 4, "experts_active": 2, "layers": 1, "bits": 4},  # < 50
            {"name": "x", "total_b": 10, "active_b": 10, "experts": 0, "experts_active": 2, "layers": 1, "bits": 4},
            "x",
        ]
        for entry in bad:
            with self.assertRaises(ValueError, msg=str(entry)):
                bm.check_catalog([entry])
        with self.assertRaises(ValueError):
            bm.check_catalog([])
        with self.assertRaises(ValueError):
            bm.check_catalog({"name": "x"})

    def test_names_cannot_carry_terminal_controls(self):
        e = dict(FIXTURE[2], name="evil\x1b[31m\nname")
        with self.assertRaises(ValueError):
            bm.check_catalog([e])

    def test_duplicate_names_are_refused(self):
        with self.assertRaises(ValueError):
            bm.check_catalog([FIXTURE[0], FIXTURE[0]])


class Stream(ForemanTestCase):
    """T-10489: the opt-in NVMe tier. Off by default; with nvme_gb the routed experts that overflow RAM stream from NVMe."""

    def test_overflow_within_the_nvme_is_nvme_stream_and_every_byte_lives_somewhere(self):
        r = plan("moe-400b", nvme_gb=200)
        self.assertEqual(r["verdict"], "nvme-stream")
        self.assertAlmostEqual(r["gpu_gb"] + r["ram_gb"] + r["nvme_gb"], r["total_gb"], places=1)
        self.assertLessEqual(r["gpu_gb"], 16 - bm.RESERVE_GB + 1e-6)  # the context reserve stays free
        self.assertLessEqual(r["ram_gb"], 60 - bm.RAM_RESERVE_GB + 1e-6)
        self.assertGreater(r["nvme_gb"], 0)
        self.assertGreater(r["tok_s"], 0)

    def test_overflow_beyond_the_nvme_is_still_cannot_serve_and_names_it(self):
        r = plan("moe-400b", nvme_gb=50)  # about 132 GB overflow RAM: 50 GB of NVMe does not hold it
        self.assertEqual(r["verdict"], "cannot-serve")
        self.assertIn("NVMe", r["why"])
        self.assertEqual(plan("moe-400b")["verdict"], "cannot-serve")  # no NVMe given: the old refusal

    def test_a_slower_nvme_gives_a_lower_tok_s(self):
        fast, slow = plan("moe-400b", nvme_gb=200, nvme_bw=10.0), plan("moe-400b", nvme_gb=200, nvme_bw=2.0)
        self.assertGreater(fast["tok_s"], slow["tok_s"])

    def test_nvme_tok_s_is_the_bandwidth_bound_worked_by_hand(self):
        # 100B weights at 8 bits (1 byte each): shared 20 GB, routed 80 GB over 8 experts, 2 used (ract 20 GB).
        # vfree 28 holds the shared 20 plus 8 routed (f = 0.1); in_ram 72 vs rfree 48 leaves 24 GB for NVMe.
        # per token: (20 + 0.1*20)/220 + 0.9*20*(48/72/100 + 24/72/30) = 0.1 + 0.32 = 0.42 s -> 2.4 tok/s.
        # Swapping ram_bw and nvme_bw gives 1.8; dropping the (1 - f) factor gives 2.2.
        m = {"name": "t", "total_b": 100, "active_b": 40, "experts": 8, "experts_active": 2, "layers": 1, "bits": 8}
        r = bm.plan(m, 30, 52, vram_bw=220, ram_bw=100, nvme_bw=30, reserve_gb=2, ram_reserve_gb=4, nvme_gb=24)
        self.assertEqual(r["verdict"], "nvme-stream")
        self.assertEqual(r["ram_gb"], 48.0)
        self.assertEqual(r["nvme_gb"], 24.0)
        self.assertEqual(r["tok_s"], 2.4)

    def test_nvme_never_changes_a_model_that_fits_in_ram_or_a_dense_one(self):
        self.assertEqual(plan("moe-120b", nvme_gb=200), plan("moe-120b"))
        self.assertEqual(plan("dense-70b", nvme_gb=200)["verdict"], "cannot-serve")

    def test_the_cli_accepts_nvme_and_prints_nvme_stream(self):
        out = self.fm("bigmodel", "fit", "--vram", "16", "--ram", "60", "--nvme", "200",
                      "--catalog", write_catalog(self.tmp),
                      "--model", "moe-400b").stdout
        self.assertIn("nvme-stream", out)
        self.assertIn("NVMe", out)

    def test_bad_nvme_sizes_are_refused_by_name(self):
        for value in ("-1", "nan", "inf"):
            r = self.fm("bigmodel", "fit", "--vram", "16", "--ram", "60", "--nvme", value, check=False)
            self.assertNotEqual(r.returncode, 0, value)
            self.assertNotIn("Traceback", r.stderr + r.stdout, value)
            self.assertIn("--nvme", r.stderr + r.stdout, value)

    def test_nvme_bw_of_5e_324_is_refused_by_name_not_a_traceback(self):
        r = self.fm("bigmodel", "fit", "--vram", "16", "--ram", "60", "--nvme", "200", "--nvme-bw", "5e-324",
                    check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr + r.stdout)
        self.assertIn("--nvme-bw", r.stderr + r.stdout)


class Probe(SampoTestCase):
    def test_vram_is_the_largest_gpu_in_gb_and_a_failure_is_none(self):
        ok = mock.Mock(returncode=0, stdout="16376\n8192\n")
        with mock.patch.object(bm.subprocess, "run", return_value=ok) as run:
            self.assertAlmostEqual(bm.probe_vram_gb(), 16376 / 1024, places=3)
            self.assertIn("timeout", run.call_args.kwargs)  # a hung driver cannot hang the verb
        with mock.patch.object(bm.subprocess, "run", side_effect=FileNotFoundError):
            self.assertIsNone(bm.probe_vram_gb())
        with mock.patch.object(bm.subprocess, "run", side_effect=subprocess.TimeoutExpired("nvidia-smi", 5)):
            self.assertIsNone(bm.probe_vram_gb())
        with mock.patch.object(bm.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="N/A\n")):
            self.assertIsNone(bm.probe_vram_gb())
        with mock.patch.object(bm.subprocess, "run", return_value=mock.Mock(returncode=9, stdout="16000\n")):
            self.assertIsNone(bm.probe_vram_gb())

    def test_a_containers_limit_counts_when_it_is_less_than_the_machine(self):  # T-15414
        with tempfile.TemporaryDirectory() as d, mock.patch.object(bm, "read_meminfo", return_value="MemTotal:       62914560 kB\n"):
            for said, want in ((str(8 << 30), 8.0), ("max", 60.0), (str(1 << 62), 60.0), ("", 60.0)):
                with open(os.path.join(d, "memory.max"), "w", encoding="ascii") as f:
                    f.write(said + "\n")
                with self.subTest(said=said), mock.patch.object(bm, "CONTAINER_MAX", (os.path.join(d, "none"), f.name)):
                    self.assertAlmostEqual(bm.probe_ram_gb(), want, places=3)

    def test_ram_reads_memtotal(self):
        with mock.patch.object(bm, "read_meminfo", return_value="MemTotal:       62914560 kB\nMemFree: 1 kB\n"), \
                mock.patch.object(bm, "CONTAINER_MAX", ()):
            self.assertAlmostEqual(bm.probe_ram_gb(), 60.0, places=3)
        with mock.patch.object(bm, "read_meminfo", return_value="garbage"):
            self.assertIsNone(bm.probe_ram_gb())

    def test_planning_runs_no_subprocess_when_the_box_is_given(self):
        with mock.patch.object(bm.subprocess, "run", side_effect=AssertionError("loaded or probed something")):
            self.assertEqual(plan("moe-80b")["verdict"], "expert-offload")


class Cli(ForemanTestCase):
    def fit(self, *a, check=True):
        return self.fm("bigmodel", "fit", "--vram", "16", "--ram", "60", *a, check=check)

    def test_help_lists_the_verb_and_its_fit_action(self):
        top = self.fm("help", "--all").stdout
        self.assertIn("bigmodel", top)
        h = self.fm("bigmodel", "--help").stdout
        self.assertIn("bigmodel", h)
        self.assertRegex(h, r"\{fit[,}]")  # the action's choices (T-10496 added route): the description alone holds the word too
        self.assertIn("expert-offload", h)

    def test_a_tiny_rate_is_refused_by_name_not_a_traceback(self):
        # 5e-324 bits underflows to 0 bytes per weight: the planner divided by zero before the floor (T-10495 review)
        for flag, value in (("--bits", "5e-324"), ("--vram-bw", "5e-324"), ("--ram-bw", "1e-320")):
            r = self.fit(flag, value, check=False)
            self.assertNotEqual(r.returncode, 0, flag)
            self.assertNotIn("Traceback", r.stderr + r.stdout, flag)
            self.assertIn(flag, r.stderr + r.stdout, flag)

    def test_fit_prints_each_catalog_model_with_a_verdict(self):
        out = self.fit().stdout
        for word in ("tok/s", "GB"):
            self.assertIn(word, out)
        rows = {ln.split()[0]: ln for ln in out.splitlines() if ln.startswith("  ")}
        for name, verdict in (("gpt-oss-120b", "expert-offload"), ("qwen3-next-80b-a3b", "expert-offload"),
                              ("mistral-nemo-12b", "fits-whole"), ("deepseek-v3", "cannot-serve")):
            self.assertIn(f" {verdict}", rows[name], name)

    def test_a_deeply_nested_catalog_is_refused_not_a_traceback(self):
        path = os.path.join(tempfile.mkdtemp(), "deep.json")
        self.addCleanup(shutil.rmtree, os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as f:
            f.write("[" * 200_000)
        r = self.fit("--catalog", path, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr + r.stdout)
        self.assertIn("catalog", r.stderr + r.stdout)

    def test_fit_json_and_a_catalog_file(self):
        path = write_catalog(self.tmp)
        d = json.loads(self.fit("--catalog", path, "--json").stdout)
        by = {m["name"]: m for m in d["models"]}
        self.assertEqual(by["moe-120b"]["verdict"], "expert-offload")
        self.assertEqual(by["moe-80b"]["verdict"], "expert-offload")
        self.assertEqual(by["dense-12b"]["verdict"], "fits-whole")
        self.assertEqual(by["moe-400b"]["verdict"], "cannot-serve")
        self.assertEqual(d["box"]["vram_gb"], 16)
        self.assertEqual(d["box"]["ram_gb"], 60)

    def test_a_bad_catalog_file_exits_nonzero_naming_the_problem(self):
        path = os.path.join(self.tmp, "bad.json")
        with open(path, "w") as f:
            f.write("{not json")
        r = self.fit("--catalog", path, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("catalog", r.stderr + r.stdout)
        r = self.fit("--catalog", os.path.join(self.tmp, "missing.json"), check=False)
        self.assertNotEqual(r.returncode, 0)
        r = self.fit("--catalog", "/dev/zero", check=False)  # never read to its end
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("regular file", r.stderr + r.stdout)
        big = os.path.join(self.tmp, "big.json")
        with open(big, "w") as f:
            f.write("[" + " " * (bm.MAX_CATALOG_BYTES + 5) + "]")
        self.assertIn("over", self.fit("--catalog", big, check=False).stderr)

    def test_a_box_it_cannot_read_is_an_error_not_a_guess(self):
        # no --vram and no GPU probe: with PATH emptied nvidia-smi is not found
        r = self.fm("bigmodel", "fit", "--ram", "60", check=False, env={"PATH": "/nonexistent"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--vram", r.stderr + r.stdout)

    def test_bad_numbers_are_refused(self):
        for flags in (("--vram", "-1"), ("--ram-bw", "0"), ("--bits", "nan"), ("--reserve", "inf")):
            r = self.fm("bigmodel", "fit", "--vram", "16", "--ram", "60", *flags, check=False)
            self.assertNotEqual(r.returncode, 0, flags)

    def test_model_filter(self):
        out = self.fit("--model", "gpt-oss").stdout
        self.assertIn("gpt-oss", out)
        self.assertNotIn("mistral", out.lower())
        self.assertNotEqual(self.fit("--model", "no-such-model-xyz", check=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()
