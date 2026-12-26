"""T-3836. Project-local review of existing evidence, on demand only."""
NAME = "oversee"
TIER = ("Reports", 974)
HELP = ("review recent guard refusals, reopened closes and repeated steer patterns; --steer sends each live session "
        "its check and files a recurring rule as a task")
FN = ("sampo.steerrecur", "cmd_oversee")


def arguments(s):
    s.add_argument("--steer", action="store_true", help="send each live session with signals its check (once a day per "
                                                       "signal) and file each rule that recurs as one open task")
