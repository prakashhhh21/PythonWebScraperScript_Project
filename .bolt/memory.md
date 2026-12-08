# Project memory

## Product intent & audience

- Single-file beginner-friendly Python web scraper script; target audience is Python beginners.
- Scrapes quotes (from quotes.toscrape.com) and/or latest tech headlines; supports either use case.
- Outputs dual formats: readable `.txt` and structured `.json` (UTF-8).

## Brand personality & voice

- Friendly, encouraging, plain-language tone ("friendly messages instead of a scary crash").
- Avoid jargon; explain steps in everyday terms.

## Visual design & UX direction

- Not applicable (no UI). Console output style: clear end-of-run summary (item count + file paths), graceful non-crashing error messages.
- Code style: heavily commented, short clear comments per step; a clearly marked config section at top of file for URL, timeout, output filenames.

## Decisions, constraints & rationale

- Stack: `requests` + `BeautifulSoup` (`bs4`); install via `pip install requests beautifulsoup4`, run with `python scraper.py`.
- HTTP robustness: custom browser-like User-Agent, status code checking, try/except for timeouts, connection errors, and missing HTML elements.
- JSON written with UTF-8 encoding; `.txt` as a numbered readable list.
- Verified end-to-end: successfully scraped 10 quotes; both files created and JSON validated.

## Open questions & assumptions

- Quotes target (quotes.toscrape.com) confirmed working; tech-headlines source not yet selected/implemented.
- Assumed local file output (no DB/cloud); no pagination, scheduling, or rate limiting — unclear if needed later.