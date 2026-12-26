"""Inspect the settings catalogue and preview or apply scoped changes."""
NAME = "config"
TIER = ("Project and settings", 783)
HELP = "inspect settings and their sources, check values, preview presets and undo logged changes"
FN = ("sampo.knobs.cli", "cmd")


def arguments(s):
    s.add_argument("action", choices=("list", "get", "explain", "diff", "check", "set", "unset",
                                      "presets", "preset", "history", "undo", "serve", "pin", "unpin",
                                      "export", "import"))
    s.add_argument("words", nargs="*", metavar="ARG",
                   help="list [AREA], get/explain/unset KEY, set KEY VALUE, preset NAME, history/undo [KEY]")
    s.add_argument("--layer", choices=("machine", "org", "project", "task"), help="required for writes and undo")
    s.add_argument("--org", help="organization name for org storage or inspection")
    s.add_argument("--task", help="machine-wide task setting ID, for example T-42")
    s.add_argument("--limit", type=int, help="history rows to display (default 20)")
    s.add_argument("--why", help="short reason to record with a change")
    s.add_argument("--tighten", choices=("lower", "higher", "order", "none"),
                   help="pin only: how far a narrower layer may move from the pinned value (default none)")
    s.add_argument("--dry-run", action="store_true", help="preview a preset without changing any settings")
