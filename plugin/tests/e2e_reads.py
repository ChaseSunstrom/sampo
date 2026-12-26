"""T-8119: python3 plugin/tests/e2e_reads.py prints the repo files each read-only e2e probe actually read.

Each trusted script supplies offline_probe() alongside its live entry point. A fresh interpreter per script
records imports even when another probe has loaded the same module. The result describes the paths exercised
offline. It never authorizes a live scenario, an installer, a paid call, or changes to the suite's selection.
"""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def _trace(script):
    seen = set()

    def record(event, args):
        if event == "open":
            raw, _, flags = args
            if flags & (os.O_CREAT | os.O_APPEND | os.O_TRUNC | os.O_WRONLY | os.O_RDWR):
                raise RuntimeError("e2e probe attempted a write")
        elif event == "exec":
            raw = args[0].co_filename
        elif event.startswith("socket.") or event in {
            "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "os.fork", "os.spawn",
            "os.remove", "os.mkdir", "os.rename", "os.rmdir", "os.symlink", "os.link", "os.chmod",
        }:
            raise RuntimeError(f"forbidden during offline e2e probe: {event}")
        else:
            return
        if not isinstance(raw, (str, bytes)):
            return
        path = Path(os.fsdecode(raw)).resolve()
        if (path.is_relative_to(ROOT) and path != script and path.suffix != ".pyc"
                and path.is_file() and not path.relative_to(ROOT).parts[0].startswith(".")):
            seen.add(path.relative_to(ROOT).as_posix())

    sys.addaudithook(record)
    sys.path.insert(0, str(HERE.parent / "lib"))
    module = runpy.run_path(str(script), run_name="offline")
    module["offline_probe"]()
    return sorted(seen)


def read_map():
    result = {}
    for script in sorted((HERE / "e2e").glob("*.py")):
        if script.is_symlink():
            raise ValueError(f"unexpected e2e link: {script}")
        with tempfile.TemporaryDirectory() as home:
            env = dict(HOME=home, FOREMAN_HOME=home, FOREMAN_STATE=os.path.join(home, "state"),
                       FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1")
            child = subprocess.run([sys.executable, "-I", "-B", "-S", __file__, script.name], cwd=home,
                                   env=env, capture_output=True, text=True, timeout=30)
            if child.returncode:
                raise RuntimeError(f"{script.name} needs a read-only offline_probe(): {child.stderr[-1200:]}")
            result[script.relative_to(ROOT).as_posix()] = json.loads(child.stdout)
    return result


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(json.dumps(read_map(), indent=2, sort_keys=True))
    elif (len(sys.argv) == 2 and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
          and sys.argv[1] in {p.name for p in (HERE / "e2e").glob("*.py") if not p.is_symlink()}):
        print(json.dumps(_trace(HERE / "e2e" / sys.argv[1])))
    else:
        raise SystemExit("run without arguments")
