"""T-10595: a project's .devcontainer/devcontainer.json as the image a lane's session and checks run in: its image, env,
mounts and postCreateCommand, read as JSONC (comments and trailing commas allowed). A file that names a privileged
container, host networking, added capabilities, a runArgs flag outside the short allow list, or a mount outside the
lane is refused, never run with those options dropped. No file means no plan: the lane runs as it does today."""
import json
import os
import re
import shlex

# EDGES3: docker splits -v at colons and reads --mount as a line of CSV: a path that holds one of these is read as more than a path
MISREAD = re.compile(r'[,:"\x00-\x1f\x7f]')
ALLOWED_RUN_ARGS =("--init", "--rm")  # the only runArgs read; any other flag is refused, not guessed at
HOST_NET = ("--network=host", "--net=host")
# [HOST[:PORT]/]PATH[:TAG][@DIGEST]: never an option of docker's, a second word or a variable
IMAGE = re.compile(r"[A-Za-z0-9][\w.-]*(?::[0-9]+(?=/))?(?:/[A-Za-z0-9][\w.-]*)*(?::\w[\w.-]*)?(?:@sha256:[0-9a-f]{64})?", re.ASCII)


class DevcontainerError(ValueError):
    pass


def strip_jsonc(text):
    """The JSON text with // and /* */ comments removed outside strings, and trailing commas before } or ]."""
    out, i, n, in_str = [], 0, len(text), False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            in_str = ch != '"'
            i += 1
        elif ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        else:
            out.append(ch)
            i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def _mount_parts(m):
    """(source, target, readonly) of a mount given as a string (type=bind,source=…,target=…[,readonly]) or an object."""
    def on(v):  # a flag: true, or the bare word readonly / ro (S-04: a read-only mount stays read-only)
        return v is True or str(v).strip().lower() in ("true", "1")
    if isinstance(m, dict):
        return (str(m.get("source", "")), str(m.get("target", "")), on(m.get("readonly")) or on(m.get("ro")))
    if not isinstance(m, str):
        raise DevcontainerError(f"a mount must be a string or an object, not {m!r}")
    kv = dict(p.split("=", 1) for p in m.split(",") if "=" in p)
    ro = any(p.strip() in ("readonly", "ro") for p in m.split(",")) or on(kv.get("readonly")) or on(kv.get("ro"))
    return (kv.get("source", kv.get("src", "")), kv.get("target", kv.get("dst", kv.get("destination", ""))), ro)


def plan(root, data=None, source=None):
    """The lane's container plan from the project at root: None when it has no devcontainer.json, else
    {"image", "env", "mounts", "post_create"}. Raises DevcontainerError for a file it refuses. source: the checkout whose
    file is read, for a plan whose mounts lie in root (a lane never names its own image)."""
    if data is None:
        path = os.path.join(source or root, ".devcontainer", "devcontainer.json")
        if not os.path.isfile(path):
            return None
        try:
            with open(path, encoding="utf-8") as f:
                data = json.loads(strip_jsonc(f.read()))
        except (OSError, ValueError) as e:
            raise DevcontainerError(f"devcontainer.json can't be read: {e}") from None
    if not isinstance(data, dict):
        raise DevcontainerError("devcontainer.json must hold an object")
    args = [str(a) for a in data.get("runArgs") or []]
    if data.get("privileged") or "--privileged" in args:
        raise DevcontainerError("devcontainer.json asks for a privileged container: refused")
    if data.get("capAdd") or any(a.startswith("--cap-add") for a in args):
        raise DevcontainerError("devcontainer.json adds capabilities: refused")
    host_net = any(a in HOST_NET for a in args) or \
        any(a in ("--network", "--net") and args[i + 1:i + 2] == ["host"] for i, a in enumerate(args))
    if host_net:
        raise DevcontainerError("devcontainer.json asks for host networking: refused")
    odd = [a for a in args if a not in ALLOWED_RUN_ARGS]
    if odd:
        raise DevcontainerError(f"devcontainer.json's runArgs {odd[0]!r} is not read: refused")
    image = data.get("image")
    if not isinstance(image, str) or not image.strip():
        raise DevcontainerError("devcontainer.json names no image (build is not read)")
    if not IMAGE.fullmatch(image.strip()):
        raise DevcontainerError(f"devcontainer.json's image {image.strip()!r} is not a plain image reference: refused")
    real_root = os.path.realpath(root)
    mounts = []
    for m in data.get("mounts") or []:
        src, target, readonly = _mount_parts(m)
        src = src.replace("${localWorkspaceFolder}", real_root)
        if not target.startswith("/") or not src:
            raise DevcontainerError(f"a mount needs an absolute target and a source: {m!r}")
        full = os.path.realpath(src if os.path.isabs(src) else os.path.join(real_root, src))
        if full != real_root and not full.startswith(real_root + os.sep):
            raise DevcontainerError(f"a mount outside the lane is refused: {src}")
        if odd := next((x for x in (src, full, target) if MISREAD.search(x)), None):  # EDGES3
            raise DevcontainerError(f"a mount's {odd!r} has a comma, a colon, a double quote or a control character, which docker would "
                                    "read as an option of the mount: refused")
        mounts.append(f"{full}:{target}" + (":ro" if readonly else ""))  # S-04: readonly is kept, as docker's :ro
    env = {str(k): str(v) for k, v in (data.get("containerEnv") or {}).items()}
    post = data.get("postCreateCommand")
    # a list is one command's argv in devcontainer.json (not steps to join with &&): quoted for the shell that runs it
    post = shlex.join(str(a) for a in post) if isinstance(post, list) else (post or "")
    return {"image": image.strip(), "env": env, "mounts": mounts, "post_create": str(post)}
