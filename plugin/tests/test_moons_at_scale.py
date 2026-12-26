"""A real keep loop and catalogue with deterministic, in-process model answers."""
import os
import threading
from unittest import mock

import test_moons_export as export_fixture
import test_moons_scale as T
from sampo import core as c, kalevala, models, moonground


class AtScale(T._Funnel):
    def test_keep_ground_draw_export_measure_without_store_wait(self):
        path = os.path.join(self.tmp, "gen0.md")
        c.write_atomic(path, "root charter\n")
        self.fm("genesis", "init", "--file", path)
        self.fm("kalevala", "start")
        user = self.seed(T.FLAKY)[0]
        other = list(self.ms.add(self.p, [T.DEPLOY], export_fixture.Export.SAMPO_CELL, "fake", 2))[0][0]
        with mock.patch.object(self.ms, "_ask", side_effect=T.Judge(self.ms)), \
                mock.patch.object(self.ms, "_embedder", return_value=dict(T.PROFILE)), \
                mock.patch.object(self.ms, "_local", return_value=dict(T.PROFILE)), \
                mock.patch.object(self.ms, "_grow", side_effect=AssertionError("seed pool suffices")), \
                mock.patch.object(models, "embed", side_effect=self.embed):
            result = self.ms.grow(self.p, keep=2, hours=1, workers=1, local_only=True)
        self.assertEqual((result["survivors"], result["stopped"]), (2, "keep"))
        self.assertEqual(set(moonground.state(self.p)), {user, other})
        held, release = threading.Event(), threading.Event()

        def hold_store():
            with self.ms.store_lock(self.p):
                held.set()
                release.wait(20)

        holder = threading.Thread(target=hold_store)
        holder.start()
        try:
            self.assertTrue(held.wait(5))
            plan = kalevala.gen(self.p)
            self.assertTrue(plan["giant"])
            self.assertTrue(holder.is_alive())
        finally:
            release.set()
            holder.join(5)
        self.assertFalse(holder.is_alive())
        out = os.path.join(self.tmp, "catalogue")
        self.ms.export(self.p, out)
        _, entries = export_fixture.Export.cat(self, out)
        self.assertEqual(set(entries), {user, other})
        self.assertEqual((entries[user]["grid"], entries[other]["grid"]), ("user", "sampo"))
        for r in entries.values():
            self.assertIn(r["ground"], moonground.STATES)
            self.assertEqual(r["drawn"], "gen-1")
            self.assertIn(r["id"], c.find_brief(self.p, plan["giant"]).section("Design"))
        for bar, rc in [(2, 0), (3, 1)]:
            self.assertEqual(self.fm("measure", "moons-kept", "--min", str(bar), check=False).returncode, rc)
