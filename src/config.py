"""Central configuration for the scraping pipeline."""

from pathlib import Path

BASE_URL = "https://books.toscrape.com/"
USER_AGENT = "Mozilla/5.0 (compatible; book-price-scraper/1.0; learning project)"

REQUEST_TIMEOUT = 15      # seconds
MAX_RETRIES = 3
DEFAULT_DELAY = 1.0       # seconds between requests (be polite)

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT_DIR / "data" / "raw" / "books_raw.csv"
PROCESSED_PATH = ROOT_DIR / "data" / "processed" / "books_clean.csv"

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
