---
name: roborazzi
title: Roborazzi (Android screenshot tests)
area: jvm
tags: [android, robolectric, screenshot, testing, roborazzi]
detect: [dep:io.github.takahirom.roborazzi:roborazzi]
related: [robolectric, roborazzi-compose, android]
---
io.github.takahirom.roborazzi:roborazzi: screenshot testing for Android under Robolectric, recording and comparing PNG images of views from unit tests.

## Verify
- `./gradlew :app:verifyRoborazziDebug`: compares the current screenshots with the recorded ones and fails on a difference.
- `./gradlew :app:recordRoborazziDebug`: records new baseline images, run only after you have reviewed the change.
- `./gradlew :app:testDebugUnitTest`: the Robolectric tests run and produce the images.

## Test first
Capture one view and check that the image file is written, so a missing capture call fails the test.
```kotlin
@RunWith(RobolectricTestRunner::class)
class ButtonShotTest {
    @Test
    fun capturesButton() {
        val activity = Robolectric.buildActivity(ButtonActivity::class.java).setup().get()
        activity.findViewById<View>(R.id.button).captureRoboImage()
    }
}
```
`captureRoboImage` writes its file under the module's screenshot folder; check that folder for the output.

## Do
- Record baselines on one machine and check them in, so every developer and CI compares against the same images.
- Fix the screen size and density in the Robolectric config so images are the same on every run.
- Name each screenshot after the state it shows (empty, loading, error), so a diff names the screen.
- Review every changed image in the pull request, not only the pass or fail result.
- Keep the number of screenshots to the states that matter; each one costs review time.
- Run the verify task in CI and the record task only by hand.

## Avoid
- Recording baselines on a different machine or font set: the images differ by a pixel row and every test fails. Record in one place.
- Running the record task in CI: it overwrites the baselines and the diff never fails. Keep it manual.
- Taking screenshots with animations running: the frames differ on every run. Turn animations off in the test setup.
- Ignoring a changed image because it looks similar: a shifted layout looks similar too. Check each diff.
- Capturing the whole screen when one view is the subject: the image then changes with unrelated UI. Capture the view.
- Assuming the images prove the app works on a device: Robolectric renders with its own rules. Test on device for behaviour.

## Review
- [ ] Baselines are recorded in one environment and committed.
- [ ] Screen size and density are fixed.
- [ ] Animations are off in tests.
- [ ] Every changed image was reviewed.
