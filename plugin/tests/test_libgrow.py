"""T-15256: sampo lib grow. A model of the user's own names missing library cards and writes them; nothing false, broken or
unasked for gets staged, and what it reads back never becomes a path elsewhere."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 - puts plugin/lib on the path
from sampo import cli, lib, libgrow

CARD = """---
name: {name}
title: Demo tool
area: tools
tags: [demo, tool]
detect: []
related: []
---
Demo tool runs a demo and decides nothing else, so it is a good card for a test of cards.

## Verify
- `demo --version`: prints the version of the demo tool that is installed on this machine.
- `demo check .`: exits 0 when the folder holds a sound demo and names each fault when not.

## Test first
Test that a sound demo passes.
```python
def test_demo(tmp_path):
    assert run(tmp_path) == 0
```

## Do
- Pin the version in the project's own manifest, so that every machine runs the same one.
- Pass `--strict` in continuous integration, where a warning has to stop the build at once.
- Keep the configuration in `demo.toml` at the top of the repository, beside the manifest.
- Run it before the tests, because it is faster and its faults explain many a red test.
- Give each demo a name of its own, since the report names them and nothing else does so.

## Avoid
- Running it on the home folder: it reads every file below, so give it the project's folder.
- Ignoring exit code 2: it means that the tool could not start, and nothing was checked then.
- Editing the generated report: the next run writes it anew, so change the source of it.
- Two versions side by side: they write to one cache, and each finds the other's files broken.

## Review
- [ ] The version is pinned.
- [ ] The exit code is looked at.
"""


class Model:
    """A scripted one: what it answers by who is asked."""
    def __init__(self, topics=(), cards=(), doubts=()):
        self.topics, self.cards, self.doubts, self.asked = list(topics), list(cards), list(doubts), []

    def __call__(self, messages, seconds, **options):
        kind = {libgrow.TOPICS: "topics", libgrow.CHECK: "doubts"}.get(messages[0]["content"], "cards")
        self.asked.append((kind, messages[-1]["content"]))
        script = getattr(self, kind)
        self.options = options
        return dict(reply=script.pop(0) if script else "NOTHING" if kind == "doubts" else "", thinking="is --strict real?", input_tokens=1, output_tokens=1)


class Grow(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.place = Path(folder.name)
        (self.place / "in").mkdir()

    def grow(self, model, **given):
        args = argparse.Namespace(**{**dict(model="own", into=str(self.place / "out"), topics=None, area="tools", n=9, workers=1, drafts=None), **given})
        said = io.StringIO()
        with mock.patch("sampo.models.resolve", return_value={"name": "own", "own": True, "base_url": "https://models.example/v1"}), \
                mock.patch("sampo.sealed.asker", return_value=model), contextlib.redirect_stdout(said):
            libgrow.cmd(args)
        return said.getvalue()

    def staged(self):
        return sorted(str(x.relative_to(self.place / "out" / "cards")) for x in (self.place / "out" / "cards").rglob("*.md"))

    def test_a_card_is_linted_doubted_and_staged(self):
        self.assertEqual(lib.admit_problems(CARD.format(name="demo-tool"), "/nowhere", "tools", "demo-tool"), [])
        broken = CARD.replace("    assert run", "  assert run(").format(name="demo-tool")
        model = Model(topics=["demo-tool | Demo tool | the flags\ngit | Git | exists\nBad Name | x | y\nno fields"],
                      cards=[broken, CARD.format(name="demo-tool"), CARD.format(name="demo-tool")], doubts=['"--strict": no such flag'])
        said = self.grow(model)
        self.assertEqual(self.staged(), ["tools/demo-tool.md"], said)
        self.assertEqual([k for k, _ in model.asked], ["topics", "cards", "cards", "doubts", "cards", "doubts"])
        self.assertIn("does not parse", model.asked[2][1])
        self.assertIn("no such flag", model.asked[4][1])
        self.assertIn("0 topic(s) wait", said)
        self.assertEqual(self.grow(Model()).split(" card")[0], "0")  # a second run has nothing left to do

    def test_a_name_found_in_one_area_is_refused_in_every_other(self):
        have = {"tools": [("git", "Git")], "web": []}

        def ask(messages, seconds, **options):
            return dict(reply="demo-tool | Demo tool | the flags")
        got = [[x["name"] for x in libgrow.topics(area, have, ask, lambda row: None)] for area in ("tools", "web")]
        self.assertEqual(got, [["demo-tool"], []])

    def test_a_card_that_stays_doubted_is_dropped(self):
        name = "demo-tool"
        model = Model(topics=["demo-tool | Demo tool | the flags"], cards=[CARD.format(name=name)] * 9, doubts=["invented"] * 9)
        self.assertIn("1 dropped", self.grow(model))
        self.assertEqual(self.staged(), [])

    def test_a_reviewer_without_words_is_asked_again_and_never_counts_as_a_doubt(self):
        card = CARD.format(name="demo-tool")
        model = Model(topics=["demo-tool | Demo tool | the flags"], cards=[card], doubts=["", "NOTHING"])
        self.grow(model)
        self.assertIn("is --strict real?", model.asked[-1][1])  # it answers from what it thought, without thinking it all again
        self.assertIs(model.options["think"], False)
        self.assertEqual(self.staged(), ["tools/demo-tool.md"])
        (self.place / "out" / "cards" / "tools" / "demo-tool.md").unlink()
        (self.place / "out" / "cards.jsonl").unlink()
        said = self.grow(Model(cards=[card], doubts=["", ""]))
        self.assertIn("1 without an answer", said)
        self.assertFalse((self.place / "out" / "cards.jsonl").exists())  # so the next run takes it up again

    def test_a_draft_is_held_to_the_same_tests(self):
        (self.place / "in" / "tools").mkdir()
        (self.place / "in" / "tools" / "demo-tool.md").write_text(CARD.format(name="demo-tool"))
        model = Model(topics=["demo-tool | Demo tool | the flags\nother-tool | Other tool | no draft of it"], cards=[CARD.format(name="demo-tool")], doubts=["a wrong flag"])
        self.grow(model, drafts=str(self.place / "in"))
        self.assertEqual([k for k, _ in model.asked], ["topics", "doubts", "cards", "doubts"])
        self.assertEqual(self.staged(), ["tools/demo-tool.md"])

    def test_given_topics_are_taken_and_no_new_ones_are_asked_for(self):
        (self.place / "in" / "tools.tsv").write_text("demo-tool\tDemo: tool\tthe flags\ngit\tGit\talready there\n../up\tUp\tx\ntwo\tfields\n")
        (self.place / "in" / "nowhere.tsv").write_text("a-card\tA\tx\n")
        model = Model(cards=[CARD.format(name="demo-tool")])
        self.grow(model, topics=str(self.place / "in"))
        self.assertEqual((self.staged(), [k for k, _ in model.asked]), (["tools/demo-tool.md"], ["cards", "doubts"]))

    def test_what_is_read_back_never_leads_elsewhere(self):
        out = self.place / "out"
        (out / "cards").mkdir(parents=True)
        rows = [dict(area="..", name="x", title="t", what="w"), dict(area="tools", name="../../up", title="t", what="w"), dict(area="tools", name=7, title="t", what="w"),
                dict(area="tools", name="demo-tool")]
        (out / "topics.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows) + '{"area": "tools", "na{"area": "tools"}\n')  # the last: one cut short, one added to it
        model = Model(topics=[""])
        self.grow(model)
        self.assertEqual([k for k, _ in model.asked], ["topics"])
        os.symlink(self.place / "in", out / "cards" / "tools")
        with self.assertRaisesRegex(cli.UsageError, "is a link"):
            self.grow(Model())


if __name__ == "__main__":
    unittest.main()
