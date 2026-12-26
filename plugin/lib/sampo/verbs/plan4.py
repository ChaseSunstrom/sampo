"""sampo plan4 (T-7288): the calls a plan_4*.sh script made for one task, as one verb: the handler is sampo.plan4.cmd_plan4."""
NAME = "plan4"
TIER = ("Every task", 61)
HELP = ("plan one task in one call: its criterion verifies, sections, extra fields, criteria, steps, log lines and "
        "(--brief) its lane brief, in the order the plan_4 scripts ran them; a call already in place is skipped, the "
        "first failing call stops the rest, --dry-run prints the chain and writes nothing (T-7288)")
FN = ("sampo.plan4", "cmd_plan4")


def arguments(s):
    s.add_argument("id", help="the task to plan (its id)")
    s.add_argument("--verify", action="append", default=[], metavar="N=CMD",
                   help="criterion N's verify command (task ac ID edit N --verify CMD); repeatable")
    s.add_argument("--section", action="append", default=[], metavar="NAME=TEXT",
                   help="set a brief section, e.g. Approach=...; repeatable (task set --section NAME --text TEXT)")
    s.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                   help="set a field, e.g. priority=urgent (task set ID KEY=VALUE); repeatable")
    s.add_argument("--ac", action="append", default=[], metavar="TEXT :: CMD",
                   help="add a criterion with its verify, as task new --ac takes it; repeatable")
    s.add_argument("--step", action="append", default=[], metavar="TEXT",
                   help="add a step to the end of the task; repeatable")
    s.add_argument("--log", action="append", default=[], metavar="TEXT",
                   help="append a log line; repeatable")
    s.add_argument("--brief", action="store_true", help="then run lane brief for the task and print its launch and plan lines")
    s.add_argument("--dry-run", action="store_true", help="print the chain of calls and write nothing")
