"""manifest-version-check's checker: a fresh pass over the scope's manifests (gen.py's reading, run again on the snapshot),
then every fact is compared with it: each row with the line of its declaring key, the versions and verdict over all rows, how
many were left out, and the files with no version or that won't parse."""
import configparser
import glob
import json
import os
import re
import tomllib
import xml.etree.ElementTree as ET

from cardkit import fail, has_dtd, read_input, utf8_text

ROWS = 200
MANIFESTS = ("package.json", "pyproject.toml", "Cargo.toml", "setup.cfg", "pom.xml", "build.gradle", "Chart.yaml")
SECTION = re.compile(r"^\s*\[([^\]]+)\]")
TOML_KEY = re.compile(r"^\s*version\s*[=:]\s*['\"]?([^'\"\s#]+)")
JSON_KEY = re.compile(r'"version"\s*:\s*"([^"]*)"')
POM_KEY = re.compile(r"<version>\s*([^<\s]+)\s*</version>")
GRADLE = re.compile(r"^version\s*=?\s*['\"]([^'\"]+)['\"]")
CHART = re.compile(r"^version:\s*['\"]?([^'\"\s#]+)")
PY_VERSION = re.compile(r"^__version__\s*=\s*['\"]([^'\"]+)['\"]")
TOML_DECLS = {"pyproject.toml": [("pyproject [project]", ("project", "version"), "project"),
                                 ("pyproject [tool.poetry]", ("tool", "poetry", "version"), "tool.poetry")],
              "Cargo.toml": [("cargo [package]", ("package", "version"), "package"),
                             ("cargo [workspace.package]", ("workspace", "package", "version"), "workspace.package")]}


def top_line(lines, rx, value):
    hits = [(len(ln) - len(ln.lstrip()), i) for i, ln in enumerate(lines, 1)
            if (m := rx.search(ln)) and m.group(1) == value]
    return min(hits)[1] if hits else None


def section_line(lines, section, value):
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
    """[(label, version, line)] for each version the file declares, the line being the declaring key's."""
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
            return []
        return [("setup.cfg [metadata]", v, section_line(lines, "metadata", v))]
    if base == "pom.xml":
        data = text.encode("utf-8")
        if has_dtd(data):
            raise ValueError("declares a DTD or entities, which this card does not read")
        root = ET.fromstring(data)
        v = next((c.text or "" for c in root if c.tag.rsplit("}", 1)[-1] == "version"), "").strip()
        return [("maven", v, top_line(lines, POM_KEY, v))] if v else []
    if base == "build.gradle":
        return [("gradle", m.group(1), i) for i, ln in enumerate(lines, 1) if (m := GRADLE.match(ln))]
    if base == "Chart.yaml":
        return [("helm Chart", m.group(1), i) for i, ln in enumerate(lines, 1) if (m := CHART.match(ln))]
    return []


inp = read_input()
facts, root = inp["facts"], inp["inputs"]["root"]
if not isinstance(facts, dict):
    fail("the version report isn't an object with rows, no_version, unreadable, versions and omitted")
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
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
    except (ValueError, SyntaxError, LookupError, configparser.Error) as e:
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
want = {"root": root, "verdict": "none found" if not rows else "agree" if len(versions) == 1 else "disagree",
        "versions": dict(sorted(versions.items())), "rows": rows[:ROWS], "omitted": max(0, len(rows) - ROWS),
        "no_version": no_version[:ROWS], "unreadable": unreadable[:ROWS]}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the manifests in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
