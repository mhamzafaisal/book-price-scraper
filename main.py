"""Command-line entry point.

Examples:
    python main.py                      # quick run, listing pages only
    python main.py --details            # also visit each book page (category, UPC, stock)
    python main.py --max-pages 3        # test run on 3 pages
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse
import logging

from src import config
from src.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Book price scraping pipeline")
    parser.add_argument("--details", action="store_true",
                        help="visit each book page for category, UPC, reviews, stock (slower)")
    parser.add_argument("--delay", type=float, default=config.DEFAULT_DELAY,
                        help="seconds to wait between requests (default: %(default)s)")
    parser.add_argument("--max-pages", type=int, default=None,
                        help="limit number of listing pages (useful for testing)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    df = run(details=args.details, delay=args.delay, max_pages=args.max_pages)

    print("\nPreview:")
    print(df.head())
    print("\nSummary:")
    print(df.describe(include="all").T)


if __name__ == "__main__":
    main()
