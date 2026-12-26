---
name: androidx-webkit
title: AndroidX WebKit (Android)
area: jvm
tags: [android, kotlin, webview, androidx, webkit]
detect: [dep:androidx.webkit:webkit]
related: [android, kotlin-android, okhttp]
---
androidx.webkit:webkit: AndroidX helpers for WebView that add features the platform WebView lacks on older devices, guarded by feature checks.

## Verify
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath`: the resolved androidx.webkit version in the release build.
- `./gradlew :app:testDebugUnitTest`: the unit tests pass.
- Run on an API level the project supports and open a page that uses the feature; check the log shows no unsupported-feature error.

## Test first
Test the code path that runs when the feature is missing, so the fallback is exercised and not only the happy path.
```kotlin
@Test
fun unsupportedFeatureUsesFallback() {
    val used = WebViewFeatureGate.pickStrategy(supported = false)
    assertEquals(Strategy.Fallback, used)
}
```
The gate function is the project's own wrapper around WebViewFeature checks.

## Do
- Check support with `WebViewFeature.isFeatureSupported` before calling a feature, and keep a fallback for when it is false.
- Use `WebViewCompat` and `WebSettingsCompat` instead of the platform classes, so the same call works on old devices.
- Add message listeners with `WebViewCompat.addWebMessageListener` and restrict the allowed origins to the pages you control.
- Keep the WebView settings in one place, set once when the view is created.
- Test the feature gate with a fake support result as well as on real devices.
- Pin the androidx.webkit version in the version catalog and update it deliberately.

## Avoid
- Calling a compat feature without the support check: it throws on devices that lack it. Check first.
- Allowing every origin in a message listener: any page the WebView loads can talk to your bridge. Name the allowed origins.
- Setting WebView settings in several places: the last one wins and the behaviour depends on order. Centralise them.
- Assuming the feature set is the same on every API level: test the lowest API the app supports.
- Leaving JavaScript bridges open to remote pages: a page you do not control can call native code. Restrict the origins.
- Updating the library without reading its release notes: a feature flag can change its default. Read the notes.

## Review
- [ ] Every compat call sits behind a support check.
- [ ] Message listeners name their allowed origins.
- [ ] WebView settings are set in one place.
- [ ] The lowest supported API level was tested.
