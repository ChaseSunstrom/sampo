---
name: vscode-tmgrammar-test
title: vscode-tmgrammar-test (npm)
area: node
tags: [node, vscode, textmate, grammar, syntax-highlighting]
detect: [dep:vscode-tmgrammar-test]
related: [vscode-extension, vscode-language-client]
---
vscode-tmgrammar-test: runs tests for TextMate grammars, checking that each token in a sample file gets the scope the test file declares.

## Verify
- `npm ls vscode-tmgrammar-test`: the version the project resolves.
- `vscode-tmgrammar-test -g syntaxes/LANG.tmLanguage.json "test/**/*.LANG"`: runs the grammar against the sample test files (replace the names with the project's).
- `npm test`: the project script that runs the same check exits 0.

## Test first
Write one sample line with an expected scope comment, run the tool against it, and confirm a wrong scope fails.
```text
// SYNTAX TEST "source.lang"
let x = 1
//^^^ storage.type.lang
```
A wrong scope in the marker line must make the command exit non-zero before the grammar is trusted.

## Do
- Keep one test file per grammar feature (strings, comments, numbers) so a failure names the feature.
- Write the expected scope for each token you care about, not for every character.
- Run the grammar test in CI next to the extension build, so a grammar change cannot ship untested.
- Use the same grammar file path the extension's package manifest points to.
- Name the language in the first line of each test file, so the right grammar is picked.
- Update the expected scopes deliberately when the scope naming changes, and note why in the commit.

## Avoid
- Testing only that the grammar loads: a grammar can load and still tokenise wrong. Assert the scopes.
- Pointing the test at a copy of the grammar instead of the shipped file: the tested file and the shipped file can differ.
- Writing the expected scope from the current output without reading it: the test then locks in the bug. Check each by hand.
- Ignoring a failed scope because the highlighting looks right in the editor: the editor and the test may use different themes or grammars. Trust the test.
- Writing huge test files: a failure then points at a long line with no clue. Keep them short.
- Expecting the tool to check the theme colours: it checks scopes only. Verify colours in the editor.

## Review
- [ ] Grammar tests run in CI.
- [ ] Tests assert scopes for the tokens that matter.
- [ ] The test runs against the shipped grammar file.
- [ ] Expected scopes were checked by hand.
