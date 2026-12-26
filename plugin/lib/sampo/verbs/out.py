"""T-6128. Explicit local queries of the current session's saved Bash output."""
NAME = "out"
TIER = ("Finding your way", 530)
HELP = "show part of this session's saved Bash output by the ID in a compact note"
FN = ("sampo.outfetch", "cmd_out")


def arguments(s):
    s.add_argument("saved_id", metavar="ID")
    part = s.add_mutually_exclusive_group()
    part.add_argument("--grep", metavar="RE", help="matching lines with context")
    part.add_argument("--lines", metavar="A-B", help="inclusive 1-based line range")
    s.add_argument("--around", type=int, metavar="N", help="context lines per side with --grep (default 2, max 20)")
