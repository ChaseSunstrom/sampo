"""T-10521 (role runners 1/3 of T-6423): `sampo run --roles build=N,land=M,chores=K` names how many workers each role gets.
build is the lane pool's width (what --parallel N gives), land is the one merge worker (the train lands one lane at a
time, so it is 0 or 1), chores is kept for its own pool (T-10522). Parsing is pure; apply_roles maps it onto run's args."""

ROLES = ("build", "land", "chores")
LAND_MAX = 1  # the train merges one lane at a time
CAP_MAX = 100  # the most lanes `fm lane max` allows, so no role asks for more than a pool can hold
_USAGE = "--roles takes role=N pairs, e.g. --roles build=3,land=1,chores=2 (roles: build, land, chores)"


def parse_roles(text):
    """{role: cap} for the roles `text` names, each at most once. Raises cli.UsageError naming the problem: an empty or
    malformed pair, an unknown or repeated role, a cap that is not a whole number from 0 to CAP_MAX, land above 1, or
    every cap zero (nothing would run)."""
    from sampo import cli
    if not isinstance(text, str) or not text.strip():
        raise cli.UsageError(f"--roles is empty: {_USAGE}")
    caps = {}
    for part in text.split(","):
        pair = part.strip()
        if not pair:
            raise cli.UsageError(f"--roles {text!r} has an empty entry: {_USAGE}")
        role, eq, num = (x.strip() for x in pair.partition("="))
        if not eq:
            raise cli.UsageError(f"--roles entry {pair!r} is not role=N: {_USAGE}")
        if role not in ROLES:
            raise cli.UsageError(f"--roles: unknown role {role!r} (roles: {', '.join(ROLES)})")
        if role in caps:
            raise cli.UsageError(f"--roles: {role} is repeated; name each role once")
        if not (num.isascii() and num.isdigit()):
            why = "negative" if num.startswith("-") and num[1:].isascii() and num[1:].isdigit() else "not a whole number"
            raise cli.UsageError(f"--roles: {role}={num} is {why}; a cap is a whole number from 0 to {CAP_MAX}")
        n = int(num) if len(num) < 8 else CAP_MAX + 1
        if n > CAP_MAX:
            raise cli.UsageError(f"--roles: {role}={num[:12]} is too large; the most is {CAP_MAX}")
        if role == "land" and n > LAND_MAX:
            raise cli.UsageError(f"--roles: land={n} is above {LAND_MAX}: the train lands one lane at a time (land=0 or 1)")
        caps[role] = n
    if not any(caps.values()):
        raise cli.UsageError(f"--roles {text!r} is all zero: no role would run; give one role a cap above 0")
    return caps


def apply_roles(args):
    """Read args.roles (the flag's text, or None) into args.role_caps and set the pool width from build, as --parallel N
    does. No --roles leaves args untouched. Raises cli.UsageError for a bad spec, for --parallel N naming another width
    than build, and for a build or land of 0, whose pools come with T-10522."""
    from sampo import cli
    text = getattr(args, "roles", None)
    if text is None:
        return
    caps = parse_roles(text)
    for role in ("build", "land"):
        if caps.get(role) == 0:
            raise cli.UsageError(f"--roles {role}=0 isn't supported yet: the {role} pool runs only with the chores pool "
                                 "(T-10522); give it 1 or more")
    if "build" in caps:
        typed = getattr(args, "parallel", 1)
        if typed not in (1, caps["build"]):
            raise cli.UsageError(f"--roles build={caps['build']} and --parallel {typed} name two pool widths: drop one")
        args.parallel = caps["build"]
    args.role_caps = caps
