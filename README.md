# Book Price Scraper

A small, production-style web scraping pipeline that collects book listings from [books.toscrape.com](https://books.toscrape.com) (a sandbox site built for scraping practice), cleans them, validates them, and saves an analysis-ready CSV dataset.

This is **Project 1** of my data analytics portfolio. The dataset it produces is reused in the follow-up projects (EDA, data visualization).

## Features

- Crawls the full paginated catalogue (50 pages, about 1,000 books)
- Optional deep scrape of each book page for category, UPC, review count and stock quantity
- Retry with backoff, request timeouts and polite delays between requests
- Separate raw and processed outputs, so the original scrape is never overwritten
- Data cleaning (type conversion, deduplication, invalid-row removal) and validation checks
- Command-line interface and offline unit tests

## Pipeline

```mermaid
flowchart LR
    A[Extract<br/>requests + BeautifulSoup] --> B[Save raw CSV<br/>data/raw]
    B --> C[Transform<br/>clean types, dedupe]
    C --> D[Validate<br/>quality rules]
    D --> E[Load<br/>data/processed]
```

| Stage | Module | What it does |
|---|---|---|
| Extract | `src/scraper.py` | Downloads pages, follows pagination, parses HTML |
| Transform | `src/cleaner.py` | Converts prices to numbers, ratings to 1-5, builds `in_stock` and `stock_qty`, drops duplicates |
| Validate | `src/cleaner.py` | Fails if data is empty, has duplicate URLs, ratings outside 1-5 or non-positive prices |
| Orchestrate | `src/pipeline.py` | Runs the stages in order and writes outputs |

## Project structure

```
book-price-scraper/
├── main.py                # CLI entry point
├── src/
│   ├── config.py          # URLs, delays, paths
│   ├── scraper.py         # extract
│   ├── cleaner.py         # transform + validate
│   └── pipeline.py        # orchestration
├── tests/
│   └── test_pipeline.py   # offline unit tests
├── data/
│   ├── raw/               # untouched scrape output
│   └── processed/         # cleaned dataset
├── requirements.txt
└── README.md
```

## Getting started

Requires Python 3.10+.

```bash
git clone https://github.com/mhamzafaisal/book-price-scraper.git
cd book-price-scraper

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py                  # fast run: listing pages only
python main.py --details        # adds category, UPC, review count, stock quantity (slower)
python main.py --max-pages 3    # quick test run
python main.py --delay 0.5      # change the pause between requests (seconds)
```

Run the tests (no internet needed):

```bash
pytest
```

## Output

`data/processed/books_clean.csv`

| Column | Type | Description |
|---|---|---|
| `title` | text | Book title |
| `price_gbp` | float | Price in British pounds |
| `rating` | int | Star rating, 1 to 5 |
| `availability` | text | Availability text from the listing |
| `in_stock` | bool | Derived from availability |
| `url` | text | Link to the book page |
| `category` | text | Genre (only with `--details`) |
| `upc` | text | Product code (only with `--details`) |
| `num_reviews` | int | Number of reviews (only with `--details`) |
| `stock_qty` | int | Units available (only with `--details`) |

## Responsible scraping

- Targets a site that exists specifically for scraping practice
- Sends a descriptive User-Agent and waits between requests
- If you adapt this to a real website, check its `robots.txt` and terms of service first

## Tech stack

Python, requests, BeautifulSoup4, pandas, pytest

## Next steps

- Project 2: exploratory data analysis on this dataset
- Project 3: visualizations and dashboard
- Project 4: sentiment analysis on text data

## License

MIT
