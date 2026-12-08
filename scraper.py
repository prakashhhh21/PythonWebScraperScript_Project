"""
Simple web scraper: extracts quotes from quotes.toscrape.com
and saves them to a .txt file and a .json file.

How to use:
  1. Install the required packages:  pip install requests beautifulsoup4
  2. Run the script:                 python scraper.py
"""

import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# ----- Settings you can easily change -------------------------------------

URL = "http://quotes.toscrape.com/"  # The site we want to scrape
TIMEOUT = 10  # Seconds to wait for the site before giving up
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

# Files where results are saved (same folder as this script)
OUTPUT_DIR = Path(__file__).parent
TXT_FILE = OUTPUT_DIR / "quotes.txt"
JSON_FILE = OUTPUT_DIR / "quotes.json"


def fetch_page(url: str) -> str:
    """Download the HTML of a web page and return it as text."""
    # Build headers: a User-Agent makes our request look like a normal browser,
    # because some sites block requests that don't identify themselves.
    headers = {"User-Agent": USER_AGENT}

    try:
        # Send the GET request to the website.
        response = requests.get(url, headers=headers, timeout=TIMEOUT)

        # Check that the server answered with a success code (200-299).
        # If not (e.g. 404 Not Found), raise an exception with a clear message.
        response.raise_for_status()
        return response.text

    except requests.exceptions.Timeout:
        # The site took too long to answer.
        raise RuntimeError(f"The request timed out after {TIMEOUT} seconds.")
    except requests.exceptions.ConnectionError:
        # We could not reach the site at all (no internet, wrong address...).
        raise RuntimeError("Could not connect to the site. Check your internet or the URL.")
    except requests.exceptions.HTTPError as error:
        # The site answered, but with an error code (404, 500, ...).
        raise RuntimeError(f"The site returned an error: {error}")
    except requests.exceptions.RequestException as error:
        # Any other network problem.
        raise RuntimeError(f"The request failed: {error}")


def parse_quotes(html: str) -> list[dict]:
    """Find all quotes in the HTML and return them as a list of dictionaries."""
    # BeautifulSoup reads the raw HTML and lets us search inside it.
    soup = BeautifulSoup(html, "html.parser")

    # Each quote on this site lives inside a <div class="quote"> tag.
    quote_blocks = soup.find_all("div", class_="quote")

    # If the page has no quote blocks, the site layout may have changed.
    if not quote_blocks:
        raise ValueError("No quotes found - the page structure may have changed.")

    quotes = []
    for block in quote_blocks:
        # .get_text(strip=True) pulls out clean text without extra spaces/newlines.
        text = block.find("span", class_="text").get_text(strip=True)

        # The author name is in a <small class="author"> tag.
        author_tag = block.find("small", class_="author")
        author = author_tag.get_text(strip=True) if author_tag else "Unknown"

        # Tags are small labels, each one inside an <a class="tag"> tag.
        tags = [tag.get_text(strip=True) for tag in block.find_all("a", class_="tag")]

        quotes.append({"quote": text, "author": author, "tags": tags})

    return quotes


def save_txt(quotes: list[dict], path: Path) -> None:
    """Save the quotes as a readable, human-friendly text file."""
    lines = []
    for i, item in enumerate(quotes, start=1):
        lines.append(f"{i}. {item['quote']}")
        lines.append(f"   Author: {item['author']}")
        lines.append(f"   Tags:   {', '.join(item['tags']) if item['tags'] else 'none'}")
        lines.append("")  # Blank line between quotes for readability

    # UTF-8 encoding makes sure special characters (quotes, accents) are saved correctly.
    path.write_text("\n".join(lines), encoding="utf-8")


def save_json(quotes: list[dict], path: Path) -> None:
    """Save the quotes as a structured JSON file."""
    with path.open("w", encoding="utf-8") as file:
        # indent=2 makes the file easy to read; ensure_ascii=False keeps
        # characters like " and é as-is instead of escaping them.
        json.dump(quotes, file, indent=2, ensure_ascii=False)


def main() -> None:
    """Run the full scrape: download, parse, save, and report."""
    try:
        print(f"Downloading {URL} ...")
        html = fetch_page(URL)

        print("Extracting quotes ...")
        quotes = parse_quotes(html)

        # Save both output files.
        save_txt(quotes, TXT_FILE)
        save_json(quotes, JSON_FILE)

        # Print a clear summary of what was done.
        print("\nDone! Summary")
        print(f"  Quotes scraped : {len(quotes)}")
        print(f"  Text file      : {TXT_FILE}")
        print(f"  JSON file      : {JSON_FILE}")

    except (RuntimeError, ValueError) as error:
        # If anything went wrong above, show a friendly message and stop.
        print(f"\nScraping failed: {error}")
        raise SystemExit(1)


# This block runs main() only when the script is executed directly
# (not when imported by another script).
if __name__ == "__main__":
    main()
