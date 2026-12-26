"""T-5315: models.key_check names a secrets file others can read or another user owns, a configured profile whose key_env
is unset, and a profile whose server answered 401 or 403 (recorded by complete and embed through note_refused; a later
answer that is neither clears it). No key value appears in a finding or in the state file."""
import json
import os
import unittest
import unittest.mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m
from test_models import SECRET, Base, oa_reply

MSG = [{"role": "user", "content": "hi"}]


class KeysBase(Base):
    def write_profiles(self, **profs):
        with open(os.path.join(self._tmp.name, "models.json"), "w", encoding="utf-8") as f:
            json.dump({"profiles": profs}, f)

    def secrets(self, mode, text="FM_TEST_KEY=" + SECRET + "\n"):
        path = os.environ["SAMPO_SECRETS"]
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(path, mode)
        return path

    def whats(self):
        return [(x["what"], x["name"]) for x in m.key_check()]


class KeyCheck(KeysBase):

    def test_a_clean_setup_has_no_findings(self):
        self.secrets(0o600)
        self.write_profiles(a={"kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m", "key_env": "FM_TEST_KEY"})
        self.assertEqual(m.key_check(), [])

    def test_a_secrets_file_others_can_read_is_named_with_its_mode(self):
        path = self.secrets(0o640)
        got = [x for x in m.key_check() if x["what"] == "secrets file"]
        self.assertEqual([x["name"] for x in got], [path])
        self.assertIn("640", got[0]["why"])

    def test_a_secrets_file_another_user_owns_is_named(self):
        path = self.secrets(0o600)
        real = os.stat

        def stat(p, *a, **kw):  # a file someone else owns, without needing a second account
            r = real(p, *a, **kw)
            if p == path:
                return os.stat_result((r.st_mode, r.st_ino, r.st_dev, r.st_nlink, os.getuid() + 1, r.st_gid, r.st_size,
                                       int(r.st_atime), int(r.st_mtime), int(r.st_ctime)))
            return r
        with unittest.mock.patch("os.stat", stat):
            got = [x for x in m.key_check() if x["what"] == "secrets file"]
        self.assertEqual(len(got), 1)
        self.assertIn("another user", got[0]["why"])

    def test_a_profile_whose_key_env_is_unset_is_named(self):
        self.write_profiles(a={"kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m", "key_env": "FM_TEST_KEY"},
                            b={"kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m"})
        self.assertEqual(self.whats(), [("key unset", "a")])
        self.secrets(0o600)
        self.assertEqual(m.key_check(), [])

    def test_a_401_then_a_403_are_recorded_and_a_200_clears_the_record(self):
        f = self.fake((401, {"error": "bad key " + SECRET}, None), (403, "no", None), (200, oa_reply("ok"), None))
        prof = self.profile(f)
        with self.assertRaises(m.ModelError):
            m.complete(prof, MSG, max_tokens=5)
        self.assertEqual(m.refused()["t"]["status"], 401)
        self.assertEqual(self.whats(), [("refused", "t")])
        with self.assertRaises(m.ModelError):
            m.complete(prof, MSG, max_tokens=5)
        self.assertEqual(m.refused()["t"]["status"], 403)
        self.assertEqual(m.complete(prof, MSG, max_tokens=5)["text"], "ok")
        self.assertEqual(m.refused(), {})
        self.assertEqual(m.key_check(), [])

    def test_embed_records_a_refusal_too(self):
        f = self.fake((401, "no", None), (200, {"data": [{"index": 0, "embedding": [0.1]}]}, None))
        prof = self.profile(f)
        with self.assertRaises(m.ModelError):
            m.embed(prof, ["x"])
        self.assertIn("t", m.refused())
        m.embed(prof, ["x"])
        self.assertEqual(m.refused(), {})

    def test_another_error_neither_records_nor_clears(self):
        f = self.fake((401, "no", None), (400, "bad request", None))
        prof = self.profile(f)
        with self.assertRaises(m.ModelError):
            m.complete(prof, MSG, max_tokens=5)
        with self.assertRaises(m.ModelError):
            m.complete(prof, MSG, max_tokens=5)
        self.assertEqual(m.refused()["t"]["status"], 401, "a 400 is no answer about the key: the record stays")

    def test_no_key_value_reaches_a_finding_or_the_state_file(self):
        self.secrets(0o644)
        f = self.fake((401, {"error": "key " + SECRET + " rejected"}, None))
        prof = self.profile(f)
        with self.assertRaises(m.ModelError):
            m.complete(prof, MSG, max_tokens=5)
        text = json.dumps(m.key_check()) + open(m._refused_path(), encoding="utf-8").read()
        self.assertNotIn(SECRET, text)
        self.assertNotIn("sk-test", text)


class DoctorKeys(KeysBase):
    """T-5318: the doctor's keys line and its --fix repair of the file mode."""

    def test_the_line_names_each_box_whose_cached_record_reads_key_refused(self):  # T-5318
        from sampo import bus, doctor
        self.secrets(0o600)
        reg = {"kith-x": {"target": "u@h", "fm": "/x"}, "kith-y": {"target": "u@k", "fm": "/x"}}
        health = {"kith-x": {"reach": "key refused"}, "kith-y": {"reach": "ok"}}
        with unittest.mock.patch.object(bus, "remotes", return_value=reg), \
                unittest.mock.patch.object(bus, "box_health", side_effect=lambda n, r=None: health.get(n)):
            r = doctor.check_keys()
        self.assertEqual(r.status, "WARN")
        self.assertIn("kith-x key refused", r.detail)
        self.assertNotIn("kith-y", r.detail)

    def test_the_line_passes_when_nothing_is_found_and_warns_naming_each_finding(self):
        from sampo import doctor
        self.secrets(0o600)
        self.assertEqual(doctor.check_keys().status, "PASS")
        path = self.secrets(0o644)
        r = doctor.check_keys()
        self.assertEqual(r.status, "WARN")
        self.assertIn(path, r.detail)
        self.assertNotIn(SECRET, r.detail)

    def test_fix_sets_a_file_the_user_owns_to_600_and_says_so(self):
        from sampo import doctor
        path = self.secrets(0o644)
        fixed, left = doctor.fix([doctor.check_keys()])
        self.assertEqual(left, [])
        self.assertIn("set " + path + " to 600", fixed[0])
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
        self.assertEqual(doctor.check_keys().status, "PASS")

    def test_fix_leaves_a_file_another_user_owns_untouched_and_named(self):
        from sampo import doctor
        path = self.secrets(0o644)
        real = os.stat

        def stat(p, *a, **kw):
            r = real(p, *a, **kw)
            return os.stat_result((r.st_mode, r.st_ino, r.st_dev, r.st_nlink, os.getuid() + 1, r.st_gid, r.st_size,
                                   int(r.st_atime), int(r.st_mtime), int(r.st_ctime))) if p == path else r
        with unittest.mock.patch("os.stat", stat), unittest.mock.patch("os.chmod") as chmod:
            fixed, left = doctor.fix([doctor.check_keys()])
        chmod.assert_not_called()
        self.assertEqual(fixed, [])
        self.assertIn("another user", left[0])


if __name__ == "__main__":
    unittest.main()
