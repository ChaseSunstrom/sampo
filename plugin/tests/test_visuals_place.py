"""T-5278. Fixture-only placement of the snippets produced by readme.picture."""
import os
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, readme, visuals

PRODUCT = readme.picture(None, "docs/assets/screens/cart.png", "Cart at checkout")
ARCH = readme.picture("docs/assets/diagrams/arch-dark.svg", "docs/assets/diagrams/arch-light.svg", "Services")
START, END = visuals.START, visuals.END


class Placement(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.path = Path(self.repo, "README.md")

    def test_product_first_actual_snippets_keep_every_other_byte_and_second_run_is_idle(self):
        left = b"\xef\xbb\xbf# Pixelmart  \r\n\r\n" + START.encode() + b"\r\n"
        right = END.encode() + b"\r\n\r\nOld notes.  \r\nNo final newline."
        self.path.write_bytes(left + b"old pictures\r\n" + right)
        self.assertTrue(visuals.place(self.path, [ARCH, PRODUCT]))
        expected = left + b"\r\n" + PRODUCT.encode() + b"\r\n\r\n" + ARCH.encode().replace(b"\n", b"\r\n") + b"\r\n\r\n" + right
        self.assertEqual(self.path.read_bytes(), expected)
        with mock.patch.object(c, "write_atomic", side_effect=AssertionError):
            self.assertFalse(visuals.place(self.path, [ARCH, PRODUCT]))

    def test_insert_after_first_heading_outside_fences_and_keep_handwritten_sections(self):
        for heading in ("# Shop", "Shop\n====", "### Shop"):
            left = "~~~~md\n# Example\n~~~\n## Still code\n~~~~\n\n" + heading + "\n"
            self.path.write_text(left + "Buy online.\n")
            items = [dict(kind="diagram", snippet="Diagram"), dict(kind="shot", snippet="Product")]
            self.assertTrue(visuals.place(self.path, items))
            self.assertEqual(self.path.read_text(), left + f"\n{START}\n\nProduct\n\nDiagram\n\n{END}\n\nBuy online.\n")
            self.assertFalse(visuals.place(self.path, items))

    def test_front_matter_is_not_a_setext_heading(self):
        left = "---\ntitle: Shop\n---\n\n# Shop\n"
        self.path.write_text(left + "Description.\n")
        self.assertTrue(visuals.place(self.path, PRODUCT))
        self.assertTrue(self.path.read_text().startswith(left + "\n" + START))
        self.assertFalse(visuals.place(self.path, [PRODUCT]))

    def test_refuse_broken_duplicate_and_fenced_blocks(self):
        for text, why in [(START, "pair"), (END, "pair"), (END + "\n" + START, "pair"),
                          (f"{START}\n{END}\n{START}\n{END}", "pair"),
                          (f"```md\n{START}\n```\n{END}", "fence"), (f"  ~~~\n{START}\n{END}\n  ~~~", "fence")]:
            self.path.write_text(text)
            with self.assertRaisesRegex(ValueError, why):
                visuals.place(self.path, [PRODUCT])
            self.assertEqual(self.path.read_text(), text)

    def test_no_partial_update_for_private_text_or_redirect(self):
        self.path.write_text("# Shop\n")
        for value in (START, "```", "file:///home/alice/secret"):
            with self.assertRaises(ValueError):
                visuals.place(self.path, [ARCH, value])
        link = self.path.with_name("alias.md")
        os.symlink(self.path, link)
        with self.assertRaises(OSError):
            visuals.place(link, [PRODUCT])
        self.assertEqual(self.path.read_text(), "# Shop\n")
