"""sampo sealed REQUEST: a model of the user's own changes a copy of the project in a sandbox and leaves a branch to review (T-15235).

The copy holds the committed files with their last 30 commits (so also what one of these removed), no network, no home folder and nothing else of this machine, so the model may run any
command there and no guard has to read it. It works with three tools (bash, edit, write) and no step plan. Then a fresh
context tries the change on the project's own inputs in a copy of that copy, and what it saw go wrong is mended. The answer
leaves the sandbox as one patch that a git inside it wrote, and becomes one commit on a new branch sealed/ID, made with an
index of its own: no file, hook or setting of the copy runs or is trusted out here. Nothing is merged."""
import base64
import contextlib
import glob
import html
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import stat
import subprocess
import tempfile
import time
import urllib.parse

from sampo import core as c

MINUTES = 50  # for one request
BUILD = 0.55  # the share of it after which the change is tried as it stands, so that there is time to mend what that shows
TURNS = 240
PROBE_SECONDS, PROBE_LAST, PROBE_TURNS = 600, 300, 40  # for the fresh context that tries the change, and for its last answer
OUTPUT = 14000  # characters of one command's output the model sees
NOTES = 16000  # characters of its own reasoning it gets back when that took a whole answer
WINDOW = 520_000  # characters of conversation kept whole; past it the oldest outputs are dropped
PICTURES = 3
DISK_FREE = 8 << 30  # a command that leaves less of the disk is stopped
MEMORY_FREE = 2 << 30  # and one that leaves less of this machine's memory
COPY_MAX, COPY_FILES = 4 << 30, 400_000  # of a repository the model worked in, copied for a trial or a grade
PATCH_MAX = 20 << 20
SYSTEM = """You are a senior engineer who changes a real repository. It is at {root}, in a sandbox without network. Use the tools.
How to work:
1. Find the code the goal is about, its callers, and the existing tests of that area. Read how those tests call the code: the output
   format, the function signatures and the names they use are the conventions your change has to follow. Read a whole function or a
   few hundred lines at once, not ten lines at a time, and stop reading when you know where the change goes.
   Run each example the goal gives and note what comes out beside what the goal wants to come out. What it says it expects is the
   requirement for all of them: also when it says so in a comment, an aside or a question, when nothing fails there today, or when the
   code around it does otherwise. Take the narrower reading only if the wider one breaks an existing test.
2. Write tests for each thing the goal asks for ("Done when", if it has such lines) in the test file where that area's tests live, in
   their style, before the code. For a reported bug, first see it happen.
3. Implement the whole goal, with the names it gives, in the style of the code around it. Update help text and docs that name it.
   For a wrong result, look for the same one beside it: the function's other modes, the opposite direction, the sibling types that share
   its code. Where you see it there too and no test or doc calls it right, mend the shared cause, not only the case that was reported.
4. Run the change on inputs as they really look in this project: find them in its tests, docs, templates and records. Then run your
   tests and the area's existing tests (python3 -m unittest path or -k name from the folder the project uses; only the classes that
   touch your change, as whole files can take minutes). Fix what fails.
   People write the same input in several forms (one per line, several on one line, with other marks): handle those this project uses.
   When the input is a format that others define too, read how the installed libraries and tools that read or write it treat each form
   (find their source and run them). Refuse a form as unsupported only when they refuse it, not because the project never wrote it.
5. Read `git diff` once more against the goal. When every line of it is met, answer without a tool call: DONE.
Each result says how much time is left. Spend it on the change and on checks that could show it wrong, not on running passing tests again."""
PLAIN = """You are at {root}, a code repository in a sandbox without network. Resolve the issue you are given by changing the repository's files with
the tools. When you are finished, answer without a tool call: DONE."""  # for comparison: the same model and tools, none of the method
PROBE = """You try out a change that someone else made in a repository, before it is accepted. The repository with the change is at {root}, in a
sandbox without network: a copy, so nothing you do there counts. Use the tools. You don't fix anything.
1. From the goal's own words, not from the diff, write down what must now work, and for whom. Run each example the goal gives. What it
   says it expects, also in a comment, an aside or a question, must come out for every one of them, not only for the one that failed.
2. Look up how the inputs of that behaviour really look in this project: existing tests, docs, templates, examples, records. People write
   the same thing in several forms, and the forms this project already uses all count. For a format that others define too, so do the forms
   that the installed libraries for it accept.
3. Then read `git diff`, and run the changed code on at least eight such inputs: the usual form first, then the other forms, then empty,
   repeated, and wrong ones. Run the real command where there is one, not only the function. For a mended wrong result, also try the
   function's other modes and the sibling types that share its code: the same wrong result there counts as something you saw go wrong.
4. Answer without a tool call. List only what you saw go wrong when you ran it, most serious first, at most 6 points, each with the exact
   input, what came out, and the words of the goal that ask for something else. Also name a line of the goal with no code behind it.
   Matters of taste don't count. If nothing went wrong, answer NOTHING."""


def _tool(name, about, **fields):
    return dict(type="function", function=dict(name=name, description=about, parameters=dict(
        type="object", properties={k: dict(type="string", description=v) for k, v in fields.items()}, required=list(fields))))


TOOLS = [
    _tool("bash", f"Run a bash command in the repository's top folder and see its output (at most {OUTPUT} characters of it). "
          "It is stopped after 150 seconds, and what it left running in the background is stopped with it: run a long test set in parts. "
          "Files in the repository and /tmp stay for the next command; the folder and variables you set do not.", command="the command"),
    _tool("edit", "Replace one piece of text in a file. The old text must be in the file exactly once: give enough whole lines around it.",
          path="the file, from the top of the repository", old="the text to replace, whole lines copied exactly", new="the text to put there"),
    _tool("write", "Write a whole new file, or replace a whole small one.", path="the file, from the top of the repository", content="everything in it"),
]


LOOK = _tool("look", "See an HTML or SVG file of the repository as a browser draws it: you get the picture, and a list of what a measurement of the "
             "page found (errors, text that is cut off, overlaps or is hard to read, a page wider than the screen).",
             path="the file, from the top of the repository", width="the screen's width in pixels, 320 to 1920",
             height="the screen's height in pixels, 300 to 2400", seconds="how long after loading the picture is taken, 0 to 20: look twice to judge motion")
MEASURE = r"""<script>addEventListener("load",()=>setTimeout(()=>{const out=[],say=(k,e,t)=>{if(out.length<40)out.push(k+": <"+e.tagName.toLowerCase()+(e.id?"#"+e.id:"")+"> "+JSON.stringify((t||e.textContent||"").trim().replace(/\s+/g," ").slice(0,60)))};
const W=document.documentElement.clientWidth;if(document.documentElement.scrollWidth>W+1)out.push("the page is "+document.documentElement.scrollWidth+" px wide on a "+W+" px screen");
const rgb=c=>(c.match(/[\d.]+/g)||[]).map(Number),lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const texts=[];for(const e of document.body?document.body.querySelectorAll("*"):[]){const s=getComputedStyle(e);if(s.visibility=="hidden"||s.display=="none"||+s.opacity<.05)continue;
const own=[...e.childNodes].filter(n=>n.nodeType==3&&n.textContent.trim());if(!own.length||/^(script|style|title|desc|noscript|option)$/i.test(e.tagName))continue;const t=own.map(n=>n.textContent).join(" ");
const r=document.createRange();r.selectNodeContents(own[0]);const b=r.getBoundingClientRect();if(b.width<2||b.height<2)continue;
if((s.overflowX=="hidden"||s.overflowX=="clip")&&e.scrollWidth>e.clientWidth+2&&b.height>8)say("text is cut off",e,t);
if(b.right>W+2||b.left<-2)say("text runs off the screen",e,t);if(parseFloat(s.fontSize)<10.5&&!e.closest("svg"))say("text under 11 px",e,t);
let p=e,bg=null;while(p&&!bg){const q=getComputedStyle(p),c=rgb(q.backgroundColor);if(q.backgroundImage!="none"||p.tagName=="svg")break;if(c.length==3||c[3]>.95)bg=c;p=p.parentElement}
const col=rgb(s.color);if(bg&&(col.length==3||col[3]>.95)){const a=lum(col),d=lum(bg),k=(Math.max(a,d)+.05)/(Math.min(a,d)+.05),big=parseFloat(s.fontSize)>=24;if(k<(big?3:4.5))say("contrast "+k.toFixed(1)+" to 1",e,t)}
texts.push([e,b,t])}
for(let i=0;i<texts.length&&i<400;i++)for(let j=i+1;j<texts.length&&j<400;j++){const [e,a,t]=texts[i],[f,b,u]=texts[j];if(e.contains(f)||f.contains(e))continue;
const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>4&&h>Math.min(a.height,b.height)*.35)say("text overlaps "+JSON.stringify(u.trim().slice(0,30)),e,t)}
const o=document.createElement("pre");o.id="sampo-found";o.textContent=JSON.stringify(out);document.body.append(o)},900))</script>"""


def browser():
    """The folder of a headless browser on this machine, or None."""
    from sampo import shot
    found = os.path.realpath(shot.chrome() or "")
    return os.path.dirname(found) if os.path.basename(found) == "chrome-headless-shell" else None


def look(work, path, width=1280, height=800, seconds=1.0):
    """(picture as PNG bytes or None, what was found): the file drawn by a browser in a sandbox that holds only the browser and a
    read-only view of the repository."""
    program, file = browser(), Path(work) / path
    if not program:
        return None, "There is no headless browser on this machine"
    with tempfile.TemporaryDirectory(prefix="sampo-look-") as d:
        def read(name, most):
            fd = os.open(os.path.join(d, name), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as f:
                return f.read(most)

        def draw(options, over=None):
            name = "/repo/" + str(path)
            binds = ["--ro-bind", program, "/opt/browser", *(["--ro-bind", over, name] if over else [])]
            page = "file://" + urllib.parse.quote(name)
            return jail(work, "exec /opt/browser/chrome-headless-shell --no-sandbox --disable-gpu --enable-unsafe-swiftshader --hide-scrollbars --enable-logging=stderr "
                        "--renderer-process-limit=1 --js-flags=--max-old-space-size=768 "
                        f"--window-size={width},{height} --virtual-time-budget={max(1, round(seconds * 1000))} {shlex.quote(page)} {options}", 60, d, binds, "ro")
        said = draw("--screenshot=/tmp/look.png")
        try:
            png = read("look.png", 8 << 20)
        except OSError:
            return None, "The browser drew nothing: " + said[-400:]
        errors = [x.split("CONSOLE", 1)[1][:300] for x in said.split("\n") if "CONSOLE" in x and re.search(r"Error|error|Failed|not ", x) and "GL Driver" not in x][:10]
        found = []
        if file.suffix.lower() in (".html", ".htm"):
            mark = "found-" + secrets.token_hex(8)  # no page holds it by accident; a script of the page could, so this is advice to its maker and no proof
            with tempfile.TemporaryDirectory(prefix="sampo-look-") as apart:  # no sandbox may write here: nothing to be led astray by
                copy = os.path.join(apart, "page.html")
                with open(copy, "w", errors="surrogateescape") as f:
                    f.write(file.read_text(errors="surrogateescape") + MEASURE.replace("sampo-found", mark))
                draw("--dump-dom > /tmp/dom.txt", over=copy)
            try:
                said = read("dom.txt", 16 << 20).decode(errors="replace").rpartition(f'<pre id="{mark}">')[2].partition("</pre>")[0]
                found = [str(x)[:300] for x in json.loads(html.unescape(said[:60_000]))[:40]]
            except (OSError, ValueError, TypeError, RecursionError):
                found = ["the page could not be measured"]
    return png, "\n".join([f"Drawn at {width}x{height}, {seconds:g} s after loading.", *["error" + x for x in errors], *found] +
                          ([] if errors or found else ["The measurement found nothing wrong."]))


def short(folders):
    """What runs out on this machine, as the note a stopped command ends with; "" when nothing does."""
    if any(shutil.disk_usage(x).free < DISK_FREE for x in folders):
        return f"\n[stopped: under {DISK_FREE >> 30} GB of disk are free; delete what you no longer need]"
    try:
        with open("/proc/meminfo", encoding="ascii") as f:
            left = next(int(x.split()[1]) << 10 for x in f if x.startswith("MemAvailable:"))
    except (OSError, StopIteration, ValueError):
        return ""
    return "" if left >= MEMORY_FREE else f"\n[stopped: under {MEMORY_FREE >> 30} GB of memory are free on this machine; do it with less at once]"


# What of /etc the loader, Python, git, bash and the browser read. Nothing here names this machine or who uses it: the rest of /etc
# does, and the accounts and host names a program asks for are made up in jail().
ETC = ("ld.so.cache", "ld.so.conf", "ld.so.conf.d", "alternatives", "fonts", "localtime", "nsswitch.conf", "protocols", "services", "mime.types",
       "ssl/openssl.cnf", "pki/tls/openssl.cnf", "crypto-policies", "perl")  # no certificates: there is no network, and one made here can name its maker
PYTHON_ETC = "/etc/python3*"  # Debian's Python imports its site settings from there


def jail(work, command, seconds=150, tmp=None, binds=(), mode="rw"):
    """The command's output in the sandbox: the system read-only, the repository writable, nothing else of this machine. /tmp is
    the folder tmp, which later commands see again, or empty memory. It is stopped when little disk or memory is left, and the
    kernel ends it before anything else when memory runs out sooner than that is seen."""
    room = ["--bind", str(tmp), "/tmp"] if tmp else ["--size", "2147483648", "--tmpfs", "/tmp"]
    from sampo import fence
    etc = [x for path in [*("/etc/" + x for x in ETC), *glob.glob(PYTHON_ETC)] for x in ("--ro-bind-try", path, path)]
    made, fds = [], []
    for name, text in (("passwd", f"sandbox:x:{os.getuid()}:{os.getgid()}:sandbox:/tmp/home:/bin/bash\n"), ("group", f"sandbox:x:{os.getgid()}:\n"),
                       ("hosts", "127.0.0.1 localhost sandbox\n::1 localhost\n")):
        read, write = os.pipe()  # a few bytes, so writing them before anyone reads never waits
        os.write(write, text.encode())
        os.close(write)
        fds.append(read)
        made += ["--perms", "0444", "--ro-bind-data", str(read), "/etc/" + name]
    argv = [fence.helper().find_bwrap() or "bwrap", "--ro-bind", "/usr", "/usr", *etc, *made, "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64", "--dev", "/dev", "--proc", "/proc", *room, "--dir", "/tmp/home",
            "--bind" if mode == "rw" else "--ro-bind", str(work), "/repo", *binds,
            "--chdir", "/repo", "--unshare-all", "--hostname", "sandbox", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "PATH", "/usr/bin:/bin",
            "--setenv", "HOME", "/tmp/home", "--setenv", "LANG", "C.UTF-8", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "nice", "-n", "19", "choom", "-n", "1000", "--", "prlimit",
            "--as=6442450944" if mode == "rw" else "--data=3221225472",  # a browser reserves far more than it uses: what it writes to counts
            "--nproc=512", "--fsize=268435456", "timeout", "-k", "5", str(seconds), "bash", "-c", command]
    with tempfile.TemporaryFile() as said:  # a file, which --fsize bounds, so a flood of output never fills this process
        try:
            # --clearenv is for the command only: bwrap itself is process 1 in there, and /proc/1/environ would show Sampo's keys
            run = subprocess.Popen(argv, stdout=said, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, pass_fds=fds, env={"PATH": "/usr/bin:/bin"})
        finally:
            for fd in fds:  # the sandbox has its own
                os.close(fd)
        end, full = time.monotonic() + seconds + 20, ""
        try:
            while True:
                try:
                    code = run.wait(0.05)  # often: a loop of fallocate takes gigabytes in a second
                    break
                except subprocess.TimeoutExpired:
                    full = short([work, tmp] if tmp else [work])
                    if full or time.monotonic() > end:
                        code = 124
                        break
        finally:
            if run.poll() is None:
                run.kill()  # and with it all in its process namespace
                run.wait()
        size, head, tail = said.seek(0, 2), OUTPUT * 2 // 3, OUTPUT // 3
        said.seek(0)
        out = said.read(OUTPUT if size <= OUTPUT else head).decode(errors="replace")
        if size > OUTPUT:
            said.seek(size - tail)
            out += f"\n[... {size - OUTPUT} bytes left out ...]\n" + said.read(tail).decode(errors="replace")
    return out + full + f"\n[exit {code}{': stopped after ' + str(seconds) + ' s' if code == 124 and not full else ''}]"


RUNNER = """import os, sys, unittest
def main():
    with open("/tmp/word") as f:
        word = f.read()
    os.remove("/tmp/word")
    ours, turn = os.pipe()
    child = os.fork()
    if not child:  # the tree's code is loaded here, in a process that has let go of the word
        os.close(ours)
        del word
        sys.path.insert(0, os.getcwd())
        result = unittest.TextTestRunner(stream=sys.stdout, verbosity=0).run(unittest.defaultTestLoader.loadTestsFromName(sys.argv[1]))
        good = result.testsRun == 1 and result.wasSuccessful() and not result.skipped and not result.expectedFailures
        sys.stdout.flush()
        os.write(turn, b"green" if good else b"red")
        os._exit(0)
    os.close(turn)
    os.waitpid(child, 0)
    os.set_blocking(ours, False)  # what the test started may still hold the other end
    try:
        said = os.read(ours, 100)
    except BlockingIOError:
        said = b""
    print("\\n" + word, "green" if said == b"green" else "red", flush=True)
main()
"""


def one_test(work, test, seconds=240):
    """(whether the test, path::module.Class.test_name, passes, its output). The runner and all it imports lie outside the tree,
    so a file there can't take unittest's place, and the verdict carries a word that the tree's code has no name for.
    That stops accidents and easy cheats. It is no proof against code written to cheat, which can always lie to the unittest
    it runs in: a grade counts together with a look at the change."""
    path, name = test.split("::")
    with tempfile.TemporaryDirectory(prefix="sampo-test-") as apart, tempfile.TemporaryDirectory(prefix="sampo-test-") as tmp:
        word = secrets.token_hex(16)
        Path(apart, "run.py").write_text(RUNNER)
        Path(tmp, "word").write_text(word)
        out = jail(work, f"cd {shlex.quote(os.path.dirname(path) or '.')} && python3 -I -B /opt/run/run.py {shlex.quote(name)}", seconds, tmp,
                   ["--ro-bind", apart, "/opt/run"])
    return f"\n{word} green\n" in out, out


def opened_up(tree):
    """Every folder and file below, as (path, lstat); what its owner made unreadable is made readable first. No link is followed."""
    todo = [str(tree)]
    while todo:
        here = todo.pop()
        with contextlib.suppress(OSError):
            os.chmod(here, 0o700)
            with os.scandir(here) as inside:
                for x in inside:
                    at = x.stat(follow_symlinks=False)
                    if stat.S_ISDIR(at.st_mode):
                        todo.append(x.path)
                    elif stat.S_ISREG(at.st_mode) and at.st_mode & 0o600 != 0o600:
                        os.chmod(x.path, stat.S_IMODE(at.st_mode) | 0o600)
                    yield x.path, at


def discard(tree):
    """Removes a folder the model owned, also what it made unreadable."""
    if os.path.isdir(tree) and not os.path.islink(tree):
        for _ in opened_up(tree):
            pass
        shutil.rmtree(tree, ignore_errors=True)


def copy_tree(source, to):
    """A copy of a folder the model owns: links as links, and no pipe, socket or device, which would stop the copying. A folder
    that would take more than COPY_MAX, each name of a file counted as a file, is not copied."""
    size = 0
    for n, (_, at) in enumerate(opened_up(source)):
        size += at.st_size
        if size > COPY_MAX or n > COPY_FILES:
            raise RuntimeError(f"the folder holds over {COPY_MAX >> 30} GB or {COPY_FILES} files")

    def special(folder, names):
        return [n for n in names if not any(kind(os.lstat(os.path.join(folder, n)).st_mode) for kind in (stat.S_ISREG, stat.S_ISDIR, stat.S_ISLNK))]
    shutil.copytree(source, to, symlinks=True, ignore=special)


def lay_over(tree, name, data):
    """Puts a file of ours over whatever a model left at its place; data None takes it away. Never through a link of the model's."""
    tree, place = Path(tree), Path(tree) / name
    if not place.parent.resolve().is_relative_to(tree.resolve()):
        raise RuntimeError(f"{name}: the answer made its folder a link that leaves the repository")
    if place.is_dir() and not place.is_symlink():
        shutil.rmtree(place)
    place.unlink(missing_ok=True)
    if data is not None:
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)


class Folder:
    """The repository as a folder of this machine, whose commands run in the jail."""
    root = "/repo"

    def __init__(self, work, run=jail):
        self.work, self.run = Path(work), run

    def _real(self, path):
        real = (self.work / path).resolve()
        return real if real.is_relative_to(self.work.resolve()) and (real.is_file() or not real.exists()) else None  # never a pipe

    def names(self, path):
        """Whether a path names a file the model may write."""
        return self._real(path) is not None

    def read(self, path):
        real = self._real(path)
        return real.read_text(errors="surrogateescape") if real and real.is_file() else None

    def write(self, path, text):
        real = self._real(path)
        real.parent.mkdir(parents=True, exist_ok=True)
        real.write_text(text, errors="surrogateescape")  # an existing file keeps its mode

    def bash(self, command):
        return self.run(self.work, command)

    def look(self, path, width, height, seconds):
        return look(self.work, path, width, height, seconds)

    @contextlib.contextmanager
    def copy(self):
        """The same repository once more, for a trial whose writes don't count."""
        copy = self.work.parent / "probe"
        discard(copy)
        try:
            copy_tree(self.work, copy)
            yield Folder(copy, self.run)
        finally:
            discard(copy)


def change(tree, path, content=None, old=None, new=None):
    """Writes a file whole, or replaces one piece of it, and says what it did or why it could not."""
    path = path.strip()
    path = os.path.normpath(path.removeprefix(tree.root + "/") if path else "")
    if path.startswith(("/", "..")) or path == "." or ".git" in Path(path).parts or not tree.names(path):
        return f"Not changed: {path if path != '.' else 'no path'} is not a file of the repository"
    if content is None:
        text = tree.read(path)
        if text is None:
            return f"Not changed: there is no file {path}"
        if not old.strip():
            return "Not changed: the old text is empty; copy the lines the new text goes beside"
        if text.count(old) == 1:
            content = text.replace(old, new)
        else:
            lines, before = text.rstrip("\n").split("\n"), old.strip("\n").split("\n")
            spot = place(lines, before, new.strip("\n").split("\n") if new.strip() else [], 0)
            if spot is None:
                here = {x.strip() for x in lines}
                lost = next((x for x in before if x.strip() and x.strip() not in here), None)
                return f"Not changed: {path}: " + (f"this line is not in the file: {lost.strip()!r}" if lost else
                                                   "the old lines are in the file more than once or not together: copy more lines around them")
            lines[spot[0]:spot[0] + spot[1]] = spot[2]
            content = "\n".join(lines) + "\n"
    if path.endswith(".py"):
        try:
            compile(content, path, "exec", dont_inherit=True)
        except (SyntaxError, ValueError, RecursionError, MemoryError) as e:  # the last two: brackets or signs nested too deep to parse
            return f"Not changed: {path} would not parse, line {getattr(e, 'lineno', '?')}: {getattr(e, 'msg', e)}"
    tree.write(path, content)
    return f"Changed {path}"


def use(tree, call):
    """What one tool call did."""
    try:
        given = json.loads(call["arguments"] or "{}")
        if call["name"] == "bash":
            return tree.bash(str(given["command"]))
        if call["name"] == "edit":
            return change(tree, str(given["path"]), old=str(given["old"]), new=str(given["new"]))
        if call["name"] == "write":
            return change(tree, str(given["path"]), content=str(given["content"]))
        if call["name"] == "look" and hasattr(tree, "look"):
            path = os.path.normpath(str(given["path"]).removeprefix(tree.root + "/"))
            if path.startswith(("/", "..")) or not tree.names(path) or tree.read(path) is None:
                return f"There is no file {given['path']}"
            size = [min(most, max(least, int(float(given.get(k) or usual)))) for k, least, most, usual in
                    (("width", 320, 1920, 1280), ("height", 300, 2400, 800))]
            return tree.look(path, *size,min(20.0, max(0.1, float(given.get("seconds") or 1))))
        return f"There is no tool {call['name']!r}: use bash, edit or write"
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError) as e:
        return f"The call could not be read ({type(e).__name__}: {e}); send it again with every field"
    except OSError as e:  # README.md/x, a name too long, a folder it closed to itself
        return f"Not done: {e.strerror or type(e).__name__}"


def trim(messages):
    """The conversation with its oldest outputs dropped once it is too long for the window; what the model wrote stays. Of the
    pictures it keeps the newest PICTURES."""
    for m in [m for m in messages if isinstance(m["content"], list)][:-PICTURES]:
        m["content"] = m["content"][0]["text"] + " [picture dropped]"
    size = sum(len(m["content"]) for m in messages)
    for m in messages[2:-8]:
        if size <= WINDOW:
            break
        if m["role"] == "tool" and len(m["content"]) > 400:
            size -= len(m["content"]) - 60
            m["content"] = m["content"][:40] + " [output dropped]"
    return messages


TAG = r"/?(?:tool_call|function|parameter)\b"
TAGGED = ("Not done: this text holds the tag {tag}, which the model server takes for the start of a tool call, so it cut your text there. "
          "Put an @ after the < of every such tag: <@tool_call>, <@function=name>, <@/tool_call>. The @ is taken out before the text is used, "
          "so the file gets the real tag. Length, quotes and line breaks are not the trouble.")


def untangle(calls):
    """The calls the model meant. A server reads tool-call tags inside a text as calls of their own: the text ends at the tag, and what
    followed it comes as calls nobody made (one run on such a project lost 40 of its 152 answers to this, and blamed the length)."""
    for n, call in enumerate(calls):
        if not _reads(call) and re.search("<" + TAG, call["arguments"] or ""):
            return calls[:n + 1]
    return calls


def act_on(act, tree, call):
    if not _reads(call) and (cut := re.search("<" + TAG + "[^>]{0,40}>?", call["arguments"] or "")):
        return TAGGED.format(tag=cut[0])
    return act(tree, dict(call, arguments=re.sub("<@(?=" + TAG + ")", "<", call["arguments"] or "")))


CIRCLE = ("You made the same call {n} times and its answer does not change:\n{call}\n\nThose repeats are taken out of this conversation. Say in one "
          "sentence what you know now and what you still need, then take a different step.")


def talk(messages, tree, ask, log, end, clock, turns, kind, seed, temperature=0.2, last=None, tools=None, act=None):
    """Lets the model use its tools until it answers without one: {reply}, or {stop: why it ended}. No answer is begun
    after `end`; one that is under way may go on until `last`. tools and act: other tools than the three, and what does them.
    A model that goes round in circles is taken out of them: what it wrote last is what it writes next, so the repeats leave the
    conversation, and it answers with more variety until something new comes (3 of 66 runs made one call 78 to 414 times)."""
    seen, tools, act = [], tools or TOOLS, act or use
    told, again, cuts, start = {}, 0, 0, 0
    for turn in range(turns):
        if end - clock() < 30:
            return dict(stop="timeout")
        try:
            got = ask(trim(messages), (last or end) - clock(), temperature=min(1.0, temperature + 0.3 * cuts), seed=seed + turn, effort="low", tools=tools)
            log(dict(event="answer", kind=kind, **got))
            if not got["reply"].strip() and not got.get("calls") and got.get("thinking") and end - clock() >= 30:
                # all its room went into thinking, and the next answer would think it all again: it acts on its notes, without more
                messages.append(dict(role="user", content="You reasoned until your room was gone, and nothing was done yet. The end of your notes:\n" +
                                     got["thinking"][-NOTES:] + "\n\nAct on them now, with the next tool call or your answer."))
                got = ask(trim(messages), (last or end) - clock(), temperature=min(1.0, temperature + 0.3 * cuts), seed=seed + turn, effort="low", tools=tools, think=False)
                log(dict(event="answer", kind=kind, **got))
        except TimeoutError:
            return dict(stop="timeout")
        reply, calls = got["reply"].strip(), untangle(got.get("calls") or [])
        said = dict(role="assistant", content=reply, reasoning=got.get("thinking", ""))
        if not calls:
            messages.append(dict(said, content=reply or "(no answer)"))
            return dict(reply=reply)
        ids, news = [f"{kind}{len(messages)}-{turn}-{n}" for n in range(len(calls))], False
        start = start if again else len(messages)
        messages.append(dict(said, tool_calls=[dict(id=i, type="function", function=x if _reads(x) else dict(x, arguments="{}"))
                                               for i, x in zip(ids, calls)]))
        seen_now = []
        for i, call in zip(ids, calls):
            began = clock()
            note = act_on(act, tree, call)
            if isinstance(note, tuple):
                if note[0]:
                    seen_now.append((call, note[0]))
                note = note[1]
            if call["name"] == "bash":
                note = note.removesuffix("]") + f"; took {clock() - began:.0f} s, {max(0, end - clock()) / 60:.0f} min left]"
            body = note.rsplit("\n[exit", 1)[0].strip()
            if call["name"] == "bash" and len(body) > 80 and any(body in x for x in seen):
                note += "\n[You were already shown all of this. Take the next step with what you know.]"
            seen.append(body)
            news = news or told.get((call["name"], call["arguments"])) != body
            told[call["name"], call["arguments"]] = body
            log(dict(event="result", text=note[:20000]))
            messages.append(dict(role="tool", tool_call_id=i, content=note))
        for call, png in seen_now:  # a picture comes after the results: few servers take one inside a result
            messages.append(dict(role="user", content=[dict(type="text", text="The picture of look " + call["arguments"][:200]), dict(
                type="image_url", image_url=dict(url="data:image/png;base64," + base64.b64encode(png).decode()))]))
        again = 0 if news else again + 1
        cuts = 0 if news else cuts
        if again == 2:
            note, again, cuts = CIRCLE.format(n=3 + 2 * cuts, call=calls[0]["name"] + " " + calls[0]["arguments"][:300]), 0, cuts + 1
            messages[start:] = [dict(role="user", content=note)]
            log(dict(event="result", text=note))
    return dict(stop="turns")


def probe(goal, tree, ask, log, end, clock):
    """What a fresh context saw go wrong when it ran the change on a copy of the tree; "" when nothing did."""
    with tree.copy() as copy:
        copy.bash("git add -AN .")  # so that git diff shows new files
        messages = [dict(role="system", content=PROBE.replace("{root}", copy.root)), dict(role="user", content="Goal\n" + goal.strip())]
        got = talk(messages, copy, ask, log, min(end, clock() + PROBE_SECONDS) - 60, clock, PROBE_TURNS, "probe", 1000)
        if "stop" in got and end - clock() > 30:  # out of time or turns: what it has seen so far still counts
            messages.append(dict(role="user", content="Stop here. Answer now without a tool call, as step 4 says, with what you have seen so far."))
            try:  # a minute was too short for a model that thinks first, and the missed end of a trial ended the whole run
                got = ask(trim(messages), min(PROBE_LAST, end - clock()), temperature=0.2, seed=999, effort="low")
                log(dict(event="answer", kind="probe", **got))
            except TimeoutError:
                log(dict(event="error", error="the trial gave no answer in time"))
    said = got.get("reply", "").strip()
    return "" if re.fullmatch(r"\W*NOTHING\b.{0,200}", said, re.S) else said


EARLY = 0.3  # the share of a request's time after which a repository that is still unchanged is pointed out
NOTHING = ("{gone:.0f} of your {all:.0f} minutes are gone and the repository is unchanged: only what is written there counts. You know enough for a first "
           "version. Write it now, with the edit tool, at the most likely place; then run it, and look further only where it fails.")


def solve(goal, tree, ask, log, clock=time.monotonic, seconds=MINUTES * 60, seed=42, temperature=0.2, plain=False):
    """Works on the tree until the model is done, a fresh context has tried the change, and what it saw is dealt with."""
    end = clock() + seconds
    messages = [dict(role="system", content=(PLAIN if plain else SYSTEM).replace("{root}", tree.root)),
                dict(role="user", content="Goal\n" + goal.strip() + "\n\nThe top of the repository:\n" + tree.bash("git log --oneline | head -3; ls"))]
    tried, idle, build, early = plain, 0, clock() + seconds * BUILD, None if plain else clock() + seconds * EARLY

    def state():
        return tree.bash("git status --porcelain; git diff HEAD | git hash-object --stdin").rsplit("\n[exit", 1)[0]
    before = "" if plain else state()
    while idle < 5:
        got = talk(messages, tree, ask, log, end if tried else early or build, clock, TURNS, "step", seed + len(messages), temperature, end)
        if "stop" in got and (tried or got["stop"] != "timeout"):
            return got["stop"]
        if "stop" in got and (early or state() == before):  # four of 66 runs looked for 50 minutes and wrote nothing
            tried, early = not early, None  # nothing to try out at BUILD either: the time goes to writing it
            if state() == before:
                note = NOTHING.format(gone=(clock() - end + seconds) / 60, all=seconds / 60)
                log(dict(event="result", text=note))
                messages.append(dict(role="user", content=note))
            continue
        if "stop" in got or re.search(r"\bDONE\b", got["reply"]):
            if tried:
                return "done"
            tried, idle = True, 0
            wrong = probe(goal, tree, ask, log, end, clock)
            if not wrong:
                return "done"
            note = ("Someone who has only the goal tried your change on a copy and reports this. Run each case yourself. Where the goal's words or "
                    "this project's own usage ask for something else than what comes out, fix it and add the case to your tests; where the report "
                    "is wrong, leave the code. Then answer DONE:\n" + wrong[:8000])
        else:
            idle += 1
            note = "That answer had no tool call. Take the next step with a tool, or answer DONE when every line of the goal is met."
        log(dict(event="result", text=note))
        messages.append(dict(role="user", content=note))
    return "idle"


def _reads(call):
    """Whether a call's arguments are a JSON object: a server refuses a conversation that holds a broken one."""
    try:
        return isinstance(json.loads(call["arguments"]), dict)
    except (ValueError, TypeError):
        return False


# ---------------------------------------------------------------- where an edit's old lines are in the file

def _shared(before, after):
    """How many lines the two begin and end with in common: the context a loose match may do without."""
    head = 0
    while head < min(len(before), len(after)) and before[head] == after[head]:
        head += 1
    tail = 0
    while tail < min(len(before), len(after)) - head and before[-1 - tail] == after[-1 - tail]:
        tail += 1
    return head, tail


def place(source, before, after, start):
    """(index, lines matched, replacement) for one change, or None. Exact lines first, then lines that differ in their
    outer blanks, then the same with context dropped from the ends. A place must be the only one of its kind."""
    head, tail = _shared(before, after)
    for drop in range(max(head, tail) + 1):
        a, b = min(drop, head), min(drop, tail)
        old, new = before[a:len(before) - b], after[a:len(after) - b]
        if not any(x.strip() for x in old):
            continue
        for same in (lambda x: x, str.strip):
            want = [same(x) for x in old]
            at = [i for i in range(len(source) - len(old) + 1) if [same(x) for x in source[i:i + len(old)]] == want]
            later = [i for i in at if i >= start]
            if len(at) > 1 and len(later) == 1:
                at = later
            if len(at) != 1:
                continue
            i = at[0]
            shift = next((len(s) - len(s.lstrip()) - (len(x) - len(x.lstrip())) for s, x in zip(source[i:], old) if x.strip()), 0)
            return i, len(old), _fitted(source[i:i + len(old)], old, new, shift)
    lines = [i for i, s in enumerate(source) if s.strip()]  # last: the same lines with other blank lines between them
    want = [x.strip() for x in before if x.strip()]
    at = [k for k in range(len(lines) - len(want) + 1) if want and [source[i].strip() for i in lines[k:k + len(want)]] == want]
    if len(at) != 1:
        return None
    i, last = lines[at[0]], lines[at[0] + len(want) - 1]
    first = next(x for x in before if x.strip())
    shift = len(source[i]) - len(source[i].lstrip()) - (len(first) - len(first.lstrip()))
    fixed = _fitted(source[i:last + 1], before, _bare(after), shift)
    return i, last + 1 - i, [x for n, x in enumerate(fixed) if x.strip() or n < 2 or fixed[n - 1].strip() or fixed[n - 2].strip()]


def _fitted(here, old, new, shift):
    """The new lines at the file's own indentation: an unchanged line as the file has it, another moved by shift."""
    out = []
    for x in new:
        hit = x if x in here else next((s for s in here if s.strip() == x.strip()), None) if x.strip() and x in old else None
        if hit is not None and x in old:
            out.append(hit)
        elif shift > 0:
            out.append(" " * shift + x if x.strip() else x)
        else:
            out.append(x[min(-shift, len(x) - len(x.lstrip())):])
    return out


def _bare(lines):
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    while lines and not lines[0].strip():
        lines = lines[1:]
    return lines


# ---------------------------------------------------------------- the verb

def patch_of(work, tmp, base, run=jail):
    """What the copy holds beyond the commit it began at, new files too, as one patch made inside the sandbox."""
    said = run(work, "rm -rf /tmp/answer.patch; git add -A -N . && git diff --binary --no-ext-diff --no-textconv --no-color "
                     f"{base} > /tmp/answer.patch", tmp=tmp)
    if "[exit 0" not in said[-12:]:
        raise RuntimeError(f"the change could not be read: {said[-300:]}")
    fd = os.open(Path(tmp) / "answer.patch", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)  # the model owns this folder: never through a link
    with os.fdopen(fd, "rb") as f:
        data = f.read(PATCH_MAX + 1)
    if len(data) > PATCH_MAX:
        raise RuntimeError(f"the change is over {PATCH_MAX >> 20} MB")
    return data


def as_commit(top, base, patch, message, name):
    """(commit, its stat): the patch on top of `base`, on the new branch `name`. No working file and no index of the user's changes."""
    with tempfile.TemporaryDirectory(prefix="sampo-sealed-") as d:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_INDEX_FILE=os.path.join(d, "index"), **{f"GIT_{who}_{k}": v for who in ("AUTHOR", "COMMITTER")
                                                               for k, v in (("NAME", "sampo sealed"), ("EMAIL", "sealed@localhost"))})

        def git(*args, stdin=b""):
            r = subprocess.run(c.git_argv(top, *args, env=env), input=stdin, capture_output=True, env=env, timeout=300)
            if r.returncode:
                raise RuntimeError(f"git {args[0]}: {r.stderr.decode(errors='replace').strip()[-300:]}")
            return r.stdout.decode(errors="replace").strip()
        git("read-tree", base)
        git("apply", "--cached", "--whitespace=nowarn", stdin=patch)
        commit = git("commit-tree", git("write-tree"), "-p", base, "-F", "-", stdin=message.encode())
        git("update-ref", "refs/heads/" + name, commit, "0" * 40)  # only ever a new branch
        return commit, git("diff", "--stat=100", "--no-ext-diff", base, commit)


class Record:
    """One conversation on disk, and what it spent."""
    def __init__(self, path):
        self.began, self.stream, self.spent = time.monotonic(), path.open("w"), dict(calls=0, input_tokens=0, output_tokens=0)

    def __call__(self, row):
        print(json.dumps(dict(row, at=round(time.monotonic() - self.began, 1))), file=self.stream, flush=True)
        if row["event"] == "answer":
            self.spent["calls"] += 1
            self.spent["input_tokens"] += row["input_tokens"]
            self.spent["output_tokens"] += row["output_tokens"]


def asker(profile, project=None):
    """solve()'s model: one answer of this profile, with its reasoning. A call the server drops is tried twice more."""
    from sampo import models

    def ask(messages, seconds, temperature=None, seed=None, effort=None, tools=None, think=True):
        body = dict(profile.get("body") or {}, temperature=temperature, seed=seed)
        if not models.profile_local(profile):  # a proxy in front of the server cuts a long answer that shows no sign of life
            body.update(stream=True, stream_options={"include_usage": True})
        end = time.monotonic() + seconds
        for wait in (5, 20, 60, 120, 240, None):  # two of 63 runs ended on three cut answers in a row, with half their time left
            try:
                r = models.complete(dict(profile, body=body), messages, tools=tools, max_tokens=16000, think=think, project=project, purpose="code",
                                    timeout=max(30, min(600, int(end - time.monotonic()))))
                break
            except models.ModelError as e:
                if e.reasoning:  # it thought until its room was gone: an answer without a tool call, which solve() answers
                    return dict(reply="", thinking=e.thought, input_tokens=0, output_tokens=min(16000, len(e.thought) // 3))  # the server's count is lost
                if e.status in (400, 401, 403, 404, 413, 422):  # it was understood and refused: asking again gets the same answer
                    raise
                if end - time.monotonic() < 60:
                    raise TimeoutError("no time left") from e
                if wait is None or end - time.monotonic() < wait + 60:
                    raise
                time.sleep(wait)
        calls = [dict(name=x["name"], arguments=x["args"]["_raw"] if set(x["args"]) == {"_raw"} else json.dumps(x["args"])) for x in r["tool_calls"]]
        return dict(reply=r["text"] or "", thinking=r.get("thought") or "", input_tokens=r["usage"].get("in") or 0,
                    output_tokens=r["usage"].get("out") or 0, **(dict(calls=calls) if calls else {}))
    return ask


def sweep(place, keep=20, day=86400):
    """Drops the records past the newest `keep`, and the copies a killed run left; never one written to in the last day."""
    rooms = sorted((x for x in place.glob("*") if x.is_dir()), key=lambda x: x.name, reverse=True)
    for n, room in enumerate(rooms):
        events = room / "events.jsonl"
        if time.time() - (events if events.exists() else room).stat().st_mtime > day:
            for d in [room] if n >= keep else [room / "repo", room / "tmp", room / "probe"]:
                discard(d)


def may_leave(p, top):
    """Whether the whole repository at top, which is what gets copied, may go to a model on another machine: its own
    project is known, and neither that nor p nor any project in a folder of any checkout of it is sensitive. A project
    record that can't be read may be one of those, and so may one in a checkout git doesn't list: no."""
    from sampo import models
    owner, known = c.find_project(top, create=False), c.all_projects()
    rows = [x.strip("\0").split("\0") for x in c._git(top, "worktree", "list", "--porcelain", "-z", timeout=30).split("\0\0")]
    listed = {os.path.realpath(row[0][9:]): "bare" in row for row in rows if row[0].startswith("worktree ")}
    # a main checkout whose git folder is elsewhere (a submodule's) is listed as that folder, not as where its files are
    hidden, roots = any(os.path.isdir(x) and not bare and not os.path.exists(os.path.join(x, ".git")) for x, bare in listed.items()), listed
    if owner is None or hidden or os.path.realpath(top) not in roots or c.unreadable_slugs(known):
        return False
    inside = [q for q, _ in known if any((os.path.realpath(q.root) + os.sep).startswith(x.rstrip(os.sep) + os.sep) for x in roots)]
    return all(models.may_leave(q) for q in (p, owner, *inside))


def cleared(p, profile, named):
    """(the repository's folder, whether its code may leave this machine); refused when the profile's server is on another
    machine and the code may not go there."""
    from sampo import cli, models
    top = c._git(p.root, "rev-parse", "--show-toplevel").strip()
    leaves = bool(top) and may_leave(p, top)
    if not models.profile_local(profile) and not (leaves and (profile.get("own") is True or named)):
        raise cli.UsageError(f"{profile['name']} runs on another machine, and this project's code may not go there: the project is marked "
                             "sensitive (sampo sensitive), or the server is not your own and you did not name it with --model")
    return top, leaves


def cmd_sealed(args):
    from sampo import cli, fence, models
    p = cli.resolve(args)
    request = " ".join(args.request).strip()
    if not request:
        raise cli.UsageError("sampo sealed needs the request, in quotes")
    on, why, _ = fence.status()
    if not on:
        raise cli.UsageError(f"sampo sealed runs a model's commands only in its sandbox, and that can't start here: {why}")
    profile = models.resolve(args.model)
    if not args.model and not models.profile_unmetered(profile):
        raise cli.UsageError(f"{profile['name']} is a paid model: name it with --model to use it here")
    top, leaves = cleared(p, profile, bool(args.model))
    base = c._git(top, "rev-parse", "HEAD").strip() if top else ""
    if not base:
        raise cli.UsageError("sampo sealed works on a git repository that has a commit")
    left = len(c._git(top, "status", "--porcelain", timeout=60).splitlines())
    name = time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}"
    room = Path(c.state_dir()) / "sealed" / name
    sweep(room.parent)
    work, tmp = room / "repo", room / "tmp"
    tmp.mkdir(parents=True, mode=0o700)
    row = dict(id=name, model=profile["name"], base=base)
    try:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        got = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "clone", "-q", "--template=", "--no-local", "--depth", "30", "--no-tags",
                              "file://" + top, str(work)], capture_output=True, timeout=900, env=env)
        if got.returncode or c._git(str(work), "rev-parse", "HEAD").strip() != base:
            raise cli.UsageError(f"no copy of the project: {got.stderr.decode(errors='replace').strip()[-300:] or 'its commit changed meanwhile'}")

        def run(work, command, tmp=tmp):
            return jail(work, command, tmp=tmp)
        shutil.rmtree(work / ".git" / "logs", ignore_errors=True)  # they name the folder it came from, and so its owner
        run(work, "git config user.email sealed@localhost; git config user.name sealed; git remote remove origin")
        log, began = Record(room / "events.jsonl"), time.monotonic()
        if left and not args.json:
            print(f"{left} uncommitted file(s) are not in the copy: it holds what is committed.")
        if not args.json:
            print(f"{profile['name']} works in a sealed copy, at most {args.minutes} min. Its steps: {room / 'events.jsonl'}", flush=True)
        try:
            row["ended"] = solve(request, Folder(work, run), asker(profile, p if leaves else None), log, seconds=args.minutes * 60)
        except Exception as e:  # whatever it was, what the model has made so far is still read and kept
            row["ended"] = f"error: {c.plain(str(e) or type(e).__name__)[:300]}"
        row.update(seconds=round(time.monotonic() - began), **log.spent)
        stat = ""
        try:
            patch = patch_of(work, tmp, base, run)
            if patch.strip():
                (room / "answer.patch").write_bytes(patch)
                commit, stat = as_commit(top, base, patch, f"{request.splitlines()[0][:72]}\n\nMade by {profile['name']} in a sealed copy "
                                         f"(sampo sealed {name}). Nobody has reviewed it yet.\n", "sealed/" + name)
                row.update(branch="sealed/" + name, commit=commit)
                (room / "answer.patch").unlink()
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:  # the record is written all the same, and a patch that was read is kept
            kept = (f"; its patch: {room / 'answer.patch'}" if (room / "answer.patch").exists() else
                    "; ask for a smaller change, or for fewer new files" if "is over" in str(e) else "")
            row["lost"] = c.plain(str(e))[:300] + kept
    finally:
        for d in (work, tmp, room / "probe"):
            discard(d)
    c.write_atomic(str(room / "run.json"), json.dumps(row))
    c.log_event(p, "sealed", data={k: row.get(k) for k in ("model", "ended", "seconds", "calls", "input_tokens", "output_tokens", "branch")})
    spent = f"{row['ended']}; {row['seconds'] // 60} min, {row['calls']} calls, {row['output_tokens']} tokens written"
    if "lost" in row:
        cli.out(args, row, f"There is a change, but no branch could be made of it ({spent}): {row['lost']}")
        return 1
    if "branch" not in row:
        cli.out(args, row, f"It changed nothing ({spent}).")
        return 1
    cli.out(args, row, f"{stat}\n\nOn the new branch {row['branch']} ({spent}). Nothing is merged. To read it: git diff {base[:10]} {row['branch']}")
    return 0
