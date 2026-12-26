"""T-6699 (T-6085, T-3915): what sampo-fast, the native PreToolUse fast path, decides beyond a first Read. Each case runs
the Python hook and the native binary on the same bytes (test_fast_equiv.Base.pair): both give the same exit code,
stdout, stderr and state files, and the native side decides the call (True) or hands it on (False) as the case says."""
import hashlib
import json
import os

from test_fast_equiv import Base


class BashEdit(Base):
    """T-3915: what the hook ledger says about where PreToolUse time goes, and why sampo-fast still hands the shell and
    file tools to Python. Measured on this machine's ledger (161,121 PreToolUse rows): Bash 66% of the calls and 70% of the
    hook time (median 106 ms, 82 ms of it the guard), Edit 9% of the calls and 21% of the time (median 237 ms), Write 4%;
    Read, Grep and Glob together 20% of the calls and 3% of the time. An allow of Bash or Edit is not the guard's alone: it
    runs the user's rules, the lease and intent bus, the lane's start, the taint and ask checks and sixteen note builders,
    and stamps the pause and the last command; none of that is a pure function of the payload sampo-fast can mirror, so
    there is no allow path to port that the guard proves safe. The tests pin what is measurable and what must stay."""

    def test_two_second_timing_record_must_match_the_tool(self):
        stamp = os.path.join("state", "logs", "hook-slow.json")
        keys = "ts kind event tool session_id ms phase phase_ms load".split()
        row = dict(kind="hook_slow", event="PreToolUse", session_id="sess-1", tool="Edit", phase="parse", phase_ms=2010)
        rows = [([], dict(kind="hook_ms", tool="Bash")), (keys, row)]
        files = {stamp: b'{"sess-1": 137.0}', os.path.join("state", "events.jsonl"): rows}
        self._slow_event(files)
        self.assertEqual(len(rows), 2)
        row["tool"] = "Bash"
        self._slow_event(files)
        self.assertEqual(len(rows), 1)
        self.assertNotIn(stamp, files)

    def test_only_paired_timing_diagnostics_are_volatile(self):
        log = os.path.join("state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(os.path.join(self.home, log)), exist_ok=True)
        def observed(*messages):
            with open(os.path.join(self.home, log), "wb") as f, open(os.path.join(self.home, log + ".last"), "wb") as h:
                for msg in messages:
                    f.write(b"2026-12-18T00:00:00Z " + msg)
                    h.write(b"101 " + hashlib.sha1(msg).hexdigest().encode() + b"\n")
            return self.tree(self.home)[0]
        slow = b"PreToolUse slow hook (ms): imports 50 after 970 total 1020; load per cpu 1.0\n"
        watch = b"PreToolUse hook still running at 1000 ms, last mark imports (ms so far): imports 3; load per cpu ?\n"
        error = b"PreToolUse unexpected exception\n"
        before = self.tree(self.home)[0]
        self.assertEqual(observed(slow, watch), before)
        self.assertEqual(observed(error, slow), observed(error))
        self.assertNotEqual(observed(slow.replace(b"imports 50", b"imports invalid")), before)
        observed(slow)
        with open(os.path.join(self.home, log + ".last"), "wb") as h:
            h.write(b"101 " + b"0" * 40 + b"\n")
        self.assertIn(log + ".last", self.tree(self.home)[0])

    def row(self, tool, ms, **more):
        return dict({"kind": "hook_ms", "event": "PreToolUse", "tool": tool, "ms": ms}, **more)

    def test_the_share_per_tool_is_counted_from_the_ledger_rows(self):
        from sampo import bench
        rows = ([self.row("Bash", 100)] * 6 + [self.row("Bash", 300, fast=True)] + [self.row("Edit", 200)] * 2
                + [self.row("Read", 20, fast=True)] * 4
                + [self.row("", 10), {"kind": "hook_ms", "event": "SessionStart", "ms": 900},
                   {"kind": "hook_ms", "event": "PreToolUse", "tool": "Bash", "ms": "x"},
                   {"kind": "tool", "tool": "Bash"}, "junk", None])
        got = bench.tool_share(rows)
        self.assertEqual([r["tool"] for r in got["tools"]], ["Bash", "Read", "Edit", "?"], "most calls first")
        bash = got["tools"][0]
        self.assertEqual((bash["calls"], bash["native"], bash["ms"]), (7, 1, 900.0))
        self.assertEqual(bash["median_ms"], 100.0)
        self.assertEqual((got["calls"], got["ms"]), (14, 1390.0))
        self.assertAlmostEqual(bash["call_share"], 0.5)
        self.assertAlmostEqual(bash["ms_share"], 900 / 1390, places=3)
        self.assertEqual(got["tools"][1]["native"], 4)

    def test_an_empty_ledger_has_no_tools_and_no_division(self):
        from sampo import bench
        self.assertEqual(bench.tool_share([]), {"calls": 0, "ms": 0.0, "tools": []})

    def test_the_bench_verb_prints_the_share_of_this_ledger(self):
        import argparse
        import contextlib
        import io
        from sampo import bench
        os.makedirs(os.path.join(self.home, "state"), exist_ok=True)
        with open(os.path.join(self.home, "state", "events.jsonl"), "w") as f:
            for r in [self.row("Bash", 100)] * 3 + [self.row("Read", 20, fast=True)]:
                f.write(json.dumps(r) + "\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bench.hooks_bench(argparse.Namespace(share=True, json=True, hook=None, runs=1))
        got = json.loads(out.getvalue())
        self.assertEqual((got["calls"], got["tools"][0]["tool"], got["tools"][0]["calls"]), (4, "Bash", 3))

    def test_the_shell_and_file_tools_stay_with_python_and_agree(self):
        """Allowed calls of each guarded tool: sampo-fast hands them on, and Python's answer and state are what is run."""
        a = os.path.join(self.repo, "a.py")
        with open(a, "w") as f:
            f.write("a\n")
        pl = lambda tool, **ti: {"payload": {"tool_name": tool, "tool_input": ti}}
        self.cases([("bash, a read-only command", pl("Bash", command="git status"), False),
                    ("bash, a plain echo", pl("Bash", command="echo hi"), False),
                    ("powershell", pl("PowerShell", command="Get-Date"), False),
                    ("edit", pl("Edit", file_path=a, old_string="a", new_string="b"), False),
                    ("write", pl("Write", file_path=os.path.join(self.repo, "new.py"), content="x\n"), False),
                    ("multiedit", pl("MultiEdit", file_path=a, edits=[{"old_string": "a", "new_string": "b"}]), False),
                    ("notebook edit", pl("NotebookEdit", notebook_path=a, new_source="x"), False)])


class GuardReplay(Base):
    """T-14324: common recorded Sampo input shapes with all values replaced. Only the hook runs.
    Compare the guard decision independently before comparing the two hook processes and their state."""

    def replay(self, tool, inputs, blocked):
        import fmguard
        ctx = fmguard.Ctx(self.repo, self.repo, self.tmp, self.home)
        # The command form of Monitor shares the Bash guard. Send Monitor itself to both hooks.
        decision = fmguard.check("Bash" if tool == "Monitor" else tool, inputs, ctx)
        self.assertEqual(decision is not None, blocked, decision)
        payload = {"tool_name": tool, "tool_input": inputs}
        self.assertFalse(self.pair(payload, expected_code=2 if blocked else 0), "Python must own this decision")

    def commands(self, tool):
        self.replay(tool, dict(description="Inspect a clean checkout", command="git status"), False)
        self.replay(tool, dict(description="Malformed command", command=None), True)

    def test_bash(self):
        self.commands("Bash")

    def test_monitor(self):
        self.commands("Monitor")

    def test_edit(self):
        path = os.path.join(self.repo, "sample.py")
        with open(path, "w") as f:
            f.write("a\n")
        for name, blocked in [(path, False), (os.path.join(self.repo, ".git", "config"), True)]:
            self.replay("Edit", dict(file_path=name, old_string="a", new_string="b", replace_all=False), blocked)

    def test_write(self):
        for name, blocked in [("fresh.py", False), (".git/config", True)]:
            self.replay("Write", dict(file_path=os.path.join(self.repo, name), content="a\n"), blocked)


class ReadDedupe(Base):
    """T-6085: hooks._read_dedupe only has something to say when the store holds an entry for this very range that no note
    was given for. sampo-fast reads the store itself, so a repeat Read it can prove is no note stays native; a range it
    can't judge (an entry to note, a store it can't parse) is Python's."""

    def setUp(self):
        super().setUp()
        self.wide = os.path.join(self.repo, "wide.txt")  # past the 800-byte floor, short of the line bar
        with open(self.wide, "w") as f:
            f.write(("x" * 100 + "\n") * 100)
        self.store = os.path.join(self.home, "state", "sessions", "sess-1.readseen-main.json")

    def seg(self, off=1, lim=2000):
        with open(self.wide) as f:
            return "\n".join(f.read().splitlines()[off - 1:off - 1 + lim])

    def keep(self, off=1, lim=2000, noted=False, digest=None, extra=None, name=None):
        """Write the store with one entry for wide.txt's range (and `extra` entries beside it)."""
        key = f"{os.path.realpath(name or self.wide)}:{off}:{lim}"
        entry = {"h": digest or hashlib.sha1(self.seg(off, lim).encode()).hexdigest(), "at": 1, "noted": noted}
        with open(self.store, "w") as f:
            json.dump({"n": 1, "r": dict({key: entry}, **(extra or {}))}, f)

    def read(self, **ti):
        return {"payload": {"tool_name": "Read", "tool_input": dict({"file_path": self.wide}, **ti)}}

    def test_a_store_that_would_not_answer_stays_native(self):
        """No entry for the range, or the entry already carried its note: Python answers nothing, so native decides, and
        leaves what Python leaves (no lock file made beside the store)."""
        with open(self.store, "w") as f:
            json.dump({"n": 0, "r": {}}, f)
        self.cases([("an empty store", self.read(), True),
                    ("an empty store, a range", self.read(offset=2, limit=5), True)])
        self.keep(noted=True)
        self.cases([("the range was noted already", self.read(), True)])
        self.keep(off=3, lim=7)  # an un-noted entry, but for another range
        self.cases([("another range's entry", self.read(), True),
                    ("another range's entry, a bigger limit", self.read(offset=3, limit=8), True)])
        self.keep(noted=True, extra={f"{os.path.realpath(self.wide)}-other:1:2000": {"h": "x", "at": 1}})
        self.cases([("a noted range beside an un-noted one of a longer name", self.read(), True)])

    def test_an_entry_that_may_be_noted_goes_to_python(self):
        """An un-noted entry for the very range (offset and limit, their defaults 1 and 2000, as hooks._read_range keys it):
        Python may answer with a note, so native defers."""
        self.keep()
        self.cases([("the whole file", self.read(), False),
                    ("the whole file, explicit defaults", self.read(offset=1, limit=2000), False),
                    ("another range", self.read(offset=2, limit=5), True)])
        self.keep(off=2, lim=5)
        self.cases([("a range", self.read(offset=2, limit=5), False),
                    ("the whole file", self.read(), True)])
        self.keep(digest="0" * 40)  # changed since: Python may answer with the hunks
        self.cases([("a changed range", self.read(), False)])
        self.keep(name=self.wide)
        os.symlink(self.wide, os.path.join(self.repo, "link.txt"))
        self.cases([("the same file through a link", self.read(file_path=os.path.join(self.repo, "link.txt")), False),
                    ("the same file by a relative path", self.read(file_path="wide.txt"), False)])

    def test_a_store_native_cannot_read_goes_to_python(self):
        for name, text in (("not JSON", "{nope"), ("a list", "[]"), ("no r", '{"n": 1}'), ("r a list", '{"n": 1, "r": []}'),
                           ("empty file", ""), ("an entry that is no object", None)):
            with self.subTest(name), open(self.store, "w") as f:
                f.write(text if text is not None else
                        json.dumps({"n": 1, "r": {f"{os.path.realpath(self.wide)}:1:2000": 5}}))
            self.cases([(name, self.read(), False if name != "an entry that is no object" else True)])

    def test_a_store_of_another_agent_or_a_ranged_bad_input_is_native(self):
        self.keep()
        agent = {"payload": {"tool_name": "Read", "agent_id": "ab12", "tool_input": {"file_path": self.wide}}}
        self.cases([("another agent's read", agent, True),
                    ("pages given", self.read(pages="1"), True),
                    ("a limit of 0", self.read(limit=0), True),
                    ("a float offset", self.read(offset=1.5), True),
                    ("a bool limit", self.read(limit=True), True)])

    def test_a_store_in_a_folder_python_cannot_name_is_native(self):
        """An id that is no word names no store: hooks._read_seen_path is None, so a repeat of it is no note."""
        self.keep()
        odd = {"payload": {"tool_name": "Read", "session_id": "a/b", "tool_input": {"file_path": self.wide}}}
        self.cases([("an odd session id", odd, True)])
