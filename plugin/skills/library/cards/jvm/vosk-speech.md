---
name: vosk-speech
title: Vosk offline speech recognition (JVM)
area: jvm
tags: [java, speech, recognition, offline, vosk]
detect: [dep:com.alphacephei:vosk]
related: [android, kotlin-coroutines]
---
com.alphacephei:vosk: offline speech recognition for Java and Android, using a downloaded acoustic model with a Recognizer that accepts audio in chunks.

## Verify
- `./gradlew test`: the recognizer tests pass with a small test model and a known audio clip.
- `./gradlew :app:dependencies --configuration releaseRuntimeClasspath`: the resolved vosk version and its native libraries.
- Run the app on a device and speak a known phrase; check the transcript in the log.

## Test first
Feed a known short clip to a recognizer built on a test model and check the final text contains an expected word.
```kotlin
@Test
fun transcribesKnownClip() {
    val model = Model(testModelDir().absolutePath)
    val rec = Recognizer(model, 16000f)
    val pcm = testClipBytes()
    rec.acceptWaveForm(pcm, pcm.size)
    val text = rec.finalResult
    assertTrue(text.contains("hello"))
    rec.close(); model.close()
}
```
`testModelDir()` and `testClipBytes()` are the project's helpers for a small model and a clip.

## Do
- Match the recognizer's sample rate to the model's and to the audio you feed it, typically 16 kHz mono.
- Feed audio in chunks as it arrives and read partial results between them, not only at the end.
- Read the final result when the speaker stops, and reset the recognizer between utterances.
- Close the recognizer and the model when the screen or service ends, since both hold native memory.
- Ship or download the model once, and check its files before loading.
- Run recognition on a background thread; the call blocks while it processes the audio.

## Avoid
- Feeding audio at a different sample rate than the model expects: the transcript is garbage with no error. Resample first.
- Loading the model on the main thread: loading takes seconds and freezes the UI. Load in the background.
- Forgetting to close the model and recognizer: native memory leaks and the next load can fail. Close both.
- Reusing one recognizer for several utterances without a reset: the earlier words leak into the next result. Reset between them.
- Trusting partial results as final: they change as more audio arrives. Use the final result.
- Assuming the offline model is accurate for every accent and noise level: test on the audio the users will produce.

## Review
- [ ] Sample rate matches the model.
- [ ] Model loading and recognition run off the main thread.
- [ ] Recognizers and models are closed.
- [ ] Final results are used, not partial ones.
