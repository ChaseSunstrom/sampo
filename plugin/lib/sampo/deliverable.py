"""T-10543. Check a document, research brief or workbook against a local spec.

All referenced files live under the deliverable's directory. No model, network,
formula evaluator or project discovery. See docs/check-deliverable.md.
"""
import csv
import json
import math
import os
import re
import sys
import zipfile
import zlib
from urllib.parse import unquote

from sampo import office
from sampo.base.text import plain

DOC_EXT, ANALYSIS_EXT = (".docx", ".md", ".txt"), (".xlsx", ".xlsm")
DOC_KEYS = {"headings", "min_words", "max_words", "cites"}
ANALYSIS_KEYS = {"table", "source"}
AGGS = ("sum", "count", "mean", "min", "max")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|FIXME|XXX|PLACEHOLDER)\b|(?i:\[insert\b|lorem\s+ipsum|<placeholder>)")
CITE = re.compile(r"\[cite:([^\[\]]*)\]")
LINK = re.compile(r"\[[^\[\]]*\]\(([^()\s]*)\)")
EXTERNAL = re.compile(r"(?i)\b(?:[a-z][\w+.-]{0,31}://|mailto:)|<[!/?a-z]")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.*)$")


class DeliverableError(Exception):
    """An invalid spec, unsupported input or unreadable file."""


def _local(base, name, *, folder=False):
    """Resolve before checking containment. A FIFO or device cannot supply evidence."""
    if not isinstance(name, str) or not name.strip() or "\x00" in name or "\\" in name or ".." in name.split("/"):
        raise DeliverableError(f"invalid workspace path {name!r}")
    path = os.path.realpath(os.path.join(base, name))
    if os.path.commonpath([base, path]) != base or not (os.path.isdir(path) if folder else os.path.isfile(path)):
        raise DeliverableError(f"expected a local {'folder' if folder else 'file'} in the workspace for {name!r}")
    return path


def _kind(path, spec):
    if not isinstance(spec, dict):
        raise DeliverableError("the spec must be a JSON object")
    ext = os.path.splitext(path)[1].lower()
    if ext not in DOC_EXT + ANALYSIS_EXT:
        raise DeliverableError(f"unsupported deliverable extension {ext!r}")
    analysis = ext in ANALYSIS_EXT
    kind = spec.get("kind", "ANALYSIS" if analysis else "DOCUMENT")
    allowed = ("ANALYSIS",) if analysis else ("DOCUMENT", "RESEARCH")
    if kind not in allowed:
        raise DeliverableError(f"kind {kind!r} does not fit {ext}")
    used = set(spec) - {"kind"}
    if not used:
        raise DeliverableError("the spec holds no check")
    unknown = used - (ANALYSIS_KEYS if analysis else DOC_KEYS)
    if unknown:
        raise DeliverableError(f"unknown spec key(s) for {kind}: {', '.join(sorted(map(str, unknown)))}")
    if analysis:
        return kind
    headings = spec.get("headings")
    if "headings" in spec and not (isinstance(headings, list) and headings and
                                   all(isinstance(h, str) and h.strip() for h in headings)):
        raise DeliverableError("headings must be a nonempty list of heading texts")
    for key in ("min_words", "max_words"):
        if key in spec and (type(spec[key]) is not int or spec[key] < 0):
            raise DeliverableError(f"{key} must be a whole number, 0 or more")
    if spec.get("min_words", 0) > spec.get("max_words", math.inf):
        raise DeliverableError("min_words exceeds max_words")
    if kind == "RESEARCH" and "cites" not in spec:
        raise DeliverableError("RESEARCH needs a cites folder of saved notes")
    return kind


def _cell(table):
    if not isinstance(table, dict) or set(table) - {"cell", "agg", "column"} or table.get("agg") not in AGGS:
        raise DeliverableError(f"each table needs a cell and an agg from {', '.join(AGGS)}")
    column = table.get("column")
    if table["agg"] != "count" or "column" in table:
        if not isinstance(column, str) or not column.strip():
            raise DeliverableError("table.column must name a source column")
    cell = table.get("cell")
    match = office.CELL.fullmatch(cell + "=") if isinstance(cell, str) else None
    if not match or match[5] or match[4].startswith("0") or "'" in (match[2] or ""):
        raise DeliverableError("table.cell must be a sheet and a cell such as Summary!B7")
    return (match[1] or match[2]).replace("''", "'"), match[3].upper() + match[4]


def _office(path, document):
    """Use the Office reader's DTD protection and size limits. Never follow package relationships."""
    with open(path, "rb") as raw, zipfile.ZipFile(raw) as z:
        if len(set(z.namelist())) != len(z.infolist()) or sum(i.file_size for i in z.infolist()) > office.MEMBER_MAX:
            raise DeliverableError("duplicate archive members or oversized Office package")
        for member in z.namelist():
            if member.lower().endswith(".rels"):
                relationships = office._xml(z, member)
                if relationships.tag.rpartition("}")[2] != "Relationships":
                    raise DeliverableError("malformed Office relationships")
                for rel in relationships:
                    target = unquote(rel.get("Target", ""))
                    if (rel.get("TargetMode", "Internal") != "Internal" or not target or ":" in target
                            or target.startswith("//") or "\\" in target):
                        raise DeliverableError("external or malformed Office relationship")
        if not document:
            return office.workbook(raw)
        root = office._xml(z, "word/document.xml")
        if root is None:
            raise DeliverableError("missing word/document.xml")
        if any(root.find(".//" + office.W + tag) is not None for tag in ("hyperlink", "instrText", "fldSimple")):
            raise DeliverableError("Word hyperlinks and fields are unsupported")
        lines = []
        for p in root.iter(office.W + "p"):
            style = p.find(office.W + "pPr/" + office.W + "pStyle")
            name = style.get(office.W + "val", "") if style is not None else ""
            text = "".join(t.text or "" for t in p.iter(office.W + "t"))
            lines.append((text, bool(re.fullmatch(r"Heading ?[1-9]", name, re.I))))
        return lines


def _lines(path, ext):
    if ext == ".docx":
        yield from _office(path, True)
        return
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            heading = HEADING.match(line)
            if line.lstrip().startswith(("```", "~~~")):
                raise DeliverableError("fenced blocks are unsupported in a checked document")
            yield (heading[1] if heading else line), bool(heading)


def _references(line, path, base, folder, number, observe):
    for match in CITE.finditer(line):
        name = match[1].strip()
        if folder and name and os.path.basename(name) == name:
            try:
                note = _local(folder, name)
                if os.path.dirname(note) == folder and os.path.getsize(note) and not os.path.samefile(path, note):
                    if observe:
                        observe(note)
                    continue
            except DeliverableError:
                pass
        yield f"unresolved citation {name!r} on line {number}"
    for match in LINK.finditer(line):
        try:
            target = unquote(match[1], errors="strict")
            if not os.path.isabs(target) and not any(c in target for c in ":?#"):
                linked = _local(base, target)
                if observe:
                    observe(linked)
                continue
        except (DeliverableError, UnicodeError):
            pass
        yield f"unresolved link {match[1]!r} on line {number}"
    remainder = CITE.sub("", LINK.sub("", line))
    if "[" in remainder or "]" in remainder or EXTERNAL.search(remainder):
        yield f"unsupported link or malformed citation on line {number}"


def _document(path, spec, base, kind, ext, observe, sections):
    folder = _local(base, spec["cites"], folder=True) if "cites" in spec else None
    problems, found = [], set()
    section = None
    words = claims = 0
    for number, (line, heading) in enumerate(_lines(path, ext), 1):
        problems.extend(f"placeholder {m[0]!r} on line {number}" for m in PLACEHOLDER.finditer(line))
        problems.extend(_references(line, path, base, folder, number, observe))
        if heading:
            section = line.strip().casefold()
            found.add(section)
        elif line.strip():
            words += len(line.split())
            if sections is not None and section:
                body = CITE.sub("", line).strip(" .!?*-").casefold()
                if re.search(r"\w", body) and body not in ("none", "n/a", "na") and not PLACEHOLDER.search(line):
                    sections.add(section)
            if kind == "RESEARCH":
                # One claim per physical line. A citation elsewhere in a paragraph cannot cover this claim.
                claims += 1
                claim = CITE.sub("", line).strip(" .!?")
                if not claim or not re.search(r"\[cite:[^\[\]]+\][.!?]?\s*$", line) or re.search(r"[.!?]\s+\S", claim):
                    problems.append(f"expected one claim ending in a saved note citation on line {number}")
    if kind == "RESEARCH" and not claims:
        problems.append("no research claims")
    for heading in spec.get("headings", []):
        if heading.strip().casefold() not in found:
            problems.append(f"missing heading: {heading}")
    if words < spec.get("min_words", 0):
        problems.append(f"{words} words, under the minimum {spec['min_words']}")
    if words > spec.get("max_words", math.inf):
        problems.append(f"{words} words, over the maximum {spec['max_words']}")
    return problems


def _source(path, agg, column):
    """Stream rows. Reject ambiguous headers and malformed rows before accepting an aggregate."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)
        fields = next(reader, [])
        if not fields or len(set(fields)) != len(fields) or not all(s.strip() for s in fields):
            raise DeliverableError("the CSV needs distinct, nonempty column names")
        if column is not None and column not in fields:
            raise DeliverableError(f"source has no column {column!r}")
        index = fields.index(column) if column is not None else None
        count = 0

        def numbers():
            nonlocal count
            for row in reader:
                if not row:
                    continue
                if len(row) != len(fields):
                    raise DeliverableError(f"wrong number of fields on CSV line {reader.line_num}")
                count += 1
                if agg == "count":
                    yield 1
                    continue
                try:
                    value = float(row[index])
                except ValueError:
                    value = math.nan
                if not math.isfinite(value):
                    raise DeliverableError(f"{column!r} on CSV line {reader.line_num} needs a finite number")
                yield value

        if agg == "count":
            return sum(numbers())
        if agg in ("min", "max"):
            value = (min if agg == "min" else max)(numbers(), default=None)
        else:
            value = math.fsum(numbers())
        if not count:
            raise DeliverableError(f"source has no rows to recompute {agg} from")
        return value / count if agg == "mean" else value


def _analysis(path, spec, base, observe):
    tables = spec.get("table")
    tables = tables if isinstance(tables, list) else [tables]
    if not tables:
        raise DeliverableError("spec needs at least one table cell")
    checks = [(_cell(table), table) for table in tables]
    source = _local(base, spec.get("source"))
    if observe:
        observe(source)
    sheets = _office(path, False)
    book = {name: cells for name, cells, _ in sheets}
    if len(book) != len(sheets):
        raise DeliverableError("duplicate sheet names")
    problems, results = [], {}
    for (sheet, ref), table in checks:
        cell = table["cell"]
        key = table["agg"], table.get("column")
        if key not in results:
            results[key] = _source(source, *key)
        want = results[key]
        if sheet not in book:
            problems.append(f"no sheet {sheet!r}")
            continue
        got = book[sheet].get(ref)
        if got is None:
            problems.append(f"{cell} has no cached value. Save the recalculated workbook first.")
        elif type(got) not in (int, float) or not math.isfinite(got):
            problems.append(f"{cell} needs a finite number")
        elif not math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-9):
            problems.append(f"{cell} is {got}, but {key[0]} of {key[1] or 'rows'} in {spec['source']} is {want}")
    return problems


def _base(path):
    return os.path.realpath(os.path.dirname(path) or ".")


def check(path, spec, *, observe=None, sections=None):
    """Return (ok, problems). Raise DeliverableError on malformed inputs and unreadable files.
    At task finish observe each resolved input and optionally collect headings with body text.
    """
    kind = _kind(path, spec)
    try:
        base = _base(path)
        ext = os.path.splitext(path)[1].lower()
        local = _local(base, os.path.basename(path))
        if observe:
            observe(local)
        if kind == "ANALYSIS":
            problems = _analysis(local, spec, base, observe)
        else:
            problems = _document(local, spec, base, kind, ext, observe, sections)
    except (OSError, ValueError, OverflowError, csv.Error, zipfile.BadZipFile, office.OfficeError,
            zlib.error, EOFError, RuntimeError) as e:
        raise DeliverableError(f"cannot check {path}: {e}") from None
    return not problems, problems


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DeliverableError(f"duplicate spec key {key!r}")
        result[key] = value
    return result


def _load_spec(text, path):
    try:
        if not text.lstrip().startswith("{"):
            with open(_local(_base(path), os.path.realpath(text)), encoding="utf-8-sig") as f:
                text = f.read()
        return json.loads(text, object_pairs_hook=_unique)
    except (OSError, ValueError, RecursionError) as e:
        raise DeliverableError(f"invalid --spec: {e}") from None


def cmd(args):
    from sampo import cli
    words = args.words or []
    if len(words) != 1 or len(args.spec or []) != 1:
        print("sampo check deliverable FILE --spec SPEC.json|'{...}'", file=sys.stderr)
        return 2
    valued = ("cell", "sheets", "contains", "for_ext", "python", "timeout", "backtest", "evidence", "since", "step", "ac")
    switches = ("clear", "literal", "fresh", "repeat", "fail_fast", "affected", "why", "lock", "hold", "shape_green", "all_steps")
    if any(getattr(args, key, None) is not None for key in valued) or any(getattr(args, key, False) for key in switches):
        print("check deliverable takes a file and --spec only. Remove office or gate options.", file=sys.stderr)
        return 2
    path = words[0]
    try:
        ok, problems = check(path, _load_spec(args.spec[0], path))
    except DeliverableError as e:
        print(f"sampo check deliverable: {plain(str(e))}", file=sys.stderr)
        return 2
    cli.out(args, {"file": path, "ok": ok, "problems": problems},
            "\n".join([plain(f"✗ {path}: {p}") for p in problems] or [plain(f"✓ {path}: every check holds")]))
    return 0 if ok else 1
