---
name: pyperclip
title: Pyperclip
area: python
tags: [python, clipboard, copy, paste, desktop, cross-platform]
detect: [dep:pyperclip]
related: [pyautogui, pytest-mock, input-validation, secrets-management]
---
Pyperclip: read and write the system clipboard from Python, on Windows, macOS and Linux, through a platform helper.

## Verify
- `git grep -nE "pyperclip\.(copy|paste)" -- ':!*test*'`: clipboard access sits behind one wrapper.
- `python -c "import pyperclip; pyperclip.copy('x'); assert pyperclip.paste() == 'x'"`: the round trip works on this host (fails with no helper, which is itself the finding).
- `pytest -q -k clipboard`: tests replace the module; none need a real clipboard.

## Test first
Clipboard access fails on headless hosts, so test the wrapper against a fake.
```python
import mybot.clip as clip


def test_copy_sends_text_to_clipboard(monkeypatch):
    sent = []
    monkeypatch.setattr(clip.pyperclip, "copy", sent.append)
    clip.copy_link("https://example.com")
    assert sent == ["https://example.com"]
```
Keep the fake simple. The wrapper is the unit under test, not the OS clipboard.

## Do
- Install the platform helper on Linux: `xclip`, `xsel`, or `wl-clipboard` on Wayland. Without one, calls raise `PyperclipException`.
- Catch `pyperclip.PyperclipException` at the wrapper and return a clear error.
- Pass `str` only. Convert with `str(...)` deliberately rather than relying on implicit output.
- Clear the clipboard after copying a secret, and say so in the UI.
- Put a size check before copying very large payloads, since some helpers truncate.
- Keep clipboard use in user-facing code; batch jobs and servers should pass data directly.

## Avoid
- Assuming a clipboard exists in CI, containers or SSH sessions. Skip or mock those tests.
- Copying passwords or tokens and leaving them there. Clear them on a timer or after paste.
- Trusting `paste()` as safe input: anything any application put on the clipboard arrives here. Validate it like any user input.
- Calling `copy` from a background thread on some platforms: marshal it to the main thread.
- Using the clipboard as an IPC channel between processes. It is shared and visible to every app.
- Assuming paste returns `None` when empty: it returns `''`, so check for empty text.
- Forgetting that Wayland sessions need `wl-clipboard`, not `xclip`.

## Review
- [ ] Clipboard calls are behind one wrapper that handles `PyperclipException`.
- [ ] Tests never touch the real clipboard.
- [ ] Pasted text is validated before use.
- [ ] Secrets copied to the clipboard are cleared afterwards.
- [ ] The required Linux helper is documented in the install notes.
