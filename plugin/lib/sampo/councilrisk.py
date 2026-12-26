"""T-5208: advisory classification of literal shell commands for the council. Never executes or authorizes a command."""
import os
import re

import fmguard as guard
from sampo.base.text import SHELL_NAMES


_SQL = re.compile(r"(?:^|;)\s*(?:drop\s+(?:table|database|index|schema|view|role|user|function|sequence|trigger)\b"
                  r"|truncate\s+(?:table\s+)?[\w\"`\[])", re.I)
_FORGE_WRITES = frozenset("add approve archive cancel close comment create delete edit enable disable fork merge "
                          "publish reopen rerun review run set sync transfer unarchive update upload".split())
_SHELLS = set(SHELL_NAMES)


def _git(args):
    verb, rest = guard._fm_subcommand(args, guard._GIT_VALUED, twins=False)
    opts = rest[:rest.index("--")] if "--" in rest else rest
    short = "".join(a[1:] for a in opts if re.fullmatch(r"-[a-zA-Z]+", a))
    if verb in ("push", "clean") and ("--dry-run" in opts or "n" in short):
        return None
    if verb == "push":
        forced = ("f" in short or "d" in short or "--delete" in opts or "--mirror" in opts
                  or any(a.split("=")[0] in guard.PUSH_FORCE for a in opts)
                  or any(a.startswith(("+", ":")) for a in rest))
        return "destructive" if forced else "outward"
    if (verb == "clean" or verb == "reset" and "--hard" in opts
            or verb == "checkout" and ("--" in rest or "." in opts or "--force" in opts or "f" in short)
            or verb == "restore" and ("--worktree" in opts or "W" in short or not ("--staged" in opts or "S" in short))):
        return "destructive"
    return None


def _sends(name, args):
    """Explicit method, or a body that makes the default method a write."""
    forge = name in ("gh", "glab")
    fields = ("--field", "--raw-field", "--input") if forge else (
        "--data", "--data-ascii", "--data-binary", "--data-raw", "--data-urlencode", "--json",
        "--form", "--form-string", "--upload-file", "--post-data", "--post-file", "--body-data", "--body-file")
    method, body = "", False
    for i, word in enumerate(args):
        if word == "--":
            break
        key, _, value = word.partition("=")
        compact = re.fullmatch(r"-[fsSLkviN]*([XdFT])(.*)", word) if name == "curl" else None
        if compact and compact[1] == "X":
            key, value = "--request", compact[2]
        elif forge and word.startswith("-X"):
            key, value = "--method", word[2:]
        if key in ("--method", "--request"):
            method = value or (args[i + 1] if i + 1 < len(args) else "?")
        elif key in fields or (forge and word.startswith(("-f", "-F"))) or compact:
            body = True
    if method:
        return method.upper() not in ("GET", "HEAD") or (body and name == "curl")
    return body and not (name == "curl" and ("--get" in args or "-G" in args))


def _classify(name, args):
    if guard._check_publish(name, args):
        return "outward"
    if name == "git":
        return _git(args)
    if name == "rm":
        for a in args:
            if a == "--":
                break
            if a == "--recursive" or re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*", a):
                return "destructive"
    if name in ("gh", "glab"):
        noun, rest = guard._fm_subcommand(args, (*guard.FORGE_VALUED, "--host"), twins=False)
        verb, _ = guard._fm_subcommand(rest, guard.FORGE_VALUED, twins=False)
        if (noun == "api" and _sends(name, rest)) or (noun != "api" and verb in _FORGE_WRITES):
            return "outward"
    if name in ("curl", "wget") and _sends(name, args):
        return "outward"
    if name == "ssh" and args and not {"-V", "-G", "-Q"}.intersection(args):
        return "outward"
    if name == "rsync" and any(a == "--dry-run" or re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", a) for a in args):
        return None
    if name in ("scp", "rsync"):
        if any(not a.startswith("-") and re.match(r"(?:[^/:\s]+:|(?:ssh|rsync)://)", a) for a in args):
            return "outward"
    return None


def risky(cmd):
    """Return destructive before outward for a mixed command. None means no literal match, never permission."""
    if not isinstance(cmd, str) or not cmd.strip():
        return None
    pending, seen, result = [cmd], set(), None
    while pending and len(seen) < 64:
        text = pending.pop()
        if text in seen:
            continue
        seen.add(text)
        shell, bodies = guard._heredocs(text)
        shell = guard._strip_comments(shell)
        pending.extend(guard._subst_bodies(shell, tails=False))
        previous = []
        for part in guard._split(guard._tokens(guard._lines(shell))):
            argv, _ = guard._strip_wrappers(part.argv)
            if not argv:
                continue
            name, args = os.path.basename(argv[0]), argv[1:]
            if name in _SHELLS:
                pending.extend(guard._shell_c(args))
            elif name == "eval":
                pending.append(" ".join(args))
            if name in ("psql", "mysql", "mariadb", "sqlite3", "sqlcmd"):
                sql = [*args, bodies, *(s for op, s in part.feeds if op == "<<<")]
                if part.piped and previous[:1] in (["echo"], ["printf"]):
                    sql.extend(previous[1:])
                if any(_SQL.search(s) for s in sql):
                    return "destructive"
            elif name.lower() in ("drop", "truncate") and _SQL.search(" ".join(argv)):
                return "destructive"
            previous = argv
            match = _classify(name, args)
            if match == "destructive":
                return match
            result = match or result
    return result
