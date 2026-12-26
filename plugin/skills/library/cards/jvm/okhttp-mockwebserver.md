---
name: okhttp-mockwebserver
title: MockWebServer (OkHttp, JVM)
area: jvm
tags: [java, kotlin, testing, okhttp, mockwebserver, http]
detect: [dep:com.squareup.okhttp3:mockwebserver]
related: [okhttp, junit5, mockk]
---
com.squareup.okhttp3:mockwebserver: a scriptable HTTP server for tests, which returns queued responses and records each request it receives.

## Verify
- `./gradlew test`: the HTTP client tests pass against the mock server.
- `./gradlew :app:dependencies --configuration testRuntimeClasspath`: confirms the mockwebserver version matches the okhttp version in use.
- Read the recorded requests in one test (takeRequest) and check their method and path, so the assertions run against real traffic.

## Test first
Queue one response, call the client and check that the request reached the mock with the expected path.
```kotlin
@Test
fun getsItemsFromServer() {
    val server = MockWebServer()
    server.start()
    server.enqueue(MockResponse().setBody("[]").setResponseCode(200))
    val client = ItemClient(server.url("/").toString())
    client.list()
    val req = server.takeRequest()
    assertEquals("/items", req.path)
    server.shutdown()
}
```
`ItemClient` stands for the project's own client under test.

## Do
- Start the server in a setup method and call `shutdown` in teardown, so ports are released between tests.
- Queue exactly the responses each test needs, and assert the requests with `takeRequest`.
- Use `server.url("/")` for the base URL so the client under test uses the mock's real address.
- Set the response code and headers explicitly, including content type for JSON bodies.
- Test timeouts with `setBodyDelay` or a socket policy, not with sleeps in the test.
- Match the mockwebserver version to the okhttp version so their APIs agree.

## Avoid
- Forgetting to shut the server down: the port stays bound and the next test fails with an address-in-use error. Shut down every time.
- Queuing responses in a shared server across tests: order-dependent failures follow. Give each test its own server.
- Asserting only the response code: a wrong path with a 200 from a catch-all still passes. Check the recorded request.
- Hard-coding port numbers: they collide on a busy machine. Let the server pick its port.
- Mixing mockwebserver 3 and okhttp 4 APIs: the package and class names differ. Check the pairing.
- Using a real network host in tests: the test then depends on the internet and on that host. Use the mock.

## Review
- [ ] The server is started and shut down per test.
- [ ] Recorded requests are asserted.
- [ ] Ports are chosen by the server.
- [ ] The versions of okhttp and mockwebserver match.
