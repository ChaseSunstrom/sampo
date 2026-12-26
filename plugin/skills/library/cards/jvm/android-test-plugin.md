---
name: android-test-plugin
title: Android test module plugin (Gradle)
area: jvm
tags: [android, gradle, instrumentation, macrobenchmark, test-module]
detect: [dep:com.android.test]
related: [android, android-macrobenchmark, gradle]
---
com.android.test: the Android Gradle plugin for a separate test module that runs instrumentation or benchmarks against a target app module.

## Verify
- `./gradlew :benchmark:assemble`: the test module builds against its target.
- `./gradlew :benchmark:connectedCheck`: runs the instrumentation tests on a connected device or emulator.
- `./gradlew :app:dependencies`: confirms the Android Gradle plugin version the modules share.

## Test first
Check that the test module names its target app, so a missing target fails the build before any test runs.
```kotlin
// benchmark/build.gradle.kts
plugins { id("com.android.test") }
android {
    targetProjectPath = ":app"
}
```
Remove the `targetProjectPath` line in a scratch copy: the build must fail. Restore it before use.

## Do
- Set `targetProjectPath` to the app module the tests measure, and keep the build type matched to a release-like build.
- Use a `benchmark` build type in the target that is signed for release but debuggable off, so the numbers are meaningful.
- Run benchmarks on a physical device with the screen on and a stable thermal state; emulators give noisy results.
- Keep the test module's dependencies separate from the app's, so test libraries do not ship.
- Apply the same Android Gradle plugin version to every module in the build.
- Name the test module after what it measures, such as `benchmark` or `e2e`.

## Avoid
- Pointing the test module at a debug build for performance numbers: debug builds are slow and the numbers mislead. Use a release-like type.
- Running benchmarks on an emulator and comparing them with device numbers: the figures differ by a large factor. Keep one environment.
- Mixing plugin versions across modules: the build fails with a confusing class error. Align them in the version catalog.
- Adding test libraries to the app module: they then ship in the release APK. Keep them in the test module.
- Skipping the target's build variant check: the test runs against an app it did not expect. Name the variant.
- Trusting one run: benchmarks vary between runs. Repeat and compare the median.

## Review
- [ ] targetProjectPath names the app module.
- [ ] Benchmarks run on a device with a release-like build.
- [ ] Test-only libraries stay out of the app.
- [ ] The plugin version is shared across modules.
