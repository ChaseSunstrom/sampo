---
name: protobuf-protoc
title: protoc compiler artifact (JVM)
area: jvm
tags: [java, protobuf, protoc, codegen, gradle]
detect: [dep:com.google.protobuf:protoc]
related: [protobuf-javalite, gradle, kotlin-serialization]
---
com.google.protobuf:protoc: the protoc compiler published as a Maven artifact, so a Gradle build can generate code from .proto files without a system install.

## Verify
- `./gradlew generateProto`: runs the code generation task (the task name the protobuf Gradle plugin registers).
- `./gradlew build`: the generated sources compile.
- `git status`: confirms the generated folder is ignored and not committed when the build creates it.

## Test first
Check the protoc version the build resolves matches the runtime version, so a mismatch fails before generation.
```kotlin
// build.gradle.kts
protobuf {
    protoc { artifact = "com.google.protobuf:protoc:${libs.versions.protobuf.get()}" }
}
```
A scratch build with a mismatched runtime version must fail the version check; restore the pin afterwards.

## Do
- Pin the protoc artifact to the same version as the runtime library, in the version catalog.
- Put the `.proto` files in one folder and point the plugin at it.
- Generate into the build folder, not the source tree, and let the build regenerate on each run.
- Run generation in CI on a clean checkout so the build never depends on a stale generated file.
- Choose the language targets the project uses (java, kotlin lite) in the plugin block and leave the others out.
- Keep the protoc version recorded next to the proto files so a reviewer can see what generated them.

## Avoid
- Using a system protoc with a different version than the Gradle artifact: the generated code then fails against the runtime. Use the artifact.
- Committing generated sources: they go stale and conflict on merge. Generate them in the build.
- Changing the protoc version without regenerating: old generated code and the new runtime can disagree. Regenerate and test.
- Letting the plugin fetch a protoc for the wrong platform: the native binary fails on other machines. Use the classifier the build resolves.
- Editing generated files by hand: the next generation overwrites them. Edit the .proto file.
- Pointing the compiler at a proto folder outside the repository: the build then depends on files it cannot track. Keep them inside.

## Review
- [ ] The protoc version matches the runtime.
- [ ] Generated code is built, not committed.
- [ ] Only the needed language targets are generated.
- [ ] A clean CI checkout generates and builds.
