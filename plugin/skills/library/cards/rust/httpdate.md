---
name: httpdate
title: httpdate (Rust)
area: rust
tags: [rust, http, date, header, caching]
detect: [dep:httpdate]
related: [hyper, axum, reqwest]
---
httpdate: parse and format the date of an HTTP header (Date, Last-Modified, If-Modified-Since, Expires) as SystemTime.

## Verify
- `cargo tree -i httpdate`: which crates pull it in.
- `cargo test`: the round trip and the bad-date tests pass.
- `cargo clippy --all-targets -- -D warnings`: no unwrap on a parsed header where the lint is on.

## Test first
Check that a date with a wrong weekday is refused, so a lenient hand-made parser fails the test.
```rust
#[test]
fn refuses_a_wrong_weekday() {
    use std::time::{Duration, UNIX_EPOCH};
    let at = UNIX_EPOCH + Duration::from_secs(784111777);
    assert_eq!(httpdate::fmt_http_date(at), "Sun, 06 Nov 1994 08:49:37 GMT");
    assert_eq!(httpdate::parse_http_date("Sun, 06 Nov 1994 08:49:37 GMT").unwrap(), at);
    assert!(httpdate::parse_http_date("Sun, 07 Nov 1994 08:48:37 GMT").is_err());
}
```

## Do
- Write a header with `fmt_http_date(SystemTime)`: it gives the one form HTTP asks for, in GMT.
- Read a header with `parse_http_date(&str)`: it takes that form and the two old ones (RFC 850 and asctime).
- Treat a date that does not parse as a missing header: answer an If-Modified-Since you can't read with the full body.
- Compare as `HttpDate`, or cut the file's time to whole seconds first: a header holds no fraction of a second.
- Use the `HttpDate` type in a hot path: it is 8 bytes and its Display writes without a String.

## Avoid
- Comparing a file's modified time with a parsed If-Modified-Since directly: the file's fraction of a second makes it newer every time, so no request ever gets a 304. Cut it to seconds.
- Unwrapping a parsed client header: one bad date panics the handler. Match on the error.
- Formatting a time before 1970 or past the year 9999: the conversion to HttpDate panics. Check a time that came from outside first.
- Using it for RFC 3339 or log timestamps: it reads only the HTTP forms. Use time, jiff or chrono there.
- Trusting Last-Modified alone for a file written twice in one second: both have the same date. Send an ETag too.

## Review
- [ ] No unwrap or expect on a date a client or a peer sent.
- [ ] Not-modified checks compare whole seconds.
- [ ] A time from outside is inside 1970 to 9999 before it is formatted.
- [ ] A header that does not parse falls back to the full response.
