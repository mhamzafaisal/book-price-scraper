"""Orchestrates the pipeline: extract -> save raw -> transform -> validate -> save processed."""

import logging

import pandas as pd

from src import config
from src.cleaner import clean, validate
from src.scraper import scrape_books

log = logging.getLogger(__name__)


def run(details: bool = False, delay: float = config.DEFAULT_DELAY,
        max_pages: int | None = None) -> pd.DataFrame:
    # 1. Extract
    raw = scrape_books(details=details, delay=delay, max_pages=max_pages)
    if raw.empty:
        raise RuntimeError("Scraper returned no data. Check your connection or the site's structure.")

    # 2. Save raw snapshot (never overwrite with cleaned data)
    config.RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(config.RAW_PATH, index=False, encoding="utf-8")
    log.info("Saved raw data -> %s (%d rows)", config.RAW_PATH, len(raw))

    # 3. Transform + 4. Validate
    cleaned = clean(raw)
    validate(cleaned)

    # 5. Load
    config.PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(config.PROCESSED_PATH, index=False, encoding="utf-8")
    log.info("Saved clean data -> %s (%d rows)", config.PROCESSED_PATH, len(cleaned))

    return cleaned
