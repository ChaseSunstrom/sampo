---
name: okhttp
title: OkHttp (JVM)
area: jvm
tags: [java, kotlin, http, client, okhttp, android]
detect: [dep:com.squareup.okhttp3:okhttp]
related: [okhttp-mockwebserver, retrofit, kotlin-coroutines]
---
com.squareup.okhttp3:okhttp: the HTTP client for Java, Kotlin and Android, with connection pooling, timeouts, interceptors and HTTP/2.

## Verify
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath`: the resolved okhttp version and any conflicting copies.
- `./gradlew test`: the client tests pass against a mock server.
- `curl -sv URL -o /dev/null` on the same host: an independent check that the endpoint answers (replace URL).

## Test first
Build the client with a short timeout and check that a slow server causes a timeout error, so a missing timeout fails.
```kotlin
@Test
fun slowServerTimesOut() {
    val client = OkHttpClient.Builder().readTimeout(Duration.ofMillis(100)).build()
    // The project's mock server returns a response after 1 second.
    val result = runCatching { client.newCall(slowRequest()).execute().close() }
    assertTrue(result.isFailure)
}
```
`slowRequest()` is the project's helper that targets the delayed mock endpoint.

## Do
- Create one `OkHttpClient` per app and reuse it; each client owns its own connection pool.
- Derive per-call variants with `newBuilder()` when one call needs a different timeout.
- Set connect, read and call timeouts explicitly.
- Close each response, by `use` in Kotlin, so the connection returns to the pool.
- Check `isSuccessful` and read the body only after the status check.
- Put authentication and common headers in an application interceptor, not in each call.

## Avoid
- Building a new client per request: each one starts its own pool and thread pool. Share one.
- Leaving a response unclosed: the connection stays busy and the pool runs out. Close every response.
- Relying on default timeouts for production calls: a silent server can hold a call for a long time. Set them.
- Logging request headers wholesale: the Authorization header lands in the log. Redact it.
- Parsing a large body without a limit: the memory use follows the server's response size. Limit it.
- Mixing okhttp 3 and 4 packages on one classpath: the duplicate classes clash. Resolve one version.

## Review
- [ ] One client is shared and derived per call when needed.
- [ ] Every response is closed.
- [ ] Timeouts are set.
- [ ] Authorization headers are redacted in logs.
