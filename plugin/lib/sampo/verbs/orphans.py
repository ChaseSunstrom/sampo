"""T-9121. The tool shells a dead claude session left: listed here and in sampo doctor, ended only by an explicit call."""
NAME = "orphans"
TIER = ("Finding your way", 531)
HELP = "list the tool shells a dead claude session left (nothing ended); `orphans end pid:start ...` ends the listed ones"
FN = ("sampo.toolshells", "cmd_orphans")


def arguments(s):
    s.add_argument("words", nargs="*", metavar="end ID", help="`end` then the pid:start ids to end, or nothing to list")
