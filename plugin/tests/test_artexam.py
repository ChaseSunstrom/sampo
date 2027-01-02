"""T-15254: sampo exam art sheet. A judge gets pictures a and b; only the key says whose page is which."""
import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 - puts plugin/lib on the path
from sampo import artexam


class Pair(unittest.TestCase):
    def test_the_key_names_the_other_makers_page_and_the_pictures_name_nobody(self):
        with tempfile.TemporaryDirectory() as d:
            here, other, to = Path(d, "mine"), Path(d, "other"), Path(d, "blind", "dots")
            (other / "dots").mkdir(parents=True)
            here.mkdir()
            (here / "index.html").write_text("model's")
            (other / "dots" / "index.html").write_text("other's")

            def look(work, path, width, height, at):
                text = Path(work, path).read_text()
                return text.encode(), "drawn"
            for _ in range(8):  # both orders come up
                with mock.patch.object(artexam.sealed, "look", look):
                    row = artexam.pair(here, "dots", d, "unused", other, to)
                self.assertEqual({(to / f"{row['claude']}-{w}-9s.png").read_text() for w in (1280, 390)}, {"other's"})
                self.assertEqual({p.name[0] for p in to.iterdir()}, {"a", "b"})
                self.assertEqual(len(list(to.iterdir())), 12)
            self.assertEqual([p.name for p in here.iterdir()], ["index.html"])


class Best(unittest.TestCase):
    def test_the_late_pictures_are_compared_also_when_one_could_not_be_taken(self):
        def view(page, lost):
            def look(path, width, height, at):
                return None if (width, at) == lost else f"{page} {width} {at:g}".encode(), ""
            return artexam.views(mock.Mock(look=look))
        seen = []

        def ask(messages, seconds, **options):
            seen.append([base64.b64decode(x["image_url"]["url"].split(",")[1]).decode() for x in messages[1]["content"] if x["type"] == "image_url"])
            return dict(reply="BETTER A")
        artexam.best(ask, lambda row: None, "brief", [view("one", (1280, 1.5)), view("two", (390, 9))])
        self.assertEqual(seen[0], ["one 1280 9", "one 390 9", "two 1280 9"])


class Notes(unittest.TestCase):
    def test_the_notes_do_not_draw_the_page_the_brief_asks_for(self):
        for name in ("composition.md", "design-direction.md"):
            text = (artexam.NOTES / name).read_text(encoding="utf-8")
            self.assertIn("iln", text)
            shown = artexam.notes(text, "studio")
            self.assertNotRegex(shown, r"(?i)kiln")
            self.assertGreater(len(shown), len(text) / 2)
            self.assertEqual(artexam.notes(text, "dots"), text)


class Make(unittest.TestCase):
    """A scripted maker writes page 1, 2, 3 and 4; a scripted director sends each back; `better` decides each choice."""
    def made(self, better, fail=None):
        asked, wrote = [], []

        def answer(**kw):
            return dict(dict(reply="", thinking="", input_tokens=1, output_tokens=1), **kw)

        def ask(messages, seconds, temperature=None, seed=None, effort=None, tools=None, think=True):
            system, last = messages[0]["content"], messages[-1]
            if system == artexam.DIRECTOR:
                asked.append(("director", [m["role"] for m in messages]))
                self.assertEqual(sum(x["type"] == "image_url" for x in last["content"]), 4)  # what our server takes in one question
                return answer(reply="The word is missing.\nMARK 4/10")
            if system == artexam.CHOOSE:
                shown = [base64.b64decode(x["image_url"]["url"].split(",")[1]).decode() for x in last["content"] if x["type"] == "image_url"]
                self.assertEqual(len(shown), 4)
                return answer(reply="It is.\nBETTER " + better(int(shown[0]), int(shown[-1])))
            if last["role"] == "tool":
                return answer(reply="DONE")
            if fail == len(wrote):
                raise RuntimeError("the server is gone")
            wrote.append(last["content"])
            return answer(calls=[dict(name="write", arguments=json.dumps(dict(path="index.html", content=str(len(wrote)))))])
        with tempfile.TemporaryDirectory() as d, mock.patch.object(
                artexam.sealed, "look", lambda work, path, *_: (Path(work, path).read_bytes(), "drawn\nfound nothing wrong")):
            row = artexam.make(Path(d), "dots", "Dots that gather into MOTION.", ask)
            page = Path(d, "index.html")
            return row, page.read_text() if page.exists() else None, asked, wrote

    def test_the_page_goes_back_to_its_maker_with_a_fresh_view(self):
        row, page, asked, wrote = self.made(lambda a, b: "A" if a > b else "B")
        self.assertEqual((row["pages"], row["kept"], page, row["ended"]), (4, 4, "4", "done"))
        self.assertEqual(asked, [("director", ["system", "user"])] * 3)  # it never sees the maker's words
        self.assertIn("The word is missing", wrote[1])
        self.assertEqual(row["marks"], ["4"] * 3)

    def test_an_earlier_page_is_kept_only_when_it_wins_in_both_orders(self):
        self.assertEqual(self.made(lambda a, b: "A" if a == 2 or b != 2 and a > b else "B")[1], "2")
        self.assertEqual(self.made(lambda a, b: "A")[1], "4")  # one who always takes the first has no opinion

    def test_a_lost_server_keeps_what_there_is(self):
        row, page, _, _ = self.made(lambda a, b: "B", fail=2)
        self.assertEqual((page, row["pages"]), ("2", 2))
        self.assertIn("the server is gone", row["ended"])
        self.assertIsNone(self.made(lambda a, b: "B", fail=0)[1])

    def test_the_guide_it_is_told_of_is_there(self):
        self.assertIn("composition.md", [x.name for x in artexam.NOTES.glob("*.md")])


if __name__ == "__main__":
    unittest.main()
