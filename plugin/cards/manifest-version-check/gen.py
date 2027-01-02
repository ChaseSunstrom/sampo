"""manifest-version-check: the version each manifest in a folder or glob declares, with its file and line, and whether they
agree. Manifests are package.json, pyproject.toml, Cargo.toml, setup.cfg, pom.xml, build.gradle and Chart.yaml; a Python
file counts when it has a top-level __version__ string. A manifest that declares no version (or a dynamic one) is listed
apart, as is one that will not parse."""
import configparser
import glob
import json
import os
import re
import tomllib
import xml.etree.ElementTree as ET

from cardkit import emit, fail, has_dtd, read_input, utf8_text

ROWS = 200  # rows the facts keep (the rest are counted in omitted)
MANIFESTS = ("package.json", "pyproject.toml", "Cargo.toml", "setup.cfg", "pom.xml", "build.gradle", "Chart.yaml")
SECTION = re.compile(r"^\s*\[([^\]]+)\]")
TOML_KEY = re.compile(r"^\s*version\s*[=:]\s*['\"]?([^'\"\s#]+)")
JSON_KEY = re.compile(r'"version"\s*:\s*"([^"]*)"')  # searched, not matched: a one-line package.json has no indent
POM_KEY = re.compile(r"<version>\s*([^<\s]+)\s*</version>")
GRADLE = re.compile(r"^version\s*=?\s*['\"]([^'\"]+)['\"]")
CHART = re.compile(r"^version:\s*['\"]?([^'\"\s#]+)")
PY_VERSION = re.compile(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]")
# (label, key path in the parsed TOML, the [section] its version line sits under)
TOML_DECLS = {"pyproject.toml": [("pyproject [project]", ("project", "version"), "project"),
                                 ("pyproject [tool.poetry]", ("tool", "poetry", "version"), "tool.poetry")],
              "Cargo.toml": [("cargo [package]", ("package", "version"), "package"),
                             ("cargo [workspace.package]", ("workspace", "package", "version"), "workspace.package")]}


def top_line(lines, rx, value):
    """The line where rx captures value, least indented and first when tied: the top-level key, not a nested one."""
    hits = [(len(ln) - len(ln.lstrip()), i) for i, ln in enumerate(lines, 1)
            if (m := rx.search(ln)) and m.group(1) == value]
    return min(hits)[1] if hits else None


def section_line(lines, section, value):
    """The line of version = value under [section] of a TOML or INI file, else None."""
    cur, first = None, (value.split() or [""])[0]
    for i, ln in enumerate(lines, 1):
        h = SECTION.match(ln)
        if h:
            cur = h.group(1).strip()
            continue
        m = TOML_KEY.match(ln)
        if m and cur == section and m.group(1) == first:
            return i
    return None


def read_manifest(name, text):
    """[(label, version, line)] for each version the file declares; [] when it declares none. Raises ValueError,
    SyntaxError or configparser.Error when the file won't parse."""
    base, lines = os.path.basename(name), text.split("\n")
    if name.endswith(".py"):
        return [("python __version__", m.group(1), i) for i, ln in enumerate(lines, 1) if (m := PY_VERSION.match(ln))]
    if base == "package.json":
        doc = json.loads(text)
        v = doc.get("version") if isinstance(doc, dict) else None
        return [("npm", v, top_line(lines, JSON_KEY, v))] if isinstance(v, str) else []
    if base in TOML_DECLS:
        doc, out = tomllib.loads(text), []
        for label, path, section in TOML_DECLS[base]:
            v = doc
            for key in path:
                v = v.get(key) if isinstance(v, dict) else None
            if isinstance(v, str):
                out.append((label, v, section_line(lines, section, v)))
        return out
    if base == "setup.cfg":
        cp = configparser.ConfigParser(interpolation=None)
        cp.read_string(text)
        v = cp.get("metadata", "version", fallback=None)
        if v is None or v.startswith(("attr:", "file:")):
            return []  # a dynamic version is no version of its own
        return [("setup.cfg [metadata]", v, section_line(lines, "metadata", v))]
    if base == "pom.xml":
        data = text.encode("utf-8")
        if has_dtd(data):
            raise ValueError("declares a DTD or entities, which this card does not read")  # no XXE or entity expansion
        root = ET.fromstring(data)
        v = next((c.text or "" for c in root if c.tag.rsplit("}", 1)[-1] == "version"), "").strip()
        return [("maven", v, top_line(lines, POM_KEY, v))] if v else []
    if base == "build.gradle":
        return [("gradle", m.group(1), i) for i, ln in enumerate(lines, 1) if (m := GRADLE.match(ln))]
    if base == "Chart.yaml":
        return [("helm Chart", m.group(1), i) for i, ln in enumerate(lines, 1) if (m := CHART.match(ln))]
    return []


inp = read_input()["inputs"]
root = inp["root"]
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {root!r}")
rows, no_version, unreadable = [], [], []
for name in names:
    base = os.path.basename(name)
    if base not in MANIFESTS and not name.endswith(".py"):
        continue
    text = utf8_text(name)
    if text is None:
        unreadable.append({"file": name, "error": "not UTF-8 text"})
        continue
    try:
        decls = read_manifest(name, text)
    except (ValueError, SyntaxError, LookupError, configparser.Error) as e:  # LookupError: an unknown XML encoding
        unreadable.append({"file": name, "error": ((str(e).splitlines() or ["won't parse"])[0])[:160]})
        continue
    if not decls:
        if base in MANIFESTS:
            no_version.append(name)
        continue
    rows += [{"file": name, "label": label, "version": v, "line": ln} for label, v, ln in decls]
versions = {}
for r in rows:
    versions[r["version"]] = versions.get(r["version"], 0) + 1
versions = dict(sorted(versions.items()))
verdict = "none found" if not rows else "agree" if len(versions) == 1 else "disagree"
emit({"root": root, "verdict": verdict, "versions": versions, "rows": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS), "no_version": no_version[:ROWS], "unreadable": unreadable[:ROWS]})
