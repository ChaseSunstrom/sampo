"""Text safe to print or show (T-11018, step 1): plain() strips what could move a cursor, retitle a terminal or disguise
text, plain_lines() applies it per line, fit() cuts a line with an ellipsis. Stdlib only (see __init__.py).
"""
from sampo.base.infra import lazy

_VARSEL = lazy("[︀-️\U000e0100-\U000e01ef]")  # variation selectors: printable, yet stripped below
_LINE_ENDS = lazy("\r\n|[\r\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")
OFF_WORDS = ("off", "0", "no", "false")  # T-10739: a switch or setting set to one of these is off, to one of the next is on
ON_WORDS = ("on", "1", "yes", "true")
NO_FILE_PARTS = ("", ".", "..", ".git")  # a path in a repository with one of these between its slashes names no file of its own
GIT_LOOKS = ("status", "diff", "log", "show")  # the git commands that only look, whatever file they name
COPY_TOOLS = ("cp", "mv", "install", "ln")  # T-13986: they write their last operand (or the -t folder), not the first
WORKTREE_ADD_VALUED = ("-b", "-B", "--reason")  # the options of `git worktree add` whose value is the next word, not the new folder
QUOTED_ESCAPES = ("$", "`", '"', "\\")  # what a backslash escapes inside double quotes
FIND_RUNS = ("-exec", "-execdir", "-ok", "-okdir")  # find's options that run a command, each taking the words up to its ;
SHELL_NAMES = ("sh", "bash", "zsh", "dash", "ksh")  # the shells a pipe or a wrapper names by these words
OPENERS = ("(", "[", "{")  # the brackets that open a group
CLOSERS = (")", "]", "}")  # the brackets that close one, in the same pairs' order

# The verbs of Sampo that only read; for a verb that does more, the argument that says so and its reading values. What a coding CLI
# that `sampo code` runs may do (T-1388, cli._worker_may), and what a builder's lane may do besides its own verbs (fmguard._lane_reads).
# T-1388 review: log appends ledger events (a forged check_run passes a gate); recall and map write with some flags.
WORKER_READS = {"state", "next", "queue", "help", "outline", "gates", "why", "show", "glance", "logs"}
WORKER_SUBREADS = {"task": ("task_cmd", {"show", "list", "ls"}), "lib": ("action", {"search", "show", "list", "suggest"}),
                   "timeline": ("out", {None}),  # printed only: --out would write past the run's own write guard
                   "playbooks": ("action", {"show", "route", "preview"}),  # T-1621: prints, but can rebuild fm
                   # map's map.json cache; route (T-1833) also writes the playbook index in state and one event; not blame (T-1622): git in a FOREMAN_PLAYBOOKS repo runs its filters
                   "vetoes": ("action", {"list"}), "research": ("research_cmd", {"list", "show"}),
                   "design": ("action", {"lint", "palette", "contrast", "tokens", "infer"}),  # T-1506..T-1652: read
                   "img": ("out", {None}),  # T-1630: info and diff read; --out writes
                   "motion": ("action", {"check"})}
WORKER_WRITES = {"queue": ("--replan", "--prune", "--apply"),  # the options that make one of these reads a write: the order in the ledger, items closed
                 "design": ("--save", "--clear")}  # the pane's palette


def plain(s):
    """Text safe to print or show in a dialog: no control, format (bidi overrides, zero-width) or line/paragraph
    separator characters that could move the cursor, retitle the terminal or disguise the text, nor variation selectors
    (T-1621 review: invisible, so a run of them after a character can smuggle a payload)."""
    if isinstance(s, str) and s.isprintable() and not _VARSEL.search(s):  # T-2017: isprintable is False for every
        return s  # Cc, Cf, Zl and Zp character, so printable text has none to strip; ~30x faster than the scan below
    import unicodedata
    return "".join(ch for ch in (s or "") if unicodedata.category(ch) not in ("Cc", "Cf", "Zl", "Zp")
                   and not ("︀" <= ch <= "️" or "\U000e0100" <= ch <= "\U000e01ef"))


def plain_lines(text):
    """plain() for each line of a multi-line text: newlines kept, tabs become spaces (plain() would drop them)."""
    return "\n".join(plain(l.replace("\t", "    ")) for l in (text or "").split("\n"))


def line_ends(text):
    """Every line end that a reader of a brief knows, as \\n (T-13991): open() turns \\r into one, and str.splitlines also splits at \\x0b,
    \\x0c, \\x1c to \\x1e, \\x85, \\u2028 and \\u2029. Asked before a text is checked by line, so the check sees what the reader will."""
    return _LINE_ENDS.sub("\n", text)


def fit(text, width):
    """One line cut to width with an ellipsis."""
    return text if len(text) <= width else text[:max(1, width - 1)] + "…"
