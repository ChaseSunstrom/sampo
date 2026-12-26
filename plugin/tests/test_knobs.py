"""T-13987. Test only the shape of synthetic input. No reference is resolved."""
import unittest

import helpers  # noqa: F401
from sampo.knobs import registry as r


class KnobChecks(unittest.TestCase):
    def setUp(self):
        self.reg = r.Registry()
        self.reg.register(r.Knob("fixture.ref", "secret_ref", "", "name only"))
        self.reg.register(r.Knob("fixture.items", "list", [], "names only"))

    def refused(self, key, value):
        with self.assertRaises(r.BadValue) as err:
            self.reg.validate(key, value)
        self.assertIn(key, str(err.exception))
        self.assertNotIn(str(value).strip("[]'"), str(err.exception))


class SecretRefGroups(KnobChecks):
    def test_four_character_groups_are_never_names(self):
        for value in ("-".join(("ABCD", "EFGH", "IJKL", "MNOP")), "-".join(["a7Cd"] * 8)):
            with self.subTest(size=len(value)):
                self.refused("fixture.ref", value)
                self.refused("fixture.items", [value])
                self.refused("fixture.items", value[:10] + "," + value[10:])


class CredentialSlot(KnobChecks):
    def test_secret_refs_use_the_same_symbol_checks_as_list_items(self):
        for value in ("a" * 8 + "-bbbb-cccc-dddd-" + "f" * 12, "vault-" + "ab123c" * 5,
                      "ghp_" + "A" * 32):
            with self.subTest(size=len(value)):
                self.refused("fixture.ref", value)
                self.refused("fixture.items", [value])

    def test_short_or_embedded_credential_shapes_are_refused_without_echoing_them(self):
        segment = "aB4c" * 4
        for value in ("whsec_" + "x" * 20, "vault." + segment, "qa-" + segment + "-eu"):
            self.refused("fixture.ref", value)
            self.refused("fixture.items", [value])
        self.refused("fixture.ref", "A7" * 10)

    def test_an_unqualified_mixed_case_literal_is_not_a_reference(self):
        for value in ("MyWebhookKey" + "2026", "aBcDEfg" * 7, "vault." + "ghp_" + "R" * 29):
            self.refused("fixture.ref", value)


class ReferenceNameValid(KnobChecks):
    def test_environment_and_vault_names_need_no_lookup(self):
        for value in (" MY_VAULT_ENTRY ", "TOKEN", "slack-bot", "slack.bot_token", "grokbot_key",
                      "npm_token", "hf_token", "prod-eu-west-1-cluster-a7b2c9d4-backend",
                      "MY_SERVICE_API_KEY_FOR_STAGING_ENV_2026", "foreman-T-10869-registry-credential-shape"):
            self.assertEqual(self.reg.validate("fixture.ref", value), value.strip())
