"""T-6615 batch: the members that have a check here. T-3159: `sampo worklog` is the running log of what Sampo did, read
back from the project ledger, so the user can see in the morning what was done and when."""
import json
import os

from helpers import ForemanTestCase


class WorkLogT3159(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_t3159_worklog_lists_what_was_done_since_a_time(self):
        self.fm("log", "t3159-marker", '{"n": 1}')
        out = self.fm("worklog", "--since", "2000-01-01T00:00:00Z").stdout
        self.assertIn("t3159-marker", out)
        later = self.fm("worklog", "--since", "2999-01-01T00:00:00Z").stdout
        self.assertNotIn("t3159-marker", later)

    def test_t3159_worklog_json_is_one_record_per_event_in_time_order(self):
        self.fm("log", "t3159-json-a")
        self.fm("log", "t3159-json-b")
        rows = json.loads(self.fm("worklog", "--since", "2000-01-01T00:00:00Z", "--json").stdout)["events"]
        names = [r["event"] for r in rows if r.get("event") == "log"]
        self.assertGreaterEqual(len(names), 2)
        ts = [r["ts"] for r in rows]
        self.assertEqual(ts, sorted(ts))
        self.assertTrue(all({"ts", "event", "task", "summary"} <= set(r) for r in rows))

    def test_t6615_worklog_text_keeps_each_record_on_one_line(self):
        self.fm("log", "t6615-esc\nforged\x1b[31m")
        out = self.fm("worklog", "--since", "2000-01-01T00:00:00Z").stdout
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\nforged", out)
        self.assertEqual(sum("t6615-esc" in line for line in out.splitlines()), 1)

    def test_t6615_worklog_since_with_an_offset_is_reported_in_utc(self):
        since = json.loads(self.fm("worklog", "--since", "2999-01-01T01:00:00+01:00", "--json").stdout)["since"]
        self.assertEqual(since, "2999-01-01T00:00:00Z")

    def test_t6615_unparseable_since_is_refused_naming_the_value(self):
        r = self.fm("worklog", "--since", "last tuesday", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("last tuesday", r.stderr + r.stdout)

    def test_t6615_lone_surrogate_in_ledger_data_prints_in_text_and_json(self):
        self.fm("log", "t6615-surrogate", '{"note": "\\ud800 lone"}')
        text = self.fm("worklog", "--since", "2000-01-01T00:00:00Z").stdout
        self.assertIn("t6615-surrogate", text)
        rows = json.loads(self.fm("worklog", "--since", "2000-01-01T00:00:00Z", "--json").stdout)["events"]
        self.assertTrue(any("t6615-surrogate" in r["summary"] for r in rows))


class RunePageKalevalaT3458(ForemanTestCase):
    """T-3458: the page that was Rune's is named Kalevala (title, eyebrow, the site's nav), so the site reads as the
    rename did: Foreman to Sampo, Rune to Kalevala."""
    ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")

    def read(self, *parts):
        with open(os.path.join(self.ROOT, *parts), encoding="utf-8") as f:
            return f.read()

    def test_t3458_genesis_page_title_and_eyebrow_say_kalevala(self):
        page = self.read("site", "genesis", "index.html")
        self.assertIn("<title>Kalevala · Sampo</title>", page)
        self.assertIn("Sampo · Kalevala · ", page)
        self.assertNotIn("<title>Rune · Sampo</title>", page)

    def test_t3458_site_nav_links_the_page_as_kalevala(self):
        build = self.read("site", "build.py")
        self.assertIn('("Kalevala", "genesis/index.html")', build)
        self.assertNotIn('("Rune", "genesis/index.html")', build)

    def test_t3458_the_moonshot_link_and_the_towers_title_say_kalevala(self):
        self.assertIn("All of them in Kalevala&#x27;s sky", self.read("site", "build.py"))
        page = self.read("site", "genesis", "index.html")
        self.assertIn("The tower of Kalevala:", page)
        self.assertNotIn("The tower of Rune", page)

    def test_t6615_landing_section_says_kalevala(self):
        page = self.read("site", "index.html")
        self.assertIn("Kalevala forges the next Sampo.", page)
        self.assertNotIn("Rune forges", page)
        self.assertNotIn("Rune and Louhi", page)
        self.assertIn("so the prompt tower is Kalevala.", page)
        self.assertNotIn("so the prompt tower is Rune.", page)
