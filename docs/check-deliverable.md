# Check a deliverable

Run `sampo check deliverable FILE --spec JSON_OR_FILE` from a local folder. It needs no project, network or model. Add `--json` for the file name, pass flag and list of problems.

The exit code is 0 when all checks pass, 1 for a failed check and 2 for invalid input or unreadable files. The spec must contain at least one check. Unknown, duplicate and mixed-kind keys are errors.

Place any spec file, CSV source, notes and link targets under the deliverable's directory. Pass the spec filename from the working directory. Paths inside the spec and document resolve from the deliverable's directory. Links that escape through symlinks fail.

## Documents

Try this example in a fresh folder.

```sh
mkdir notes
printf '%s\n' 'Sales rose 21 percent.' > notes/sales.txt
printf '%s\n' '# Summary' 'Sales rose [cite:sales.txt].' 'See [figures](notes/sales.txt).' > report.md
sampo check deliverable report.md --spec '{"headings":["Summary"],"min_words":3,"max_words":30,"cites":"notes"}'
```

Text and Markdown files use UTF-8 and heading lines beginning with one to six hashes and a space. Word files use the built-in Heading 1 through Heading 9 paragraph styles in the document body. Heading matches ignore case. Word bounds count whitespace-separated tokens outside headings.

The checker flags uppercase words `TODO`, `TBD`, `FIXME`, `XXX` and `PLACEHOLDER`. It also flags `[insert`, `lorem ipsum` and `<placeholder>` in any case. Use `[cite:NAME]` for a separate, nonempty file directly inside the `cites` folder. Use `[label](relative-file)` for local links and images, with spaces encoded as `%20`. This simple format excludes fragments, remote URLs, reference links, other bracket markup, HTML, fenced blocks, Word fields and Word hyperlinks.

## Research briefs

Use one claim per body line and end each with a saved note citation, optionally followed by punctuation. A heading needs no citation. The checker tests citation placement and file existence. A reviewer still needs to assess whether the note supports the claim.

```sh
printf '%s\n' '# Findings' 'Sales rose [cite:sales.txt].' > brief.txt
sampo check deliverable brief.txt --spec '{"kind":"RESEARCH","cites":"notes"}'
```

## Analysis workbooks

Save the recalculated `.xlsx` or `.xlsm` workbook and a UTF-8 CSV with a header in the same folder. To compare the sum of the amount column and the row count against two saved cells, use the following spec in `checks.json`.

```json
{
  "kind": "ANALYSIS",
  "source": "sales.csv",
  "table": [
    {"cell": "Summary!B7", "agg": "sum", "column": "amount"},
    {"cell": "Summary!C7", "agg": "count"}
  ]
}
```

Run `sampo check deliverable summary.xlsx --spec checks.json`. For one cell, `table` can be one object. Use `sum`, `min`, `max` or `mean` with a numeric column. `count` counts data rows and takes an optional column name. Only the specified cells are checked. Each finite cached number must agree within relative or absolute tolerance of 1e-9. A matching constant also passes. The checker never executes macros or formulas and rejects external Office relationships. The uncompressed package limit is 64 MiB.
