"""llama-swap config writer (T-12981 step 4).

One box, several models or engines, one GPU: llama-swap (a public project) starts the engine a request names and stops
the idle one. This module only writes its YAML from adapter commands, so a tuned config reaches it without hand-copying
flags. Strings are written as JSON double-quoted scalars, which YAML reads as the same string, so a name or an argument
with a quote, colon or hash cannot break the file.
"""
import json
import shlex

from . import _files

PORT_MARK = "__PORT__"  # shlex leaves it unquoted; render() turns it into llama-swap's ${PORT} macro


class SwapError(ValueError):
    pass


def _q(s):
    return json.dumps(str(s), ensure_ascii=False)


def entry(name, adapter, model, config, probe=None, ttl=600, aliases=()):
    """A swap entry for `name`: the adapter's command for `config` with the port left to llama-swap."""
    return {"name": name, "argv": adapter.command(model, "127.0.0.1", PORT_MARK, config, probe), "ttl": ttl, "aliases": list(aliases)}


def render(entries, health_timeout=300, start_port=5800):
    if not entries:
        raise SwapError("no models to write")
    seen, lines = set(), [f"healthCheckTimeout: {int(health_timeout)}", f"startPort: {int(start_port)}", "models:"]
    for e in entries:
        name = str(e.get("name") or "")
        if not name.strip() or "\n" in name or "\r" in name:
            raise SwapError(f"bad model name {name!r}")
        if name in seen:
            raise SwapError(f"model {name!r} listed twice")
        seen.add(name)
        if not e.get("argv"):
            raise SwapError(f"model {name!r} has no command")
        cmd = shlex.join(str(a) for a in e["argv"]).replace(PORT_MARK, "${PORT}")
        lines += [f"  {_q(name)}:", f"    cmd: {_q(cmd)}", f"    proxy: {_q('http://127.0.0.1:${PORT}')}", f"    ttl: {int(e.get('ttl', 600))}"]
        if e.get("aliases"):
            lines.append("    aliases: [" + ", ".join(_q(a) for a in e["aliases"]) + "]")
    return "\n".join(lines) + "\n"


def write(path, text):
    """Atomic: a reader (or llama-swap's reload) never sees half a file."""
    return _files.atomic_write(path, text)
