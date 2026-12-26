"""T-7192: local steering over Sampo's existing bus."""
NAME = "say"
TIER = ("Running elsewhere", 1291)
HELP = "send a typed request to a live session, task or this project's active builders without waking a model"
FN = ("sampo.bus", "cmd_say")


def arguments(s):
    s.add_argument("words", nargs="+", help="the request, at most 2,000 characters")
    s.add_argument("--kind", default="steer", choices=("steer", "requirement", "priority", "question", "stop"),
                   help="request type. A stop is a request, never a signal or change of authority")
    s.add_argument("--to", metavar="SESSION|TASK|all",
                   help="required. Unique session prefix of at least six characters, T-N or all in this project")
