"""T-9185: the places run.py uses Sampo's own modules (the redactor, the job sandbox), in a file of their own. run.py loads
this one by path from its own folder (run.py's sampo_helper), so a copy of run.py that a fixture repo runs alone names no
Sampo module, and its stored `python3 tests/run.py` is not a draft the ward refuses (T-6668). This file keeps plain imports:
it is judged beside run.py like any file of the tree. Without the lib beside the tests folder, run.py never calls it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")


def _on_path():
    if LIB not in sys.path:
        sys.path.insert(0, LIB)


def redactor():
    """Sampo's redactor (core.redact), or None where nothing is known to be safe to keep (a failure to import it too)."""
    if not os.path.isdir(os.path.join(LIB, "sampo")):
        return None
    try:
        _on_path()
        from sampo import core
        return core.redact
    except Exception:
        return None


def assertion_digest(text, tree):
    """Compare the complete exception before the recorder limits its display."""
    _on_path()
    from sampo import train
    return train._assertion_digest(text, tree)


def failure_ids(cid, rows):
    """Compare a retained failure through the same routine as a fresh run. No failure text crosses the process boundary."""
    _on_path()
    from sampo import train
    ids = []
    train._shape_failures({"failed": rows}, [cid], ids, None, os.path.dirname(os.path.dirname(HERE)))
    return ids


def marker_dirs():
    """T-7682: follow the native launcher's list, including its per-user temp fallbacks."""
    if not hasattr(os, "getuid") or not os.path.isfile(os.path.join(LIB, "sampo", "fastbuild.py")):
        return []  # Windows or a copy of the runner with a partial lib
    _on_path()
    from sampo import fastbuild
    return fastbuild._marker_dirs(fastbuild.account_home(), os.environ)


def workers():
    """T-11091: Sampo's remote-worker module (workers), or None without the lib beside the tests folder."""
    if not os.path.isdir(os.path.join(LIB, "sampo")):
        return None
    try:
        _on_path()
        from sampo import workers as mod
        return mod
    except Exception:
        return None


def builder_affected(here, tid):
    """T-11617. Resolve one started builder on its own branch. Never execute a stored command."""
    if not os.path.isdir(os.path.join(LIB, "sampo")):
        return None
    import re
    _on_path()
    from sampo import cli, core

    # Merely selecting tests must not relocate a read-only registry.
    if not core.env_get("SAMPO_STATE") and not core._writable(os.path.join(core.foreman_home(), "state")):
        raise ValueError("read-only registry")
    p = core.find_project(here)
    if p and p.lane and core.git_root(os.getcwd()) != p.root:
        return None  # the caller is in another checkout
    b = core.find_brief(p, tid) if p and p.lane else None
    if not b and any(os.path.isfile(os.path.join(here, "..", "..", name))
                     for name in (".fm-brief.md", ".fm-scratch/brief.md")):
        raise ValueError("unreadable builder registry")
    if not (b and b.id == tid and b.status == "active"
            and b.meta.get("builder") and b.meta.get("lane_started")
            and b.meta.get("lane") == p.lane and b.meta.get("lane_branch") == "foreman/" + tid):
        return None
    if not b.meta.get("base") or os.path.realpath(here) != os.path.join(p.root, "plugin", "tests"):
        raise ValueError("unknown lane base or runner")
    selected = {}
    _, tests, _ = cli.affected(p, b=b, builder_selectors=selected)
    if not selected or set(selected) != set(tests):
        raise ValueError("incomplete selection")
    names, due = [], 0
    for path, selectors in selected.items():
        if selectors is None and not path.endswith(".py"):
            due += 1
            continue
        if not selectors or not os.path.isfile(os.path.join(p.root, path)):
            raise ValueError("unavailable selection")
        for selector in selectors:
            match = re.fullmatch(r"(test\w*)(?:(?:::|\.)[^\W\d]\w*)?", selector)
            if not match or path != f"plugin/tests/{match[1]}.py":
                raise ValueError("unknown selector")
            names.append(selector)
    if due:
        sys.stderr.write(f"run.py: other runner checks still due ({due}). Run sampo check --affected for all checks.\n")
    return list(dict.fromkeys(names))


def sandbox_status():
    """(available, why) for Sampo's job sandbox (sandbox.available), as run.py's --sandbox asks it."""
    _on_path()
    from sampo import sandbox
    return sandbox.available()


def root_record_fd():
    """T-14631: a fresh descriptor of the host's root-owner record for one class's sandbox (sandbox.root_record_fd), or None."""
    _on_path()
    from sampo import sandbox
    return sandbox.root_record_fd()


def sandboxed(argv, tmp, env, here, record=None):
    """T-3222: argv and env for a class in Sampo's job sandbox: the repo read-only, only its own temp folder writable, no
    network, credential folders empty, secret variables gone. record: root_record_fd's descriptor (T-14631), passed to bwrap."""
    _on_path()
    from sampo import sandbox
    repo = os.path.dirname(os.path.dirname(here))  # T-3246: readable even under /tmp (sampo ship's scratch tree)
    return (sandbox.argv(argv, tmp, cwd=here, nest=True, reads=[repo], record=record),  # nest: tests that run bwrap themselves
            sandbox.job_env(env, tmp))


def flaky_note(path):
    """T-4275: a standalone copy of the runner has no local flake reader."""
    if not os.path.isfile(os.path.join(LIB, "sampo", "runflakes.py")):
        return ""
    _on_path()
    from sampo import runflakes
    return runflakes.flaky_note(path)


def record_cost(made):
    """Only the outer run writes a cost. No class names, paths or user arguments."""
    if os.path.isdir(os.path.join(LIB, "sampo")):
        _on_path()
        from sampo import proccpu
        proccpu.append_cost(dict(t=made["t"], cpu_s=made["cpu_s"], spawns=made["spawns"],
                                 classes=made["classes"], kind=made["origin"], verb=proccpu.parent_id()))
