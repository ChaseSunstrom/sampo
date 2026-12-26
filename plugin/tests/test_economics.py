"""T-0703 (Frontier 03, first slice): what a session costs comes from how much context every turn re-reads, so the
cost model is per session, and task boundaries compact by tokens, not only by a share of a 1M window."""
import datetime
import json
import os
import re

from helpers import ForemanTestCase
from test_hooks import HookCase, parse


def usage(n, r, w, i=0, o=500, ago=None, one_hour=False):
    ago = 10 - n if ago is None else ago
    ts = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    u = {"cache_read_input_tokens": r, "cache_creation_input_tokens": w, "input_tokens": i, "output_tokens": o}
    if one_hour:  # how Claude Code logs a 1 h cache write
        u["cache_creation"] = {"ephemeral_1h_input_tokens": w, "ephemeral_5m_input_tokens": 0}
    return {"type": "assistant", "timestamp": ts, "sessionId": "sess-a",
            "message": {"id": f"m{n}", "role": "assistant", "content": [], "usage": u}}


class SessionCost(ForemanTestCase):
    def test_each_session_shows_its_context_per_turn_split_and_busts(self):
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(self.repo)))
        os.makedirs(folder)
        rows = ((0, 40000), (40000, 2000), (42000, 1000), (1000, 60000))  # the last re-writes the context: a bust
        with open(os.path.join(folder, "sess-a.jsonl"), "w") as f:
            for n, (r, w) in enumerate(rows):
                f.write(json.dumps(usage(n, r, w)) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        out = self.fm("cost", "--sessions", env=env).stdout
        self.assertIn("sess-a", out)
        self.assertIn("4 turns", out)
        self.assertIn("1 bust", out)
        self.assertRegex(out, r"cache read \d+%")
        data = json.loads(self.fm("cost", "--sessions", "--json", env=env).stdout)
        s = data["sessions"][0]
        self.assertEqual((s["turns"], s["busts"]), (4, 1))
        self.assertEqual(s["avg_context"], (40000 + 42000 + 43000 + 61000) // 4)
        self.assertFalse(s["over"])
        self.assertNotIn("over 750k", out)

    def test_one_hour_cache_writes_cost_2x_and_keep_the_cache_an_hour(self):
        # T-1820: on the 1 h cache a write costs 2× base input, not 1.25×, and a 10-min gap is not an expiry
        from sampo import cost
        self.assertEqual(cost.weighted({"cache_creation_input_tokens": 100, "output_tokens": 2,
                                          "cache_creation": {"ephemeral_1h_input_tokens": 60}}), 40 * 1.25 + 60 * 2 + 10)
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(self.repo)))
        os.makedirs(folder)
        rows = ((90, 0, 40000), (89, 40000, 2000), (79, 1000, 45000), (5, 1000, 46000))  # re-writes after 10, 74 min
        with open(os.path.join(folder, "sess-a.jsonl"), "w") as f:
            for n, (ago, r, w) in enumerate(rows):
                f.write(json.dumps(usage(n, r, w, ago=ago, one_hour=True)) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        s = json.loads(self.fm("cost", "--sessions", "--json", env=env).stdout)["sessions"][0]
        self.assertEqual(s["bust_causes"], {"context edit": 1, "ttl": 1})  # warm at 10 min; expired at 74
        self.assertEqual(s["input_equivalent"], 133000 * 2 + 42000 // 10 + 2000 * 5)
        self.assertEqual(s["bust_cost"], round(91000 * (2 - 0.1)))  # re-written instead of read
        self.assertIn("2 busts (1 context edit, 1 ttl) ≈ 173k lost", self.fm("cost", "--sessions", env=env).stdout)

    def test_a_session_averaging_over_the_lead_window_is_flagged(self):
        # T-1797: the regression check: no session should average past the lead window (750K, T-10931)
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(self.repo)))
        os.makedirs(folder)
        with open(os.path.join(folder, "sess-a.jsonl"), "w") as f:
            for n in range(3):
                f.write(json.dumps(usage(n, 800000, 1000)) + "\n")
        env = {"CLAUDE_CONFIG_DIR": cfg}
        out = self.fm("cost", "--sessions", env=env).stdout
        self.assertIn("over 750k", out)
        self.assertIn("fm install-user", out)
        self.assertIn("1 session(s) average over 750k a reply", out)  # past the top 15 rows too
        self.assertTrue(json.loads(self.fm("cost", "--sessions", "--json", env=env).stdout)["sessions"][0]["over"])

    def test_subagent_replies_stay_out_of_their_parents_average(self):
        # a subagent transcript carries its parent's sessionId; its own context isn't the parent's per-turn figure
        self.fm("init")
        cfg = os.path.join(self.tmp, "cfg")
        folder = os.path.join(cfg, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(self.repo)))
        os.makedirs(os.path.join(folder, "sess-a", "subagents"))
        with open(os.path.join(folder, "sess-a.jsonl"), "w") as f:
            f.write(json.dumps(usage(0, 40000, 1000)) + "\n")
        with open(os.path.join(folder, "sess-a", "subagents", "agent-1.jsonl"), "w") as f:
            for n in range(1, 4):
                f.write(json.dumps(usage(n, 380000, 1000)) + "\n")
        s = json.loads(self.fm("cost", "--sessions", "--json", env={"CLAUDE_CONFIG_DIR": cfg}).stdout)["sessions"][0]
        self.assertEqual((s["turns"], s["avg_context"], s["over"]), (1, 41000, False))


class BoundaryTokens(HookCase):
    def stop(self, msg):
        return self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": "sess-1"})

    def test_a_task_boundary_past_200k_tokens_is_noted_on_a_1m_window(self):
        self.fm("init")
        self.task(focus=False)
        sessions = os.path.join(self.home, "state", "sessions")
        os.makedirs(sessions, exist_ok=True)
        with open(os.path.join(sessions, "sess-1.json"), "w") as f:
            json.dump({"context_pct": 25, "context_size": 1000000}, f)  # 250k tokens, a quarter of the window
        reason = parse(self.stop("Finished the previous task."))["reason"]
        self.assertIn("250k tokens", reason)


# T-10471: one fake token per known shape (core._SECRET_RES), each in a valid form of its own pattern, with the secret
# value inside it: a redactor that strips only the keyword or the prefix still leaks the value, and fails here.
REDACTION_TOKENS = {
    "a private key": ("-----BEGIN PRIVATE KEY-----FAKEkeyBODY0123-----END PRIVATE KEY-----", "FAKEkeyBODY0123"),  # pragma: allowlist secret
    "a JWT": ("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJmYWtlIn0.ZmFrZXNpZ25hdHVyZQ", "ZmFrZXNpZ25hdHVyZQ"),  # pragma: allowlist secret
    "an sk-ant key": ("sk-ant-FAKEfake123", "FAKEfake123"),  # pragma: allowlist secret
    "an sk key": ("sk-FAKEfakeFAKEfakeFAKE123456", "FAKEfakeFAKEfakeFAKE123456"),  # pragma: allowlist secret
    "a GitHub token": ("ghp_FAKEfakeFAKEfakeFAKE123456", "FAKEfakeFAKEfakeFAKE123456"),  # pragma: allowlist secret
    "a GitHub PAT": ("github_pat_FAKEfakeFAKEfakeFAKE123456", "FAKEfakeFAKEfakeFAKE123456"),  # pragma: allowlist secret
    "an AWS key": ("AKIAFAKEFAKEFAKE1234", "FAKEFAKEFAKE1234"),  # pragma: allowlist secret
    "a Slack token": ("xoxb-FAKE-fakefake12", "FAKE-fakefake12"),  # pragma: allowlist secret
    "a GitLab token": ("glpat-FAKEfakeFAKEfakeFAKE1", "FAKEfakeFAKEfakeFAKE1"),  # pragma: allowlist secret
    "a Google key": ("AIzaFAKEfakeFAKEfakeFAKEfakeFAKE12", "FAKEfakeFAKEfakeFAKEfakeFAKE12"),  # pragma: allowlist secret
    "an authorization header": ("Authorization: Bearer FAKEfakeTOKEN123", "FAKEfakeTOKEN123"),
    "a password value": ("password=FAKEfakeSECRET99", "FAKEfakeSECRET99"),
    "a token value": ("token=FAKEfakeSECRET99", "FAKEfakeSECRET99"),
    "a JSON secret value": ('"secret": "FAKEfakeSECRET99"', "FAKEfakeSECRET99"),
    "a password in a URL": ("https://deployer:FAKEfakeSECRET99@git.example.test/repo.git", "FAKEfakeSECRET99"),
    "a password with an @ in a URL": ("https://deployer:FAKEfake@SECRET99@git.example.test/repo.git", "SECRET99"),  # pragma: allowlist secret
    "an ApiKey authorization header": ("Authorization: ApiKey FAKEfakeTOKEN123", "FAKEfakeTOKEN123"),
}


class EvalCaseRedaction(ForemanTestCase):
    """T-10471: a known token of each shape, in a blocked task's title, raw request and block reason, never reaches a
    file or a folder name that eval_case or models.shadow writes. Brief.parse feeds the token past the CLI, so the
    writers themselves are what is proven."""

    def _brief(self, token):
        from sampo import core as c
        return c.Brief.parse(f"---\nid: T-0042\ntype: FIX\ntier: S\nstatus: blocked\n---\n"
                             f"# {token}\n\n## Raw request\n> export with {token} please\n\n"
                             f"## Log\n- 2026-12-05T10:00:00Z blocked: the exporter stopped at {token}\n")

    def _written(self, root):
        """Every folder name, file name and file body under root."""
        names, bodies = [], []
        for dirpath, dirs, files in os.walk(root):
            names.append(os.path.relpath(dirpath, root))
            names.extend(dirs)
            for n in files:
                names.append(n)
                with open(os.path.join(dirpath, n), encoding="utf-8") as f:
                    bodies.append(f.read())
        return names, bodies

    def test_every_core_secret_pattern_has_a_fixture(self):
        from sampo import core as c
        for kind, (rx, _) in zip(c._SECRET_KINDS, c._SECRET_RES):
            self.assertTrue(any(rx.search(x) for x, _ in REDACTION_TOKENS.values()), kind)

    def test_no_token_of_a_known_shape_reaches_an_eval_case_or_a_shadow_row(self):
        from sampo import core as c
        from sampo import cost, models
        self.fm("init")
        p = c.find_project(self.repo)
        for kind, (token, secret) in REDACTION_TOKENS.items():
            with self.subTest(kind=kind):
                out = os.path.join(self.tmp, "cases", re.sub(r"\W+", "-", kind))
                folder, files = cost.eval_case(p, self._brief(token), out_dir=out)
                names, bodies = self._written(out)
                shadow = os.path.join(p.dir, models.SHADOW)
                if os.path.exists(shadow):  # one row per subtest: the shadow file is appended, never reset
                    os.remove(shadow)
                models.shadow(p, "intake-type", f"fix the exporter for {token}", "FIX", task="T-0042")
                with open(shadow, encoding="utf-8") as f:
                    bodies.append(f.read())
                self.assertIn("[REDACTED", "".join(bodies), f"{kind}: the token never reached a writer")  # not vacuous
                # the title is the token alone, so the folder name is its whole redaction: a leak shows as no 'redacted'
                self.assertIn("redacted", os.path.basename(folder).lower(), f"{kind}: the folder name is not redacted")
                for text in names + bodies:
                    for part in (token, secret):
                        self.assertNotIn(part.lower(), text.lower(), f"{kind}: a written name or file holds the secret")

    def test_a_secret_cut_at_the_description_width_leaves_no_part(self):
        from sampo import core as c
        from sampo import cost
        self.fm("init")
        p = c.find_project(self.repo)
        token = "sk-ant-FAKEfake123"  # pragma: allowlist secret
        head = "Regression from T-0042 (blocked: "  # the description is this, then the reason, then ')'
        why = "a" * (cost.EVAL_DESCRIPTION - 10 - len(head)) + " " + token  # fit keeps its first 8 chars
        b = c.Brief.parse(f"---\nid: T-0042\ntype: FIX\ntier: S\nstatus: blocked\n---\n# fix the exporter\n\n"
                          f"## Raw request\n> export it\n\n## Log\n- 2026-12-05T10:00:00Z blocked: {why}\n")
        out = os.path.join(self.tmp, "cut")
        cost.eval_case(p, b, out_dir=out)
        names, bodies = self._written(out)
        self.assertIn("[REDACTE", "".join(bodies), "the reason's token never reached a writer")  # not vacuous: fit cuts the marker
        for text in names + bodies:
            self.assertNotIn(token[:8].lower(), text.lower(), "a cut left a part of the token in a written file")

    def test_a_shell_form_secret_in_a_verify_command_or_a_title_never_reaches_an_eval_case(self):
        # T-10471 review: the verify commands and the title went through prose redact, which keeps the shell forms
        from sampo import core as c
        from sampo import cost
        self.fm("init")
        p = c.find_project(self.repo)
        secret = "FAKEfakeSECRET99"  # pragma: allowlist secret
        cmd = f"curl -u admin:{secret} https://x"
        b = c.Brief.parse(f"---\nid: T-0042\ntype: FIX\ntier: S\nstatus: blocked\n---\n"
                          f"# fix the upload for {cmd}\n\n"
                          f"## Acceptance criteria\n- [ ] the upload works — verify with `{cmd}`\n\n"
                          f"## Raw request\n> upload it\n\n## Log\n- 2026-12-05T10:00:00Z blocked: upload failed for {cmd}\n")
        out = os.path.join(self.tmp, "shell-form")
        _, files = cost.eval_case(p, b, out_dir=out)
        names, bodies = self._written(out)
        self.assertIn("graders/ran-checks.md", files, "the verify command was not written, so the test proves nothing")
        self.assertIn("[REDACTED", "".join(bodies), "the shell-form secret was not redacted at all")  # not vacuous
        for text in names + bodies:
            self.assertNotIn(secret.lower(), text.lower(), "a shell-form secret reached an eval case file or name")
