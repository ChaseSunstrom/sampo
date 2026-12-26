---
name: pyautogui
title: PyAutoGUI
area: python
tags: [python, gui-automation, mouse, keyboard, screenshots, desktop]
detect: [dep:pyautogui]
related: [pytest-mock, opencv, pillow, selenium]
---
PyAutoGUI: scripted mouse, keyboard and screenshot control of a desktop, with fail-safes and image search.

## Verify
- `git grep -nE "pyautogui\.(click|moveTo|write|press|hotkey)" -- ':!*test*'`: GUI calls live in one module, not spread across the code.
- `python -c "import pyautogui; print(pyautogui.FAILSAFE, pyautogui.PAUSE)"`: fail-safe and pause are the values you expect.
- `pytest -q -k gui`: tests run against a mocked `pyautogui`, not the real screen.

## Test first
Patch the module so no real input is sent. Assert the calls, not the screen.
```python
from unittest import mock

import mybot.gui as gui


def test_clicks_save_button(monkeypatch):
    fake = mock.Mock()
    fake.locateCenterOnScreen.return_value = (100, 200)
    monkeypatch.setattr(gui, "pyautogui", fake)
    gui.click_save()
    fake.click.assert_called_once_with(100, 200)
```
Tests live beside the module. Keep the real `pyautogui` import out of unit tests.

## Do
- Leave `FAILSAFE = True`: slamming the mouse into a screen corner raises `FailSafeException` and stops the script.
- Keep `PAUSE` set on purpose; the default 0.1 s gap between calls is a pacing choice, not a timing guarantee.
- Use `pyautogui.locateCenterOnScreen(image, confidence=0.9)` and handle `None`; the `confidence` argument needs OpenCV installed.
- Wait for the target window or element to appear before clicking.
- Run unattended jobs under a virtual display (Xvfb on Linux) and never on a machine someone is using.
- Log each action with its coordinates so a failed run can be replayed.

## Avoid
- Hard-coded pixel coordinates: they break at other resolutions and DPI scales. Locate by image or by window.
- Ignoring `None` from `locate*`: the next call clicks nothing and reports success. Check and raise.
- Typing secrets with `write`: keystrokes can land in any focused window. Paste from a secret store into the field instead.
- Disabling `FAILSAFE` to make a run finish: fix the position logic instead.
- `typewrite` with non-ASCII text: it drops characters. Use `write` for plain text, or the clipboard for Unicode.
- Calling `pyautogui` at import time: importing it on a headless host fails, so keep imports inside the functions that need a display.
- Assuming the focused window is the intended one: activate and verify it first.

## Review
- [ ] Every click or keystroke follows a check that the target is on screen.
- [ ] `locate*` results are checked for `None` before use.
- [ ] `FAILSAFE` is still enabled.
- [ ] Unit tests mock the module; no real input in CI.
- [ ] Secrets never go through `write` or `typewrite`.
- [ ] The job has a timeout and a way to stop.
