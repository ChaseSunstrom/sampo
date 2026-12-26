"""Opt-in execution only. The checker never executes the module again."""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

from cardkit import emit, fail, read_input
from harness import CAP, analyze, receipt


def run(inputs, files):
    target, runner, k = inputs.get("target", ""), inputs.get("runner"), inputs.get("k", "")
    if inputs.get("log") or target not in files or runner not in ("unittest", "pytest"):
        fail("run mode needs one target and an explicit runner, without log")
    if (not re.fullmatch(r"(?:[\w.-]+/)*(?:test\w*|\w+_test)\.py", target)
            or target.startswith(("-", "@")) or k.startswith(("-", "@"))):
        fail("name one Python test module and an optional test-name filter")
    run_dir = os.path.join(os.environ["TMPDIR"], "run")
    shutil.copytree(os.getcwd(), run_dir)
    if runner == "pytest":
        if importlib.util.find_spec("pytest") is None:
            fail("environment: missing pytest in the confined interpreter")
        args = ["-m", "pytest", "-q", "-rfE", "--tb=native", "--color=no", "-p", "no:cacheprovider"]
        args += (["-k", k] if k else []) + ["--", target]
    else:
        folder = os.path.dirname(target) or "."
        args = ["-m", "unittest", "discover", "-s", folder, "-p", os.path.basename(target), "-t", folder]
        args += ["-k", k] if k else []
    with tempfile.TemporaryFile() as output:
        try:
            proc = subprocess.run([sys.executable, "-I", "-B", *args], cwd=run_dir, stdin=subprocess.DEVNULL,
                                  stdout=output, stderr=subprocess.STDOUT, timeout=45)
            status = str(proc.returncode)
        except subprocess.TimeoutExpired:
            status = "timeout"
        output.seek(0)
        data = output.read(CAP + 1)
    if len(data) > CAP:
        fail("test output exceeds the digest limit, select a smaller target")
    # Create this after the run. An existing file is never used as a result.
    with open(receipt(), "xb") as f:
        f.write(status.encode("ascii") + b"\n" + data)


request = read_input()
if request["inputs"].get("mode") == "run":
    run(request["inputs"], request["files"])
emit(analyze(request))
