"""Extract stage: download pages and parse book data from HTML."""

import logging
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

from src import config

log = logging.getLogger(__name__)


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": config.USER_AGENT})
    return session


def get_soup(session: requests.Session, url: str):
    """Fetch a URL and return parsed HTML, retrying with backoff. Returns None on failure."""
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
            response.encoding = "utf-8"  # prevents broken £ symbols
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as err:
            log.warning("Attempt %d/%d failed for %s: %s", attempt, config.MAX_RETRIES, url, err)
            time.sleep(2 * attempt)
    return None


def parse_listing(card, page_url: str) -> dict:
    """Parse one book card from a listing page."""
    link = card.h3.a
    return {
        "title": link["title"],
        "price_gbp": card.select_one("p.price_color").text,
        "rating": card.select_one("p.star-rating")["class"][1],
        "availability": card.select_one("p.availability").text.strip(),
        "url": urljoin(page_url, link["href"]),
    }


def parse_details(soup) -> dict:
    """Parse extra fields (category, UPC, reviews, stock) from a book's own page."""
    table = {row.th.text: row.td.text for row in soup.select("table.table-striped tr")}
    crumbs = soup.select("ul.breadcrumb li a")
    return {
        "category": crumbs[2].text.strip() if len(crumbs) > 2 else None,
        "upc": table.get("UPC"),
        "num_reviews": table.get("Number of reviews"),
        "availability_detail": table.get("Availability"),
    }


def scrape_books(details: bool = False, delay: float = config.DEFAULT_DELAY,
                 max_pages: int | None = None) -> pd.DataFrame:
    """Walk the paginated catalogue and return the raw (uncleaned) data."""
    session = build_session()
    rows, url, page_no = [], config.BASE_URL, 1

    while url and (max_pages is None or page_no <= max_pages):
        log.info("Scraping page %d: %s", page_no, url)
        soup = get_soup(session, url)
        if soup is None:
            log.error("Giving up on %s", url)
            break

        for card in soup.select("article.product_pod"):
            row = parse_listing(card, url)
            if details:
                time.sleep(delay)
                detail_soup = get_soup(session, row["url"])
                if detail_soup is not None:
                    row.update(parse_details(detail_soup))
            rows.append(row)

        next_link = soup.select_one("li.next a")
        url = urljoin(url, next_link["href"]) if next_link else None
        page_no += 1
        time.sleep(delay)

    return pd.DataFrame(rows)
