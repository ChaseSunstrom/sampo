#!/usr/bin/env python3
"""Fail when a commit's files are not fit for a public repository. Values are masked, never printed.

    python3 scripts/sampo_publish_check.py [COMMIT] [--base origin/main] [--notes DIR] [--accept KIND] [--list KIND]

FIT speaks of one tree, never of the commits before it or their messages: publish that tree as one new commit on the
public branch (git commit-tree), never the branch it stands on. A program also can't see a private fact in plain words
that is on no list; that takes a reader.

It reads the commit's own tree, not the checkout. What BASE (the public branch) already shows is not news, so only new
lines and new pictures count, apart from the words that may never show. The kinds of finding:

    path      a file that never belongs in public: raw screenshots, a database, an environment file
    left      a file or a line that .sampo-leave-out withholds and the mirror still holds (sampo sync export takes it out)
    term      Sampo's own private-term check (sampo private, the secrets file), as sampo ship runs it
    word      a word from DIR/words.txt
    secret    a credential's shape (sampo secrets' patterns)
    value     an address, a login, an e-mail, a home folder, a hardware address, an account or session id
    money     an amount of money beside a cap, a budget or a day's or week's spend
    picture   a picture, film, sound, font or other binary file that nobody has looked at yet
    link      a link or picture in README.md, INSTALL.md or docs/ that leads to no file in the tree

DIR (default ~/.local/share/sampo-publish, owner only) stays on this machine. words.txt has one word a line: `!word` may
not occur at all, `word` may not be new, `~word` asks for a look at each new line that has it (another project's name).
seen.json keeps digests of what somebody looked at and found harmless: `--accept KIND` adds the open findings of that
kind, so look at them first (`--list KIND` names every one). A term, a `!word`, a path and a left file can't be accepted.
Exit 0: fit to publish. 1: findings. 2: the check could not run, which is never a pass."""
import argparse
import hashlib
import ipaddress
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "plugin" / "lib"))
from sampo import core as c, release, secrets, sync  # noqa: E402

NOTES = Path("~/.local/share/sampo-publish").expanduser()
NEVER_PATH = re.compile(r"(?i)^shots/|(?:^|/)\.env(?!\.(?:example|sample|template)$)[^/]*$|\.(?:sqlite3?|db|pem|p12|kdbx)$|"
                        r"(?:^|/)(?:id_rsa|id_ed25519|private-terms\.json|secrets\.env|\.credentials\.json)$")
_IP = r"(?:\d{1,3}\.){3}\d{1,3}"
VALUES = [
    ("address", re.compile(rf"(?<![\w.])(?:[\w.+-]+@)?({_IP})(?![\w]|\.\d)")),
    ("e-mail", re.compile(r"(?<![\w.+/:-])[\w.+-]{2,64}@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?![\w(])", re.I)),
    ("login", re.compile(r"(?<![\w.])(?:root|admin|ubuntu|debian|pi)@(?!localhost)[a-z][\w.-]+")),
    ("home folder", re.compile(r"(?<![\w.~-])/(?:home|Users)/[a-z][\w-]*|(?<![\w-])-home-[a-z]\w+(?=-)")),
    ("hardware address", re.compile(r"(?<![\w:])(?:[0-9a-f]{2}:){5}[0-9a-f]{2}(?![\w:])", re.I)),
    ("local name", re.compile(r"(?<![\w.-])(?:[\w-]+\.)+(?:lan|ts\.net|home\.arpa)(?![\w-])", re.I)),
    ("account id", re.compile(r"(?<!\w)(?:session|cse|org|user|acct)_01\w{16,}|"
                              r"(?i:(?:organi[sz]ation|account|user)_?(?:uu)?id)\W{1,6}[0-9a-f]{8}-[0-9a-f-]{27}")),
]
HOME_NETS = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10")]
MONEY = re.compile(r"(?i)\$\d[\d,.]*\s*(?:/|a |per )\s*(?:day|week|month)\b|(?:cap|budget|allowance|spend|spent)\b[^.\n]{0,24}\$\d[\d,.]*|"
                   r"\$\d[\d,.]*[^.\n]{0,16}\b(?:cap|budget|allowance)\b")
EXAMPLE_MAIL = re.compile(r"(?i)@(?:[\w-]+\.)*(?:example|invalid|test|localhost)(?:\.\w+)?$|@(?:[\w-]+\.)*(?:example\.\w+|noreply\.github\.com)$|"
                          r"\.(?:png|svg|service|scope|md|py|js)$")
PICTURE = re.compile(r"(?i)\.(?:png|jpe?g|gif|webp|ico|mp4|webm|wav|mp3|pdf)$")
DOC = re.compile(r"^(?:README|INSTALL|COMMERCIAL|SAMPO)\.md$|^plugin/README\.md$|^docs/[^/]+\.md$")
LINK = re.compile(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)|(?:src|srcset|href)=\"([^\"\s]+)")
FIXED = ("path", "term", "left")  # never accepted; a !word neither


class CannotRun(Exception):
    """The check has no answer, so the tree is not cleared."""


def git(root, *args, stdin=None, ok=(0,)):
    r = subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", *args], input=stdin, capture_output=True, timeout=600)
    if r.returncode not in ok:
        raise CannotRun(f"git {args[0]} failed ({r.returncode})")
    return r.stdout


def mask(value):
    return value[:2] + "*" * min(6, max(1, len(value) - 2))


def digest(kind, value):
    return hashlib.sha256(f"{kind}\0{value}".encode("utf-8", "surrogateescape")).hexdigest()[:20]


def tree(root, commit):
    """{path: blob}: links too, no submodule."""
    rows = git(root, "ls-tree", "-r", "-z", commit).decode("utf-8", "surrogateescape").split("\0")
    return {p: meta.split()[2] for meta, _, p in (r.partition("\t") for r in rows if r) if meta.split()[1] == "blob"}


def blobs(root, ids):
    """(id, bytes) for each blob, through one git process."""
    proc = subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        for i in ids:
            proc.stdin.write(i.encode() + b"\n")
            proc.stdin.flush()
            head = proc.stdout.readline().split()
            if len(head) != 3:
                raise CannotRun("git cat-file lost a file")
            data = proc.stdout.read(int(head[2]))
            proc.stdout.read(1)
            yield i, data
    finally:
        proc.stdin.close()
        proc.stdout.close()
        proc.wait()


def read_words(path):
    """[(rule, word)]: rule is "!", "~" or ""."""
    try:
        rows = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()]
    except (OSError, ValueError):
        raise CannotRun(f"no list of private words at {path}") from None
    words = [(r[0], r[1:].strip()) if r[0] in "!~" else ("", r) for r in rows if r and r[0] != "#"]
    if not words:
        raise CannotRun(f"the list of private words at {path} is empty")
    return words


def word_re(words):
    if not words:
        return None
    longest = sorted({w.lower() for w in words}, key=len, reverse=True)
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(map(re.escape, longest)) + r")(?![a-z0-9])")


def telling_address(ip):
    """A home network's address or a public one; not loopback, a documentation range or four numbers that are none."""
    try:
        x = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return x.is_global and not x.is_multicast or any(x in n for n in HOME_NETS)


def line_values(line):
    for name, rx in VALUES:
        for m in rx.finditer(line):
            v = m.group(0)
            if name == "address" and not telling_address(m.group(1)) or name == "e-mail" and EXAMPLE_MAIL.search(v):
                continue
            yield name, v


def broken_links(path, text, files):
    """Relative links that lead to no file or folder of the tree."""
    folders = {str(p) for f in files for p in Path(f).parents}
    for n, line in enumerate(re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S).split("\n"), 1):
        for m in LINK.finditer(line):
            target = (m.group(1) or m.group(2)).split("#")[0].split("?")[0]
            if not target or re.match(r"[a-z][a-z0-9+.-]*:|/", target, re.I) or "`" in line[:m.start()].rpartition(" ")[2]:
                continue
            full = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if full not in files and full not in folders:
                yield n, target


def left_behind(root, commit, files):
    """The mirror's files and lines that the commit's own .sampo-leave-out withholds: [place]. The open weaknesses are
    those of the tree's briefs and of this machine's records: once their briefs are out, the tree alone can't say which
    ids to look for, so without the records the check does not run."""
    if sync.LEAVE_OUT not in files:
        return
    left = sync.left_entries(git(root, "show", f"{commit}:{sync.LEAVE_OUT}").decode("utf-8"))
    paths = {f: f[len(sync.DIR) + 1:] for f in files if f.startswith(sync.DIR + "/")}
    text = {i: d.decode("utf-8", "replace") for i, d in blobs(root, sorted({files[f] for f in paths}))}
    briefs = []
    for f, rel in paths.items():
        if rel.startswith(sync.BRIEFS) and sync._ID.match(os.path.basename(rel)):
            try:
                briefs.append(c.Brief.parse(text[files[f]]))
            except ValueError:
                yield f"{f}: can't be read as a brief"
    held, project = sync.held_ids(left, briefs), c.find_project(str(root))
    if project:
        held |= sync._held(project, left)
    elif "open-security" in left:
        raise CannotRun("this machine has no records of the project, so the ids of the withheld weaknesses are unknown")
    print(f"looked for {len(held - {sync.DAY_BUDGET})} withheld ids")
    for f, rel in paths.items():
        if sync._withheld(left, held, rel):
            yield f
        elif named := [n for n, ln in enumerate(text[files[f]].split("\n"), 1) if sync._names(held, ln) or sync._amounts(held, ln) != ln]:
            yield f"{f}:{named[0]}" + (f" and {len(named) - 1} more lines" if len(named) > 1 else "")


def terms(root, commit):
    """Sampo's own check over the whole tree: [(file, line numbers)]."""
    try:
        files = release._private_hits(str(root), [], commit)[1]
        lines = release.private_lines(str(root), commit, files, cap=50)
    except SystemExit as e:
        raise CannotRun(f"Sampo's private-term check did not run: {e}") from None
    status = c.private_list()[1]
    if status in ("none", "empty"):
        raise CannotRun("Sampo has no private terms on this machine (sampo private list)")
    print(f"scanned for {len(c.private_terms())} private terms and {len(release.private_values())} values of the secrets file")
    return [(f, lines.get(f, [])) for f in files]


def check(root, commit, base, words, seen):
    """{kind: [(place, what, digest or None)]}, open findings only."""
    out = defaultdict(list)
    new, old = tree(root, commit), tree(root, base)
    never, fresh, look = (word_re([w for r, w in words if r == rule]) for rule in ("!", "", "~"))
    public = set(old.values())
    values = defaultdict(list)  # (kind, name, value) -> places

    def add(kind, place, what, key):
        d = None if key is None else digest(kind, key)
        if d is None or d not in seen:
            out[kind].append((place, what, d))

    for f in new:
        if NEVER_PATH.search(f):
            add("path", f, "never public", None)
        if never and (m := never.search(f.lower())):
            add("word", f"a file name in {os.path.dirname(f) or 'the root'}", mask(m.group(0)), None)
    for place in left_behind(root, commit, new):
        add("left", place, "withheld by .sampo-leave-out", None)
    for f, nums in terms(root, commit):
        add("term", f + (":" + ",".join(map(str, nums)) if nums else ""), "a private term or a secret", None)

    where = defaultdict(list)
    for f, i in new.items():
        where[i].append(f)
    before = {}
    changed = [old[f] for f, i in new.items() if f in old and old[f] != i]
    for i, data in blobs(root, sorted(set(changed))):
        before[i] = set(data.split(b"\n"))
    for i, data in blobs(root, sorted(where)):
        f = where[i][0]
        binary = b"\0" in data[:8000]
        text = data.decode("utf-8", "replace").lower() if never else ""
        if never and never.search(text):
            for n, line in enumerate(text.split("\n"), 1):
                for m in never.finditer(line):
                    add("word", f if binary else f"{f}:{n}", mask(m.group(0)), None)
        for doc in filter(DOC.search, () if binary else where[i]):  # one text may stand at several paths
            for n, target in broken_links(doc, data.decode("utf-8", "replace"), new):
                add("link", f"{doc}:{n}", target, f"{doc}\0{target}")
        if i in public:
            continue
        if binary or any(PICTURE.search(x) for x in where[i]):
            add("picture", f, f"{len(data) // 1024} KB, not looked at", i)
            # words inside a database, a font's or a picture's own notes
            text = "\n".join(m.decode("ascii") for m in re.findall(rb"[\x20-\x7e]{6,}", data))
            lines = list(enumerate(text.split("\n"), 1))
        else:
            had = before.get(old.get(f), set())
            lines = [(n, ln.decode("utf-8", "replace")) for n, ln in enumerate(data.split(b"\n"), 1) if ln not in had]
            shapes = dict(lines)
            for n, kind in secrets.scan_text("\n".join(shapes.values()), config=any(map(secrets.CONFIG.search, where[i]))):
                number, line = lines[n - 1]
                add("secret", f"{f}:{number}", kind, line.strip())
        for n, line in lines:
            low = line.lower()
            place = f if binary else f"{f}:{n}"
            for m in fresh.finditer(low) if fresh else ():
                values["word", "new", m.group(0)].append(place)
            if look and (m := look.search(low)):
                add("word", place, f"look at this line ({mask(m.group(0))})", low.strip())
            if binary:
                continue
            for name, v in line_values(line):
                values["value", name, v].append(place)
            if MONEY.search(line):
                add("money", place, "an amount beside a cap or a spend", low.strip())

    for (kind, name, v), places in only_new(root, base, values):
        add(kind, places[0] + (f" and {len(places) - 1} more" if len(places) > 1 else ""), f"{name} {mask(v)}", v)
    return out


def only_new(root, base, values):
    """The values that no file of BASE shows."""
    if not values:
        return []
    wanted = sorted({v for _, _, v in values})
    # git grep reads its patterns from standard input: none of them shows in the process list
    text = git(root, "grep", "-h", "-a", "-i", "-F", "-f", "-", base, stdin="\n".join(wanted).encode(), ok=(0, 1)).decode("utf-8", "replace").lower()
    return [(k, places) for k, places in values.items() if not re.search(r"(?<![a-z0-9])" + re.escape(k[2].lower()) + r"(?![a-z0-9])", text)]


def load_seen(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        raise CannotRun(f"{path} can't be read") from None


def save_seen(path, seen):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(seen, f, indent=0, sort_keys=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commit", nargs="?", default="HEAD")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--root", default=str(HERE.parent))
    ap.add_argument("--notes", type=Path, default=NOTES)
    ap.add_argument("--accept", action="append", default=[], metavar="KIND")
    ap.add_argument("--list", action="append", default=[], metavar="KIND")
    a = ap.parse_args(argv)
    try:
        commit = git(a.root, "rev-parse", "--verify", a.commit + "^{commit}").decode().strip()
        base = git(a.root, "rev-parse", "--verify", a.base + "^{commit}").decode().strip()
        seen = load_seen(a.notes / "seen.json")
        found = check(a.root, commit, base, read_words(a.notes / "words.txt"), seen)
        for kind in a.accept:
            for place, _, d in found.get(kind, []):
                if d:
                    seen[d] = f"{kind} {place}"
            if kind not in FIXED:
                found[kind] = [r for r in found.get(kind, []) if r[2] is None]
        if a.accept:
            save_seen(a.notes / "seen.json", seen)
    except (CannotRun, OSError, ValueError, subprocess.SubprocessError) as e:
        print(f"publish check: could not run, so nothing is cleared: {e}")
        return 2
    found = {k: v for k, v in found.items() if v}
    for kind, rows in sorted(found.items()):
        print(f"{kind}: {len(rows)}")
        for place, what, _ in rows if kind in a.list else rows[:8]:
            print(f"  {place}  {what}")
        if len(rows) > 8 and kind not in a.list:
            print(f"  ... {len(rows) - 8} more: --list {kind}")
    size = git(a.root, "rev-parse", commit + "^{tree}").decode().strip()
    print(f"publish check: {'NOT FIT' if found else 'FIT'} · commit {commit[:10]} · tree {size} · new since {base[:10]}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
