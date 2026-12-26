---
name: onnxruntime-android
title: ONNX Runtime Android (JVM)
area: jvm
tags: [android, kotlin, onnx, inference, machine-learning]
detect: [dep:com.microsoft.onnxruntime:onnxruntime-android]
related: [android, kotlin-coroutines, python-ml]
---
com.microsoft.onnxruntime:onnxruntime-android: ONNX Runtime for Android, running exported models on the device through an environment, a session and tensors.

## Verify
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath`: the resolved ONNX Runtime version and its native libraries.
- `./gradlew :app:testDebugUnitTest`: the inference tests pass with a small test model.
- Run the app on a device and check the inference time and the output shape in the log.

## Test first
Load a tiny test model and check the output shape, so a wrong input layout fails the test.
```kotlin
@Test
fun tinyModelReturnsExpectedShape() {
    val env = OrtEnvironment.getEnvironment()
    val session = env.createSession(testModelBytes())
    val input = OnnxTensor.createTensor(env, FloatArray(4) { 0f }, longArrayOf(1, 4))
    session.run(mapOf(session.inputNames.first() to input)).use { out ->
        assertEquals(2, (out[0].value as Array<FloatArray>)[0].size)
    }
}
```
`testModelBytes()` is the project's helper that loads a small exported model from test resources.

## Do
- Create one `OrtEnvironment` per process and reuse it; sessions are the expensive part, so keep them too.
- Close tensors and results with `use`, since they hold native memory outside the JVM heap.
- Run inference off the main thread, with coroutines on a background dispatcher.
- Check the input names and shapes against the model before running, and fail with a clear message.
- Choose the execution provider deliberately and test on the device class you ship to.
- Ship the model with its version in the name, so a model change is visible in the build.

## Avoid
- Running inference on the main thread: the UI freezes for the length of the call. Use a background dispatcher.
- Creating a session per call: loading the model each time costs far more than the inference. Keep it.
- Leaking tensors and results: each holds native memory the garbage collector does not free promptly. Close them.
- Mismatched input layout: a channels-first tensor given channels-last runs and returns wrong numbers. Check the layout.
- Assuming the CPU provider and the accelerator give the same numbers: small differences appear. Test the output on the device.
- Using an untrusted model file: a model can run arbitrary graph ops. Load only models you ship.

## Review
- [ ] One environment and reused sessions.
- [ ] Tensors and results are closed.
- [ ] Inference runs off the main thread.
- [ ] Input shapes are checked against the model.
