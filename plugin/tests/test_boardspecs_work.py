"""T-4328. Tree lanes preserve actual child states and current waves."""
from helpers import SampoTestCase
from test_boardspecs_jobs import pictures


class Trees(SampoTestCase):
    def test_actual_marks_each_tier(self):
        states = ["done", "dropped", "open", "active", "blocked"]
        rows = [dict(id=f"T-{i}", tier=tier, done=2, total=5, wave=i,
                     children=[dict(status=x) for x in states])
                for i, tier in enumerate(("XL", "HUGE", "GIANT"), 1)]
        for _, text, root in pictures(dict(board=dict(bigs=rows)), "bigs", "lanes"):
            for i, r in enumerate(rows, 1):
                self.assertIn(f"{r['tier']} T-{i} 2/5 wave {i}", text)
            self.assertEqual([e.get("data-child") for e in root.findall(".//*[@data-child]")], states * 3)

    def test_the_newest_open_tree_survives_the_cap_across_projects(self):  # T-5166: project order is not recency
        old = [dict(id=f"T-{i}", tier="XL", project="first", children=[dict(status="open")], done=0, total=1, wave=1)
               for i in range(1, 13)]
        new = [dict(id="T-99", tier="XL", project="second", children=[dict(status="open")], done=0, total=1, wave=1)]
        for _, text, root in pictures(dict(board=dict(bigs=old + new, bigs_more=0)), "bigs", "lanes"):
            self.assertIn("T-99 0/1 wave 1", text)

    def test_a_small_projects_newest_tree_is_not_hidden_by_a_large_projects_ids(self):  # T-5166: each project counts its own ids
        def tree(n, project, day):
            return dict(id=f"T-{n}", tier="XL", project=project, children=[dict(status="open")], done=0, total=1, wave=1,
                        created=f"2026-12-{day:02}T08:00:00Z")
        large = [tree(14000 + i, "large", i) for i in range(1, 13)]
        small = [tree(50, "small", 20)]
        undated = [dict(tree(1, "other", 1), id="broken", created=None)]  # neither an id nor a date: never first
        for _, text, root in pictures(dict(board=dict(bigs=undated + large + small, bigs_more=0)), "bigs", "lanes"):
            self.assertIn("T-50 0/1 wave 1", text)
            self.assertNotIn("T-14001 ", text)
            self.assertNotIn("broken", text)

    def test_open_first_across_projects_and_bounded(self):
        rows = [dict(id="closed", status="done", project="first")] * 10
        rows += [dict(id=f"T-{i}", tier="XL", project="second", children=[dict(status="open")] * 42,
                      done=0, total=42, wave=1) for i in range(13)]
        for entry, text, root in pictures(dict(board=dict(bigs=rows, bigs_more=3)), "bigs", "lanes"):
            self.assertNotIn("closed", text)
            self.assertIn("T-11 0/42 wave 1 +2", text)
            self.assertEqual(len(root.findall(".//*[@data-child]")), 12 * 40)
            self.assertEqual(entry["foot"], "14 more")

    def test_unsplit_never_invents_children(self):
        for _, text, root in pictures(dict(board=dict(bigs=[dict(id="T-1", children=[], total=0)])), "bigs", "lanes"):
            self.assertIn("T-1 0/0", text)
            self.assertFalse(root.findall(".//*[@data-child]"))
