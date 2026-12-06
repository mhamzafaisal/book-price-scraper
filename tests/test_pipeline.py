"""Offline tests: no internet needed. Run with `pytest` (or `python -m tests.test_pipeline`)."""

import pandas as pd
from bs4 import BeautifulSoup

from src.cleaner import clean, validate
from src.scraper import parse_details, parse_listing

LISTING_HTML = """
<article class="product_pod">
  <p class="star-rating Three"></p>
  <h3><a href="catalogue/a-light_1000/index.html" title="A Light in the Attic">A Light in the ...</a></h3>
  <div class="product_price">
    <p class="price_color">£51.77</p>
    <p class="instock availability"> In stock </p>
  </div>
</article>
"""

DETAIL_HTML = """
<ul class="breadcrumb">
  <li><a href="/">Home</a></li><li><a href="/books">Books</a></li><li><a href="/poetry">Poetry</a></li>
</ul>
<table class="table table-striped">
  <tr><th>UPC</th><td>abc123</td></tr>
  <tr><th>Availability</th><td>In stock (22 available)</td></tr>
  <tr><th>Number of reviews</th><td>4</td></tr>
</table>
"""


def test_parse_listing():
    card = BeautifulSoup(LISTING_HTML, "html.parser").select_one("article")
    row = parse_listing(card, "https://books.toscrape.com/")
    assert row["title"] == "A Light in the Attic"
    assert row["rating"] == "Three"
    assert row["url"] == "https://books.toscrape.com/catalogue/a-light_1000/index.html"


def test_parse_details():
    d = parse_details(BeautifulSoup(DETAIL_HTML, "html.parser"))
    assert d["category"] == "Poetry"
    assert d["upc"] == "abc123"


def test_clean_and_validate():
    card = BeautifulSoup(LISTING_HTML, "html.parser").select_one("article")
    row = parse_listing(card, "https://books.toscrape.com/")
    row.update(parse_details(BeautifulSoup(DETAIL_HTML, "html.parser")))
    raw = pd.DataFrame([row, row])  # duplicate on purpose

    out = clean(raw)
    validate(out)

    assert len(out) == 1
    assert out.loc[0, "price_gbp"] == 51.77
    assert out.loc[0, "rating"] == 3
    assert bool(out.loc[0, "in_stock"]) is True
    assert out.loc[0, "stock_qty"] == 22


if __name__ == "__main__":
    test_parse_listing(); test_parse_details(); test_clean_and_validate()
    print("All tests passed")
