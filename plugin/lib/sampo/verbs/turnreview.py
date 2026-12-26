"""sampo turnreview (T-8913, T-12572): the opt-in review of each turn's diff at Stop. on|off sets the switch (meta
turn_review.on); status prints it; --tick is the one review the Stop hook starts detached."""
NAME = "turnreview"
TIER = ("Project and settings", 99)
HELP = ("the opt-in review of each turn's diff at Stop: on, off or status; --tick runs one review now (the Stop hook "
        "starts it detached), filing findings as one capture")
FN = ("sampo.turnreview", "cmd_turnreview")


def arguments(s):
    s.add_argument("state", nargs="?", choices=("on", "off", "status"), default="status",
                   help="on or off sets the switch; status (the default) prints it")
    s.add_argument("--tick", action="store_true", help="run one review of the current diff now")
