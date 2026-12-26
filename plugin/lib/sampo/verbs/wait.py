"""sampo wait (T-5593): one call that blocks until a background job ends, a process is gone or a file changes. The handler
stays sampo.jobsreg.cmd_wait; it is a verb file, not an edit of cli._build_parser (T-10731)."""
NAME = "wait"
TIER = ("Running elsewhere", 1299)
HELP = ("one call that blocks up to 570 s until a job from sampo jobs ends, a --pid is gone, or a --file exists (--grep: "
        "a line in its last MiB matches), then returns: exit 0 on change, 124 at the timeout (T-5593)")
FN = ("sampo.jobsreg", "cmd_wait")


def arguments(s):
    s.add_argument("job", nargs="?", help="a job id from sampo jobs, or its unique prefix")
    s.add_argument("--pid", type=int, help="wait until this process is gone")
    s.add_argument("--file", dest="path", help="wait until this file exists, or with --grep until a line in its last MiB matches")
    s.add_argument("--grep", help="with --file: regular expression to match in the last MiB of a regular file")
    s.add_argument("--timeout", type=float, default=570,
                   help="seconds to wait (default and cap 570; a wait still going then exits 124)")
