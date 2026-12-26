"""T-10554: core.needs_approval frees a large plan for the user's own words, and for nothing that a repo, a copy or a moved
state brings. The keys that hold a yes are sync.CONSENT_KEYS; what each layer accepts is test_consent_keys'."""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/hitl.py plugin/lib/sampo/sync.py plugin/lib/sampo/rollback.py
import os
from unittest import mock

from test_hitl_waits import Waits

from sampo import core as c
from sampo import hitl, home, rollback, sync

WORDS = "please set the plan stage to auto"
# every yes somebody else could write into a brief, so a key added to the list is forged here too
FORGED = {k: "auto" if k.startswith("stage_") and not k.endswith("_granted") else f"a-mac:{k.split('_')[1]}" if k.startswith("stage_")
          else True for k in sync.CONSENT_KEYS if k not in ("allow", "connectors_ok")}


class PlanConsent(Waits):
    def large(self, **meta):
        tid = self.task("M")
        b = self.brief(tid)
        b.meta.update(tier="L", **meta)
        c.save_brief(self.p, b)
        return tid

    def held(self, tid, autonomy="standard"):
        b = self.brief(tid)
        need = c.needs_approval(b, autonomy)
        self.assertEqual(need, c.waits_on_user(b, (), autonomy, self.p.root) == "plan approval")
        return need

    def words(self):
        self.say(WORDS)
        hitl.set_stage(self.p, "plan", "auto", why=WORDS)

    def forged(self, tid):
        """The brief as somebody else's repo or machine may hold it, with every yes in it."""
        b = self.brief(tid)
        b.meta.update(FORGED)
        self.assertIs(b.meta["approved"], True)
        return b.render()

    def test_the_users_words_free_a_large_plan_and_never_an_explore_item_or_a_refused_plan(self):
        plain, explore, refused = self.large(), self.large(explore=True), self.large(plan_hold="a second model said no")
        for tid in (plain, explore, refused):
            self.assertTrue(self.held(tid))
        self.words()
        self.assertFalse(self.held(plain))
        self.assertTrue(self.held(explore))
        self.assertTrue(self.held(refused))
        self.assertTrue(self.held(refused, "full"), "a refused plan waits in full autonomy too")

    def test_a_key_nobody_gave_and_a_moved_state_free_nothing(self):
        fake = self.large(stage_plan="auto", stage_plan_granted="a-mac:plan")
        self.assertTrue(self.held(fake))
        plain = self.large()
        self.words()
        self.assertFalse(self.held(plain))
        with mock.patch.object(c, "consent_overridden", return_value=True):  # a state that a session moved itself to
            self.assertTrue(self.held(plain))

    def test_a_brief_pulled_from_a_repo_frees_nothing(self):
        tid = self.large()
        self.fm("sync", "on")
        folder = os.path.join(sync.mirror(self.p), "tasks")
        (name,) = [x for x in os.listdir(folder) if x.startswith(tid)]
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(self.forged(tid).replace("a thing", "another thing"))
        with c.lock(self.p.dir):
            self.assertEqual(sync.import_(self.p)["updated"], 1)
        self.assertIn("another thing", self.brief(tid).title, "it was taken in")
        self.assertTrue(self.held(tid))

    def test_an_import_of_another_home_frees_nothing(self):
        tid = self.large()
        path = self.brief(tid).path
        text = home.clean("x", "tasks/" + os.path.basename(path), self.forged(tid), True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        self.assertTrue(self.held(tid))

    def test_a_rollback_frees_no_plan_again(self):
        tid = self.large()
        self.words()
        self.assertFalse(self.held(tid))
        path, out = os.path.join(self.tmp, "snap.tar.gz"), os.path.join(self.tmp, "out")
        rollback._tar_record(path)
        meta = c.read_meta(self.p)  # the user took the yes back since
        meta.pop("stages")
        c.write_meta(self.p, meta)
        self.assertTrue(self.held(tid))
        os.makedirs(out)
        slug = os.path.basename(self.p.dir)
        rollback._restore_project(self.p, slug, rollback._stage(path, out, True)[slug], out)
        self.assertTrue(self.held(tid))
