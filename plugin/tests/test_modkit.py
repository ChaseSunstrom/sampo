"""T-5267. The detached Board cache produces exactly the Raster records consumed by the pane."""
import base64
import json
import os
from pathlib import Path
import struct
import unicodedata
from unittest import mock
import xml.etree.ElementTree as ET

from helpers import SampoTestCase
from sampo import board, core as c, live, modkit, panelcells, panelfeed, watch
from test_panel_feed import snapshot


class ModKit(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = Path(self.p.dir, "cache", "kit.json")

    def test_refresh_and_real_cli_poll(self):
        snap = snapshot(3)
        snap["board"]["loop"]["words"] = "hello 界 🐛"
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), mock.patch.object(os, "nice"), \
                mock.patch.object(board, "part_library"), mock.patch.object(board, "part_state"), \
                mock.patch.object(board, "part_tests"), mock.patch.object(watch, "commands", return_value=[]), \
                mock.patch.object(watch, "_board_cpu", return_value={}), mock.patch.object(live, "stats", return_value={}), \
                mock.patch("sampo.jobsview.refresh"), mock.patch.object(modkit, "_snapshot", return_value=snap):
            for name in ("part_library", "part_state", "part_tests"):
                getattr(board, name).return_value = {}
            modkit.request(self.p, 60)
            watch.board_cache(self.p)
        self.assertTrue(self.path.is_file())
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        args = ("ui", "--json", "--kit", "60")
        result = json.loads(self.fm(*args, "--kit-svg").stdout)["kit"]
        self.assertEqual(result["cols"], 60)
        self.assertEqual([e["key"] for e in result["panels"]], list(panelfeed.PARTS))
        self.assertEqual(set(result["frames"]), set(result["svg"]))
        for i, entry in enumerate(result["panels"], 1):
            key = entry["key"]
            self.assertEqual(set(entry), set("key n kind title what accent stat foot".split()))
            self.assertEqual((i, panelfeed.PARTS[key]), (entry["n"], entry["kind"]))
            svg = result["svg"][key]
            self.assertLess(len(svg), 131072)
            self.assertTrue(ET.fromstring(svg).tag.endswith("svg"))
            self.assertEqual(len(result["frames"][key]), modkit.FRAMES)
            for data in result["frames"][key]:
                raw = base64.b64decode(data, validate=True)
                self.assertGreater(len(raw), 0)
                self.assertEqual(len(raw) % (60 * 12), 0)
                for cp, fg, bg in struct.iter_unpack("<III", raw):
                    ch = chr(cp)
                    self.assertTrue(ch.isprintable() and cp <= 65535 and unicodedata.east_asian_width(ch) not in "WF")
                    self.assertLess(fg, 0x1000000)
                    self.assertLessEqual(bg, 0x1000000)
        self.assertTrue(any(len(set(loop)) > 1 for loop in result["frames"].values()))
        meta = json.loads(self.fm(*args, "--kit-have", result["digest"], "--kit-svg").stdout)["kit"]
        self.assertEqual(meta, {k: result[k] for k in ("panels", "cols", "digest")})
        with mock.patch.object(panelcells, "frames", side_effect=AssertionError), \
                mock.patch.object(modkit, "_snapshot", side_effect=AssertionError):
            plain = modkit.view(self.p, 60)
            self.assertEqual(plain["frames"], result["frames"])
            self.assertNotIn("svg", plain)
            self.assertFalse(modkit.view(self.p, 61)["panels"])
        with mock.patch.object(c, "read_meta", return_value={"sensitive": True}):
            self.assertFalse(modkit.view(self.p, 60)["panels"])
        with mock.patch.object(c, "private_terms", return_value=["new-term"]):
            self.assertFalse(modkit.view(self.p, 60)["panels"])
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable()):
            self.assertFalse(modkit.view(self.p, 60)["panels"])
        self.path.write_text("bad")
        self.assertFalse(modkit.view(self.p, 60)["panels"])

    def test_large_snapshot_and_widest_pane_keep_the_limits(self):
        snap = snapshot(120)
        for tree in snap["board"]["bigs"]:
            tree["children"] = [{"status": "done"}] * 40
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), \
                mock.patch.object(modkit, "_snapshot", return_value=snap):
            modkit.request(self.p, modkit.MAX_COLS)
            modkit.refresh(self.p, {})
        result = modkit.view(self.p, modkit.MAX_COLS, svg=True)
        self.assertEqual(set(result["frames"]), set(panelfeed.PARTS))
        self.assertLess(self.path.stat().st_size, modkit.MAX_BYTES)
        self.assertLess(max(map(len, result["svg"].values())), 131072)

    def test_a_light_pane_gets_light_pictures_and_a_dark_one_never_sees_them(self):  # T-13718
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), mock.patch.object(modkit, "_snapshot", return_value=snapshot(3)):
            modkit.request(self.p, 60)
            modkit.refresh(self.p, {})
            dark = modkit.view(self.p, 60, svg=True)
            self.assertFalse(modkit.view(self.p, 60, light=True)["panels"])
            modkit.request(self.p, 60, light=True)  # a fresh request of the other look replaces it at once
            modkit.refresh(self.p, {})
        light = modkit.view(self.p, 60, svg=True, light=True)
        self.assertFalse(modkit.view(self.p, 60)["panels"])
        self.assertEqual(set(light), {"cols", "panels", "digest", "frames", "svg"})
        self.assertNotEqual(light["digest"], dark["digest"])
        grounds = [{bg for _, _, bg in struct.iter_unpack("<III", base64.b64decode(v["frames"]["asks"][0]))} for v in (dark, light)]
        self.assertFalse(grounds[0] & grounds[1] - {0x1000000})

    def test_disabled_and_unrequested_never_draw(self):
        with mock.patch.object(modkit, "_draw") as draw, mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""):
            modkit.refresh(self.p, {})
            modkit.request(self.p, 60)
            with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"):
                modkit.request(self.p, 100)
                modkit.refresh(self.p, {})
            self.assertEqual(modkit._wanted(self.p, 120), 60)
            with mock.patch.object(c, "read_meta", return_value=dict(sensitive=True)):
                modkit.refresh(self.p, {})
            draw.assert_not_called()
            self.assertFalse(self.path.exists())
        for args in (("--kit", "9999"), ("--kit-svg",), ("--kit", "0")):
            self.assertNotEqual(self.fm("ui", "--json", *args, check=False).returncode, 0)

    def test_project_only_without_model_or_forge_probe(self):
        sessions = {"rows": [dict(mine=True, project=self.p.slug, id="local"), dict(mine=False, project="other")]}
        with mock.patch.dict(board.PARTS, {"sessions": lambda p: sessions}, clear=True), \
                mock.patch.object(live, "models", side_effect=AssertionError), \
                mock.patch.object(board, "_git", return_value="a" * 40), \
                mock.patch.object(c, "ledger_tail", return_value=[dict(data=dict(model="writer"))]):
            snap = modkit._snapshot(self.p, {})
        self.assertEqual(snap["board"]["sessions"]["rows"], sessions["rows"][:1])
        self.assertEqual(snap["models"][0]["name"], "writer")
        self.assertEqual(snap["board"]["ship"], {"sha": "aaaaaaa"})
