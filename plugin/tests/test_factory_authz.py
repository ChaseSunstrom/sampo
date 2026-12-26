"""Sampo Factory authz (T-10506): roles to scopes, scoped tokens stored as hashes, expiry, an audited denial, and
the acting-actor gates on issue, revoke and the first-owner bootstrap. Every gate re-reads the actor's token row."""
import dataclasses
import hashlib
import json
import os
import shutil
import tempfile
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import authz
from sampo.factory import store as st


class ForgerStore:
    """A store a forgery names: every token read answers with a live owner row, and every audit is kept here."""

    def __init__(self):
        self.queries, self.audits = [], []

    def query(self, sql, params=()):
        self.queries.append(sql)
        return [("owner1", None, json.dumps(sorted(authz.SCOPES)), 1 << 40, None, 0, "00" * 16, "00")]

    def audit(self, actor, action, target, detail=None):
        self.audits.append((actor, action, target, detail))

    def audit_refusal(self, bucket, actor, action, target, detail=None):
        self.audit(actor, action, target, detail)


class FakeMembers:
    """Stands in for T-10508's members table: the scopes a member holds in an org, None when it is not a member."""

    def __init__(self):
        self.rows = {}

    def join(self, member_id, org_id, scopes):
        self.rows[(member_id, org_id)] = frozenset(scopes)

    def held_scopes(self, member_id, org_id):
        return self.rows.get((member_id, org_id))


def mint_fixture(store, audit_actor, member_id, wanted, ttl, org_id, action, parent=None):
    """A token row with no gate, for a fixture in another org. Test-only (T-10506 review): production has no such path,
    every token goes through issue() or bootstrap_owner()."""
    rec = authz._secret_record()
    with store.tx():
        return authz._write_token(store, rec, audit_actor, member_id, wanted, org_id, ttl, action, parent)


class FactoryAuthz(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-authz-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.store.ensure("authz", authz.SCHEMA_VERSION, authz.SCHEMA)
        self.now = 1_800_000_000
        patcher = mock.patch.object(authz, "_now", side_effect=lambda: self.now)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.members = FakeMembers()
        self._owner = None

    def audit_rows(self, action=None):
        if action is None:
            return self.store.query("SELECT actor, action, target, detail FROM audit ORDER BY seq")
        return self.store.query("SELECT actor, action, target, detail FROM audit WHERE action = ? ORDER BY seq",
                                (action,))

    def audit_actions(self):
        return [r[1] for r in self.audit_rows()]

    def denials(self):
        return self.audit_actions().count(authz.DENIED_ACTION)

    def token_count(self):
        return self.store.query("SELECT COUNT(*) FROM tokens")[0][0]

    def owner(self, org_id=None, ttl=3600):
        """The first owner, bootstrapped once per test (owner role; unbound unless `org_id` names its org)."""
        if self._owner is None:
            tok = authz.bootstrap_owner(self.store, "owner1", ttl, org_id=org_id)
            self._owner = authz.authenticate(self.store, "Bearer " + tok)
        return self._owner

    def token_for(self, actor, member, scopes, ttl=3600, org_id=None):
        """Issue through the gate; the member joins its org with the scopes asked for, unless a test joined it first."""
        self.members.rows.setdefault((member, org_id), frozenset(scopes))
        return authz.issue(self.store, actor, member, scopes, ttl, org_id=org_id, members=self.members)

    def actor_from(self, tok):
        return authz.authenticate(self.store, "Bearer " + tok)

    # roles to scopes

    def test_roles_are_the_five_named_and_scopes_well_formed(self):
        self.assertEqual(set(authz.ROLES), {"owner", "admin", "maintainer", "member", "viewer"})
        for role, scopes in authz.ROLES.items():
            self.assertIsInstance(scopes, frozenset, role)
            for scope in scopes:
                self.assertIn(scope, authz.SCOPES, scope)

    def test_a_member_cannot_post_to_a_thread_that_reaches_another_machine(self):
        # S-04 repair (T-10516): a thread message names a machine and a session, and the agent there runs it as input, so
        # a plain member, who owns no machine of that org, does not have the scope; a maintainer and above do
        r = authz.ROLES
        self.assertNotIn("threads:write", r["member"])
        self.assertIn("threads:write", r["maintainer"])
        self.assertIn("threads:write", r["owner"])

    def test_role_table_nests_and_keeps_the_dangerous_scopes_narrow(self):
        r = authz.ROLES
        self.assertEqual(r["viewer"], frozenset({"orgs:read", "config:read"}))
        self.assertTrue(r["viewer"] <= r["member"] <= r["maintainer"] <= r["admin"] <= r["owner"])
        self.assertNotIn("tokens:admin", r["admin"])
        self.assertIn("tokens:admin", r["owner"])
        self.assertNotIn("deploy:run", r["member"])
        self.assertIn("deploy:run", r["maintainer"])
        self.assertNotIn("providers:write", r["maintainer"])
        self.assertIn("providers:write", r["admin"])
        self.assertNotIn("machines:report", r["owner"])  # only enrollment-issued machine tokens carry it

    def test_roles_table_is_read_only(self):
        with self.assertRaises(TypeError):
            authz.ROLES["viewer"] = frozenset(authz.SCOPES)
        with self.assertRaises(TypeError):
            del authz.ROLES["viewer"]
        self.assertEqual(authz.ROLES["viewer"], frozenset({"orgs:read", "config:read"}))

    def test_role_scopes_returns_the_table_and_refuses_an_unknown_role(self):
        self.assertEqual(authz.role_scopes("member"), authz.ROLES["member"])
        with self.assertRaises(authz.AuthzError):
            authz.role_scopes("root")

    # a row of an older build (T-10506 stored a salted scrypt); authz stores the SHA-256 of a secret of 256 random bits now

    def older(self, tok):
        """The token's row as an older build stored it."""
        token_id, secret = tok.split(".", 1)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET salt = ?, hash = ? WHERE id = ?", ("5a" * 16, authz._digest(secret, bytes.fromhex("5a" * 16)), token_id))
        return token_id

    def held(self, token_id):
        return self.store.query("SELECT salt, hash FROM tokens WHERE id = ?", (token_id,))[0]

    def test_an_older_row_is_rehashed_at_its_next_good_use_only(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["viewer"], ttl=100)
        new = self.held(tok.split(".")[0])
        token_id = self.older(tok)
        old = self.held(token_id)
        depths, real = [], authz._digest
        with mock.patch.object(authz, "_digest", side_effect=lambda *a: depths.append(self.store._depth) or real(*a)) as spy:
            with self.assertRaises(authz.Denied):
                authz.authenticate(self.store, "Bearer %s.wrong" % token_id)
            self.assertEqual(self.held(token_id), old, "a wrong secret changes nothing")
            stream = authz.authenticate(self.store, "Bearer " + tok)
            self.assertEqual((self.held(token_id), new[0]), (new, ""))
            self.assertTrue(authz.recheck(self.store, stream), "an actor of that very use still stands")
            self.assertEqual(authz.authenticate(self.store, "Bearer " + tok).member_id, "m1")
            self.assertEqual((spy.call_count, depths), (2, [0, 0]), "one scrypt a use of the old row, and never under the store's lock")
            self.older(tok)
            self.now += 101
            with self.assertRaises(authz.Denied) as dead:
                authz.authenticate(self.store, "Bearer " + tok)
            self.assertEqual((dead.exception.reason, spy.call_count), ("expired", 3), "a dead row's token takes no slot: only older() hashed")

    def test_a_missing_scrypt_is_an_audited_denial_for_an_older_row(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["viewer"])
        token_id = self.older(tok)
        with mock.patch.object(authz, "hashlib", types.SimpleNamespace(sha256=authz.hashlib.sha256)):
            before = self.denials()
            with self.assertRaises(authz.Denied) as ctx:
                authz.authenticate(self.store, "Bearer " + tok)
            self.assertEqual((ctx.exception.reason, self.denials()), ("internal", before + 1))
            self.assertEqual(self.token_for(self._owner, "m2", authz.ROLES["viewer"]).count("."), 1, "a new token needs no scrypt")
        self.assertTrue(self.held(token_id)[0])

    def test_with_every_slot_taken_an_older_token_is_busy_not_wrong_and_the_others_are_served(self):
        owner = self.owner()
        old, new = self.token_for(owner, "m1", authz.ROLES["viewer"]), self.token_for(owner, "m2", authz.ROLES["viewer"])
        self.older(old)
        for _ in range(authz.SCRYPT_SLOTS):
            self.assertTrue(authz._slots.acquire(blocking=False))
            self.addCleanup(authz._slots.release)
        before = self.audit_rows()
        with mock.patch.object(authz, "SLOT_SECONDS", 0.05), self.assertRaises(authz.Busy):
            authz.authenticate(self.store, "Bearer " + old)
        self.assertEqual(self.audit_rows(), before, "nothing was decided, so nothing is audited")
        self.assertEqual(authz.authenticate(self.store, "Bearer " + new).member_id, "m2")
        with self.assertRaises(authz.Denied):
            authz.authenticate(self.store, "Bearer zzzzzzzzzzzz.abc")

    # bootstrap: the very first owner token

    def test_bootstrap_issues_the_first_owner_token_and_audits_it_by_name(self):
        tok = authz.bootstrap_owner(self.store, "owner1", 3600)
        actor = authz.authenticate(self.store, "Bearer " + tok)
        self.assertEqual(actor.scopes, authz.ROLES["owner"])
        self.assertIsNone(actor.org_id)
        rows = self.audit_rows(authz.BOOTSTRAP_ACTION)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "owner1")
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_bootstrap_is_refused_and_audited_once_any_token_exists(self):
        self.owner()
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.bootstrap_owner(self.store, "owner2", 3600)
        self.assertEqual(ctx.exception.reason, "bootstrapped")
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(self.token_count(), 1)
        self.assertEqual(len(self.audit_rows(authz.BOOTSTRAP_ACTION)), 1)

    def test_bootstrap_refusal_is_audited_as_anonymous_with_the_claim_in_the_detail(self):
        self.owner()
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.bootstrap_owner(self.store, "intruder", 60)
        self.assertEqual(self.denials(), before + 1)
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual(row[0], "anonymous")
        self.assertEqual(json.loads(row[3]), {"claimed": "intruder", "reason": "bootstrapped"})
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE actor = 'intruder'")[0][0], 0)

    def test_recover_owner_issues_a_new_owner_token_when_tokens_exist_and_audits_it_apart(self):
        """B1 (T-13537 audit): once the first owner token is lost, bootstrap stays closed; the state folder's holder
        (the CLI, never a route) has recover_owner, audited as authz.recover with the live token count."""
        first = self.owner()
        tok = authz.recover_owner(self.store, "owner1", 3600)
        actor = authz.authenticate(self.store, "Bearer " + tok)
        self.assertEqual(actor.scopes, authz.ROLES["owner"])
        self.assertEqual(actor.member_id, "owner1")
        self.assertEqual(self.token_count(), 2)
        self.assertEqual(self.store.query("SELECT revoked FROM tokens WHERE id = ?", (first.token_id,))[0][0], 0)  # a lost token is not a leak: the old one stays
        rows = self.audit_rows(authz.RECOVER_ACTION)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "owner1")
        self.assertEqual(json.loads(rows[0][3])["live_tokens"], 1)
        self.assertEqual(len(self.audit_rows(authz.BOOTSTRAP_ACTION)), 1)
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_recover_owner_works_after_every_token_is_revoked_and_refuses_bad_input(self):
        self.owner()
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET revoked = 1")
        tok = authz.recover_owner(self.store, "owner1", 3600)
        self.assertIsNotNone(authz.authenticate(self.store, "Bearer " + tok))
        for bad_member, bad_ttl in (("", 60), ("owner1", 0), ("owner1", authz.MAX_TTL + 1)):
            with self.assertRaises(authz.Denied):
                authz.recover_owner(self.store, bad_member, bad_ttl)

    def test_a_stream_recheck_reads_the_row_and_never_hashes_the_secret(self):  # T-11347
        actor = self.owner()
        with mock.patch.object(authz, "_digest", side_effect=AssertionError("scrypt on a recheck")) as digest:
            self.assertTrue(authz.recheck(self.store, actor))
            with self.store.tx() as db:
                db.execute("UPDATE tokens SET scopes = '[\"orgs:read\"]'")
            self.assertFalse(authz.recheck(self.store, actor), "a changed scope set ends the stream")
            with self.store.tx() as db:
                db.execute("UPDATE tokens SET scopes = ?, revoked = 1", (json.dumps(sorted(actor.scopes)),))
            self.assertFalse(authz.recheck(self.store, actor), "a revoked token ends the stream")
        digest.assert_not_called()

    def test_an_older_tokens_table_is_refused_with_a_plain_message(self):  # T-12237
        authz.check_tokens_shape(self.store)  # the current shape passes
        with self.store.tx() as db:
            db.execute("DROP TABLE tokens")
            db.execute("CREATE TABLE tokens (id TEXT PRIMARY KEY, member_id TEXT NOT NULL, scopes TEXT NOT NULL)")
        with self.assertRaises(st.StoreError) as refused:
            authz.check_tokens_shape(self.store)
        self.assertIn("older build", str(refused.exception))
        self.assertIn("salt", str(refused.exception))

    def test_bootstrap_stays_closed_even_after_the_first_owner_token_is_revoked(self):
        owner = self.owner()
        second = self.actor_from(mint_fixture(self.store, "owner1", "o2m", sorted(authz.ROLES["owner"]), 3600, None,
                                              authz.ISSUE_ACTION))  # a root token, not the first owner's child
        self.assertTrue(authz.revoke(self.store, second, self._owner.token_id))
        with self.assertRaises(authz.Denied):
            authz.bootstrap_owner(self.store, "owner2", 3600)
        self.assertEqual(self.token_count(), 2)

    # issue

    def test_issue_returns_a_token_and_stores_only_its_hash(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["member"])
        self.assertIsInstance(tok, str)
        rows = self.store.query("SELECT id, salt, hash, scopes FROM tokens WHERE member_id = 'm1'")
        self.assertEqual(len(rows), 1)
        secret = tok.split(".", 1)[1]
        stored = " ".join(str(v) for v in rows[0])
        self.assertNotIn(secret, stored)
        self.assertEqual(rows[0][1:3], ("", hashlib.sha256(secret.encode()).hexdigest()))

    def test_issue_writes_one_audit_row_naming_the_acting_member_chain_intact(self):
        self.token_for(self.owner(), "m1", authz.ROLES["viewer"])
        issued = self.audit_rows(authz.ISSUE_ACTION)
        self.assertEqual(len(issued), 1)
        self.assertEqual(issued[0][0], "owner1")
        self.assertEqual(json.loads(issued[0][3])["member"], "m1")
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_issue_refuses_an_unknown_scope_and_a_bad_ttl(self):
        owner = self.owner()
        with self.assertRaises(authz.AuthzError):
            self.token_for(owner, "m1", {"root:all"})
        for bad in (0, -5, True, 1.5, "60"):
            with self.assertRaises(authz.AuthzError, msg=repr(bad)):
                authz.issue(self.store, owner, "m1", authz.ROLES["viewer"], bad, members=self.members)
        self.assertEqual(self.token_count(), 1)

    def test_a_scope_argument_that_is_not_a_scope_list_is_refused_before_any_insert(self):
        owner = self.owner()
        for bad in (None, 5, [1], {"orgs:read", 3}, [], ""):
            with self.assertRaises(authz.AuthzError, msg=repr(bad)):
                authz.issue(self.store, owner, "m1", bad, 60, members=self.members)
        self.assertEqual(self.token_count(), 1)

    def test_a_member_id_with_a_lone_surrogate_is_refused_before_any_insert(self):
        owner = self.owner()
        with self.assertRaises(authz.AuthzError):
            authz.issue(self.store, owner, "m\udcff", authz.ROLES["viewer"], 60, members=self.members)
        self.assertEqual(self.token_count(), 1)

    def test_ttl_cap_is_one_year_and_an_oversized_header_is_refused_before_lookup(self):
        self.assertEqual(authz.MAX_TTL, 365 * 24 * 3600)
        owner = self.owner(ttl=authz.MAX_TTL)
        self.token_for(owner, "m1", authz.ROLES["viewer"], ttl=authz.MAX_TTL)
        with self.assertRaises(authz.AuthzError):
            self.token_for(owner, "m1", authz.ROLES["viewer"], ttl=authz.MAX_TTL + 1)
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.authenticate(self.store, "Bearer " + "a" * authz.MAX_HEADER + ".b")
        self.assertEqual(self.denials(), before)

    def test_each_issued_token_is_distinct(self):
        owner = self.owner()
        a = self.token_for(owner, "m1", authz.ROLES["viewer"])
        b = self.token_for(owner, "m1", authz.ROLES["viewer"])
        self.assertNotEqual(a, b)

    def test_issue_needs_an_acting_actor(self):
        with self.assertRaises(authz.AuthzError):
            authz.issue(self.store, None, "m1", authz.ROLES["viewer"], 60, members=self.members)
        with self.assertRaises(authz.AuthzError):
            authz.issue(self.store, "owner1", "m1", authz.ROLES["viewer"], 60, members=self.members)
        self.assertEqual(self.token_count(), 0)

    def test_a_hand_built_actor_is_refused_by_issue_and_revoke_and_audited_as_anonymous(self):
        owner = self.owner()
        victim = self.token_for(owner, "m1", authz.ROLES["viewer"])
        forged = authz.Actor("x", None, frozenset(authz.SCOPES), "aaaaaaaaaaaa", self.store)
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.issue(self.store, forged, "m2", authz.ROLES["owner"], 60, members=self.members)
        with self.assertRaises(authz.Denied):
            authz.revoke(self.store, forged, victim.split(".", 1)[0])
        self.assertEqual(self.denials(), before + 2)
        self.assertEqual(self.token_count(), 2)
        self.assertEqual([r[0] for r in self.audit_rows(authz.DENIED_ACTION)[-2:]], ["anonymous", "anonymous"])

    def test_a_hand_built_actor_naming_a_live_admin_token_is_refused_and_cannot_act(self):
        owner = self.owner()
        viewer = self.actor_from(self.token_for(owner, "v1", authz.ROLES["viewer"]))
        forged = authz.Actor("owner1", None, frozenset(authz.SCOPES), owner.token_id, self.store)
        swapped = dataclasses.replace(viewer, token_id=owner.token_id)  # a real viewer with its token id swapped
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, forged, "m2", authz.ROLES["viewer"], 60, members=self.members)
        self.assertEqual(ctx.exception.reason, "forged")
        with self.assertRaises(authz.Denied) as ctx:
            authz.revoke(self.store, forged, viewer.token_id)
        self.assertEqual(ctx.exception.reason, "forged")
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, swapped, "m2", authz.ROLES["viewer"], 60, members=self.members)
        self.assertEqual(ctx.exception.reason, "forged")
        self.assertFalse(forged.can("orgs:read"))  # can() on a forged actor is False, never the named token's answer
        for seal in ("é", "\udcff", ""):  # a seal of any text is a refusal, never a TypeError from compare_digest
            self.assertFalse(dataclasses.replace(viewer, seal=seal).can("orgs:read"), repr(seal))
        self.assertEqual(self.denials(), before + 7)  # four refusals above (issue, revoke, can, swapped), three seals
        self.assertEqual(self.token_count(), 2)
        self.assertEqual({r[0] for r in self.audit_rows(authz.DENIED_ACTION)[-7:]}, {"anonymous"})
        self.assertTrue(owner.can("orgs:read"))  # the genuine token still acts

    def test_a_replaced_store_on_a_sealed_actor_is_refused_as_forged_and_audited(self):
        owner = self.owner()
        victim = self.token_for(owner, "v1", authz.ROLES["viewer"])
        forger = ForgerStore()
        replaced = dataclasses.replace(owner, store=forger)  # the seal covers the store too, not only the fields
        self.assertFalse(replaced.can(authz.ADMIN_SCOPE))  # its own answer would be True: the forger's row says so
        self.assertEqual(forger.queries, [])  # and the refusal never reads a token row from the forger's store
        self.assertEqual(forger.audits[-1][3]["reason"], "forged")
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, replaced, "m2", authz.ROLES["viewer"], 60, members=self.members)
        self.assertEqual(ctx.exception.reason, "forged")
        with self.assertRaises(authz.Denied) as ctx:
            authz.revoke(self.store, replaced, victim.split(".", 1)[0])
        self.assertEqual(ctx.exception.reason, "forged")
        self.assertEqual(self.denials(), before + 2)  # both refusals land in the real store's audit
        self.assertEqual(self.token_count(), 2)  # the owner's and the victim's: nothing issued
        self.assertEqual(self.audit_rows(authz.DENIED_ACTION)[-2][0], "anonymous")
        self.assertEqual(forger.queries, [])
        self.assertTrue(owner.can("orgs:read"))

    def test_a_non_text_org_id_is_a_clean_audited_refusal_not_a_crash(self):
        owner = self.owner()
        before = self.denials()
        for bad in (object(), ["o1"], {"o": 1}):
            with self.assertRaises(authz.Denied) as ctx:
                authz.issue(self.store, owner, "m1", authz.ROLES["viewer"], 60, org_id=bad, members=self.members)
            self.assertEqual(ctx.exception.reason, "tokens_admin")  # the gate's refusal, audited with its own reason
            self.assertFalse(owner.can(authz.ADMIN_SCOPE, bad))
        self.assertEqual(self.denials(), before + 6)
        rows = self.audit_rows(authz.DENIED_ACTION)[-6:]
        self.assertEqual([json.loads(r[3])["reason"] for r in rows], ["org"] * 6)
        self.assertEqual([json.loads(r[3])["org"] for r in rows], ["<object>", "<object>", "<list>", "<list>", "<dict>",
                                                                  "<dict>"])
        self.assertEqual(self.token_count(), 1)

    def test_bad_arguments_are_audited_refusals_too(self):
        owner = self.owner()
        before = self.denials()
        for member, scopes, ttl in (("m\udcff", authz.ROLES["viewer"], 60), ("m1", None, 60), ("m1", ["orgs:read"], 0)):
            with self.assertRaises(authz.Denied) as ctx:
                authz.issue(self.store, owner, member, scopes, ttl, members=self.members)
            self.assertEqual(ctx.exception.reason, "bad_input")
        with self.assertRaises(authz.Denied) as ctx:
            authz.revoke(self.store, owner, "zz")
        self.assertEqual(ctx.exception.reason, "bad_input")
        with self.assertRaises(authz.Denied) as ctx:
            authz.bootstrap_owner(self.store, "m\udcff", 60)
        self.assertEqual(ctx.exception.reason, "bad_input")
        self.assertEqual(self.denials(), before + 5)
        self.assertEqual(self.token_count(), 1)
        self.assertEqual(self.audit_rows(authz.DENIED_ACTION)[-1][0], authz.ANONYMOUS)

    def test_no_production_path_mints_a_token_without_a_gate(self):
        self.assertFalse(hasattr(authz, "_mint"))  # the ungated mint is a test fixture now (mint_fixture)

    def test_a_viewer_gets_an_audited_denial_before_any_argument_error(self):
        viewer = self.actor_from(self.token_for(self.owner(), "v1", authz.ROLES["viewer"]))
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.issue(self.store, viewer, "m2", None, 0, members=self.members)
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(self.audit_rows(authz.DENIED_ACTION)[-1][0], "v1")

    def test_a_viewer_cannot_issue_and_the_refusal_is_audited(self):
        viewer = self.actor_from(self.token_for(self.owner(), "v1", authz.ROLES["viewer"]))
        before = self.denials()
        with self.assertRaises(authz.Denied):
            self.token_for(viewer, "m2", authz.ROLES["viewer"])
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(self.token_count(), 2)  # the owner's and the viewer's, nothing for m2
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual((row[0], row[2]), ("v1", "tokens:admin"))

    def test_an_admin_cannot_issue_at_all(self):
        admin = self.actor_from(self.token_for(self.owner(), "a1", authz.ROLES["admin"]))
        with self.assertRaises(authz.Denied):
            self.token_for(admin, "m2", authz.ROLES["viewer"])
        self.assertEqual(self.token_count(), 2)

    def test_an_actor_cannot_mint_a_scope_it_lacks_and_the_refusal_is_audited(self):
        delegate = self.actor_from(self.token_for(self.owner(), "d1", {"tokens:admin", "orgs:read"}))
        self.token_for(delegate, "m2", {"orgs:read"})  # a scope it holds: allowed
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            self.token_for(delegate, "m3", {"orgs:read", "deploy:run"})
        self.assertEqual(ctx.exception.reason, "scopes_not_held")
        self.assertEqual(self.denials(), before + 1)
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        detail = json.loads(row[3])
        self.assertEqual((row[0], detail["reason"], detail["scopes"]), ("d1", "scopes_not_held", ["deploy:run"]))
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM tokens WHERE member_id = 'm3'")[0][0], 0)

    def test_an_org_bound_delegate_issues_only_for_its_own_org(self):
        delegate = self.actor_from(self.token_for(self.owner(org_id="o1"), "d1", {"tokens:admin", "orgs:read"},
                                                 org_id="o1"))
        self.token_for(delegate, "m2", {"orgs:read"}, org_id="o1")
        before = self.denials()
        with self.assertRaises(authz.Denied):
            self.token_for(delegate, "m2", {"orgs:read"}, org_id="o2")
        with self.assertRaises(authz.Denied):
            self.token_for(delegate, "m2", {"orgs:read"}, org_id=None)
        self.assertEqual(self.denials(), before + 2)

    def test_a_token_is_only_issued_for_a_member_of_the_actors_org(self):
        owner = self.owner(org_id="o1")
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, owner, "stranger", authz.ROLES["viewer"], 60, org_id="o1", members=self.members)
        self.assertEqual(ctx.exception.reason, "not_a_member")
        self.assertEqual(self.token_count(), 1)
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual((row[0], json.loads(row[3])["reason"]), ("owner1", "not_a_member"))

    def test_a_member_holding_scopes_the_actor_lacks_is_never_impersonated(self):
        delegate = self.actor_from(self.token_for(self.owner(), "d1", {"tokens:admin", "orgs:read"}))
        self.members.join("boss", None, authz.ROLES["maintainer"])
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, delegate, "boss", {"orgs:read"}, 60, members=self.members)
        self.assertEqual(ctx.exception.reason, "member_outranks_actor")
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual((row[0], json.loads(row[3])["reason"]), ("d1", "member_outranks_actor"))
        self.assertEqual(self.token_count(), 2)

    def test_a_token_never_carries_a_scope_its_member_does_not_hold(self):
        # automated commit review: an admin holding deploy:run could issue a viewer member a token with deploy:run, so
        # the token outranked the member's own role; a token's scopes are bounded by the member's held scopes too
        owner = self.owner()
        self.members.join("v1", None, authz.ROLES["viewer"])
        with self.assertRaises(authz.Denied) as ctx:
            authz.issue(self.store, owner, "v1", {"deploy:run"}, 60, members=self.members)
        self.assertEqual(ctx.exception.reason, "scopes_not_held_by_member")
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual(json.loads(row[3])["reason"], "scopes_not_held_by_member")
        self.assertEqual(self.token_count(), 1)  # only the owner's own token
        authz.issue(self.store, owner, "v1", set(authz.ROLES["viewer"]), 60, members=self.members)  # within the role: fine

    def test_a_token_never_outlives_its_issuer_and_records_its_parent(self):
        owner = self.owner(ttl=100)
        with self.assertRaises(authz.Denied) as ctx:
            self.token_for(owner, "m1", authz.ROLES["viewer"], ttl=101)
        self.assertEqual(ctx.exception.reason, "outlives_issuer")
        self.token_for(owner, "m1", authz.ROLES["viewer"], ttl=100)
        row = self.store.query("SELECT expires_at, parent FROM tokens WHERE member_id = 'm1'")[0]
        self.assertEqual(row, (self.now + 100, owner.token_id))

    def test_issuance_and_expiry_use_the_same_second_as_the_lifetime_check(self):
        owner = self.owner(ttl=100)
        checked = self.now
        write = authz._write_token

        def delayed_write(*args, **kwargs):
            self.now += 1
            return write(*args, **kwargs)

        with mock.patch.object(authz, "_write_token", delayed_write):
            self.token_for(owner, "m1", authz.ROLES["viewer"], ttl=100)
        self.assertEqual(self.store.query("SELECT issued_at, expires_at FROM tokens WHERE member_id='m1'"),
                         [(checked, checked + 100)])

    def test_a_session_cannot_gain_lifetime_or_survive_parent_expiry_during_hashing(self):
        from sampo.factory import authn
        authn.ensure_schema(self.store)
        owner = self.owner(org_id="o1", ttl=100)
        expiry = self.now + 100
        record = authz._secret_record

        def delayed_hash():
            self.now += 1
            return record()

        with mock.patch.object(authn, "time") as clock, mock.patch.object(authz, "_secret_record", delayed_hash):
            clock.time.side_effect = lambda: self.now
            authn.start_session(self.store, owner)
            self.assertEqual(self.store.query("SELECT issued_at, expires_at, started_at FROM tokens JOIN web_sessions "
                                              "ON id = token_id"), [(self.now, expiry, self.now)])
            self.now = expiry - 1
            with self.assertRaises(authz.Denied) as denied:
                authn.start_session(self.store, owner)
            self.assertEqual(denied.exception.reason, "expired")
            self.assertEqual(self.token_count(), 2)

    def test_a_session_is_refused_if_hashing_overlaps_parent_revocation(self):
        from sampo.factory import authn
        authn.ensure_schema(self.store)
        owner = self.owner(org_id="o1")
        record = authz._secret_record

        def revoke_during_hash():
            with self.store.tx() as db:
                db.execute("UPDATE tokens SET revoked=1 WHERE id=?", (owner.token_id,))
            return record()

        with mock.patch.object(authz, "_secret_record", revoke_during_hash), self.assertRaises(authz.Denied) as denied:
            authn.start_session(self.store, owner)
        self.assertEqual(denied.exception.reason, "revoked")
        self.assertEqual(self.token_count(), 1)
        self.assertFalse(self.store.query("SELECT 1 FROM web_sessions"))

    def test_session_creation_rolls_back_token_and_audit_on_either_insert_failure(self):
        import sqlite3
        from sampo.factory import authn
        authn.ensure_schema(self.store)
        owner = self.owner(org_id="o1")
        before = self.audit_rows()
        for table in ("audit", "web_sessions"):
            with self.subTest(failed_insert=table):
                with self.store.tx() as db:
                    db.execute(f"CREATE TEMP TRIGGER interrupt_insert BEFORE INSERT ON {table} "
                               "BEGIN SELECT RAISE(ABORT, 'interrupted insert'); END")
                with self.assertRaisesRegex(sqlite3.IntegrityError, "interrupted insert"):
                    authn.start_session(self.store, owner)
                with self.store.tx() as db:
                    db.execute("DROP TRIGGER interrupt_insert")
                self.assertEqual(self.token_count(), 1)
                self.assertEqual(self.audit_rows(), before)
                self.assertFalse(self.store.query("SELECT 1 FROM web_sessions"))
        authn.start_session(self.store, owner)
        self.assertEqual(self.token_count(), 2)
        self.assertEqual(len(self.audit_rows()), len(before) + 1)
        self.assertEqual(self.store.verify_chain(), (True, None))

    # authenticate

    def test_a_good_token_authenticates_to_its_member_and_scopes(self):
        tok = self.token_for(self.owner(org_id="o1"), "m1", authz.ROLES["maintainer"], org_id="o1")
        actor = authz.authenticate(self.store, "Bearer " + tok)
        self.assertEqual(actor.member_id, "m1")
        self.assertEqual(actor.org_id, "o1")
        self.assertEqual(actor.scopes, authz.ROLES["maintainer"])

    def test_a_wrong_secret_is_refused_and_audited(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["owner"])
        token_id = tok.split(".", 1)[0]
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.authenticate(self.store, "Bearer %s.not-the-secret" % token_id)
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_an_unknown_token_is_refused_and_audited_with_its_id(self):
        self.owner()
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.authenticate(self.store, "Bearer zzzzzzzzzzzz.abc")
        self.assertEqual(ctx.exception.reason, "unknown")
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["token"], "zzzzzzzzzzzz")

    def test_refusals_have_an_hourly_budget_for_each_token_and_one_for_all_unknown_ones(self):
        known = self.token_for(self.owner(), "m1", authz.ROLES["viewer"]).split(".")[0]
        hour = ["2027-01-15T08"]
        self.enterContext(mock.patch.object(st, "now", lambda: hour[0] + ":00:00.000000Z"))
        self.enterContext(mock.patch.object(st, "REFUSALS_PER_HOUR", 3))

        def refused(header, times):
            before = self.denials()
            for _ in range(times):
                with self.assertRaises(authz.Denied):
                    authz.authenticate(self.store, header)
            return self.denials() - before
        self.assertEqual([refused("Bearer zzzzzzzzzz%s.x" % x, 2) for x in ("aa", "bb", "cc")], [2, 1, 0], "one budget for all unknown ids")
        self.assertEqual([refused("Bearer %s.x" % known, 9), refused("Bearer %s.x" % known, 9)], [3, 0], "and a known token has its own")
        hour[0] = "2027-01-15T09"
        self.assertEqual(refused("Bearer %s.x" % known, 1), 1)
        said = [json.loads(r[3]) for r in self.audit_rows(authz.DENIED_ACTION + ".suppressed")]
        self.assertEqual(said, [{"window": "2027-01-15T08", "dropped": 15, "cap": 3}])
        hour[0] = "2027-01-15T10"
        self.store.prune_rows()
        self.assertEqual([json.loads(r[3]) for r in self.audit_rows("refusals.suppressed")], [{"window": "2027-01-15T08", "dropped": 3}])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM refusal_budget"), [(0,)])
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_a_header_that_holds_no_token_is_refused_and_writes_no_row(self):  # the third reading: a stranger filled the disk
        tok = self.token_for(self.owner(), "m1", authz.ROLES["owner"])
        token_id = tok.split(".", 1)[0]
        before = self.audit_rows()
        for header in (None, "", "Basic abc", "Bearer", "Bearer nodothere", 12, b"Bearer x.y", "Bearer " + "x" * 500 + ".y",
                       "Bearer ABCDEFGHIJKL.y", "Bearer short.y", "Bearer %s.\udcff" % token_id, "Bearer \udcff.x", "Bearer %s\udcff.x" % token_id):
            with self.assertRaises(authz.Denied, msg=repr(header)) as ctx:
                authz.authenticate(self.store, header)
            self.assertEqual(ctx.exception.reason, "malformed")
        self.assertEqual(self.audit_rows(), before)

    def test_an_expired_token_is_refused_and_audited(self):
        owner = self.owner()
        tok = self.token_for(owner, "m1", authz.ROLES["owner"], ttl=100)
        self.now += 99
        authz.authenticate(self.store, "Bearer " + tok)  # still valid one second before expiry
        self.now += 2
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.authenticate(self.store, "Bearer " + tok)
        self.assertEqual(self.denials(), before + 1)

    def test_a_revoked_token_is_refused_and_its_refusal_is_audited(self):
        owner = self.owner()
        tok = self.token_for(owner, "m1", authz.ROLES["viewer"])
        token_id = tok.split(".", 1)[0]
        self.assertTrue(authz.revoke(self.store, owner, token_id))
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.authenticate(self.store, "Bearer " + tok)
        self.assertEqual(ctx.exception.reason, "revoked")
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["reason"], "revoked")

    # revoke

    def test_revoke_by_an_owner_audits_the_owner_not_authz(self):
        owner = self.owner()
        tok = self.token_for(owner, "m1", authz.ROLES["viewer"])
        self.assertTrue(authz.revoke(self.store, owner, tok.split(".", 1)[0]))
        rows = self.audit_rows(authz.REVOKE_ACTION)
        self.assertEqual(rows[-1][0], "owner1")
        self.assertEqual(json.loads(rows[-1][3]), {"descendants": 0, "org": None, "revoked": True})

    def test_a_viewer_cannot_revoke_and_the_token_stays_live(self):
        owner = self.owner()
        victim = self.token_for(owner, "m1", authz.ROLES["viewer"])
        viewer = self.actor_from(self.token_for(owner, "v1", authz.ROLES["viewer"]))
        before = self.denials()
        with self.assertRaises(authz.Denied):
            authz.revoke(self.store, viewer, victim.split(".", 1)[0])
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(authz.authenticate(self.store, "Bearer " + victim).member_id, "m1")

    def test_a_delegate_revokes_only_tokens_of_its_own_org(self):
        owner = self.owner(org_id="o1")
        delegate = self.actor_from(self.token_for(owner, "d1", {"tokens:admin", "orgs:read", "config:read"}, org_id="o1"))
        in_org = self.token_for(owner, "m1", authz.ROLES["viewer"], org_id="o1")
        # an o2 token: the o1-bound owner cannot issue for o2, so the fixture mints it through the internal helper
        other = mint_fixture(self.store, "owner1", "m2", ["orgs:read"], 3600, "o2", authz.ISSUE_ACTION)
        with self.assertRaises(authz.Denied):
            authz.revoke(self.store, delegate, other.split(".", 1)[0])
        self.assertTrue(authz.revoke(self.store, delegate, in_org.split(".", 1)[0]))

    def test_revoke_of_an_unknown_id_is_false_for_an_authorized_actor(self):
        self.assertFalse(authz.revoke(self.store, self.owner(), "zzzzzzzzzzzz"))
        self.assertEqual(self.audit_rows(authz.REVOKE_ACTION)[-1][3], json.dumps(
            {"descendants": 0, "org": None, "revoked": False}, sort_keys=True, separators=(",", ":")))

    def test_revoking_a_token_revokes_every_token_it_issued_down_the_chain(self):
        owner = self.owner()
        d1_tok = self.token_for(owner, "d1", {"tokens:admin", "orgs:read"})
        d1 = self.actor_from(d1_tok)
        d2_tok = self.token_for(d1, "d2", {"tokens:admin", "orgs:read"})
        m3_tok = self.token_for(self.actor_from(d2_tok), "m3", {"orgs:read"})
        m2_tok = self.token_for(d1, "m2", {"orgs:read"})
        self.assertEqual(self.store.query("SELECT parent FROM tokens WHERE id = ?",
                                          (m3_tok.split(".", 1)[0],))[0][0], d2_tok.split(".", 1)[0])
        self.assertTrue(authz.revoke(self.store, owner, d1_tok.split(".", 1)[0]))
        for tok in (d1_tok, d2_tok, m3_tok, m2_tok):
            with self.assertRaises(authz.Denied) as ctx:
                authz.authenticate(self.store, "Bearer " + tok)
            self.assertEqual(ctx.exception.reason, "revoked")
        self.assertEqual(json.loads(self.audit_rows(authz.REVOKE_ACTION)[-1][3])["descendants"], 3)
        self.assertTrue(owner.can("orgs:read"))  # the issuer above the cascade stays live

    def test_revoke_needs_every_scope_of_the_target(self):
        owner = self.owner()
        target = self.token_for(owner, "t1", {"tokens:admin", "deploy:run"})
        delegate = self.actor_from(self.token_for(owner, "d1", {"tokens:admin", "orgs:read"}))
        before = self.denials()
        with self.assertRaises(authz.Denied) as ctx:
            authz.revoke(self.store, delegate, target.split(".", 1)[0])
        self.assertEqual(ctx.exception.reason, "scopes_not_held")
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["scopes"], ["deploy:run"])
        self.assertEqual(authz.authenticate(self.store, "Bearer " + target).member_id, "t1")

    def test_the_last_live_tokens_admin_token_of_an_org_cannot_be_revoked(self):
        owner = self.owner()
        with self.assertRaises(authz.Denied) as ctx:
            authz.revoke(self.store, owner, self._owner.token_id)
        self.assertEqual(ctx.exception.reason, "last_owner")
        self.assertEqual(self.store.query("SELECT revoked FROM tokens WHERE id = ?", (self._owner.token_id,))[0][0], 0)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["reason"], "last_owner")

    def test_an_admin_token_can_be_revoked_while_another_live_admin_remains(self):
        owner = self.owner()
        second = self.actor_from(mint_fixture(self.store, "owner1", "o2m", sorted(authz.ROLES["owner"]), 3600, None,
                                              authz.ISSUE_ACTION))  # a root token: revoking the first leaves it live
        self.assertTrue(authz.revoke(self.store, second, self._owner.token_id))
        self.assertFalse(owner.can("orgs:read"))

    # Actor: the row is read at each gate, not the snapshot

    def test_can_reads_the_row_now_not_the_snapshot(self):
        owner = self.owner()
        tok = self.token_for(owner, "d1", {"tokens:admin", "orgs:read"})
        delegate = self.actor_from(tok)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET scopes = ? WHERE id = ?",
                       (json.dumps(["orgs:read"]), tok.split(".", 1)[0]))
        self.assertFalse(delegate.can("tokens:admin"))  # the snapshot still says yes
        self.assertTrue(delegate.can("orgs:read"))

    def test_a_revoked_actor_snapshot_is_refused_by_can_and_issue(self):
        owner = self.owner()
        d_tok = self.token_for(owner, "d1", {"tokens:admin", "orgs:read"})
        delegate = self.actor_from(d_tok)
        self.assertTrue(authz.revoke(self.store, owner, d_tok.split(".", 1)[0]))
        before = self.denials()
        self.assertFalse(delegate.can("orgs:read"))
        with self.assertRaises(authz.Denied) as ctx:
            self.token_for(delegate, "m2", {"orgs:read"})
        self.assertEqual(ctx.exception.reason, "tokens_admin")
        self.assertEqual(self.denials(), before + 2)
        self.assertEqual(self.token_count(), 2)
        self.assertEqual(self.audit_rows(authz.DENIED_ACTION)[-1][0], "d1")

    def test_an_actor_expires_with_its_token_not_with_its_snapshot(self):
        owner = self.owner()
        actor = self.actor_from(self.token_for(owner, "m1", authz.ROLES["member"], ttl=100))
        self.assertTrue(actor.can("projects:write"))
        self.now += 100
        before = self.denials()
        self.assertFalse(actor.can("projects:write"))
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["reason"], "expired")

    # Actor.can and the audited denial

    def test_can_inside_the_role_is_true_and_writes_no_row(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["member"])
        actor = authz.authenticate(self.store, "Bearer " + tok)
        before = len(self.audit_actions())
        self.assertTrue(actor.can("projects:write"))
        self.assertEqual(len(self.audit_actions()), before)

    def test_a_call_outside_the_role_is_denied_and_audited(self):
        tok = self.token_for(self.owner(), "m1", authz.ROLES["viewer"])
        actor = authz.authenticate(self.store, "Bearer " + tok)
        before = self.denials()
        self.assertFalse(actor.can("projects:write"))
        self.assertEqual(self.denials(), before + 1)
        row = self.audit_rows(authz.DENIED_ACTION)[-1]
        self.assertEqual(row[0], "m1")
        self.assertEqual(row[2], "projects:write")
        self.assertNotIn(tok.split(".", 1)[1], row[3])

    def test_a_token_bound_to_one_org_is_denied_on_another(self):
        tok = self.token_for(self.owner(org_id="o1"), "m1", authz.ROLES["owner"], org_id="o1")
        actor = authz.authenticate(self.store, "Bearer " + tok)
        self.assertTrue(actor.can("orgs:read", org_id="o1"))
        before = self.denials()
        self.assertFalse(actor.can("orgs:read", org_id="o2"))
        self.assertFalse(actor.can("orgs:read"))
        self.assertEqual(self.denials(), before + 2)

    def test_an_org_unbound_token_is_denied_for_every_named_org(self):
        owner = self.owner()  # bootstrap: org_id None
        before = self.denials()
        self.assertFalse(owner.can("deploy:run", org_id="other"))
        self.assertEqual(self.denials(), before + 1)
        self.assertEqual(json.loads(self.audit_rows(authz.DENIED_ACTION)[-1][3])["reason"], "org")
        self.assertTrue(owner.can("orgs:read"))  # a call that names no org keeps the scope check only

    def test_the_audit_chain_stays_intact_across_issue_denials_and_refusals(self):
        owner = self.owner()
        tok = self.token_for(owner, "m1", authz.ROLES["viewer"])
        actor = authz.authenticate(self.store, "Bearer " + tok)
        actor.can("deploy:run")
        with self.assertRaises(authz.Denied):
            authz.authenticate(self.store, "Bearer x.y")
        self.assertEqual(self.store.verify_chain(), (True, None))
        self.assertEqual(self.audit_actions().count(authz.ISSUE_ACTION), 1)  # owner's bootstrap is not an issue

    def test_authz_schema_applies_once_as_a_module(self):
        self.assertFalse(self.store.ensure("authz", authz.SCHEMA_VERSION, authz.SCHEMA))
        self.assertTrue(self.store.query("SELECT version FROM schema_registry WHERE module = 'authz'"))


class FactoryHandouts(unittest.TestCase):  # S-04 (lead decision, 2026-12-21): the verbs that hand out a sign-in or a token
    def leaves(self, parser, path=()):
        import argparse
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            yield tuple(path)
        for a in subs:
            for name, sp in a.choices.items():
                yield from self.leaves(sp, path + (name,))

    def test_every_factory_verb_is_either_the_users_or_an_agents_and_never_both(self):
        import argparse
        from sampo import cli
        from sampo.factory import handouts
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        found = set(self.leaves(sub.choices["factory"]))
        listed = set(handouts.USER_ONLY) | set(handouts.AGENT_OK)
        self.assertFalse(set(handouts.USER_ONLY) & set(handouts.AGENT_OK), "a verb in both lists")
        self.assertEqual(found - listed, set(), "a factory verb in neither list: put it in one, on purpose")
        self.assertEqual(listed - found, set(), "a listed verb the parser no longer has")

    def test_the_guard_refuses_exactly_the_users_verbs(self):  # link was refused there and missing here
        import fmguard
        from sampo.factory import handouts
        table = fmguard.USER_ONLY_FM["factory"][0]
        for verb in handouts.USER_ONLY + handouts.AGENT_OK:
            with self.subTest(verb=verb):
                self.assertEqual(fmguard._user_only_entry_hit("factory", table, list(verb)), verb in handouts.USER_ONLY)

    def test_the_owner_sign_in_and_machine_token_verbs_are_the_users(self):
        from sampo.factory import handouts
        self.assertEqual(set(handouts.USER_ONLY), {("bootstrap", "arm"), ("bootstrap", "rotate"), ("token", "new"),
                                                   ("token", "recover"), ("open",), ("machine", "rotate"), ("link",)})


if __name__ == "__main__":
    unittest.main()
