"""Transform + validate stages: turn raw scraped strings into analysis-ready data."""

import logging

import pandas as pd

from src import config

log = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["title", "price_gbp", "rating", "availability", "url"]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise types, remove duplicates and invalid rows."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Raw data is missing required columns: {missing}")

    out = df.copy()
    before = len(out)

    out["title"] = out["title"].str.strip()
    out["price_gbp"] = pd.to_numeric(
        out["price_gbp"].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce"
    )
    out["rating"] = out["rating"].map(config.RATING_MAP)
    out["in_stock"] = out["availability"].str.contains("in stock", case=False, na=False)

    if "num_reviews" in out.columns:
        out["num_reviews"] = pd.to_numeric(out["num_reviews"], errors="coerce").astype("Int64")
    if "availability_detail" in out.columns:
        out["stock_qty"] = (
            out["availability_detail"].str.extract(r"\((\d+) available\)")[0].astype("Int64")
        )
        out = out.drop(columns=["availability_detail"])

    out = out.drop_duplicates(subset="url")
    out = out.dropna(subset=["title", "price_gbp", "rating"])
    out = out[out["price_gbp"] > 0].reset_index(drop=True)

    log.info("Cleaning kept %d of %d rows", len(out), before)
    return out


def validate(df: pd.DataFrame) -> None:
    """Fail loudly if the cleaned data breaks basic quality rules."""
    problems = []
    if df.empty:
        problems.append("dataset is empty")
    if df["url"].duplicated().any():
        problems.append("duplicate URLs found")
    if not df["rating"].between(1, 5).all():
        problems.append("rating outside 1-5")
    if (df["price_gbp"] <= 0).any():
        problems.append("non-positive prices")
    if problems:
        raise ValueError("Validation failed: " + "; ".join(problems))
    log.info("Validation passed (%d rows)", len(df))
