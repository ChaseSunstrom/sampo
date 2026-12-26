---
name: similar
title: similar (Rust)
area: rust
tags: [rust, diff, text, patch, comparison]
detect: [dep:similar]
related: [rust-unsafe, insta]
---
similar: text and sequence diffing in Rust (Myers and Patience algorithms), with inline and unified diff output.

## Verify
- `cargo tree -i similar`: the crates that pull it in and the version.
- `cargo test`: diff output for fixed inputs matches the expected changes.
- `diff -u a.txt b.txt`: an independent line diff of the same two files, to compare with the crate's output on those inputs.

## Test first
Diff two short texts and assert the changed lines, so a wrong algorithm choice or a dropped change fails.
```rust
#[test]
fn reports_one_changed_line() {
    use similar::{ChangeTag, TextDiff};
    let diff = TextDiff::from_lines("a\nb\nc\n", "a\nB\nc\n");
    let changed: Vec<_> = diff
        .iter_all_changes()
        .filter(|c| c.tag() != ChangeTag::Equal)
        .map(|c| c.value().to_string())
        .collect();
    assert_eq!(changed, vec!["b\n".to_string(), "B\n".to_string()]);
}
```

## Do
- Use `TextDiff::from_lines` for line-based diffs and `from_chars` or `from_words` only when the change is inline.
- Pick the algorithm deliberately: Myers is the default; Patience gives more readable diffs for code moves.
- Set a deadline or a cost limit for very large inputs, since diffing is quadratic in the worst case.
- Render unified output with `unified_diff` for patches people read, and iterate changes when you need the structure.
- Diff normalised text (line endings, trailing spaces) when the comparison should ignore those.
- Keep the old and new inputs as the exact bytes you compare; convert them once at the start.

## Avoid
- Diffing binary files as text: the output is noise and may split inside a multi-byte character. Diff bytes or skip.
- Diffing very large files with the default settings on a hot path: the cost grows fast. Cap the size or use a deadline.
- Assuming a line diff shows intent: a moved block looks like a delete and an add. Use Patience for code.
- Comparing diff output as a string in tests when the order of equal hunks may change: assert the change list instead.
- Building patches by hand from the change list: line endings and the "no newline" marker get lost. Use the unified output.
- Mixing CRLF and LF in the two inputs: every line then differs. Normalise first.

## Review
- [ ] Inputs are normalised before diffing.
- [ ] Large inputs have a cap or a deadline.
- [ ] Binary inputs are not diffed as text.
- [ ] Tests assert the change list, not incidental output.
