"""T-5132: any MCP client finds, reads and calls a calling card by name over `sampo mcp` (stdio).

card_find (T-5603) finds a read card, card_call runs one; card_show (T-5132) reads a card's definition by name, write
cards included, since reading runs nothing; an unknown name is refused naming the nearest card; a sensitive project
serves no card at all. Writing cards are never run over MCP: card_call stays read-only (T-5603)."""
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase
from test_mcp import _Mcp, _text


class McpCardsByName(_Mcp):
    def _module(self):
        with open(os.path.join(self.repo, "mod.py"), "w") as f:
            f.write("def parse(text):\n    return text.split()\n\n\ndef main():\n    return parse('a b')\n")

    def test_card_show_is_listed_with_a_required_name(self):
        self.fm("init")
        out, _ = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        tools = {t["name"]: t for t in out[0]["result"]["tools"]}
        self.assertIn("card_show", tools)
        self.assertEqual(tools["card_show"]["inputSchema"]["required"], ["name"])
        self.assertEqual(tools["card_show"]["inputSchema"]["type"], "object")

    def test_card_call_alone_loads_upfront_and_names_the_cards_with_their_inputs(self):
        """T-14484: Claude Code defers a plugin's MCP tools (the model sees a name only) unless the tool's own tools/list
        entry carries _meta anthropic/alwaysLoad. card_call alone carries it, so every session and subagent has the
        card tool with its schema, as Smith gives a local model its card tool; the rest stay deferred. Its description
        names the cards that replace a multi-call search, each with its input keys, under the harness's 4,096 cap."""
        self.fm("init")
        out, _ = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        tools = {t["name"]: t for t in out[0]["result"]["tools"]}
        self.assertEqual(tools["card_call"].get("_meta"), {"anthropic/alwaysLoad": True})
        self.assertEqual([n for n, t in tools.items() if "_meta" in t], ["card_call"], "only card_call loads upfront")
        desc = tools["card_call"]["description"]
        self.assertLessEqual(len(desc), 4096)
        self.assertIn("worktree-relative", desc)
        self.assertIn('{"files":["app.py"],"ranges":["app.py:1-3"]}', desc)
        self.assertIn('{"path":"app.py","ranges":[{"start":1,"end":2}]}', desc)
        here = os.path.dirname(os.path.abspath(__file__))
        named = {"tests-for": ("files", "symbols"), "def-body": ("path", "name"), "py-callers": ("name",),
                 "py-outline": ("path",), "read-ranges": ("files", "ranges")}  # each card's keys as the text names them
        for name, keys in named.items():
            self.assertIn(name, desc)
            with open(os.path.join(here, "..", "cards", name, "card.json")) as f:
                card = json.load(f)
            self.assertTrue(card["read"], f"{name} is a read card, so card_call may run it")
            props = card["inputs"].get("properties") or {}
            for key in set(keys) | set(card["inputs"].get("required") or []):
                self.assertIn(f"{key}=", desc, f"{name}'s input {key} is named")
                self.assertIn(key, props, f"{name}'s named input {key} is a real input")

    def test_card_show_reads_a_read_card_by_name(self):
        self.fm("init")
        out, _ = self.talk(self.call(1, "card_show", name="py-outline"))
        text = _text(out[0])
        self.assertFalse(out[0]["result"]["isError"], text)
        card = json.loads(text)
        self.assertEqual(card["name"], "py-outline")
        self.assertTrue(card["read"])

    def test_card_show_reads_a_write_card_without_running_it(self):
        self.fm("init")
        self._module()
        path = os.path.join(self.repo, "mod.py")
        with open(path, "rb") as f:
            before = f.read()
        out, _ = self.talk(self.call(1, "card_show", name="panel-funnel"))
        self.assertFalse(out[0]["result"]["isError"], _text(out[0]))
        self.assertFalse(json.loads(_text(out[0]))["read"])  # shown as a write card, and not run
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)

    def test_an_unknown_name_is_refused_naming_the_nearest_card(self):
        self.fm("init")
        out, _ = self.talk(self.call(1, "card_show", name="py-outlne"),
                           self.call(2, "card_call", name="py-outlne", inputs={}))
        by = {m["id"]: m for m in out}
        for i in (1, 2):
            self.assertTrue(by[i]["result"]["isError"], _text(by[i]))
            self.assertIn("py-outline", _text(by[i]))

    def test_a_card_call_child_says_its_origin_is_mcp(self):
        # T-14509: all 955 call rows said via=cli, so an MCP call could not be told from Smith's or the harness's
        from sampo import mcp
        seen = {}

        class P:
            root = self.repo

        def fake_run(argv, **kw):
            seen.update(kw)
            return subprocess.CompletedProcess(argv, 0, "{}", "")

        with mock.patch.object(mcp.subprocess, "run", side_effect=fake_run):
            mcp._fm(P(), ["card", "call", "py-outline"], out_first=True, origin="mcp")
        self.assertEqual(seen["env"]["SAMPO_CARD_ORIGIN"], "mcp")
        with mock.patch.object(mcp.subprocess, "run", side_effect=fake_run):
            mcp._fm(P(), ["card", "call", "py-outline"])
        self.assertNotIn("SAMPO_CARD_ORIGIN", seen["env"], "only a card_call names its origin")
        with mock.patch.object(mcp.subprocess, "run", side_effect=fake_run), \
                mock.patch.dict(os.environ, {"SAMPO_CARD_ORIGIN": "bench"}):
            mcp._fm(P(), ["card", "call", "py-outline"], out_first=True, origin="mcp")
        self.assertEqual(seen["env"]["SAMPO_CARD_ORIGIN"], "bench", "a bench process keeps its own origin")
        with mock.patch.object(mcp.subprocess, "run", side_effect=fake_run), \
                mock.patch.dict(os.environ, {"SAMPO_CARD_ORIGIN": "gremlin"}):
            mcp._fm(P(), ["card", "call", "py-outline"], out_first=True, origin="mcp")
        self.assertEqual(seen["env"]["SAMPO_CARD_ORIGIN"], "mcp", "an invalid name does not keep the call from mcp")

    def test_a_name_that_is_not_a_card_name_is_refused_before_any_lookup(self):
        self.fm("init")
        out, _ = self.talk(self.call(1, "card_show", name="Py Outline"),
                           self.call(2, "card_show", name="x" * 42))
        by = {m["id"]: m for m in out}
        self.assertTrue(by[1]["result"]["isError"], _text(by[1]))
        self.assertTrue(by[2]["result"]["isError"], _text(by[2]))

    def test_a_sensitive_project_serves_no_card_by_name(self):
        self.fm("init")
        self.fm("sensitive", "on")
        out, _ = self.talk({"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                           self.call(2, "card_show", name="py-outline"))
        by = {m["id"]: m for m in out}
        self.assertNotIn("card_show", {t["name"] for t in by[1]["result"]["tools"]})
        self.assertTrue(by[2]["result"]["isError"], _text(by[2]))
        self.assertIn("sensitive", _text(by[2]))

    def test_card_show_strips_bidi_and_control_characters_from_the_card_text(self):  # T-5132 review: as card_find does
        import shutil
        from sampo import core as c
        extra = os.path.join(self.home, "bidi-cards")
        d = os.path.join(extra, "py-bidi")
        shutil.copytree(os.path.join(c.PLUGIN_ROOT, "cards", "py-outline"), d)
        with open(os.path.join(d, "card.json"), encoding="utf-8") as f:
            spec = json.load(f)
        spec["name"], spec["purpose"] = "py-bidi", "outline ‮evil​ \x1b[31m of a file"
        with open(os.path.join(d, "card.json"), "w", encoding="utf-8") as f:
            json.dump(spec, f, ensure_ascii=False)
        self.fm("init")
        out, _ = self.talk(self.call(1, "card_show", name="py-bidi"), env={"SAMPO_CALLCARDS": extra})
        text = _text(out[0])
        self.assertFalse(out[0]["result"]["isError"], text)
        for bad in ("‮", "​", "\x1b"):
            self.assertNotIn(bad, text)
        self.assertIn("outline", json.loads(text)["purpose"])
