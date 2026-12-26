"""sampo close4 (T-7289): one close as focus, task prove, then task finish only on a passed proof, then task show."""
NAME = "close4"
TIER = ("Every task", 99)
HELP = ("one close: focus the task, prove it, finish it only if the proof passed, then show it; --dry-run prints the "
        "chain and runs nothing; --step N records the run as that step's evidence first and --review asks the lens "
        "reviewers before the finish; finish's flags follow a --")
FN = ("sampo.close4", "cmd_close4")


def arguments(s):
    s.add_argument("id", metavar="ID", help="the task to close")
    s.add_argument("--run", required=True, help="the command task prove runs (its tests must fail on the start tree "
                                                "and pass now)")
    s.add_argument("--timeout", type=int, metavar="S", help="seconds task prove may run (passed as its --timeout)")
    s.add_argument("--step", type=int, action="append", metavar="N", help="record the run as this step's evidence first (repeatable)")
    s.add_argument("--review", action="store_true", help="after the proof, sampo audit run: its headless reviewers, one per lens "
                                                         "(paid turns), whose results the finish reads")
    s.add_argument("--dry-run", action="store_true", help="print the sampo calls it would make, in order, and run none")
    s.add_argument("finish", nargs="*", metavar="FINISH_FLAG",
                   help="flags for sampo task finish, after a --: --audit TEXT, --lens 'edge: …', --lesson, --docs …")
