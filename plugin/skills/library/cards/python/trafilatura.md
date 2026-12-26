---
name: trafilatura
title: Trafilatura
area: python
tags: [python, web-scraping, content-extraction, html, articles, metadata]
detect: [dep:trafilatura]
related: [beautifulsoup, httpx, scrapy, ssrf]
---
Trafilatura: fetch web pages and extract their main text, metadata and comments, with fallbacks when a page is messy.

## Verify
- `git grep -nE "fetch_url|trafilatura\.extract" -- ':!*test*'`: fetching and extraction are called from one place.
- `pytest -q -k extract`: extraction runs on saved HTML fixtures with no network.
- `git grep -nE "fetch_url\((request|params|args|form)" -- '*.py'`: no user-supplied URL is fetched without a check.

## Test first
Test extraction on a stored page, never on a live site.
```python
from pathlib import Path

import trafilatura

FIXTURE = Path(__file__).parent / "fixtures" / "article.html"


def test_extracts_article_body():
    html = FIXTURE.read_text(encoding="utf-8")
    text = trafilatura.extract(html)
    assert text is not None
    assert "expected phrase from the article" in text
```
Commit small, anonymised fixtures. Do not depend on a live page's wording.

## Do
- Check `fetch_url` for `None` before passing the result on; a failed fetch returns `None`.
- Pass `output_format` explicitly when the caller needs Markdown or JSON, and check the docs of the installed version for its values.
- Use `trafilatura.extract_metadata` when you need title, author or date, not string parsing.
- Set `favor_precision=True` for clean articles, `favor_recall=True` when losing text costs more.
- Cache fetched pages by URL and date so reruns do not hit the site again.
- Honour `robots.txt` and rate limits for crawls; check the site's terms.

## Avoid
- Passing `None` to `extract`: it returns `None` too, and the next step crashes. Check at each stage.
- Fetching arbitrary user-supplied URLs: it reaches internal hosts. Allow-list schemes and hosts first (see the ssrf card).
- Parsing extraction output as HTML: it is plain text or Markdown by default.
- Running without timeouts: a stalled page holds a worker. Set the timeout on the fetch.
- Trusting extracted text to be safe to render: treat it as untrusted input.
- Assuming the same selectors work across sites: the extractor is heuristic, so test on several real fixtures.
- Re-fetching the same page in every test: use the stored fixtures.

## Review
- [ ] Every fetch and extract result is checked for `None`.
- [ ] User-supplied URLs are checked before fetching.
- [ ] Fetches have timeouts and respect robots and rate limits.
- [ ] Tests use stored fixtures, not the network.
- [ ] Extracted text is treated as untrusted when rendered.
