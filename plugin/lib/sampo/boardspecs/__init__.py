"""Bundled extra Board panels. Each module exports PANELS in presentation order."""
import importlib
import pkgutil
import re
from functools import lru_cache


def validate(entries, reserved):
    keys = set(reserved)
    for spec in entries:
        key = spec["key"]
        if key in keys or not re.fullmatch("[a-z][a-z0-9_-]{0,39}", key):
            raise ValueError(f"duplicate or invalid Board key {key!r}")
        if spec.get("view", "board") not in ("board", "net") or not callable(spec["build"]):
            raise ValueError(f"invalid Board spec {key!r}")
        keys.add(key)
    return entries


@lru_cache(maxsize=1)
def discover():
    from sampo import panelfeed
    modules = sorted(m.name for m in pkgutil.iter_modules(__path__) if not m.name.startswith("_"))
    entries = tuple(entry for name in modules for entry in importlib.import_module("." + name, __name__).PANELS)
    return validate(entries, panelfeed.PARTS)
