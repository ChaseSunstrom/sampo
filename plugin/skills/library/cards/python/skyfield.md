---
name: skyfield
title: Skyfield
area: python
tags: [python, astronomy, ephemeris, positions, timescale, celestial]
detect: [dep:skyfield]
related: [numpy, pytest, freezegun]
---
Skyfield: planetary positions, sky coordinates and rise/set times from JPL ephemerides, with explicit timescales.

## Verify
- `git grep -nE "load\(['\"]de[0-9]+\.bsp" -- ':!*test*'`: ephemeris files load in one place, not at every call.
- `pytest -q -k sky`: position tests use a fixed time and compare to a known value.
- `git grep -nE "datetime\.(now|utcnow)\(" -- '*sky*' '*astro*'`: no naive wall-clock time reaches the ephemeris.

## Test first
Pin the time, then assert a stable result with a tolerance.
```python
from skyfield.api import load


def test_moon_is_within_expected_distance():
    ts = load.timescale()
    eph = load("de421.bsp")
    t = ts.utc(2024, 1, 1, 0, 0)
    astrometric = eph["earth"].at(t).observe(eph["moon"])
    distance_km = astrometric.distance().km
    assert 350_000 < distance_km < 410_000
```
The ephemeris file downloads once and is cached. Keep it out of the repo; cache it in a known folder.

## Do
- Create one `load.timescale()` and reuse it; it is cheap but the pattern is clearer.
- Load the ephemeris once per process, not per request.
- Build times with `ts.utc(...)` or `ts.from_datetime(...)` with a timezone-aware `datetime`.
- Use `.apparent()` or `.observe()` deliberately and name which one you used.
- Pin the Skyfield version and the ephemeris file name; results differ between kernels.
- Check the ephemeris coverage for the date range you need before relying on it.

## Avoid
- Passing naive `datetime` objects: they are read as UTC in some paths and local in others. Make them timezone-aware.
- Calling `load('de421.bsp')` inside a loop or request handler: each call re-reads the file. Cache it.
- Mixing UTC and TT by hand: let the timescale convert.
- Treating `distance` results as observer-relative when you wanted geocentric. Name the frame in the variable.
- Rounding coordinates before comparing; compare with a tolerance.
- Assuming network access on first run: the ephemeris download fails offline. Vendor the file or provide a path.
- Using a small kernel for far dates: outside its range the result is an error, not an estimate.

## Review
- [ ] Ephemeris and timescale are loaded once and reused.
- [ ] All datetimes are timezone-aware.
- [ ] Each position states its frame and whether it is apparent.
- [ ] Tests compare with tolerances at a fixed time.
- [ ] The kernel file name and Skyfield version are pinned.
