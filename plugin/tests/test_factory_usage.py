"""Sampo Factory usage and routing (T-10514): usage rows from machine reports roll up per org, project, provider and
account; routing.failover moves to the next provider when one fails and skips a route at its spend cap."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import machines
from sampo.factory import routing as rt
from sampo.factory import store as st
from sampo.factory import usage as us


def row(rid, project, provider, cost, account=None, tin=10, tout=5, model="m1"):
    r = {"id": rid, "project": project, "provider": provider, "model": model,
         "tokens_in": tin, "tokens_out": tout, "cost_usd": cost, "at": "2026-12-06T10:00:00Z"}
    if account is not None:
        r["account"] = account
    return r


class Usage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-usage-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        us.install(self.store)

    def rollup(self, **kw):
        return {tuple(r[k] for k in kw["by"]): r for r in us.rollup(self.store, **kw)}

    def test_rollup_per_org_project_provider_account(self):
        us.record_report(self.store, "acme", "m1", [
            row("a1", "web", "anthropic", 1.5, account="work"),
            row("a2", "web", "anthropic", 0.5, account="home"),
            row("a3", "api", "openai", 2.0, account="work"),
        ])
        us.record_report(self.store, "zeta", "m1", [row("z1", "web", "anthropic", 9.0, account="work")])

        by = ("org", "project", "provider", "account")
        got = self.rollup(by=by)
        self.assertEqual(got[("acme", "web", "anthropic", "work")]["cost_usd"], 1.5)
        self.assertEqual(got[("acme", "web", "anthropic", "home")]["cost_usd"], 0.5)
        self.assertEqual(got[("acme", "api", "openai", "work")]["cost_usd"], 2.0)
        self.assertEqual(got[("zeta", "web", "anthropic", "work")]["cost_usd"], 9.0)
        self.assertEqual(got[("acme", "web", "anthropic", "work")]["tokens_in"], 10)

        only_acme = us.rollup(self.store, by=("provider",), org="acme")
        self.assertEqual({r["provider"]: r["cost_usd"] for r in only_acme}, {"anthropic": 2.0, "openai": 2.0})

    def test_account_is_optional_and_rolls_up_as_none(self):
        us.record_report(self.store, "acme", "m1", [row("n1", "web", "anthropic", 3.0)])
        us.record_report(self.store, "acme", "m1", [row("n2", "web", "anthropic", 1.0, account="  ")])
        got = self.rollup(by=("provider", "account"))
        self.assertEqual(got[("anthropic", None)]["cost_usd"], 4.0)

    def test_account_is_trimmed_so_spellings_share_a_bucket(self):
        us.record_report(self.store, "acme", "m1", [row("t1", "web", "anthropic", 1.0, account="work")])
        us.record_report(self.store, "acme", "m1", [row("t2", "web", "anthropic", 2.0, account=" work ")])
        got = self.rollup(by=("provider", "account"))
        self.assertEqual(got[("anthropic", "work")]["cost_usd"], 3.0)

    def test_repeated_report_from_same_machine_does_not_double_count(self):
        rows = [row("d1", "web", "anthropic", 1.0, account="work")]
        self.assertEqual(us.record_report(self.store, "acme", "m1", rows), 1)
        self.assertEqual(us.record_report(self.store, "acme", "m1", rows), 0)
        self.assertEqual(us.rollup(self.store, by=("org",))[0]["cost_usd"], 1.0)

    def test_same_row_id_from_two_machines_counts_twice(self):
        us.record_report(self.store, "acme", "m1", [row("1", "web", "anthropic", 5.0)])
        self.assertEqual(us.record_report(self.store, "acme", "m2", [row("1", "web", "anthropic", 7.0)]), 1)
        self.assertEqual(us.rollup(self.store, by=("org",))[0]["cost_usd"], 12.0)

    def test_bad_rows_are_refused_and_nothing_is_written(self):
        bad = [
            [row("b1", "web", "", 1.0)],
            [row("b2", "web", "anthropic", -1.0)],
            [row("b3", "web", "anthropic", float("inf"))],
            [row("b4", "web", "anthropic", float("nan"))],
            [row("b5", "web", "anthropic", 1.0, model=5)],
            [dict(row("b6", "web", "anthropic", 1.0), at=5)],
            [{"id": "b7", "project": "web", "provider": "anthropic"}],
        ]
        for rows in bad:
            with self.assertRaises(us.UsageError):
                us.record_report(self.store, "acme", "m1", rows)
        # a batch with one bad row writes none of its good rows
        with self.assertRaises(us.UsageError):
            us.record_report(self.store, "acme", "m1", [row("ok", "web", "anthropic", 1.0),
                                                        row("bad", "web", "anthropic", float("inf"))])
        self.assertEqual(us.rollup(self.store, by=("org",)), [])

    def test_a_row_too_big_to_sum_is_refused_and_the_rollup_stays_finite(self):
        # two rows at 1e308 summed to inf in SQLite, and the usage route then answered 500 (allow_nan=False): a row's
        # cost is capped so the cost SUM stays finite (the token totals are checked by the next test)
        for bad in (row("big1", "web", "anthropic", 1e308), row("big2", "web", "anthropic", 1e7),
                    row("big3", "web", "anthropic", 1.0, tin=10 ** 13), row("big4", "web", "anthropic", 10 ** 400)):
            with self.subTest(row=bad["id"]), self.assertRaises(us.UsageError):
                us.record_report(self.store, "acme", "m1", [bad])
        self.assertEqual(us.rollup(self.store, by=("org",)), [], "a refused batch writes nothing")
        self.assertEqual(us.record_report(self.store, "acme", "m1", [row("ok1", "web", "anthropic", 1e6, tin=10 ** 12)]), 1)
        for r in us.rollup(self.store, by=("org",)):
            self.assertLess(r["cost_usd"], float("inf"))

    def test_a_group_whose_tokens_pass_2_to_the_63_still_rolls_up(self):
        # the per-row cap does not bound a group: SUM over 64-bit integers raised "integer overflow" past 2**63 and the
        # usage route answered 500 for the org; the rollup's token totals are summed as floats and read back as ints
        with self.store.tx() as db:
            for i in range(3):
                db.execute("INSERT INTO usage_rows (org, machine, id, project, provider, account, model, tokens_in, "
                           "tokens_out, cost_usd, at) VALUES ('acme', 'm1', ?, 'web', 'anthropic', NULL, 'm1', ?, 0, 0, "
                           "'2026-12-06T10:00:00Z')", ("big%d" % i, 2 ** 62))
        got = us.rollup(self.store, by=("org",))
        self.assertEqual(got[0]["tokens_in"], 3 * 2 ** 62)
        self.assertEqual(got[0]["rows"], 3)

    def test_timestamp_must_parse_and_counts_must_fit(self):
        with self.assertRaises(us.UsageError):
            us.record_report(self.store, "acme", "m1", [dict(row("t1", "web", "anthropic", 1.0), at="banana")])
        with self.assertRaises(us.UsageError):
            us.record_report(self.store, "acme", "m1", [row("t2", "web", "anthropic", 1.0, tin=2 ** 63)])
        self.assertEqual(us.record_report(self.store, "acme", "m1",
                                          [dict(row("t3", "web", "anthropic", 1.0), at="2026-12-06T10:00:00Z")]), 1)

    def test_org_is_trimmed_for_rollup_and_audit(self):
        us.record_report(self.store, " acme ", "m1", [row("s1", "web", "anthropic", 2.0)])
        self.assertEqual(us.rollup(self.store, by=("org",), org="acme")[0]["cost_usd"], 2.0)
        self.assertEqual(us.rollup(self.store, by=("org",), org=" acme ")[0]["cost_usd"], 2.0)

    def test_costs_can_request_reported_models_without_changing_the_default_rollup(self):
        machines.Machines(self.store)
        ctx = mock.Mock(store=self.store)
        data = [row("1", "web", "cloud", 2, model="mix"), row("2", "web", "cloud", 0, model="mix"),
                row("3", "web", "cloud", 0, model="", tin=0, tout=19), row("4", "web", "cloud", 1, model="other")]
        us.record_report(self.store, "acme", "m1", data)
        us.record_report(self.store, "acme", "m1", data)
        us.record_report(self.store, "elsewhere", "m1", [row("1", "web", "cloud", 10, model="not shared")])

        def read(value):
            code, body = us._get_usage(ctx, {"org": "acme", "query": {"models": value}}, None)
            self.assertEqual(code, 200)
            return body["usage"]

        with mock.patch.object(us, "SHARED_FROM", 0):
            plain = read("0")
            by_model = read("1")
            self.assertEqual(read("unexpected"), plain)
            self.assertEqual(read("1"), by_model)
        self.assertEqual(len(plain), 1)
        self.assertNotIn("model", plain[0])
        self.assertEqual([(r["model"], r["rows"]) for r in by_model], [(None, 1), ("mix", 2), ("other", 1)])
        self.assertEqual(by_model[0]["tokens_out"], 19)
        self.assertEqual({r["account"] for r in by_model}, {None})
        for key in ("tokens_in", "tokens_out", "cost_usd", "rows"):
            self.assertEqual(sum(r[key] for r in by_model), plain[0][key])

    def test_model_rollup_limits_and_cleans_labels_and_keeps_folded_groups_distinct(self):
        machines.Machines(self.store)
        ctx = mock.Mock(store=self.store)
        us.record_report(self.store, "acme", "m1", [row(str(i), "web", "api", i, model="m" + str(i)) for i in range(4)])
        with self.store.tx() as db:
            db.execute("UPDATE usage_rows SET model = ? WHERE id = '3'", ("one\u202e" + "m" * 90,))
        with mock.patch.object(us, "GROUPS_MAX", 1):
            _, data = us._get_usage(ctx, {"org": "acme", "query": {"models": "1"}}, None)
        items = data["usage"]
        self.assertEqual(len(items), 2)
        rest = next(r for r in items if r.get("groups"))
        self.assertEqual((rest["groups"], rest["rows"], rest["cost_usd"]), (3, 3, 3))
        self.assertEqual(next(r["model"] for r in items if not r.get("groups")), "one" + "m" * (us.NAME_MAX - 3))

    def test_usage_route_is_declared(self):
        machines.Machines(self.store)  # its tables, which every hub has: the answer names the revoked machines too
        routes = us.routes()
        got = [(m, p, s) for (m, p, s, _h) in routes]
        self.assertIn(("GET", "/api/v1/orgs/{org}/usage", "orgs:read"), got)
        handler = [h for (m, p, s, h) in routes if p == "/api/v1/orgs/{org}/usage"][0]

        class Ctx:
            store = self.store

        us.record_report(self.store, "acme", "m1", [row("h1", "web", "anthropic", 4.0, account="work")])
        status, body = handler(Ctx(), {"org": "acme"}, None)
        self.assertEqual(status, 200)
        self.assertEqual(body["usage"][0]["cost_usd"], 4.0)


class Routing(unittest.TestCase):
    A = {"provider": "anthropic", "account": "work", "priority": 1, "cap_usd": 10.0}
    B = {"provider": "openrouter", "account": None, "priority": 2, "cap_usd": None}
    C = {"provider": "ollama", "account": None, "priority": 3, "cap_usd": 5.0}

    def test_choose_orders_by_priority_and_skips_capped(self):
        spend = {("anthropic", "work"): 10.0, ("ollama", None): 1.0}
        got = rt.choose([self.C, self.B, self.A], spend=spend)
        self.assertEqual([r["provider"] for r in got], ["openrouter", "ollama"])

    def test_choose_filters_by_need(self):
        code = dict(self.A, needs=["code"])
        chat = dict(self.B, needs=["chat"])
        got = rt.choose([code, chat], spend={}, need="chat")
        self.assertEqual([r["provider"] for r in got], ["openrouter"])

    def test_failover_moves_to_next_on_failure(self):
        chain = [self.A, self.B, self.C]
        self.assertEqual(rt.failover(chain, self.A, spend={})["provider"], "openrouter")
        self.assertEqual(rt.failover(chain, self.B, spend={})["provider"], "ollama")
        self.assertIsNone(rt.failover(chain, self.C, spend={}))

    def test_failover_respects_spend_cap(self):
        chain = [self.A, dict(self.B, cap_usd=50.0), self.C]
        spend = {("openrouter", None): 50.0}
        self.assertEqual(rt.failover(chain, self.A, spend=spend)["provider"], "ollama")

    def test_capped_route_without_spend_map_is_refused_not_ignored(self):
        # no spend map means the caps cannot be checked: say so rather than route past a cap
        with self.assertRaises(rt.RoutingError):
            rt.choose([self.A, self.B])
        with self.assertRaises(rt.RoutingError):
            rt.failover([self.A, self.B, self.C], self.A)

    def test_failover_never_returns_the_same_login(self):
        same_login_other_needs = dict(self.A, needs=["chat"])
        self.assertIsNone(rt.failover([self.A, same_login_other_needs], self.A, spend={}))

    def test_nan_or_negative_cap_is_refused(self):
        for bad in (float("nan"), -1.0):
            with self.assertRaises(rt.RoutingError):
                rt.choose([dict(self.A, cap_usd=bad)], spend={})

    def test_account_spelling_is_one_login_for_caps_and_failover(self):
        spelled = dict(self.A, account=" work ")
        spend = {("anthropic", "work"): 10.0}
        self.assertEqual(rt.choose([spelled, self.B], spend=spend, need=None)[0]["provider"], "openrouter")
        self.assertIsNone(rt.failover([self.A, dict(self.A, account=" work ", needs=["chat"])], self.A, spend={}))

    def test_missing_priority_sorts_last(self):
        no_priority = {"provider": "local", "account": None}
        got = rt.choose([no_priority, self.B], spend={})
        self.assertEqual([r["provider"] for r in got], ["openrouter", "local"])

    def test_cap_is_per_login_so_a_sibling_route_cannot_route_past_it(self):
        # a second route on the capped login, with no cap of its own, must stay out too
        sibling = dict(self.A, needs=["chat"], cap_usd=None)
        spend = {("anthropic", "work"): 10.0}
        self.assertEqual(rt.choose([self.A, sibling], spend=spend), [])
        # the login's cap is read from the routes given: the capped route is in the list (choose takes the whole table),
        # so the sibling is out and the other login is what remains
        self.assertEqual(rt.choose([self.A, sibling, self.B], spend=spend)[0]["provider"], "openrouter")

    def test_chain_from_choose_keeps_the_login_cap_when_the_capped_route_is_not_in_it(self):
        # choose can drop the capped route (it serves other work): the chain still holds its login to the cap
        capped = dict(self.A, needs=["code"])
        sibling = dict(self.A, needs=["chat"], cap_usd=None, priority=3)
        chain = rt.choose([capped, sibling, self.B], spend={}, need="chat")
        self.assertEqual([r["provider"] for r in chain], ["openrouter", "anthropic"])
        spend = {("anthropic", "work"): 10.0}  # spent after the chain was built
        self.assertIsNone(rt.failover(chain, self.B, spend=spend))
        with self.assertRaises(rt.RoutingError):
            rt.failover(chain, self.B)
        self.assertIsNone(sibling["cap_usd"])  # the caller's table is not rewritten

    def test_malformed_route_fields_are_refused(self):
        # account 5 would never match the stored spend key "5", so its cap would fail open
        for bad in ({"account": 5}, {"account": 0}, {"provider": 7}, {"provider": None}, {"needs": "code"}):
            with self.assertRaises(rt.RoutingError, msg=bad):
                rt.choose([dict(self.A, **bad)], spend={})
            with self.assertRaises(rt.RoutingError, msg=bad):
                rt.failover([dict(self.A, **bad)], self.B, spend={})

    def test_routes_given_as_an_iterator_are_all_chosen_among(self):
        self.assertEqual(len(rt.choose(iter([self.A, self.B]), spend={})), 2)

    def test_provider_spelling_is_one_login_for_spend(self):
        # rows stored as 'Anthropic' or with a zero-width space count against the same login
        for stored in ("Anthropic", "anthropic​", " ANTHROPIC "):
            spend = {(stored, "work"): 10.0}
            self.assertEqual(rt.choose([self.A, self.B], spend=spend)[0]["provider"], "openrouter", stored)


if __name__ == "__main__":
    unittest.main()
