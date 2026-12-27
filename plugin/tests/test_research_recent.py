"""T-12166: fm research ask --days N searches for posts from the last N days: Hacker News and Reddit with no key, YouTube
and X when their key is in secrets.env. The window is enforced in code on each post's own creation time, each post is a
claim with its permalink, and a source that fails is named, never silent. A source with no key is named as not searched."""
import calendar
import inspect
import json
import os
import shutil
import tempfile
import time
import unittest
import urllib.parse
import urllib.request
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401  puts plugin/lib on the path, as every module run.py starts alone needs
from sampo import budget
from sampo import cli
from sampo import core as c
from sampo import research as r

RESEARCH = "- CLAIM: How fast is A measured | SOURCE: https://example.com/a | QUOTE: \"it runs fast\" | TIER: primary | DATE: 2026-01-02\n"
NO_KEYS = dict(return_value="")  # models.secret: no key anywhere, so YouTube and X are skipped


def _hn(*hits):
    return json.dumps({"hits": list(hits)})


def _empty(url):  # an empty answer for the source a URL names: no posts, no failure
    if "reddit" in url:
        return json.dumps({"data": {"children": []}}), None
    return _hn(), None


def _iso(epoch, fraction=False):
    return time.strftime("%Y-%m-%dT%H:%M:%S" + (".000" if fraction else "") + "Z", time.gmtime(epoch))


class AskWiring(unittest.TestCase):
    """_ask with the model runs and the community search stubbed: the note gets the community section, the failures
    are named, the skipped sources are named as not searched, and a community post under --quorum carries no model tag."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        os.makedirs(os.path.join(self.dir, "research"))
        self.p = SimpleNamespace(dir=self.dir, slug="recent-test")
        self.post = r.Claim("Fresh HN post title here", "https://news.ycombinator.com/item?id=1",
                            "Fresh HN post title here", "community", "2026-12-10")
        patches = {
            "run": mock.patch.object(r, "_run", side_effect=lambda jobs, timeout, *, project: [(RESEARCH, None) for _ in jobs]),
            "child": mock.patch.object(r, "_child", return_value=[]),
            "community": mock.patch.object(r, "community_recent", return_value=(
                [self.post], [("Reddit", "HTTP 403")], [("X", "not searched, no X_BEARER_TOKEN in secrets.env")])),
            "budget": mock.patch.object(budget, "check"),
            "log": mock.patch.object(c, "log_event"),
            "views": mock.patch.object(c, "regen_views"),
            "recall": mock.patch("sampo.recall.recall", return_value=[]),
            "session": mock.patch("sampo.cli.session", return_value=None),
        }
        self.mocks = {k: v.start() for k, v in patches.items()}
        for v in patches.values():
            self.addCleanup(v.stop)

    def args(self, **over):
        base = dict(days=7, sub=["How fast is A?"], fanout=3, quorum=None, model="sonnet", timeout=5, no_verify=True,
                    name="wiring", task=None, json=False)
        base.update(over)
        return SimpleNamespace(**base)

    def note(self, res):
        with open(res["path"], encoding="utf-8") as f:
            return f.read()

    def test_the_note_names_the_posts_the_failed_source_and_the_skipped_one(self):
        res, _, _ = r._ask(self.p, self.args(), "How fast?")
        note = self.note(res)
        self.assertIn("## Community posts, last 7 day(s)", note)
        self.assertIn("Fresh HN post title here", note)
        self.assertIn("(Reddit failed: HTTP 403)", note)
        self.assertIn("(X: not searched, no X_BEARER_TOKEN in secrets.env)", note)
        self.assertEqual(res["failed"], ["Reddit: HTTP 403"], "an unsearched source is named in the note, not a failure")

    def test_a_post_under_quorum_is_no_models_answer(self):
        res, _, _ = r._ask(self.p, self.args(quorum="other-model"), "How fast?")
        note = self.note(res)
        self.assertEqual([call.kwargs["project"] for call in self.mocks["run"].call_args_list],
                         [self.p.slug, self.p.slug])
        self.assertNotIn("None gave no answer", note)
        self.assertNotIn("gave no answer", note.split("## Community posts")[1].split("(Reddit failed")[0])

    def test_without_days_no_community_search_runs(self):
        res, _, _ = r._ask(self.p, self.args(days=None), "How fast?")
        self.mocks["community"].assert_not_called()
        self.assertNotIn("Community posts", self.note(res))

    def test_days_outside_one_to_the_maximum_is_refused_before_any_search(self):
        for days in (0, r.MAX_DAYS + 1, 10 ** 300):  # the last one is a number too big to take a float
            args = SimpleNamespace(days=days, question="x", sub=None, fanout=3, quorum=None, model="sonnet", timeout=1,
                                   no_verify=True, name=None, task=None, json=False)
            with self.assertRaises(cli.UsageError):
                r._ask(None, args, "x")


    def test_a_file_of_questions_refuses_a_bad_days_before_its_first_question(self):
        args = SimpleNamespace(file="qs.txt", days=0, name=None, sub=None, question=None, json=False, timeout=1,
                               fanout=3, quorum=None, model="sonnet", no_verify=True, task=None)
        with mock.patch("sampo.cli.resolve", return_value=self.p), mock.patch.object(c, "refuse_if_paused"):
            with self.assertRaises(cli.UsageError):
                r.cmd_ask(args)
        self.mocks["run"].assert_not_called()


class RecentWindow(unittest.TestCase):
    def setUp(self):
        keys = mock.patch("sampo.models.secret", **NO_KEYS)
        keys.start()
        self.addCleanup(keys.stop)

    def test_community_recent_takes_days(self):
        self.assertIn("days", inspect.signature(r.community_recent).parameters)
        seen = []

        def fetch(url, headers=None):
            seen.append(url)
            return _empty(url)

        now = time.time()
        r.community_recent("q", 1, fetch=fetch)
        cutoff = int(next(u for u in seen if "algolia" in u).split("created_at_i%3E")[1].split("&")[0])
        self.assertAlmostEqual(cutoff, now - 86400, delta=5, msg="a 1-day window asks the server for the last day")

    def test_a_post_older_than_the_window_is_dropped_in_code(self):
        now = time.time()
        self.assertFalse(r.in_window(int(now) - 90 * 86400, 7, now))
        self.assertTrue(r.in_window(int(now), 7, now))
        self.assertTrue(r.in_window(int(now) - 6 * 86400, 7, now))
        old = int(now) - 90 * 86400
        fetch = lambda url, headers=None: (_hn({"title": "An old HN post title", "objectID": "5", "created_at_i": old}),
                                           None) if "algolia" in url else (None, "HTTP 429")
        claims, _, _ = r.community_recent("q", 7, fetch=fetch)
        self.assertEqual(claims, [], "the server's cutoff is not trusted: the code drops a post older than the window")

    def test_the_window_allows_an_hour_of_clock_skew_ahead_and_no_more(self):
        now = time.time()
        self.assertTrue(r.in_window(int(now) + 1800, 7, now))
        self.assertFalse(r.in_window(int(now) + 7200, 7, now))

    def test_community_recent_keeps_only_in_window_posts_and_names_failures(self):
        now = time.time()
        fresh, old = int(now) - 3600, int(now) - 90 * 86400
        seen = []

        def fetch(url, headers=None):
            seen.append(url)
            if "algolia" in url:
                return _hn({"title": "Fresh HN post title here", "objectID": "1", "created_at_i": fresh},
                           {"title": "Old HN post title here", "objectID": "2", "created_at_i": old}), None
            return None, "HTTP 429"

        claims, failures, skipped = r.community_recent("claude plugins", 7, fetch=fetch)
        self.assertEqual([x.text for x in claims], ["Fresh HN post title here"])
        self.assertEqual(claims[0].url, "https://news.ycombinator.com/item?id=1")
        self.assertEqual(claims[0].quote, "Fresh HN post title here", "the quote is the title, checked on the page")
        self.assertEqual(claims[0].tier, "community")
        self.assertEqual(failures, [("Reddit", "HTTP 429")])
        self.assertEqual(skipped, [("YouTube", "not searched, no YOUTUBE_API_KEY in secrets.env"),
                                   ("X", "not searched, no X_BEARER_TOKEN in secrets.env")])
        hn = next(u for u in seen if "algolia" in u)
        self.assertIn("created_at_i%3E", hn, "the server-side cutoff is sent too")
        self.assertTrue(all(u.startswith("https://") for u in seen))

    def test_youtube_and_x_are_searched_with_their_keys_in_headers_not_the_url(self):
        now = time.time()
        keys = {"YOUTUBE_API_KEY": "yt-test-key", "X_BEARER_TOKEN": "x-test-token"}  # pragma: allowlist secret
        yt = json.dumps({"items": [{"id": {"videoId": "abc123"}, "snippet": {
            "title": "A YouTube video about plugins", "publishedAt": _iso(int(now) - 60)}}]})
        x = json.dumps({"data": [{"id": "1234", "text": "A tweet about plugins", "created_at": _iso(int(now) - 60, True)}]})
        seen = []

        def fetch(url, headers=None):
            seen.append((url, headers))
            if "googleapis" in url:
                return yt, None
            if "api.x.com" in url:
                return x, None
            return _empty(url)

        with mock.patch("sampo.models.secret", side_effect=lambda k: keys.get(k, "")):
            claims, failures, skipped = r.community_recent("plugins", 7, fetch=fetch)
        self.assertEqual(failures, [])
        self.assertEqual(skipped, [])
        self.assertEqual(sorted((x.text, x.url) for x in claims), [
            ("A YouTube video about plugins", "https://www.youtube.com/watch?v=abc123"),
            ("A tweet about plugins", "https://x.com/i/web/status/1234")])
        yt_url, yt_headers = next((u, h) for u, h in seen if "googleapis" in u)
        x_url, x_headers = next((u, h) for u, h in seen if "api.x.com" in u)
        self.assertEqual(yt_headers, {"X-Goog-Api-Key": "yt-test-key"})  # pragma: allowlist secret
        self.assertEqual(x_headers, {"Authorization": "Bearer x-test-token"})
        self.assertNotIn("yt-test-key", yt_url)
        self.assertNotIn("x-test-token", x_url)
        self.assertIn("publishedAfter=", yt_url)
        self.assertIn("start_time=", x_url)

    def test_x_reaches_seven_days_back_and_the_note_says_so_for_a_longer_window(self):
        seen = []

        def fetch(url, headers=None):
            seen.append((url, headers))
            return (json.dumps({"meta": {"result_count": 0}}), None) if "api.x.com" in url else _empty(url)

        with mock.patch("sampo.models.secret", side_effect=lambda k: "k" if k == "X_BEARER_TOKEN" else ""):
            now = time.time()
            _, failures, skipped = r.community_recent("q", 30, fetch=fetch)
        x_url = next(u for u, _ in seen if "api.x.com" in u)
        start = urllib.parse.parse_qs(urllib.parse.urlsplit(x_url).query)["start_time"][0]
        self.assertAlmostEqual(calendar.timegm(time.strptime(start, "%Y-%m-%dT%H:%M:%SZ")), now - 7 * 86400 + 60, delta=10,
                               msg="X is asked for a minute inside its 7-day limit")
        self.assertEqual(failures, [])
        self.assertIn(("X", "searched the last 7 days only: X's recent search reaches no further"), skipped)

    def test_a_redirect_to_another_host_does_not_carry_the_api_keys(self):
        req = urllib.request.Request("https://www.googleapis.com/youtube/v3/search?q=x", headers={
            "X-Goog-Api-Key": "yt-test-key", "Authorization": "Bearer x-test-token", "User-Agent": "test"})  # pragma: allowlist secret
        with mock.patch.object(r, "public_https", return_value=True):
            same = r._Redirect().redirect_request(req, None, 302, "Found", {}, "https://www.googleapis.com/v4/search")
            other = r._Redirect().redirect_request(req, None, 302, "Found", {}, "https://elsewhere.example/search")
        self.assertTrue({"x-goog-api-key", "authorization"} <= {k.lower() for k in same.headers},
                        "a redirect within the same host keeps its credentials")
        self.assertFalse({"x-goog-api-key", "authorization"} & {k.lower() for k in other.headers},
                         "a redirect to another host carries no credentials")

    def test_x_with_no_matches_is_not_a_failure(self):
        with mock.patch("sampo.models.secret", side_effect=lambda k: "k" if k == "X_BEARER_TOKEN" else ""):
            claims, failures, _ = r.community_recent("nothing", 7, fetch=lambda url, headers=None: (
                (json.dumps({"meta": {"result_count": 0}}), None) if "api.x.com" in url else _empty(url)))
        self.assertEqual(claims, [])
        self.assertEqual(failures, [])

    def test_a_post_title_is_never_verified_against_itself(self):
        now = time.time()
        fetch = lambda url, headers=None: (_hn({"title": "A false claim about the thing", "objectID": "9",
                                                "created_at_i": int(now) - 60}), None) if "algolia" in url \
            else (None, "HTTP 429")
        claims, _, _ = r.community_recent("thing", 7, fetch=fetch)
        self.assertEqual(claims[0].kind, "community")
        page = lambda url: ("A false claim about the thing is on this page", None)
        r.verify(claims, fetch=page)
        self.assertEqual(claims[0].status, "unchecked", "a post's title is its author's claim, never a checked quote")

    def test_reddit_posts_parse_and_bad_json_is_a_named_failure(self):
        now = time.time()
        reddit = json.dumps({"data": {"children": [{"data": {
            "title": "A reddit thread about plugins", "permalink": "/r/x/comments/1/a/", "created_utc": int(now) - 60}}]}})

        def fetch(url, headers=None):
            if "reddit" in url:
                return reddit, None
            return "<html>not json</html>", None

        claims, failures, _ = r.community_recent("plugins", 7, fetch=fetch)
        self.assertEqual(claims[0].url, "https://www.reddit.com/r/x/comments/1/a/")
        self.assertEqual(claims[0].date, time.strftime("%Y-%m-%d", time.gmtime(int(now) - 60)))
        self.assertEqual(failures, [("Hacker News", "not the JSON it should be (JSONDecodeError)")])

    def test_json_nested_past_the_recursion_limit_is_a_named_failure_not_a_crash(self):
        fetch = lambda url, headers=None: ("[" * 5_000_000, None) if "algolia" in url else _empty(url)
        _, failures, _ = r.community_recent("q", 7, fetch=fetch)
        self.assertEqual(failures, [("Hacker News", "not the JSON it should be (RecursionError)")])

    def test_the_days_flag_defaults_to_none_so_plain_asks_are_unchanged(self):
        parser = cli.build_parser()
        args = parser.parse_args(["research", "ask", "q"])
        self.assertIsNone(args.days)
        self.assertEqual(parser.parse_args(["research", "ask", "q", "--days", "7"]).days, 7)


if __name__ == "__main__":
    unittest.main()
