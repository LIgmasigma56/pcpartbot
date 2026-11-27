"""Elgiganten's search results are rendered client-side (no data in the raw
HTML), so this needs a headless browser. Product cards carry a structured
`data-item` analytics attribute with id/name/price/discount, which is far
more reliable to parse than the visible text."""

from urllib.parse import quote, parse_qs

from bs4 import BeautifulSoup

from .base import Listing

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def fetch(query: str, browser) -> list[Listing]:
    page = browser.new_page(user_agent=UA, locale="sv-SE")
    try:
        url = f"https://www.elgiganten.se/search?q={quote(query)}"
        page.goto(url, timeout=30000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
    finally:
        page.close()

    soup = BeautifulSoup(html, "lxml")
    listings = []
    seen_ids = set()

    for a in soup.select('a[data-type="product"][data-item]'):
        fields = parse_qs(a.get("data-item", ""))
        item_id = (fields.get("item_id") or [None])[0]
        name = (fields.get("item_name") or [""])[0]
        price_str = (fields.get("price") or [None])[0]
        discount_str = (fields.get("discount") or ["0"])[0]
        in_stock = (fields.get("in_stock") or ["true"])[0] == "true"
        href = a.get("href")

        if not item_id or item_id in seen_ids or not (name and price_str and href):
            continue
        seen_ids.add(item_id)

        try:
            price = float(price_str)
            discount = float(discount_str or 0)
        except ValueError:
            continue

        regular = price + discount if discount > 0 else None

        listings.append(
            Listing(
                source="Elgiganten",
                name=name,
                url=f"https://www.elgiganten.se{href}",
                price=price,
                regular_price=regular,
                on_sale=discount > 0,
                in_stock=in_stock,
            )
        )

    return listings
