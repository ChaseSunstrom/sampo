"""fm exam's scratch store (T-3290, moved out of louhi.py): a project copied into a fresh temp folder, and the generation
arm's grow of K moons into it. louhi.py re-exports both names, so `sampo.louhi._scratch` is this module's object."""
import os
import shutil
import tempfile
import time

from sampo import core as c


def _scratch(p):
    """A project whose files live in a fresh temp folder (the real project's meta copied, so a sensitive project stays
    sensitive); the generation arm grows its moons there, never into the project's own store."""
    d = tempfile.mkdtemp(prefix="fm-bench-")
    try:
        shutil.copy(os.path.join(p.dir, "meta.json"), d)
        return c.Project(p.slug, p.root, d)
    except BaseException:
        shutil.rmtree(d, ignore_errors=True)
        raise


def _gen_grow(p, prof, k):
    """K moons grown by one profile with reasoning off into a scratch store, then the write-time admit's verdicts;
    {added, kept, seconds, fallback} (fallback: calls another model than the profile answered)."""
    from sampo import models, moonscale
    sp, was = _scratch(p), os.environ.get("MOONS_LOCAL")
    try:
        os.environ["MOONS_LOCAL"] = prof["name"]
        t0, w0 = time.monotonic(), models.gpu_waited()
        # One measured profile per sample. The normal grow pool also schedules a paid writer.
        # A single worker keeps its GPU wait on the same timeline as the wall-clock measurement.
        r = moonscale.grow(sp, target=k, think=False, workers=1, local_only=True)
        mine = {prof["name"], prof["name"] + "+nothink"}
        fallback = sum(n for m, n in r["models"].items() if m not in mine)
        measured = sum(n for m, n in r["models"].items() if m in mine)
        if r["added"] < k or fallback or (k and not measured):
            raise ValueError(f"invalid generation sample for {prof['name']} "
                             f"({r['added']}/{k} generated, {measured} matched calls, {fallback} fallback calls)")
        secs = time.monotonic() - t0 - (models.gpu_waited() - w0)
        return {"added": r["added"], "kept": r["kept"], "seconds": secs, "scratch": sp, "fallback": fallback}
    except BaseException:
        # On success bench_generation owns this temporary store through judging. On error it never sees it.
        shutil.rmtree(sp.dir, ignore_errors=True)
        raise
    finally:
        os.environ.pop("MOONS_LOCAL", None) if was is None else os.environ.update(MOONS_LOCAL=was)
