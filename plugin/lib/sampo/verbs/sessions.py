"""T-5453, T-5460. Explicit local refresh, separate from the detached session runner."""
NAME = "sessions"
TIER = ("Running elsewhere", 1165)
HELP = "preview a local Claude Code session refresh at an idle Stop, one command at a time"
FN = ("sampo.session", "cmd_sessions")


def arguments(s):
    s.add_argument("action", choices=("refresh",))
    s.add_argument("--session", metavar="SID", help="one local session in this project")
    s.add_argument("--apply", action="store_true", help="send one command to that session, then check its response")
