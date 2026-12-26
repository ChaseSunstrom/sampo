---
name: zstandard
title: zstandard (Python)
area: python
tags: [python, compression, zstd, zstandard, codec]
detect: [dep:zstandard]
related: [flate2-python, pytest]
---
zstandard: Python bindings for Zstandard compression, with compressor and decompressor objects, streaming readers and writers, and dictionary support.

## Verify
- `python -m pytest -q`: round trips and the size-limit tests pass.
- `pip show zstandard`: the installed version, to match the project's pin.
- `zstd --version`: the command-line tool, for an independent check of a file the code wrote (if the tool is installed).

## Test first
Round-trip a payload and check it shrinks, so a silent no-op compressor fails.
```python
def test_round_trip_shrinks():
    import zstandard
    data = b"hello hello hello " * 200
    packed = zstandard.ZstdCompressor(level=3).compress(data)
    assert len(packed) < len(data)
    assert zstandard.ZstdDecompressor().decompress(packed, max_output_size=len(data)) == data
```

## Do
- Pass `max_output_size` to `decompress` when the frame may not record its content size.
- Use the streaming reader or writer for files and sockets; do not read whole payloads into memory.
- Pick a level from 1 to 22; level 3 is the library default and fits most traffic.
- Train a dictionary on samples of the real data when many small messages share a format.
- Keep one compressor per thread, since the objects are not safe to share across threads.
- Check the frame header before decoding untrusted input.

## Avoid
- Decompressing untrusted input without a size limit: a tiny frame can expand to gigabytes. Cap the output.
- Sharing a compressor object across threads without a lock: the state is corrupted. Use one per thread.
- Writing a frame and then reading it with a decompressor configured for another dictionary: decoding fails. Store the dictionary id.
- Using a very high level on hot paths: the CPU cost rises steeply for little gain. Measure first.
- Assuming the output is byte-stable across library versions: the encoder may change. Compare decoded data.
- Ignoring the error from a truncated frame: a cut stream looks valid until the end. Check the frame ends.

## Review
- [ ] Decompression of untrusted data has an output limit.
- [ ] Streams are used for large data.
- [ ] Compressor objects are not shared across threads.
- [ ] Dictionary ids are stored with frames that use one.
