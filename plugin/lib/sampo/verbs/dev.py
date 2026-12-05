"""sampo dev (T-1554), the first verb to register by its own file (T-10731): the handler stays sampo.new.cmd_dev."""
NAME = "dev"
TIER = ("Every task", 99)
HELP = ("the contributor's loop: when a tracked file changes, sampo check --affected runs the tests linked to it; "
        "--once runs it now (T-1554)")
FN = ("sampo.new", "cmd_dev")


def arguments(s):
    s.add_argument("--once", action="store_true", help="run sampo check --affected once and exit with its code")
    s.add_argument("--interval", type=float, help="seconds between looks at the files (default 1)")
