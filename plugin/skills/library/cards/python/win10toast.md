---
name: win10toast
title: win10toast (Python)
area: python
tags: [python, windows, notifications, toast, desktop]
detect: [dep:win10toast]
related: [pyinstaller, pytest]
---
win10toast: shows a Windows 10 toast notification from Python through the Windows notification API. Windows only, and no longer maintained.

## Verify
- `python -c "from win10toast import ToastNotifier; print('ok')"`: confirms the import on a Windows machine.
- `python -m pytest -q`: the notification code is tested with the toast call mocked.
- `pip show win10toast`: the installed version, for the project's record.

## Test first
Mock the toast call and check that the title and message reach it, so the test runs on any OS.
```python
def test_notify_passes_title_and_text(monkeypatch):
    import notify
    calls = []
    class Fake:
        def show_toast(self, title, msg, **kw):
            calls.append((title, msg))
    monkeypatch.setattr(notify, "ToastNotifier", lambda: Fake())
    notify.send("Build", "done")
    assert calls == [("Build", "done")]
```
The module name `notify` is the project's own wrapper around the library.

## Do
- Wrap the library in one small function in the project, so a replacement touches one file.
- Pass `threaded=True` to `show_toast` so the call returns without waiting for the toast to close.
- Keep the duration short and the message to one or two lines; Windows truncates longer text.
- Import the package lazily inside the Windows-only code path, so other platforms do not fail on import.
- Check the platform before you call it and fall back to a log line elsewhere.
- Plan a replacement: the library is unmaintained and may break on newer Windows versions.

## Avoid
- Calling the toast from a non-Windows machine: the import or the call fails. Guard the path with a platform check.
- Leaving `threaded` off: the call blocks until the toast is dismissed, freezing the script. Set it.
- Sending user data or secrets in the toast text: it shows on screen and in the notification history. Keep it generic.
- Spamming a toast per event: Windows groups or drops them and the user stops reading. Batch messages.
- Assuming the notification shows when the user has focus assist on: it may be suppressed. Log the message too.
- Building a long-lived dependency on it: the project has no maintenance now. Keep the wrapper thin.

## Review
- [ ] The library is called only through one wrapper.
- [ ] The call is threaded and the import is lazy.
- [ ] Messages carry no secrets.
- [ ] A fallback exists on non-Windows platforms.
