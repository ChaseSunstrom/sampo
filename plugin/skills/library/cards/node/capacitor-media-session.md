---
name: capacitor-media-session
title: Capacitor media session (npm)
area: node
tags: [node, capacitor, mobile, media, playback]
detect: [dep:@capgo/capacitor-media-session]
related: [capacitor, expo-router]
---
@capgo/capacitor-media-session: a Capacitor plugin that exposes the media session on mobile, so lock screens and headsets show the current track and its controls.

## Verify
- `npm ls @capgo/capacitor-media-session`: the version the project resolves.
- `npm run build`: the web build succeeds with the plugin imported.
- Run the app on a device or emulator and check the lock screen shows the title set in the code.

## Test first
Mock the plugin in unit tests and check that playback state changes call the set-metadata method with the track title.
```js
import { test, expect, vi } from "vitest";
import * as mediaSession from "./mediaSessionWrapper";

test("metadata carries the track title", async () => {
  const set = vi.fn();
  mediaSession.__setPluginForTests({ setMetadata: set });
  await mediaSession.showTrack({ title: "Song", artist: "Band" });
  expect(set.mock.calls[0][0].title).toBe("Song");
});
```
The wrapper module is the project's own; it keeps the plugin behind one import.

## Do
- Wrap the plugin in one module of the project, so calls go through a single place.
- Set the metadata whenever the track changes, and the playback state whenever play or pause changes.
- Register action handlers once, at startup, for the controls the app supports.
- Clear the metadata and handlers when playback ends, so a stale title does not stay on the lock screen.
- Test the handlers on a real device; the simulator does not show the lock screen.
- Keep artwork URLs to https and sized for the device.

## Avoid
- Registering the same action handler on every track change: handlers stack and fire twice. Register once.
- Leaving the metadata set after the session ends: the lock screen shows a track that is not playing. Clear it.
- Setting the playback state without the metadata: some systems show nothing. Set both.
- Using an http artwork URL: mobile systems reject it or show a blank image. Use https.
- Testing only on the web build: the plugin is native-only, so the web build hides the bug. Run on a device.
- Forgetting to sync after install: the native project does not see the plugin until the Capacitor sync step runs. Run it.

## Review
- [ ] The plugin is called through one wrapper module.
- [ ] Action handlers register once.
- [ ] Metadata and state are cleared when playback ends.
- [ ] A device run has confirmed the lock screen.
