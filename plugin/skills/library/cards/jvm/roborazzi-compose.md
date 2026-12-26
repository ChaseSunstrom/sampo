---
name: roborazzi-compose
title: Roborazzi Compose (screenshot tests)
area: jvm
tags: [android, compose, robolectric, screenshot, roborazzi]
detect: [dep:io.github.takahirom.roborazzi:roborazzi-compose]
related: [roborazzi, jetpack-compose, robolectric]
---
io.github.takahirom.roborazzi:roborazzi-compose: Roborazzi support for Jetpack Compose, capturing a composable under a Compose test rule as a PNG for comparison.

## Verify
- `./gradlew :app:verifyRoborazziDebug`: compares the composable screenshots with the recorded baselines.
- `./gradlew :app:testDebugUnitTest`: the compose screenshot tests run under Robolectric.
- Open one captured PNG and check it shows the composable in the state the test set.

## Test first
Capture a composable with a fixed state and check that the output image is written, so a missing capture fails.
```kotlin
@RunWith(RobolectricTestRunner::class)
class CardShotTest {
    @get:Rule val rule = createComposeRule()

    @Test
    fun capturesCardInLoadedState() {
        rule.setContent { Card(title = "kith", loading = false) }
        rule.onRoot().captureRoboImage()
    }
}
```
`Card` stands for a project composable; the state arguments must be fixed values.

## Do
- Set the composable's state explicitly in each test, with fixed data and no clock-dependent text.
- Capture the root node or a named test tag, so the image is limited to the subject.
- Use the same theme wrapper in tests as in the app, so colours and typography match.
- Record baselines in one environment and compare them in CI.
- Keep previews and screenshot tests on the same composable states, so a visual change shows in both.
- Disable or fix animations with the test clock before capturing.

## Avoid
- Showing the current time or a random value in a captured composable: every run differs. Inject fixed data.
- Capturing before composition settles: the image shows a loading frame. Wait for idle.
- Using the default theme in tests when the app uses a custom one: the images show the wrong palette. Wrap with the app theme.
- Recording baselines from a laptop and comparing in CI: fonts differ and every diff fails. Record in CI's environment or a matching one.
- Treating an identical-looking image as correct: a missing padding change shows as one pixel row. Read the diff.
- Mixing screenshot tests with behaviour assertions in one test: a visual diff then hides a logic failure. Keep them apart.

## Review
- [ ] Composable state is fixed in each test.
- [ ] The app theme wraps every capture.
- [ ] Captures wait for composition to settle.
- [ ] Baselines match the CI environment.
