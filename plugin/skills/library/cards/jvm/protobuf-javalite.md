---
name: protobuf-javalite
title: Protobuf Java Lite (JVM)
area: jvm
tags: [java, protobuf, serialization, android, lite]
detect: [dep:com.google.protobuf:protobuf-javalite]
related: [protobuf-protoc, kotlin-serialization, android]
---
com.google.protobuf:protobuf-javalite: the Protocol Buffers runtime for Java and Android with a smaller footprint, which omits reflection and descriptors.

## Verify
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath`: confirms the lite runtime is present and the full runtime is not.
- `./gradlew :app:testDebugUnitTest`: the round-trip tests for the generated messages pass.
- `./gradlew :app:assembleRelease` and a check of the dex size: confirms the lite runtime keeps the app small.

## Test first
Serialize a generated message and parse it back, so a mismatch between generated and runtime code fails.
```kotlin
@Test
fun messageRoundTrips() {
    val msg = Sample.Item.newBuilder().setId(7).setName("kith").build()
    val parsed = Sample.Item.parseFrom(msg.toByteArray())
    assertEquals(msg, parsed)
}
```
`Sample.Item` stands for a generated message from the project's `.proto` file.

## Do
- Generate code with `option optimize_for = LITE_RUNTIME;` in the `.proto` file, so the generated classes match the lite runtime.
- Use `toByteArray` and `parseFrom` for wire data, and check the parse exception for corrupt input.
- Keep one set of `.proto` files as the source of truth, shared by the server and the client.
- Field-number changes break old data: never renumber a field, mark removed ones `reserved`.
- Keep the generated code out of version control when the build generates it on each run.
- Pin the protobuf version so the generated code and the runtime match.

## Avoid
- Mixing the full runtime and the lite runtime on one classpath: the classes clash and the build or runtime fails. Keep one.
- Reusing a field number after removing a field: old messages then decode into the wrong field. Mark it reserved.
- Calling reflection APIs in lite code: the lite runtime does not provide them and the call throws. Use the generated accessors.
- Parsing untrusted bytes without catching the parse exception: a crafted message can crash the handler. Catch and reject.
- Generating code with a different protoc version than the runtime: the generated code may not compile. Align the versions.
- Comparing messages by their bytes: field order is not fixed across versions. Compare the fields.

## Review
- [ ] The lite option is set in the .proto files.
- [ ] Only the lite runtime is on the classpath.
- [ ] Field numbers are never reused.
- [ ] Parse errors are caught for untrusted input.
