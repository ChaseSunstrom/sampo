"""`sampo factory install` (T-12236 step 4): the hub and agent user units, written under a temp home. systemctl is
mocked, so no real unit or service is touched."""
import argparse
import contextlib
import http.client
import http.server
import io
import json
import os
import sqlite3
import threading
import urllib.error
from unittest import mock

from helpers import ForemanTestCase, after, busy_factor, read_text

from sampo import core as c
from sampo import serve as sserve
from sampo.factory import agent, api, authn, authz, events, machines, orgs, targets, usage, web
from sampo.factory import serve as fserve
from sampo.factory import store as st

REAL_POST = agent.Client.post
REAL_HUB_ANSWERS = fserve._hub_answers  # InstallCase patches the name for installs; the probe tests need the real one
ENROLL = "enrollment-token-x9q"  # must never reach a unit or a file the install writes
HUB_UNIT = "sampo-factory-hub.service"
AGENT_UNIT = "sampo-factory-agent.service"


def systemctl_live(running):
    """A fake systemctl for an install: the live page service is enabled and active (or disabled and inactive) when asked,
    and every other call succeeds with no output (T-12236 review)."""
    def ctl(*args, check=True):
        out = {"is-enabled": "enabled" if running else "disabled", "is-active": "active" if running else "inactive"}
        return mock.Mock(returncode=0, stdout=out.get(args[0], ""))
    return ctl


class InstallCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.uhome = os.path.join(self.tmp, "uhome")  # HOME: the unit dir lives under XDG_CONFIG_HOME here
        self.xdg = os.path.join(self.uhome, ".config")
        self.state = os.path.join(self.tmp, "state", agent.STATE_NAME)
        env = mock.patch.dict(os.environ, {"HOME": self.uhome, "XDG_CONFIG_HOME": self.xdg,
                                           "SAMPO_FACTORY_ENROLLMENT_TOKEN": ENROLL})
        env.start()
        self.addCleanup(env.stop)
        ctl = mock.patch.object(sserve, "_systemctl")
        self.ctl = ctl.start()
        self.addCleanup(ctl.stop)
        which = mock.patch("shutil.which", return_value="/usr/bin/systemctl")
        which.start()
        self.addCleanup(which.stop)
        # no test reaches a hub: an install that tries to enroll is refused here unless a test says otherwise
        post = mock.patch.object(agent.Client, "post", side_effect=agent.HubError("no hub in this test"))
        post.start()
        self.addCleanup(post.stop)
        live = mock.patch.object(agent, "_live_report", return_value={"lanes": []})  # no real live read in an install
        live.start()
        self.addCleanup(live.stop)
        up = mock.patch.object(fserve, "_hub_answers", return_value=True)  # no real hub in an install
        up.start()
        self.addCleanup(up.stop)

    def path(self, name):
        return os.path.join(self.xdg, "systemd", "user", name)

    def install(self, **kw):
        return fserve.install_units(state_path=kw.pop("state_path", self.state), **kw)

    def enroll(self):
        agent.save_state(self.state, {"machine_id": "m-one", "token": "machine-token-one"})


class Units(InstallCase):
    def test_writes_the_hub_and_agent_units_under_the_user_unit_dir(self):
        r = self.install(port=8080)
        self.assertEqual(r["units"], [self.path(HUB_UNIT), self.path(AGENT_UNIT)])
        for name in (HUB_UNIT, AGENT_UNIT):
            self.assertIn(sserve.MARK, read_text(self.path(name)))

    def test_the_hub_unit_serves_on_loopback_and_the_port(self):
        self.install(port=8080)
        execs = [ln for ln in read_text(self.path(HUB_UNIT)).splitlines() if ln.startswith("ExecStart=")]
        self.assertEqual(len(execs), 1)
        self.assertIn("factory serve --host 127.0.0.1 --port 8080", execs[0])
        self.assertIn(os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), execs[0])

    def test_the_agent_unit_names_the_hub_and_runs_the_agent(self):
        self.install(port=8080)
        text = read_text(self.path(AGENT_UNIT))
        self.assertIn("Environment=SAMPO_FACTORY_HUB_URL=http://127.0.0.1:8080", text)
        execs = [ln for ln in text.splitlines() if ln.startswith("ExecStart=")]
        self.assertIn("factory agent --state", execs[0])
        self.assertIn(self.state, execs[0])

    def test_a_path_folder_inside_the_repo_the_install_runs_from_is_left_out_of_both_units(self):
        # T-12236 adversary: direnv's PATH_add puts the repo's own bin on PATH; a unit with it runs that code at each start
        repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(repo, ".git"))
        os.makedirs(os.path.join(repo, "bin"))
        os.makedirs(os.path.join(repo, "sub"))
        inside, outside = os.path.join(repo, "bin"), os.path.join(self.tmp, "tools")
        os.makedirs(outside)
        here = os.getcwd()
        os.chdir(os.path.join(repo, "sub"))
        self.addCleanup(os.chdir, here)
        with mock.patch.dict(os.environ, {"PATH": f"{inside}:{outside}:/usr/bin"}):
            self.install(port=8080)
        for name in (HUB_UNIT, AGENT_UNIT):
            line = [ln for ln in read_text(self.path(name)).splitlines() if ln.startswith('Environment="PATH=')][0]
            self.assertNotIn(inside, line)
            self.assertIn(outside, line)

    def test_the_state_folder_variables_of_the_install_reach_both_units(self):
        # a unit gets no shell environment: the variables that pick the folders must be written into it (T-12236)
        with mock.patch.dict(os.environ, {"SAMPO_FACTORY_DATA": os.path.join(self.tmp, "fdata"),
                                          "XDG_STATE_HOME": os.path.join(self.tmp, "xstate")}):
            self.install(port=8080)
            for name in (HUB_UNIT, AGENT_UNIT):
                text = read_text(self.path(name))
                self.assertIn("SAMPO_FACTORY_DATA=", text)
                self.assertIn("XDG_STATE_HOME=", text)
        self.assertIn(f"--data {os.path.join(self.tmp, 'fdata')}", read_text(self.path(HUB_UNIT)))

    def test_a_control_character_in_a_state_variable_is_refused_and_nothing_is_written(self):
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": "/tmp/x\nExecStart=/bin/false"}):
            with self.assertRaises(ValueError):
                self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))

    def test_the_enrollment_token_never_reaches_a_unit(self):
        self.install(port=8080)
        for name in (HUB_UNIT, AGENT_UNIT):
            self.assertNotIn(ENROLL, read_text(self.path(name)))

    def test_the_hub_url_defaults_to_the_loopback_port_and_a_given_url_is_kept(self):
        r = self.install(port=9191)
        self.assertEqual(r["factory_url"], "http://127.0.0.1:9191")
        self.install(port=9191, hub="https://factory.example.org")
        self.assertIn("Environment=SAMPO_FACTORY_HUB_URL=https://factory.example.org",
                      read_text(self.path(AGENT_UNIT)))

    def test_a_foreman_home_with_a_space_is_written_and_the_unit_is_accepted(self):
        # a space is a legal character in the home's comment line (only control characters are refused)
        with mock.patch.object(c, "foreman_home", return_value="/tmp/my home"):
            self.install(port=8080)
        self.assertIn("# foreman-home: /tmp/my home", read_text(self.path(HUB_UNIT)).splitlines())

    def test_a_hub_url_with_a_name_makes_the_hub_answer_to_that_name(self):
        """T-13551 review: the hub binds loopback and a loopback hub answers 421 to any other Host (B14), so behind a
        proxy that forwards the URL's name the install probe and every agent report failed. The unit passes the name."""
        from sampo import cli
        args = cli.build_parser().parse_args(["factory", "install", "--hub", "https://Factory.Example.org:8443/",
                                              "--local-hub"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fserve.cmd_factory(args), 0)
        self.assertIn(mock.call("restart", HUB_UNIT), self.ctl.call_args_list)
        hub_unit = read_text(self.path(HUB_UNIT))
        self.assertIn("--allow-host factory.example.org", hub_unit)
        self.install(port=8080)  # a loopback URL needs no extra name
        self.assertNotIn("--allow-host", read_text(self.path(HUB_UNIT)))

    def test_serve_takes_allow_host_and_merges_it_with_the_configs_list(self):
        from sampo import cli
        args = cli.build_parser().parse_args(["factory", "serve", "--allow-host", "a.example", "--allow-host", "b.example"])
        self.assertEqual(args.allow_host, ["a.example", "b.example"])
        self.assertEqual(fserve._merge_hosts({"allowed_hosts": ["c.example"]}, ["a.example"]), ["c.example", "a.example"])
        self.assertEqual(fserve._merge_hosts({}, ["a.example"]), ["a.example"])
        self.assertEqual(fserve._merge_hosts({"allowed_hosts": "c.example"}, None), ["c.example"])
        self.assertIsNone(fserve._merge_hosts({}, None))  # none given: the hub's own default

    def test_the_data_folder_is_passed_to_the_hub(self):
        data = os.path.join(self.tmp, "data")
        self.install(port=8080, data=data)
        self.assertIn(f"--data {data}", read_text(self.path(HUB_UNIT)))

    def test_a_relative_data_folder_is_written_as_an_absolute_path(self):
        # T-12236 review: the hub unit has no WorkingDirectory, so a relative --data would resolve under the home
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.tmp)  # the install makes the folder
        self.install(port=8080, data="rel-data")
        self.assertIn(f"--data {os.path.abspath('rel-data')}", read_text(self.path(HUB_UNIT)))

    def test_the_data_folder_is_closed_and_written_without_its_link(self):
        """The hub's own start has no terminal. The guard passes there a folder of its account's own that nobody else may write, and
        no link: an install that left either gave a unit that never came up."""
        real, link = (os.path.join(os.path.realpath(self.tmp), n) for n in ("disk", "srv"))
        os.makedirs(real)
        os.chmod(real, 0o775)
        os.symlink(real, link)
        self.install(port=8080, data=link)
        self.assertEqual(os.stat(real).st_mode & 0o777, 0o700)
        words = read_text(self.path(HUB_UNIT)).split()
        self.assertEqual(words[words.index("--data") + 1], real)

    def test_a_data_folder_that_is_not_the_factorys_to_close_is_left_and_no_unit_is_written(self):
        shared = os.path.join(self.tmp, "shared")
        os.makedirs(os.path.join(shared, "photos"))
        os.chmod(shared, 0o775)
        with self.assertRaisesRegex(ValueError, "(?s)holds more than the Factory's files .photos.*chmod 700.*--data.*no unit was written"):
            self.install(port=8080, data=shared)
        os.rmdir(os.path.join(shared, "photos"))
        with mock.patch.object(fserve.os, "geteuid", return_value=os.geteuid() + 1), \
                self.assertRaisesRegex(ValueError, "(?s)belongs to another account.*--data.*no unit was written"):
            self.install(port=8080, data=shared)
        in_the_way = os.path.join(self.tmp, "file")
        with open(in_the_way, "w"):
            pass
        with self.assertRaisesRegex(ValueError, "(?s)cannot be used.*--data.*no unit was written"):
            self.install(port=8080, data=os.path.join(in_the_way, "data"))
        self.assertEqual(os.stat(shared).st_mode & 0o777, 0o775, "not touched")
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)) or os.path.exists(self.path(AGENT_UNIT)))

    def test_a_trailing_slash_on_the_hub_url_is_dropped_before_the_probe(self):
        # T-12236 review: the probe joins /api/v1/session to the URL; a doubled slash never matches the hub's route
        seen = []
        with mock.patch.object(fserve, "_hub_answers", side_effect=lambda url, **kw: seen.append(url) or True):
            r = self.install(port=8080, hub="http://127.0.0.1:8080/")
        self.assertEqual(seen, ["http://127.0.0.1:8080"])
        self.assertEqual(r["factory_url"], "http://127.0.0.1:8080")


class Refusals(InstallCase):
    def test_a_hub_url_with_a_password_is_refused_and_nothing_is_written(self):
        # T-12236 review: the URL goes into a 0644 unit and onto the terminal: user:password is refused before anything is written
        with self.assertRaises(ValueError):
            self.install(port=8080, hub="https://user:secret@hub.example.org")
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))

    def test_a_loopback_hub_url_must_name_the_port_the_hub_binds(self):
        # T-12236 review: the probe checks the listener on --port, so a URL on another loopback port would reach a stranger
        with self.assertRaises(ValueError):
            self.install(port=8080, hub="http://127.0.0.1:9999")
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))

    def test_a_plain_http_hub_off_loopback_is_refused_and_nothing_is_written(self):
        with self.assertRaises(ValueError):
            self.install(port=8080, hub="http://factory.example.org")
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))

    def test_a_hub_url_with_a_newline_is_refused(self):
        with self.assertRaises(ValueError):
            self.install(port=8080, hub="https://factory.example.org\nExecStart=/bin/false")
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))

    def test_a_foreman_home_with_a_newline_is_refused_and_nothing_is_written(self):
        # the home goes into the unit as a "# foreman-home:" line, so a newline in it would add a directive
        with mock.patch.object(c, "foreman_home", return_value="/home/someone/x\nExecStart=/bin/false"):
            with self.assertRaises(ValueError):
                self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))

    def test_a_port_outside_1_to_65535_is_refused(self):
        for port in (0, 65536, -1):
            with self.assertRaises(ValueError):
                self.install(port=port)

    def test_a_unit_without_the_sampo_mark_is_not_overwritten(self):
        os.makedirs(os.path.dirname(self.path(HUB_UNIT)))
        with open(self.path(HUB_UNIT), "w") as f:
            f.write("[Service]\nExecStart=/usr/bin/someone-else\n")
        with self.assertRaises(c.PolicyError):
            self.install(port=8080)
        self.assertEqual(read_text(self.path(HUB_UNIT)), "[Service]\nExecStart=/usr/bin/someone-else\n")
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))
        self.ctl.assert_not_called()

    def test_a_unit_with_the_mark_of_another_foreman_home_is_not_overwritten(self):
        # the Sampo mark alone is not this home's: a unit whose home line names another FOREMAN_HOME is refused too
        os.makedirs(os.path.dirname(self.path(HUB_UNIT)))
        other = sserve.MARK + "\n" + sserve.HOME_TAG + "/some/other/home\n[Service]\nExecStart=/usr/bin/other\n"
        with open(self.path(HUB_UNIT), "w") as f:
            f.write(other)
        with self.assertRaises(c.PolicyError):
            self.install(port=8080)
        self.assertEqual(read_text(self.path(HUB_UNIT)), other)
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))
        self.ctl.assert_not_called()

    def test_an_unenrolled_machine_with_no_token_is_refused_before_anything_is_written(self):
        # the agent could not start here: the install must not start the hub and leave this machine unreported
        with mock.patch.dict(os.environ):
            os.environ.pop("SAMPO_FACTORY_ENROLLMENT_TOKEN", None)
            with self.assertRaises(ValueError):
                self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.ctl.assert_not_called()

    def test_a_directory_at_a_unit_path_is_refused_with_policy_error_and_nothing_is_written(self):
        os.makedirs(self.path(AGENT_UNIT))  # a directory is not a unit this install wrote: refuse, no traceback
        with self.assertRaises(c.PolicyError):
            self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.ctl.assert_not_called()

    def test_a_symlink_at_a_unit_path_is_refused_and_nothing_is_written(self):
        # a symlink is not a regular file this install wrote: refused like a directory, and its target is left alone
        os.makedirs(os.path.dirname(self.path(AGENT_UNIT)))
        # the target carries this home's mark: only the regular-file check refuses it (a followed link would pass otherwise)
        target = os.path.join(self.tmp, "elsewhere.service")
        mine = f"{sserve.MARK}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/usr/bin/someone-else\n"
        with open(target, "w") as f:
            f.write(mine)
        os.symlink(target, self.path(AGENT_UNIT))
        with self.assertRaises(c.PolicyError):
            self.install(port=8080)
        self.assertTrue(os.path.islink(self.path(AGENT_UNIT)))
        self.assertEqual(read_text(target), mine)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.ctl.assert_not_called()

    def test_no_systemctl_is_refused_and_nothing_is_written(self):
        with mock.patch("shutil.which", return_value=None):
            with self.assertRaises(c.PolicyError):
                self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))


class Systemd(InstallCase):
    def test_reloads_then_enables_and_restarts_the_hub(self):
        self.install(port=8080)
        # the bus precheck runs before any unit is written (T-12236 review), then the reload, enable and restart
        self.assertEqual(self.ctl.call_args_list[:4],
                         [mock.call("show-environment"), mock.call("daemon-reload"), mock.call("enable", HUB_UNIT),
                          mock.call("restart", HUB_UNIT)])

    def test_the_agent_is_enabled_only_once_it_has_enrolled(self):
        r = self.install(port=8080)
        self.assertFalse(r["agent_enabled"])
        self.assertNotIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertTrue(any("factory agent" in n and "ENROLLMENT_TOKEN" in n for n in r["notes"]), r["notes"])

        self.ctl.reset_mock()
        self.enroll()
        r = self.install(port=8080)
        self.assertTrue(r["agent_enabled"])
        self.assertIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertIn(mock.call("restart", AGENT_UNIT), self.ctl.call_args_list)

    def test_a_token_in_the_environment_enrolls_this_machine_during_install(self):
        # T-12236: a first-time install starts the agent too; the token is used here and never written into a unit
        reply = {"machine_id": "m-new", "token": "machine-token-new"}

        def post(self_, path, body, auth=True):  # the hub proves the enrollment token first (T-13545)
            if path.endswith("/enroll/challenge"):
                return {"proof": machines.proof(ENROLL, machines.ENROLL_MAC_ID, body["nonce"])}
            return reply

        with mock.patch.object(agent.Client, "post", post):
            r = self.install(port=8080)
        self.assertTrue(r["agent_enabled"])
        self.assertIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertNotIn(ENROLL, read_text(self.path(AGENT_UNIT)))
        self.assertEqual(agent.load_state(self.state)["machine_id"], "m-new")

    def hub_store(self, orgs=("acme",)):
        """A data folder whose Factory store holds one org per name, each with an owner."""
        from sampo.factory import authn
        data = os.path.join(self.tmp, "hubdata")
        os.makedirs(data, exist_ok=True)
        store = st.Store(os.path.join(data, fserve.DB_NAME))
        authn.ensure_schema(store)
        for name in orgs:
            with store.tx() as db:
                oid = st.new_id()
                db.execute("INSERT INTO orgs (id, name, created_at) VALUES (?, ?, ?)", (oid, name, st._now()))
        store.close()
        return data

    def minted_install(self, data, **kw):
        """An install with no enrollment token in the shell; returns (result, the enrollment tokens the agent posted)."""
        posted = []
        hub = st.Store(os.path.join(data, fserve.DB_NAME))  # the hub's own answer to the enrollment challenge (T-13545)
        self.addCleanup(hub.close)

        def post(self_, path, body, auth=True):
            if path.endswith("/enroll/challenge"):
                return {"proof": machines.Machines(hub).enroll_challenge(body["ref"], body["nonce"])}
            if path.endswith("/enroll"):
                posted.append(body.get("enrollment_token"))
            return {"machine_id": "m-new", "token": "machine-token-new"}
        with mock.patch.dict(os.environ):
            os.environ.pop("SAMPO_FACTORY_ENROLLMENT_TOKEN", None)
            with mock.patch.object(agent.Client, "post", post):
                return self.install(port=8080, data=data, **kw), posted

    def test_install_with_no_token_mints_one_from_the_local_hubs_only_org(self):
        """T-12719: against a hub on this machine, one command starts both: the install mints the enrollment token."""
        data = self.hub_store()
        r, posted = self.minted_install(data)
        self.assertTrue(r["agent_enabled"])
        self.assertIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertEqual(len(posted), 1)
        self.assertTrue(posted[0] and posted[0] != ENROLL)
        self.assertNotIn(posted[0], read_text(self.path(AGENT_UNIT)))  # never written into a unit
        store = st.Store(os.path.join(data, fserve.DB_NAME))  # a real enrollment token of that org
        self.addCleanup(store.close)
        self.assertTrue(machines.Machines(store).enroll(posted[0], "box")["token"])

    def test_install_names_the_org_when_the_store_holds_several_and_refuses_when_it_cannot_choose(self):
        data = self.hub_store(orgs=("acme", "beta"))
        with mock.patch.dict(os.environ):
            os.environ.pop("SAMPO_FACTORY_ENROLLMENT_TOKEN", None)
            with self.assertRaises(ValueError) as ctx:
                self.install(port=8080, data=data)
        self.assertIn("--org", str(ctx.exception))
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))  # still nothing written
        r, posted = self.minted_install(data, org="beta")
        self.assertTrue(r["agent_enabled"])
        self.assertEqual(len(posted), 1)
        with self.assertRaises(ValueError):  # an unenrolled machine (a fresh state file) and an org the store lacks
            self.minted_install(data, org="nowhere", state_path=os.path.join(self.tmp, "other", agent.STATE_NAME))

    def test_install_mints_nothing_for_a_hub_on_another_machine_or_with_no_store(self):
        data = self.hub_store()
        with mock.patch.dict(os.environ):
            os.environ.pop("SAMPO_FACTORY_ENROLLMENT_TOKEN", None)
            with self.assertRaises(ValueError):  # the hub is elsewhere: its store is not this folder
                self.install(port=8080, data=data, hub="https://factory.example")
            with self.assertRaises(ValueError):
                self.install(port=8080, data=os.path.join(self.tmp, "empty"))
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))

    def test_the_live_page_service_is_retired_once_the_hub_holds_the_report(self):
        self.enroll()
        with mock.patch.object(agent.Client, "post", return_value={"ok": True, "machine_id": "m-one"}) as post, \
                mock.patch.object(fserve, "_read_back", return_value=(True, "")):
            r = self.install(port=8080)
        self.assertTrue(post.call_args[0][0].endswith("/report"), post.call_args)
        self.assertIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("is stopped and disabled" in n for n in r["notes"]), r["notes"])

    def test_the_live_page_service_keeps_running_when_the_hub_does_not_confirm_the_report(self):
        self.enroll()
        # an exception item is raised, else returned; a bare {"ok": True} names no machine, so it is no store
        for outcome in (agent.HubError("down"), {}, {"ok": False}, {"ok": True}, {"ok": True, "machine_id": "m-other"}):
            self.ctl.reset_mock()
            with mock.patch.object(agent.Client, "post", side_effect=[outcome]):
                r = self.install(port=8080)
            self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False),
                             self.ctl.call_args_list)
            self.assertTrue(any("still runs" in n for n in r["notes"]), r["notes"])

    def test_an_enroll_whose_state_cannot_be_saved_is_not_enrolled(self):
        # T-12236: a state file that cannot be written is no enrollment: no agent unit, the live page keeps its report
        reply = {"machine_id": "m-new", "token": "machine-token-new"}
        with mock.patch.object(agent.Client, "post", return_value=reply), \
                mock.patch.object(agent, "save_state", side_effect=OSError("read-only")):
            r = self.install(port=8080)
        self.assertFalse(r["agent_enabled"])
        self.assertNotIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("did not enroll" in n for n in r["notes"]), r["notes"])

    def test_a_hub_that_does_not_come_up_on_its_port_is_refused_before_the_agent_or_the_live_page_changes(self):
        self.enroll()
        with mock.patch.object(fserve, "_hub_answers", return_value=False), self.assertRaises(ValueError):
            self.install(port=8080)
        self.assertNotIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_a_reply_without_a_token_does_not_crash_the_enroll(self):
        # the hub's enroll reply is read as a dict: a short one is a failed enroll with a note, not a traceback
        with mock.patch.object(agent.Client, "post", return_value={}):
            r = self.install(port=8080)
        self.assertFalse(r["agent_enabled"])
        self.assertTrue(any("did not enroll" in n for n in r["notes"]), r["notes"])
        self.assertFalse(os.path.exists(self.state))

    def test_the_hub_url_is_recorded_for_watch(self):
        self.install(port=9191)
        with open(os.path.join(c.state_dir(), fserve.HUB_URL_FILE)) as f:
            self.assertEqual(f.read().strip(), "http://127.0.0.1:9191")

    def test_an_unenrolled_agent_left_from_an_earlier_install_is_disabled(self):
        self.enroll()
        self.install(port=8080)
        os.remove(self.state)
        self.ctl.reset_mock()
        self.install(port=8080)
        self.assertIn(mock.call("disable", "--now", AGENT_UNIT, check=False), self.ctl.call_args_list)


class Verb(InstallCase):
    def test_the_verb_prints_the_factory_address_and_exits_zero(self):
        buf = io.StringIO()
        self.assertEqual(fserve.run_install(port=8080, state_path=self.state, out=buf), 0)
        self.assertIn("http://127.0.0.1:8080", buf.getvalue())

    def test_the_verb_refuses_a_bad_hub_with_exit_two(self):
        buf = io.StringIO()
        self.assertEqual(fserve.run_install(port=8080, hub="http://factory.example.org", state_path=self.state,
                                            out=buf), 2)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))


class Listener:
    """A server on loopback in this process that answers every GET with one status and body: a stand-in hub, or an
    impostor on a port (T-12236 review)."""

    def __init__(self, status, body):
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                self.send_response(outer.status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(outer.body)))
                self.end_headers()
                self.wfile.write(outer.body)

        self.status, self.body = status, body
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class HubProbe(InstallCase):
    def hub_unit(self, main_pid):
        """systemctl's answers for the hub unit: active, with the given MainPID."""
        def ctl(*args, check=True):
            if args[:1] == ("is-active",):
                return mock.Mock(stdout="active\n")
            if args[:1] == ("show",):
                return mock.Mock(stdout=f"{main_pid}\n")
            return mock.Mock(stdout="", returncode=0)
        self.ctl.side_effect = ctl

    def test_the_hub_is_only_the_server_that_answers_its_session_route_with_its_json(self):
        # the probe answers from this process, which is the hub unit's MainPID here
        self.hub_unit(os.getpid())
        for status, body, want in ((200, b"<html>not the hub</html>", False), (401, b'{"active": false}', False),
                                   (200, b'{"active": false}', True)):
            srv = Listener(status, body)
            self.addCleanup(srv.close)
            self.assertIs(REAL_HUB_ANSWERS(srv.url, tries=1, pause=0), want, (status, body))

    def test_a_listener_the_hub_unit_does_not_run_is_not_the_hub(self):
        # T-12236 review: the enrollment token is sent to whatever answers the hub URL, so a copy of the hub's reply
        # is not proof: the socket on the hub's port must belong to the hub unit's main process
        srv = Listener(200, b'{"active": false}')
        self.addCleanup(srv.close)
        self.hub_unit(os.getppid())  # a process that holds no socket on this port
        self.assertFalse(REAL_HUB_ANSWERS(srv.url, tries=1, pause=0, port=srv.port))
        self.hub_unit(os.getpid())
        self.assertTrue(REAL_HUB_ANSWERS(srv.url, tries=1, pause=0, port=srv.port))

    def test_a_missing_user_bus_is_refused_before_any_unit_is_written(self):
        # T-12236 review: the bus precheck runs before the units are written, so a refused install leaves none behind
        def ctl(*args, check=True):
            if args[:1] in (("show-environment",), ("daemon-reload",)):
                raise c.PolicyError("no user bus")
            return mock.Mock(stdout="", returncode=0)
        self.ctl.side_effect = ctl
        with self.assertRaises(c.PolicyError):
            self.install(port=8080)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))

    def test_an_unwritable_state_folder_is_refused_before_the_token_is_spent(self):
        with mock.patch.object(agent.Client, "post") as post, mock.patch("os.access", return_value=False):
            r = self.install(port=8080)
        self.assertFalse(post.called)  # the single-use token is never sent to the hub
        self.assertFalse(r["agent_enabled"])
        self.assertTrue(any("not writable" in n for n in r["notes"]), r["notes"])


class RemoteInstall(InstallCase):
    """T-14680: the remote URL is a fixture. Use the actual client, hub routes and a separate in-memory store."""
    url = "https://factory.example:9443/hub"

    def setUp(self):
        super().setUp()
        self.hub = st.Store(":memory:")
        self.addCleanup(self.hub.close)
        token = machines.Machines(self.hub).issue_enrollment("acme")
        self.snapshot = {"sessions": [{"id": "s"}], "lanes": [{"task": "t"}], "tasks": {"active": 1},
                         "trains": [{"id": "train"}], "usage": [{"id": "u", "project": "p", "provider": "unknown",
                                                                "tokens_in": 1, "tokens_out": 2, "cost_usd": 0.25}]}
        self.routes = api.route_table(fserve.MODULES)
        self.posts = []
        self.old_hub = False
        for patch in (mock.patch.dict(os.environ, {"SAMPO_FACTORY_ENROLLMENT_TOKEN": token}),
                      mock.patch.object(agent, "_live_report", return_value=self.snapshot),
                      mock.patch.object(agent.Client, "post", REAL_POST),
                      mock.patch.object(agent._OPENER, "open", side_effect=self.open)):
            patch.start()
            self.addCleanup(patch.stop)
        self.ctl.side_effect = systemctl_live(True)

    def open(self, req, timeout):
        self.assertTrue(req.full_url.startswith(self.url + "/api/"))
        path = req.full_url[len(self.url):]
        bearer = req.get_header("Authorization")
        self.posts.append((path.rsplit("/", 1)[-1], bool(bearer)))
        ctx = api.Ctx(self.hub, None, bearer=bearer)
        route = next(r for r in self.routes if r.method == "POST" and r.match(path) is not None)
        status, reply = route.handler(ctx, route.match(path), json.loads(req.data))
        if status != 200:
            error = urllib.error.HTTPError(req.full_url, status, "fixture refused", {}, io.BytesIO())
            self.addCleanup(error.close)
            raise error
        if self.old_hub:
            reply.pop("verified", None)
        answer = io.BytesIO(json.dumps(reply).encode())
        answer.status = status
        return answer

    def test_help_distinguishes_a_remote_agent_from_a_local_reverse_proxy(self):
        # Both commands are entry points for configuring Host forwarding. A remote URL
        # by itself must never be advertised as permission to install a local hub.
        def help_text(*args):
            return " ".join(self.fm("factory", *args, "--help").stdout.split())

        overview = help_text()
        self.assertIn("--local-hub", overview)
        self.assertIn("loopback", overview)
        serving = help_text("serve")
        self.assertIn("--allow-host", serving)
        self.assertIn("--local-hub", serving)
        install = help_text("install")
        self.assertIn("--local-hub", install)
        self.assertIn("reverse proxy", install.lower())
        self.assertIn("https", install.lower())
        self.assertFalse(self.posts)

    def test_refused_http_responses_close_before_a_retry_or_a_reported_error(self):
        for probe in (False, True):
            with self.subTest(probe=probe):
                body = io.BytesIO(b"untrusted response")
                error = urllib.error.HTTPError(self.url, 401, "refused", {}, body)
                self.addCleanup(error.close)
                with mock.patch.object(agent._OPENER, "open", side_effect=error):
                    if probe:
                        self.assertFalse(REAL_HUB_ANSWERS(self.url, tries=1, pause=0))
                    else:
                        with self.assertRaises(agent.HubError) as caught:
                            agent.Client(self.url).post("/report", {})
                        self.assertEqual(caught.exception.status, 401)
                        self.assertNotIn("untrusted response", str(caught.exception))
                self.assertTrue(body.closed)

    def test_only_the_agent_installs_and_the_remote_store_replaces_the_live_page(self):
        for first in (True, False):  # initial enrollment and saved enrollment
            self.ctl.reset_mock()
            self.posts.clear()
            # A remote-only install must not configure a local proxy or consult a local store.
            with mock.patch.object(fserve, "_read_back", return_value=(True, "")) as local_store, \
                    mock.patch.object(api, "host_of", wraps=api.host_of) as proxy_host:
                result = self.install(hub=self.url)
            local_store.assert_not_called()
            proxy_host.assert_not_called()
            self.assertEqual(result["units"], [self.path(AGENT_UNIT)])
            self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
            self.assertFalse(any(HUB_UNIT in call.args for call in self.ctl.call_args_list))
            # T-14163: the hub proves who it is before it gets the enrollment token, and again before the machine's own
            self.assertEqual(self.posts, ([("challenge", False), ("enroll", False)] if first else []) +
                             [("challenge", False), ("report", True)])
            self.assertIn(mock.call("restart", AGENT_UNIT), self.ctl.call_args_list)
            self.assertIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertEqual(self.hub.query("SELECT id FROM usage_rows"), [("u",)])
        self.assertEqual(machines.Machines(self.hub).list("acme")[0]["sessions"], self.snapshot["sessions"])

    def test_a_non_loopback_install_cannot_use_a_local_org_as_enrollment(self):
        # --local-hub enables proxy forwarding. It cannot mint an enrollment
        # for a non-loopback URL, so do not send the operator to --org.
        with mock.patch.dict(os.environ), mock.patch.object(fserve, "_local_org") as local_org:
            os.environ.pop("SAMPO_FACTORY_ENROLLMENT_TOKEN", None)
            for proxy in (False, True):
                with self.subTest(proxy=proxy):
                    with self.assertRaisesRegex(ValueError, "SAMPO_FACTORY_ENROLLMENT_TOKEN") as err:
                        self.install(hub=self.url, local_hub=proxy, org="acme")
                    message = str(err.exception)
                    self.assertIn("on the hub machine", message)
                    self.assertIn("sampo factory token enroll --org NAME", message)
                    self.assertIn("on this machine", message)
                    self.assertNotIn("--org", message.replace("sampo factory token enroll --org NAME", ""))
        local_org.assert_not_called()
        self.assertEqual(self.posts, [])
        self.ctl.assert_not_called()

    def test_a_remote_reinstall_keeps_the_enrollment_it_already_read(self):
        # T-14680: a second read can fail transiently. With another enrollment available in
        # the shell, treating that as a first install would register the same machine twice.
        hub = machines.Machines(self.hub)
        saved = hub.enroll(hub.issue_enrollment("acme"), "existing machine")
        agent.save_state(self.state, saved)
        with mock.patch.object(agent, "load_state", side_effect=[saved, None]) as read:
            self.install(hub=self.url)
        read.assert_called_once_with(self.state)
        self.assertEqual(self.posts, [("challenge", False), ("report", True)])
        self.assertEqual(agent.load_state(self.state)["machine_id"], saved["machine_id"])
        self.assertEqual(len(hub.list("acme")), 1)
        self.assertIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_an_ack_without_the_remote_rows_keeps_the_live_page(self):
        with mock.patch.object(machines.usage, "record_report", return_value=0):
            result = self.install(hub=self.url)
        self.assertEqual(self.posts[-1], ("report", True))
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("remote" in n and "still runs" in n for n in result["notes"]), result["notes"])

    def test_a_legacy_ack_without_a_read_back_keeps_the_live_page(self):
        self.old_hub = True
        out = io.StringIO()
        self.assertEqual(fserve.run_install(hub=self.url, state_path=self.state, out=out), 0)
        self.assertIn("still runs", out.getvalue())
        self.assertNotIn(HUB_UNIT, out.getvalue())
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_a_remote_object_is_not_an_empty_list_of_trains(self):
        self.snapshot["trains"] = []
        with self.hub.tx() as db:
            db.execute("""CREATE TRIGGER corrupt_trains AFTER UPDATE OF report ON machines
                          BEGIN UPDATE machines SET report = json_set(NEW.report, '$.trains', json('{}'))
                          WHERE id = NEW.id; END""")
        self.install(hub=self.url)
        self.assertEqual(self.posts[-1], ("report", True))
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_a_remote_session_dropped_in_storage_keeps_the_live_page(self):
        with self.hub.tx() as db:
            db.execute("""CREATE TRIGGER drop_session AFTER UPDATE OF report ON machines
                          BEGIN UPDATE machines SET report = json_set(NEW.report, '$.sessions', json('[]'))
                          WHERE id = NEW.id; END""")
        self.install(hub=self.url)
        self.assertEqual(self.posts[-1], ("report", True))
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_a_remote_401_without_proof_cannot_collect_or_delete_the_saved_token(self):
        self.enroll()  # credentials from a different hub
        before = agent.load_state(self.state)
        with self.assertRaisesRegex(ValueError, "identity"):
            self.install(hub=self.url)
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))
        self.assertEqual(self.posts, [("challenge", False)])
        self.assertEqual(agent.load_state(self.state), before)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)

    def test_a_remote_probe_checks_the_https_session_without_a_local_listener(self):
        with mock.patch.object(agent._OPENER, "open") as opened:
            opened.return_value.__enter__.return_value.status = 200
            opened.return_value.__enter__.return_value.read.return_value = b'{"active":false}'
            self.assertTrue(REAL_HUB_ANSWERS(self.url, tries=1, pause=0))
            opened.assert_called_once_with(self.url + "/api/v1/session", timeout=2)
            self.ctl.assert_not_called()

    def test_a_failed_remote_probe_changes_no_unit_and_sends_nothing(self):
        fserve._hub_answers.return_value = False
        with self.assertRaisesRegex(ValueError, "remote"):
            self.install(hub=self.url)
        self.assertFalse(self.posts)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))


class ReadBack(InstallCase):
    def store(self, report, usage_ids):
        """A Factory store holding one machine's stored report and usage rows, as the hub writes them."""
        data = os.path.join(self.tmp, "fdata")
        os.makedirs(data, exist_ok=True)
        s = st.Store(os.path.join(data, fserve.DB_NAME))
        try:
            with s.tx() as db:
                db.execute("CREATE TABLE IF NOT EXISTS machines (id TEXT PRIMARY KEY, report TEXT)")
                db.execute("CREATE TABLE IF NOT EXISTS usage_rows (machine TEXT, id TEXT)")
                db.execute("INSERT INTO machines (id, report) VALUES (?, ?)", ("m-one", json.dumps(report)))
                for u in usage_ids:
                    db.execute("INSERT INTO usage_rows (machine, id) VALUES (?, ?)", ("m-one", u))
        finally:
            s.close()
        return data

    def test_the_live_page_stays_when_the_factory_store_lacks_the_posted_rows(self):
        # T-12236 review: the hub's ack is not the proof; the Factory's own store must hold the same rows
        self.enroll()
        snap = {"lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1}, "usage": [{"id": "u1"}]}
        ok_post = {"ok": True, "machine_id": "m-one"}
        held = self.store({"lanes": [], "trains": [], "tasks": {"active": 1}}, [])  # no lane, no usage row
        with mock.patch.object(agent, "_live_report", return_value=snap), \
                mock.patch.object(agent.Client, "post", return_value=ok_post):
            r = self.install(port=8080, data=held)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("still runs" in n for n in r["notes"]), r["notes"])

    def test_the_live_page_stays_when_the_stored_report_dropped_its_sessions(self):
        # T-12236 intent review: the overview's session counts come from the stored report's sessions, so a store that
        # kept the lanes, trains, tasks and usage but dropped the sessions is not yet the live page's equal
        self.enroll()
        snap = {"sessions": [{"id": "s-1"}], "lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1},
                "usage": [{"id": "u1"}]}
        held = self.store({"lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1}}, ["u1"])
        with mock.patch.object(agent, "_live_report", return_value=snap), \
                mock.patch.object(agent.Client, "post", return_value={"ok": True, "machine_id": "m-one"}):
            r = self.install(port=8080, data=held)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("still runs" in n for n in r["notes"]), r["notes"])

    def test_install_records_the_live_page_it_retired_so_uninstall_can_bring_it_back(self):
        self.enroll()
        self.ctl.side_effect = systemctl_live(True)  # the live page runs; systemctl disable --now succeeds
        with mock.patch.object(fserve, "_report_live", return_value=(True, "")):
            self.install(port=8080)
        self.assertTrue(os.path.exists(os.path.join(sserve.unit_dir(), fserve.LIVE_RETIRED_FILE)))

    def test_a_live_page_the_user_had_disabled_is_not_marked_for_uninstall(self):
        # T-12236 review: install stops only a live page that runs; uninstall must not start one the user turned off
        self.enroll()
        self.ctl.side_effect = systemctl_live(False)
        with mock.patch.object(fserve, "_report_live", return_value=(True, "")):
            r = self.install(port=8080)
        self.assertIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        with open(os.path.join(sserve.unit_dir(), fserve.LIVE_RETIRED_FILE)) as f:
            self.assertEqual(f.readline().strip(), "none")  # the marker is written, but uninstall has no page to bring back
        self.assertTrue(any("is stopped and disabled" in n for n in r["notes"]), r["notes"])

    def test_a_stored_report_with_the_same_counts_but_other_lanes_keeps_the_live_page(self):
        # T-12236 review: the store must hold the same rows, not merely the same number of them
        self.enroll()
        snap = {"lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1}, "usage": []}
        held = self.store({"lanes": [{"task": "t-2"}], "trains": [], "tasks": {"active": 1}}, [])
        with mock.patch.object(agent, "_live_report", return_value=snap), \
                mock.patch.object(agent.Client, "post", return_value={"ok": True, "machine_id": "m-one"}):
            r = self.install(port=8080, data=held)
        self.assertNotIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("still runs" in n for n in r["notes"]), r["notes"])

    def test_a_boolean_is_not_a_stored_task_count(self):
        # JSON true compares equal to 1 in Python but fails the hub's report contract.
        held = self.store({"tasks": {"active": True}}, [])
        ok, _ = fserve._read_back(held, "m-one", {"tasks": {"active": 1}})
        self.assertFalse(ok)

    def test_the_live_page_is_retired_when_the_factory_store_holds_the_rows(self):
        self.enroll()
        snap = {"lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1}, "usage": [{"id": "u1"}]}
        held = self.store({"lanes": [{"task": "t-1"}], "trains": [], "tasks": {"active": 1}}, ["u1"])
        with mock.patch.object(agent, "_live_report", return_value=snap), \
                mock.patch.object(agent.Client, "post", return_value={"ok": True, "machine_id": "m-one"}):
            r = self.install(port=8080, data=held)
        self.assertIn(mock.call("disable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("is stopped and disabled" in n for n in r["notes"]), r["notes"])

    def test_a_401_on_the_saved_enrollment_forgets_it_and_the_agent_stays_off(self):
        # a state file from a previous hub: the hub answers 401, so the install does not treat the machine as enrolled
        self.enroll()
        with mock.patch.object(agent.Client, "post", side_effect=agent.HubError("401", status=401)):
            r = self.install(port=8080)
        self.assertFalse(r["agent_enabled"])
        self.assertFalse(os.path.exists(self.state))
        self.assertNotIn(mock.call("enable", AGENT_UNIT), self.ctl.call_args_list)


class Uninstall(InstallCase):
    def test_uninstall_brings_back_the_live_page_only_when_install_retired_it_and_removes_the_factory_files(self):
        # T-12236 review: install disabled sampo-live.service; uninstall re-enables it, and the hub URL and the machine
        # token that install left in the state folder go
        agent.save_state(agent.default_state_path(), {"machine_id": "m-one", "token": "machine-token-one"})
        self.ctl.side_effect = systemctl_live(True)  # the live page runs; systemctl disable --now succeeds
        with mock.patch.object(fserve, "_report_live", return_value=(True, "")):
            self.install(port=8080, state_path=agent.default_state_path())
        self.assertTrue(os.path.exists(os.path.join(c.state_dir(), fserve.HUB_URL_FILE)))
        self.ctl.reset_mock()
        self.ctl.side_effect = None
        self.ctl.return_value = mock.Mock(returncode=0, stdout="")
        notes = fserve.restore_live_page()
        self.assertIn(mock.call("enable", "--now", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertTrue(any("re-enabled" in n for n in notes), notes)
        self.assertFalse(os.path.exists(os.path.join(c.state_dir(), fserve.HUB_URL_FILE)))
        self.assertFalse(os.path.exists(agent.default_state_path()))
        self.assertFalse(os.path.exists(os.path.join(sserve.unit_dir(), fserve.LIVE_RETIRED_FILE)))

    def test_uninstall_finds_what_install_recorded_when_its_shell_has_other_folders(self):
        # T-12236 review: install wrote its agent state and hub URL under one state folder; the uninstall runs with another
        self.enroll()
        self.ctl.side_effect = systemctl_live(True)
        with mock.patch.object(fserve, "_report_live", return_value=(True, "")):
            self.install(port=8080)
        self.assertTrue(os.path.exists(self.state))
        self.ctl.side_effect = systemctl_live(False)
        with mock.patch.object(c, "state_dir", return_value=os.path.join(self.tmp, "other-state")):
            notes = fserve.restore_live_page()
        self.assertTrue(any("re-enabled" in n for n in notes), notes)
        self.assertFalse(os.path.exists(self.state))
        self.assertFalse(os.path.exists(os.path.join(sserve.unit_dir(), fserve.LIVE_RETIRED_FILE)))
        self.assertFalse(os.path.exists(os.path.join(c.state_dir(), fserve.HUB_URL_FILE)))

    def test_uninstall_leaves_the_live_page_alone_when_install_never_retired_it(self):
        self.ctl.reset_mock()
        fserve.restore_live_page()
        self.assertFalse(any(call.args[:1] == ("enable",) and fserve.LIVE_UNIT in call.args
                             for call in self.ctl.call_args_list), self.ctl.call_args_list)

    def test_a_live_page_that_only_ran_is_started_again_and_never_enabled(self):
        # T-12236 review: a page the user disabled but left running is stopped by install and started again, not enabled
        self.enroll()
        self.ctl.side_effect = lambda *a, check=True: mock.Mock(
            returncode=0, stdout={"is-enabled": "disabled", "is-active": "active"}.get(a[0], ""))
        with mock.patch.object(fserve, "_report_live", return_value=(True, "")):
            self.install(port=8080)
        self.ctl.reset_mock()
        self.ctl.side_effect = None
        self.ctl.return_value = mock.Mock(returncode=0, stdout="")
        notes = fserve.restore_live_page()
        self.assertIn(mock.call("start", fserve.LIVE_UNIT, check=False), self.ctl.call_args_list)
        self.assertFalse(any(call.args[:1] == ("enable",) for call in self.ctl.call_args_list), self.ctl.call_args_list)
        self.assertTrue(any("started again" in n for n in notes), notes)

    def test_a_relative_line_in_the_marker_deletes_nothing_in_the_current_folder(self):
        # T-12236 adversary: the marker's paths are install's absolute ones; a relative line names no file of install's
        os.makedirs(os.path.dirname(self.path(fserve.LIVE_RETIRED_FILE)), exist_ok=True)
        with open(self.path(fserve.LIVE_RETIRED_FILE), "w") as f:
            f.write("none\nkeep.txt\n")
        here = os.getcwd()
        os.chdir(self.tmp)
        self.addCleanup(os.chdir, here)
        with open(os.path.join(self.tmp, "keep.txt"), "w") as f:
            f.write("mine\n")
        fserve.restore_live_page()
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "keep.txt")))

    def test_a_marker_line_naming_a_file_install_never_writes_deletes_nothing(self):
        # T-12236 adversary: the marker is a plain file; an absolute line naming any other file must not remove it
        os.makedirs(os.path.dirname(self.path(fserve.LIVE_RETIRED_FILE)), exist_ok=True)
        other = os.path.join(self.tmp, "notes.txt")
        with open(other, "w") as f:
            f.write("mine\n")
        with open(self.path(fserve.LIVE_RETIRED_FILE), "w") as f:
            f.write(f"none\n{other}\n")
        fserve.restore_live_page()
        self.assertTrue(os.path.exists(other))

    def test_uninstall_without_an_install_marker_keeps_a_hand_made_enrollment(self):
        # T-12236 review: an agent enrolled by hand is not install's to remove: no marker, no removal
        agent.save_state(agent.default_state_path(), {"machine_id": "m-hand", "token": "machine-token-hand"})
        fserve.restore_live_page()
        self.assertTrue(os.path.exists(agent.default_state_path()))

    def test_the_hub_and_agent_units_are_found_and_removed(self):
        self.install(port=8080)
        found = fserve.factory_units()
        self.assertEqual(set(found), {HUB_UNIT, AGENT_UNIT})
        fserve.remove_factory_units(found)
        self.assertFalse(os.path.exists(self.path(HUB_UNIT)))
        self.assertFalse(os.path.exists(self.path(AGENT_UNIT)))
        self.assertIn(mock.call("daemon-reload", check=False), self.ctl.call_args_list)


class TokenEnroll(ForemanTestCase):
    """T-12762: `sampo factory token enroll --org NAME` is how an owner gets a machine enrollment token; before it,
    machines.issue_enrollment had no caller, so no machine could enroll."""

    def setUp(self):
        super().setUp()
        self.data = os.path.join(self.tmp, "fdata")

    def run_token(self, cmd, **kw):
        out, err = io.StringIO(), io.StringIO()
        args = argparse.Namespace(token_cmd=cmd, data=self.data, **kw)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = fserve.cmd_token(args)
        return code, out.getvalue(), err.getvalue()

    def test_an_issued_enrollment_token_enrolls_one_machine_once(self):
        self.assertEqual(self.run_token("new", org="acme", member="owner")[0], 0)
        code, out, _ = self.run_token("enroll", org="acme")
        self.assertEqual(code, 0)
        secret = out.strip().splitlines()[-1]
        store = st.Store(os.path.join(self.data, fserve.DB_NAME))
        self.addCleanup(store.close)
        got = machines.Machines(store).enroll(secret, "box")
        self.assertTrue(got["machine_id"] and got["token"])
        with self.assertRaises(machines.Denied):  # once only
            machines.Machines(store).enroll(secret, "box2")

    def test_an_unknown_org_is_refused_with_exit_two(self):
        self.assertEqual(self.run_token("new", org="acme", member="owner")[0], 0)
        code, out, err = self.run_token("enroll", org="other")
        self.assertEqual(code, 2)
        self.assertIn("no org named other", err)
        self.assertEqual(out, "")

    def test_no_store_is_refused_and_none_is_created(self):
        code, out, err = self.run_token("enroll", org="acme")
        self.assertEqual(code, 2)
        self.assertIn("token new", err)
        self.assertFalse(os.path.exists(os.path.join(self.data, fserve.DB_NAME)))

    def test_recover_gives_an_owner_a_new_token_when_the_first_is_lost(self):
        """B1 (T-13537 audit): `token new` is refused once any token exists, so a lost owner token had no way back."""
        code, out, _ = self.run_token("new", org="acme", member="owner")
        first = out.strip().splitlines()[-1]
        code, out, err = self.run_token("new", org="acme", member="owner")
        self.assertEqual(code, 2)
        self.assertIn("token recover", err)  # the refusal says the way back
        code, out, err = self.run_token("recover", org="acme", member="owner")
        self.assertEqual((code, err), (0, ""))
        second = out.strip().splitlines()[-1]
        self.assertNotEqual(first, second)
        store = st.Store(os.path.join(self.data, fserve.DB_NAME))
        self.addCleanup(store.close)
        from sampo.factory import authz
        self.assertEqual(authz.authenticate(store, "Bearer " + second).scopes, authz.ROLES["owner"])
        self.assertEqual(len(store.query("SELECT 1 FROM audit WHERE action = ?", (authz.RECOVER_ACTION,))), 1)

    def test_recover_refuses_what_it_cannot_name_and_creates_no_store(self):
        code, _, err = self.run_token("recover", org="acme", member="owner")  # no store at all
        self.assertEqual(code, 2)
        self.assertIn("token new", err)
        self.assertFalse(os.path.exists(os.path.join(self.data, fserve.DB_NAME)))
        self.run_token("new", org="acme", member="owner")
        for kw, word in (({"org": "other", "member": "owner"}, "no org"), ({"org": "acme", "member": "nobody"}, "no member")):
            code, out, err = self.run_token("recover", **kw)
            self.assertEqual((code, out), (2, ""))
            self.assertIn(word, err)

    def test_the_owner_check_and_the_issue_share_one_transaction(self):
        """T-13551 review: recover_token read the member's role in one transaction and issued in another, so a member
        demoted in between still got an owner token. The issue now runs inside the transaction that read the role."""
        from sampo.factory import authn, authz
        self.run_token("new", org="acme", member="owner")
        store = st.Store(os.path.join(self.data, fserve.DB_NAME))
        self.addCleanup(store.close)
        depth = []
        real = authz.recover_owner

        def spy(s, *a, **kw):
            depth.append(s._depth)
            return real(s, *a, **kw)

        with mock.patch.object(authz, "recover_owner", spy):
            authn.recover_token(store, "acme", "owner")
        self.assertEqual(len(depth), 1)
        self.assertGreater(depth[0], 0, "recover_owner ran outside the transaction that read the role")

    def test_a_refusal_inside_the_recovery_is_still_audited(self):
        """The Denied from recover_owner (bad input) reaches the caller as ValueError, and its audit row is kept."""
        from sampo.factory import authn, authz
        self.run_token("new", org="acme", member="owner")
        store = st.Store(os.path.join(self.data, fserve.DB_NAME))
        self.addCleanup(store.close)
        with self.assertRaises(ValueError):
            authn.recover_token(store, "acme", "owner", ttl=0)
        rows = store.query("SELECT detail FROM audit WHERE action = ?", (authz.DENIED_ACTION,))
        self.assertTrue(any("bad_input" in r[0] for r in rows), rows)

    def test_open_makes_one_link_for_the_owners_live_token_and_refuses_another_member(self):
        self.assertEqual(self.run_token("new", org="acme", member="owner")[0], 0)
        out = io.StringIO()
        with mock.patch("webbrowser.open", return_value=False) as browser, contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(io.StringIO()), mock.patch.dict(os.environ):
            os.environ.pop("SSH_CONNECTION", None)
            code = fserve.cmd_open(argparse.Namespace(org="acme", member="owner", port=8080, data=self.data))
        self.assertEqual(code, 0)
        url = out.getvalue().strip().splitlines()[-1]
        self.assertRegex(url, r"^http://127\.0\.0\.1:8080/open/[A-Za-z0-9_-]{40,}$")
        browser.assert_called_once()
        self.assertNotIn(url.rsplit("/", 1)[1], str(browser.call_args), "the link is on no command line")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code = fserve.cmd_open(argparse.Namespace(org="acme", member="nobody", port=8080, data=self.data))
        self.assertEqual(code, 2)
        self.assertIn("no live owner token", err.getvalue())

    def test_open_needs_no_name_with_one_owner_and_names_the_choices_with_two(self):  # T-14776: one word signs the owner in
        def opened(**kw):
            out, err = io.StringIO(), io.StringIO()
            with mock.patch("webbrowser.open", return_value=False), mock.patch.dict(os.environ), contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(err):
                os.environ.pop("SSH_CONNECTION", None)
                code = fserve.cmd_open(argparse.Namespace(**{"org": None, "member": None, "port": 8080, "data": self.data, **kw}))
            return code, out.getvalue(), err.getvalue()
        self.assertEqual(self.run_token("new", org="acme", member="owner")[0], 0)
        code, out, _ = opened()
        self.assertEqual(code, 0)
        self.assertIn("for owner in acme", out)
        store = fserve.open_store(os.path.join(self.data, fserve.DB_NAME))
        try:
            with store.tx() as db:
                db.execute("INSERT INTO members (id, org_id, name, role, created_at) SELECT 'mem_second', id, 'Ann Lee', "
                           "'owner', 0 FROM orgs")
        finally:
            store.close()
        self.assertEqual(self.run_token("recover", org="acme", member="Ann Lee")[0], 0)
        code, _, err = opened()
        self.assertEqual(code, 2)
        self.assertIn("--org acme --member 'Ann Lee'", err)
        self.assertEqual(opened(member="Ann Lee")[0], 0)

    def test_open_over_ssh_prints_the_tunnel_and_opens_no_browser_here(self):  # T-14776: a hub on another machine
        self.assertEqual(self.run_token("new", org="acme", member="owner")[0], 0)
        out = io.StringIO()
        with mock.patch("webbrowser.open") as browser, contextlib.redirect_stdout(out), \
                mock.patch.dict(os.environ, {"SSH_CONNECTION": "192.0.2.7 50000 192.0.2.10 2222"}):
            code = fserve.cmd_open(argparse.Namespace(org=None, member=None, port=8090, data=self.data))
        self.assertEqual(code, 0)
        browser.assert_not_called()  # a text browser here would use the link up
        self.assertRegex(out.getvalue(), r"ssh -N -L 8090:127\.0\.0\.1:8090 -p 2222 \S+@192\.0\.2\.10\n")
        self.assertRegex(out.getvalue().strip().splitlines()[-1], r"^http://127\.0\.0\.1:8090/open/[A-Za-z0-9_-]{40,}$")

    def test_the_printed_ssh_command_holds_no_text_of_a_tampered_connection(self):
        good = fserve._tunnel_command("192.0.2.7 50000 2001:db8::5 22".split(), 8080)
        self.assertRegex(good, r"^ssh -N -L 8080:127\.0\.0\.1:8080 '?[\w.-]+@2001:db8::5'?$")
        for bad in ("a 1 $(id) 22", "a 1 192.0.2.10;id 22", "a 1 192.0.2.10 22;id", "a 1 192.0.2.10 0", "a 1 192.0.2.10", "x"):
            self.assertEqual(fserve._tunnel_command(bad.split(), 8080), "ssh -N -L 8080:127.0.0.1:8080 YOU@THIS-MACHINE", bad)
        with mock.patch("getpass.getuser", return_value="a;id"):
            self.assertIn("'a;id@192.0.2.10'", fserve._tunnel_command("a 1 192.0.2.10 22".split(), 8080))

    def test_the_open_verb_parses(self):
        from sampo import cli
        args = cli.build_parser().parse_args(["factory", "open", "--org", "acme", "--member", "sam", "--port", "9000"])
        self.assertEqual((args.factory_cmd, args.org, args.member, args.port), ("open", "acme", "sam", 9000))
        args = cli.build_parser().parse_args(["factory", "open"])  # the one owner needs no names
        self.assertEqual((args.org, args.member, args.port), (None, None, 8080))

    def test_the_recover_verb_parses(self):
        from sampo import cli
        args = cli.build_parser().parse_args(["factory", "token", "recover", "--org", "acme", "--member", "sam"])
        self.assertEqual((args.token_cmd, args.org, args.member), ("recover", "acme", "sam"))

    def test_a_factory_db_that_is_not_a_sqlite_file_is_exit_two_not_a_traceback(self):
        """T-12771: both token verbs build the Store before their try, so a damaged factory.db raised."""
        os.makedirs(self.data)
        with open(os.path.join(self.data, fserve.DB_NAME), "wb") as f:
            f.write(b"this is not a database " * 40)
        for cmd, kw in (("new", {"org": "acme", "member": "owner"}), ("enroll", {"org": "acme"})):
            code, out, err = self.run_token(cmd, **kw)
            self.assertEqual(code, 2, cmd)
            self.assertEqual(out, "", cmd)
            self.assertIn("sampo factory:", err, cmd)
            self.assertNotIn("Traceback", err, cmd)

    def test_the_verb_parses(self):
        from sampo import cli
        args = cli.build_parser().parse_args(["factory", "token", "enroll", "--org", "acme"])
        self.assertEqual((args.token_cmd, args.org), ("enroll", "acme"))


class MirroredEnv(InstallCase):
    """T-12766: the real CLI imports core first, and core.mirror_env moves every SAMPO_X to FOREMAN_X, so a direct
    os.environ.get("SAMPO_FACTORY_...") never saw what the user set (install always refused as not enrolled, and the
    agent unit could not find its hub). These run the mirror first, as the CLI does."""

    def mirrored(self, **names):
        env = mock.patch.dict(os.environ, names)
        env.start()
        self.addCleanup(env.stop)
        c.mirror_env(os.environ)

    def test_install_reads_a_mirrored_enrollment_token(self):
        self.mirrored(SAMPO_FACTORY_ENROLLMENT_TOKEN=ENROLL)
        self.assertNotIn("SAMPO_FACTORY_ENROLLMENT_TOKEN", os.environ)
        try:
            self.install()
        except ValueError as e:
            self.assertNotIn("is not set", str(e))

    def test_the_hub_url_and_data_folder_are_read_after_the_mirror(self):
        self.mirrored(SAMPO_FACTORY_HUB_URL="http://127.0.0.1:8080", SAMPO_FACTORY_DATA=os.path.join(self.tmp, "fd"))
        self.assertEqual(fserve.known_hub_url(), "http://127.0.0.1:8080")
        self.assertEqual(fserve.default_data(), os.path.join(self.tmp, "fd"))

    def test_the_units_get_the_mirrored_data_folder(self):
        self.mirrored(SAMPO_FACTORY_DATA=os.path.join(self.tmp, "fd"))
        lines, names = fserve._run_env()
        self.assertIn(f"Environment=SAMPO_FACTORY_DATA={os.path.join(self.tmp, 'fd')}", lines)
        self.assertIn("SAMPO_FACTORY_DATA", names)

    def test_install_notes_name_every_persisted_folder_after_mirroring(self):
        folder = os.path.join(self.tmp, "data with spaces")
        self.mirrored(SAMPO_FACTORY_DATA=folder, SAMPO_FACTORY_ENROLLMENT_TOKEN=ENROLL)
        result = self.install()
        note, = [s for s in result["notes"] if "folder variables" in s]
        self.assertIn("SAMPO_FACTORY_DATA", note)
        self.assertNotIn(folder, note)
        self.assertNotIn(ENROLL, note)
        for unit in (HUB_UNIT, AGENT_UNIT):
            text = read_text(self.path(unit))
            self.assertIn("Environment=" + sserve._arg("SAMPO_FACTORY_DATA=" + folder), text)
            self.assertNotIn(ENROLL, text)

    def test_the_agent_finds_its_hub_under_the_mirrored_name(self):
        seen = {}

        class Stop(Exception):
            pass

        def fake_agent(base_url, **kw):
            seen["url"], seen["token"] = base_url, kw.get("enrollment_token")
            raise Stop()
        with mock.patch.object(agent, "Agent", side_effect=fake_agent), self.assertRaises(Stop):
            agent.main(env={"FOREMAN_FACTORY_HUB_URL": "http://127.0.0.1:8080",
                            "FOREMAN_FACTORY_ENROLLMENT_TOKEN": ENROLL}, state_path=self.state)
        self.assertEqual(seen, {"url": "http://127.0.0.1:8080", "token": ENROLL})


class InstallWroteFiles(ForemanTestCase):
    """T-13195: `sampo uninstall` (restore_live_page, the one caller) removes only the files install wrote, each checked as
    a plain file before any read, whatever paths the marker names."""
    AGENT = json.dumps({"machine_id": "m-1", "token": "t-1"})
    URL = "http://127.0.0.1:8080"

    def setUp(self):
        super().setUp()
        self.state, self.units, self.other = (os.path.join(self.tmp, x) for x in ("state", "units", "other"))
        for d in (self.state, self.units, self.other):
            os.makedirs(d)
        for patcher in (mock.patch.object(c, "state_dir", return_value=self.state),
                        mock.patch.object(sserve, "unit_dir", return_value=self.units),
                        mock.patch.object(sserve, "_systemctl", return_value=mock.Mock(returncode=0, stdout=""))):
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)
        return path

    def uninstall(self, *paths, url=URL):
        """An uninstall whose marker names these paths: {path: whether it is still there}, and the notes."""
        self.write(os.path.join(self.units, fserve.LIVE_RETIRED_FILE),
                   "\n".join(["none", *paths, *(["url=" + url] if url else [])]) + "\n")
        notes = fserve.restore_live_page()
        self.assertFalse(os.path.exists(os.path.join(self.units, fserve.LIVE_RETIRED_FILE)))
        return [os.path.lexists(p) for p in paths], " ".join(notes)

    def test_a_fifo_or_a_device_the_marker_names_is_never_opened(self):
        fifo = os.path.join(self.state, "agent.json")
        os.mkfifo(fifo)  # an open would block forever
        url_fifo = os.path.join(self.other, fserve.HUB_URL_FILE)
        os.mkfifo(url_fifo)
        kept, notes = self.uninstall(fifo, url_fifo, "/dev/zero")
        self.assertEqual(kept, [True, True, True])
        self.assertIn(f"{fifo} was left", notes)

    def test_a_symlink_or_an_oversized_file_is_left_alone(self):
        target = self.write(os.path.join(self.tmp, "real.json"), self.AGENT)
        link = os.path.join(self.tmp, "custom.json")
        os.symlink(target, link)
        big = self.write(os.path.join(self.tmp, "big.json"), json.dumps(
            {"machine_id": "m-1", "token": "t", "pad": "x" * fserve.STATE_FILE_MAX}))
        self.assertEqual(self.uninstall(link, big)[0], [True, True])
        self.assertTrue(os.path.exists(target))

    def test_a_url_file_in_another_folder_goes_only_when_it_holds_the_url_the_install_recorded(self):
        inside = os.path.join(self.state, fserve.HUB_URL_FILE)
        other = os.path.join(self.other, fserve.HUB_URL_FILE)
        for text, url, stays in ((self.URL + "\n", self.URL, False), ("http://127.0.0.1:9\n", self.URL, True),
                                 (self.URL + "\n", "", True), ("my own notes\n", self.URL, True)):
            with self.subTest(text=text, url=url):
                self.write(inside, "http://127.0.0.1:1\n")
                self.write(other, text)
                self.assertEqual(self.uninstall(inside, other, url=url)[0], [False, stays])

    def test_an_agent_state_goes_wherever_install_put_it_and_other_json_stays(self):
        mine = self.write(os.path.join(self.tmp, "my-agent.json"), self.AGENT)
        inventory = self.write(os.path.join(self.tmp, "inventory.json"), json.dumps({"machine_id": "m-1"}))
        self.assertEqual(self.uninstall(mine, inventory)[0], [False, True])


class HubRoutes(ForemanTestCase):
    def test_the_hub_mounts_the_org_config_route(self):  # T-10572: a module that is not in MODULES answers 404
        paths = {(m, p) for mod in fserve.MODULES for m, p, _scope, _h in mod.routes()}
        self.assertIn(("GET", "/api/v1/orgs/{org}/config"), paths)
        self.assertIn(("PUT", "/api/v1/orgs/{org}/config"), paths)
        self.assertIn(("PUT", "/api/v1/orgs/{org}/projects/{project}/roles/{member}"), paths)  # T-10617


class PrivateData(ForemanTestCase):
    """The second Factory reading: factory.db was made 0644 under umask 022, so another account could read messages and
    token hashes where the folder let it through."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.umask, os.umask(0o022))
        self.data = os.path.join(self.tmp, "fdata")
        self.db = os.path.join(self.data, fserve.DB_NAME)

    def mode(self, path):
        return os.stat(path).st_mode & 0o777

    def test_the_stores_files_are_the_users_alone_new_or_old(self):
        os.makedirs(self.data)
        s = st.Store(self.db)
        s.audit("u", "x.did", "t")  # the -wal and -shm files exist now
        files = [self.db, self.db + "-wal", self.db + "-shm"]
        self.assertEqual([self.mode(f) for f in files], [0o600] * 3)
        for f in files:
            os.chmod(f, 0o664)  # as an older hub left them
        again = st.Store(self.db)
        self.assertEqual([self.mode(f) for f in files], [0o600] * 3)
        with s.tx():  # the tightening did not drop the first connection's lock: a third one waits
            with mock.patch.object(st, "BUSY_MS", 1), self.assertRaises(sqlite3.OperationalError):
                st.Store(self.db)
        again.close()
        s.close()

    def test_an_open_folder_of_the_factorys_is_closed_and_a_shared_one_refused(self):
        fserve.data_folder(self.data)
        self.assertEqual(self.mode(self.data), 0o700)
        for held in ([], [fserve.CONFIG_NAME], [fserve.DB_NAME, "notes.txt"]):
            folder = os.path.join(self.tmp, "f%d" % len(held))
            os.makedirs(folder)
            for name in held:
                with open(os.path.join(folder, name), "w"):
                    pass
            os.chmod(folder, 0o777)
            fserve.data_folder(folder)
            self.assertEqual(self.mode(folder), 0o700, held)
        # the third reading: a mixed folder was left open at the first start and closed at the second. It is refused at the first
        other = os.path.join(self.tmp, "home")
        os.makedirs(os.path.join(other, "work"))
        for mode in (0o755, 0o775):
            os.chmod(other, mode)
            for call in (lambda: fserve.data_folder(other), lambda: fserve.run_serve("127.0.0.1", 0, other)):
                with self.assertRaisesRegex(fserve.FactoryError, "holds more than the Factory's files .work."):
                    call()
            self.assertEqual((self.mode(other), os.listdir(other)), (mode, ["work"]))
        os.chmod(other, 0o700)
        fserve.data_folder(other)

    def test_another_accounts_folder_is_refused_whatever_its_mode(self):  # the third reading: its owner can swap the store
        fserve.data_folder(self.data)
        st.Store(self.db).close()
        with mock.patch.object(fserve.os, "geteuid", return_value=os.geteuid() + 1):
            for call in (lambda: fserve.run_serve("127.0.0.1", 0, self.data), lambda: fserve.open_store(self.db), lambda: fserve.list_orgs(self.data)):
                with self.assertRaisesRegex(fserve.FactoryError, "belongs to another account"):
                    call()

    def test_an_org_list_of_an_older_store_prints_no_terminal_control(self):
        fserve.data_folder(self.data)
        s = st.Store(self.db)
        orgs.ensure_schema(s)
        with s.tx() as db:
            db.execute("INSERT INTO orgs (id, name, created_at) VALUES ('o1', ?, 'x')", ("a\x9b2J\u202eb",))
        s.close()
        for as_json in (False, True):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(fserve.cmd_factory(argparse.Namespace(factory_cmd="org", data=self.data, json=as_json)), 0)
            self.assertNotRegex(out.getvalue(), "[\x80-\x9f\u202a-\u202e]")
            self.assertIn("o1", out.getvalue())


class AfterTheUpdate(ForemanTestCase):
    """What an install of the build before the third reading meets at its first start: a hub on loopback goes on as it was, and
    every other case is told in one message what to do. The store is brought back to that build's shape: its tables lack
    the columns added since, its token is a salted scrypt, its folder may be open."""

    def old_store(self, data):
        os.makedirs(data)
        os.chmod(data, 0o755)
        s = st.Store(os.path.join(data, fserve.DB_NAME))
        web.ensure_schema(s)
        with s.tx() as db:
            db.execute("INSERT INTO orgs (id, name, created_at) VALUES ('o1', 'Acme', 'x')")
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES ('m1', 'o1', 'Sam', 'owner', 'x')")
        token = authn.new_token(s, "Acme", "Sam")
        ident, secret = token.split(".", 1)
        events.emit(s, "o1", "lane.new", {"lane": "l1", "task": "T-1"})
        s.close()
        db = sqlite3.connect(os.path.join(data, fserve.DB_NAME))
        db.execute("UPDATE tokens SET salt = ?, hash = ? WHERE id = ?", ("5a" * 16, authz._digest(secret, bytes.fromhex("5a" * 16)), ident))
        for sql in ("DROP INDEX audit_chain", "ALTER TABLE audit DROP COLUMN chain", "DROP TABLE audit_routine_anchor",
                    "DROP TABLE commit_diffs", "DELETE FROM schema_registry WHERE module = 'commit_diffs'",
                    "DROP INDEX IF EXISTS events_machine", "ALTER TABLE events DROP COLUMN machine"):
            db.execute(sql)
        db.commit()
        db.close()
        return token

    def ask(self, port, token):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
        self.addCleanup(conn.close)
        conn.request("GET", "/api/v1/orgs/o1/machines", headers={"Authorization": "Bearer " + token})
        return conn.getresponse().status

    def test_a_hub_on_loopback_with_its_own_folder_starts_without_any_change(self):
        data, out, err, made = os.path.join(self.tmp, "fdata"), io.StringIO(), io.StringIO(), []
        token, real, up = self.old_store(data), api.make_server, threading.Event()

        def keep(*a, **k):
            made.append(real(*a, **k))
            up.set()
            return made[0]
        with mock.patch.object(api, "make_server", keep), mock.patch.object(fserve.signal, "signal"), contextlib.redirect_stderr(err):
            thread = threading.Thread(target=fserve.run_serve, args=("127.0.0.1", 0, data), kwargs={"out": out}, daemon=True)
            thread.start()
            self.assertTrue(up.wait(30 * busy_factor()), "the hub did not start")
            self.assertEqual([self.ask(made[0].server_address[1], token) for _ in range(2)], [200, 200], "the older build's token signs in")
            made[0].shutdown()
            thread.join(30 * busy_factor())
        self.assertEqual(os.stat(data).st_mode & 0o777, 0o700)
        self.assertEqual(err.getvalue().count("was open to other accounts: it is this account's alone now"), 1, err.getvalue())
        s = st.Store(os.path.join(data, fserve.DB_NAME))
        self.addCleanup(s.close)
        self.assertEqual(s.verify_chain(), (True, None))
        self.assertEqual(s.query("SELECT COUNT(*) FROM tokens WHERE salt != ''"), [(0,)])

    def test_each_other_case_is_told_what_to_do(self):
        data = os.path.join(self.tmp, "fdata")
        self.old_store(data)
        os.chmod(data, 0o700)
        with open(os.path.join(data, fserve.CONFIG_NAME), "w", encoding="utf-8") as f:
            json.dump({"trusted_proxy": "10.0.0.1"}, f)
        with self.assertRaises(fserve.FactoryError) as off:
            fserve.run_serve("0.0.0.0", 0, data)
        self.assertIn('put "allowed_hosts": ["hub.example"] in config.json in the data folder, or start it with --allow-host hub.example',
                      str(off.exception))
        with mock.patch.object(fserve.os, "geteuid", return_value=os.geteuid() + 1), self.assertRaises(fserve.FactoryError) as whose:
            fserve.run_serve("127.0.0.1", 0, data)
        self.assertRegex(str(whose.exception), r"run this as that account, or give another folder with --data. If all that it holds is your own, give "
                                               r"it to this account: chown -R \d+ .*fdata$")
        docker = os.path.join(self.tmp, "factory-docker.json")
        with mock.patch.object(targets, "docker_path", return_value=docker):
            for runner, op, spec, line in (
                    (targets.DockerRunner({"docker": "docker"}), "build", {"name": "web", "image": "web:1", "context": "/srv/app"},
                     '{"build": ["/srv/app"]}'),
                    (targets.ComposeRunner({"docker": "docker"}), "deploy", {"project": "shop", "file": "/srv/shop/compose.yaml", "tag": "1"},
                     '{"compose": {"shop": "/srv/shop/compose.yaml"}}')):
                with self.assertRaises(ValueError) as job:
                    runner.plan(op, spec)
                self.assertTrue(str(job.exception).endswith("factory-docker.json as " + line), job.exception)
                with open(docker, "w", encoding="utf-8") as f:
                    f.write(line)  # what the message says to write is what lets the job through
                self.assertTrue(runner.plan(op, spec))


class RowRetention(ForemanTestCase):
    """The second Factory reading: usage rows, messages, threads, enrollments and presence changes only ever grew."""

    def setUp(self):
        super().setUp()
        self.s = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.s.close)
        authn.ensure_schema(self.s)
        machines.Machines(self.s)
        events.ensure(self.s)
        with self.s.tx() as db:
            db.execute("INSERT INTO orgs (id, name, created_at) VALUES ('o', 'O', 'x')")

    def count(self, table, where="1"):
        return self.s.query("SELECT COUNT(*) FROM %s WHERE %s" % (table, where))[0][0]

    def usage(self, org, first, n):
        usage.record_report(self.s, org, "m", [{"id": "u%05d" % i, "project": "p", "provider": "x", "tokens_in": 1, "tokens_out": 1,
                                                "cost_usd": 1} for i in range(first, first + n)])

    def test_a_flood_keeps_an_orgs_newest_rows_and_takes_none_of_anothers(self):
        with mock.patch.dict(st.ROW_CAPS, usage_rows=("org", 5, "machine"), events=("org_id", 5, "machine")), mock.patch.object(st, "TRIM_EVERY", 10):
            self.usage("other", 0, 3)
            for i in range(0, 30, 6):
                self.usage("o", i, 6)
                self.assertLess(self.count("usage_rows", "org = 'o'"), 5 + 10 + 6, "never far past the cap, with no daily round")
            for i in range(25):
                events.emit(self.s, "o", "x.did", {"n": i})
            self.assertLess(self.count("events"), 5 + 10)
            self.s.prune_rows()
        self.assertEqual(self.s.query("SELECT id FROM usage_rows WHERE org = 'o' ORDER BY id"), [("u%05d" % i,) for i in range(25, 30)])
        self.assertEqual(self.count("usage_rows", "org = 'other'"), 3)
        self.assertEqual(json.loads(self.s.query("SELECT data FROM events ORDER BY seq DESC LIMIT 1")[0][0]), {"n": 24})

    def test_the_daily_round_cuts_what_is_past_its_age_and_keeps_the_rest(self):
        old, new = "2020-01-01T00:00:00.000000Z", st.now()
        with self.s.tx() as db:
            for tid, at in (("t-old", old), ("t-held", old), ("t-new", new)):
                db.execute("INSERT INTO threads (id, org_id, title, created_at) VALUES (?, 'o', 'x', ?)", (tid, at))
            for tid, at in (("t-old", old), ("t-held", old), ("t-held", new)):
                db.execute("INSERT INTO inbox (thread_id, org_id, machine_id, to_session, from_member, text, at) "
                           "VALUES (?, 'o', 'm', 's', 'a', 'x', ?)", (tid, at))
            for key, at in (("old", 1.0), ("new", after(60))):
                db.execute("INSERT INTO enrollments (token_hash, org_id, expires_at) VALUES (?, 'o', ?)", (key, at))
                db.execute("INSERT INTO machine_events (at, org_id, kind, machine_id) VALUES (?, 'o', 'machine.online', ?)", (at, key))
        said = io.StringIO()
        stop = threading.Event()
        stop.set()
        with contextlib.redirect_stdout(said):
            fserve.retention_loop(self.s, 30, stop)
        self.assertEqual(self.s.query("SELECT id FROM threads ORDER BY id"), [("t-held",), ("t-new",)])
        self.assertEqual(self.s.query("SELECT thread_id, at FROM inbox"), [("t-held", new)])
        self.assertEqual(self.s.query("SELECT token_hash FROM enrollments"), [("new",)])
        self.assertEqual(self.s.query("SELECT machine_id FROM machine_events"), [("new",)])
        self.assertIn("retention cut 2 rows of inbox", said.getvalue())

    def test_the_daily_round_says_when_the_audit_record_was_changed(self):
        seqs = [self.s.audit("u", "member.add", str(i)) for i in range(3)]
        stop = threading.Event()
        stop.set()
        for change, said in ((None, ""), ("UPDATE audit SET actor = 'x' WHERE seq = %d" % seqs[1], "row %d does not follow" % seqs[1])):
            if change:
                with self.s.tx() as db:
                    db.execute(change)
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                fserve.retention_loop(self.s, 30, stop)
            self.assertIn(said, err.getvalue())
            self.assertEqual(bool(err.getvalue()), bool(said), err.getvalue())

    def test_a_usage_rows_text_is_bounded(self):
        row = {"id": "u", "project": "p", "provider": "x", "tokens_in": 1, "tokens_out": 1, "cost_usd": 1}
        for key in ("id", "project", "provider", "account", "model", "at"):
            with self.subTest(key=key), self.assertRaises(usage.UsageError) as cm:
                usage.record_report(self.s, "o", "m", [dict(row, **{key: "2026-01-01" + " " * 300})])
            self.assertLess(len(str(cm.exception)), 200)


class AuditRetention(ForemanTestCase):
    """T-11171 (audit B11): the hub prunes its audit chain by the config's audit_keep_days, at start and then daily."""

    def store(self):
        s = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(s.close)
        return s

    def test_the_default_is_ninety_days_and_a_config_value_is_used(self):
        self.assertEqual(fserve.retention_days({}), 90)
        self.assertEqual(fserve.retention_days({"audit_keep_days": 14}), 14)

    def test_a_bad_audit_keep_days_is_refused_before_anything_listens(self):
        for bad in (0, -1, 1.5, "30", True, None, [30]):
            with self.subTest(bad=bad), self.assertRaises(fserve.FactoryError):
                fserve.retention_days({"audit_keep_days": bad})

    def test_the_loop_prunes_at_once_and_stops_when_told(self):
        s = self.store()
        for i in range(5):
            s.audit("u", "x.did", "t%d" % i)
        calls = []
        real = s.prune_audit
        s.prune_audit = lambda **kw: calls.append(kw) or real(**kw)
        stop = threading.Event()
        stop.set()  # told to stop already: one prune, then out
        fserve.retention_loop(s, 30, stop, pause=3600)
        self.assertEqual(calls, [{"keep_days": 30}])

    def test_a_prune_that_fails_is_printed_and_the_loop_goes_on(self):
        s = self.store()
        ticks, stop = [], threading.Event()

        def prune(**kw):
            ticks.append(kw)
            if len(ticks) == 1:
                raise st.StoreError("locked")
            stop.set()
            return 0
        s.prune_audit = prune
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            fserve.retention_loop(s, 30, stop, pause=0)
        self.assertEqual(len(ticks), 2)
        self.assertIn("audit retention", err.getvalue())
