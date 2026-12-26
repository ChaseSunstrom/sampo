"""T-6123 (T-8268 step 5): on the local-model path, `sampo code` shrinks a long tool result with the Bash compact-output
rules before the model reads it. The original is kept under the run's state; a `retrieve` call with its id returns the
original whole; the run's journal records the tokens sent with and without compression."""
import json
import re

from test_code import CodeCase, call, journal_text, plan

READ = 400  # a read's line cap (smith READ_MAX); the read result is over the compact-output limit at this width
ROW = "row {} ok " + "x" * 50  # a long-ish line: READ lines of it are far over the limit
ERROR_ROW = 200  # a failure line in the cut middle of the read must stay visible
MARK = re.compile(r"retrieve tool, id ([0-9a-f]{16})")


def big_file():
    lines = [ROW.format(n) for n in range(READ)]
    lines[ERROR_ROW] = f"row {ERROR_ROW} error: boom " + "x" * 50
    return "\n".join(lines) + "\n"


def fill_ids(fake):
    """The retrieve call names the id the harness wrote into the request before it (a content hash the test cannot
    know ahead of the run): an argument "@id" is replaced by that id."""
    reply = fake.reply

    def filled(step):
        if step.get("calls") and fake.seen:
            m = MARK.search(json.dumps(fake.seen[-1]))
            step = dict(step, calls=[(n, {k: (m.group(1) if m and v == "@id" else v) for k, v in a.items()})
                                     for n, a in step["calls"]])
        return reply(step)
    fake.reply = filled


class ToolResultCompress(CodeCase):
    def test_a_local_model_is_sent_the_shrunk_result_and_retrieve_returns_the_original(self):
        with open(f"{self.repo}/big.txt", "w") as fh:
            fh.write(big_file())
        steps = (call("read", path="big.txt", lines=READ), call("retrieve", id="@id"), call("done", summary="read"))
        f = self.serve("openai", plan(), *(dict(s, **{"in": 4000}) for s in steps))  # a reply reports what it read
        fill_ids(f)
        self.code("FIX: note the big file", "--model", "fake", "--no-commit", check=False)
        self.assertGreaterEqual(len(f.seen), 4, "asked after the read, after the retrieve and after the done")
        shown = json.dumps(f.seen[2])  # the request made right after the read result
        self.assertIsNotNone(MARK.search(shown), "the local model's view names the retrieve id")
        self.assertIn(f"row {ERROR_ROW} error: boom", shown, "the failure line in the cut middle is kept in view")
        self.assertNotIn("row 150 ok", shown, "the view is cut, not the whole read")
        back = json.dumps(f.seen[3])  # the request after the retrieve call: the original, whole
        for row in ("row 0 ok", f"row {ERROR_ROW} error: boom", f"row {READ - 1} ok"):
            self.assertIn(row, back)
        self.assertIn("tokens_raw", journal_text(self))
        self.assertIn("tokens_sent", journal_text(self))

        # sampo cost --per-lane shows the same counts, read from that journal
        sends = [r for r in map(json.loads, journal_text(self).splitlines()) if r.get("kind") == "compress"]
        raw, sent = (sum(r[k] for r in sends) for k in ("tokens_raw", "tokens_sent"))
        self.assertLess(sent, raw)
        got = self.fm_json("cost", "--per-lane", "--days", "1")["tool_compression"]
        self.assertEqual(got, {"T-0001": {"sends": len(sends), "raw": raw, "sent": sent}})
        said = self.fm("cost", "--per-lane", "--days", "1").stdout
        self.assertRegex(said, r"Tool results shrunk for local models .*% less, \d+ sends?\)\n  T-0001: ")

    def test_a_stored_original_comes_back_byte_for_byte(self):
        import os
        import tempfile
        from sampo import toolcompress
        with tempfile.TemporaryDirectory() as root:
            text = "\r\n".join(f"zeile {n} \t ü € 😀 \x00\x1b[31m " + "x" * 60 for n in range(400)) + "\ud800 end"  # no final newline
            view, sid = toolcompress.shrink(text, root)
            self.assertLess(len(view), len(text))
            with open(os.path.join(root, sid), "rb") as f:
                self.assertEqual(f.read(), text.encode("utf-8", "surrogatepass"))
            head, back = toolcompress.fetch(root, sid).split("\n", 1)  # one line that names it, then the original
            self.assertTrue(head.startswith(toolcompress.RETRIEVED))
            self.assertEqual(back, text)
            self.assertEqual(toolcompress.shrink(text, root), (view, sid), "the same result shrinks the same way: the cache prefix holds")

    def test_old_and_broken_journal_rows_are_not_counted(self):
        import os
        import tempfile
        import time
        from types import SimpleNamespace
        from sampo import cost
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "code"))
            now, row = time.time(), {"kind": "compress", "tokens_raw": 1000, "tokens_sent": 400}
            rows = [dict(row, ts=now - 60), dict(row, ts=now - 9 * 86400), dict(row, ts=now, tokens_sent=2000), dict(row, ts=now, tokens_raw="x")]
            for name in ("T-0007.jsonl", "T-0007.1700000000.jsonl", "T-0007.events.jsonl", "notes.jsonl"):
                with open(os.path.join(d, "code", name), "w") as f:
                    f.write("\n".join(map(json.dumps, rows)) + '\n{"kind": "compress", "tokens_raw": \n')
            self.assertEqual(cost.tool_compression(SimpleNamespace(dir=d), 7, now), {"T-0007": {"sends": 2, "raw": 2000, "sent": 800}})
        self.assertEqual(cost.tool_compression(SimpleNamespace(dir="/nonexistent"), 7), {})
