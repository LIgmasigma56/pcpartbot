"""NetOnNet also renders search results client-side. Unlike Elgiganten it has
no structured analytics attribute we can rely on, so this parses the visible
Swedish price text instead. If NetOnNet changes their markup/wording this is
the function that will need updating."""

import re
from urllib.parse import quote

from bs4 import BeautifulSoup

from .base import Listing

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

PRICE_RE = re.compile(r"Pris att betala:?\s*([\d\s\xa0]+):-")
ORIG_RE = re.compile(r"Ord(?:inarie)?\.?\s*pris:?\s*([\d\s\xa0]+):-", re.IGNORECASE)


def _to_float(s: str) -> float | None:
    try:
        return float(s.replace(" ", "").replace("\xa0", ""))
    except (ValueError, AttributeError):
        return None


def fetch(query: str, browser) -> list[Listing]:
    page = browser.new_page(user_agent=UA, locale="sv-SE")
    try:
        url = f"https://www.netonnet.se/search?query={quote(query)}"
        page.goto(url, timeout=30000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
    finally:
        page.close()

    soup = BeautifulSoup(html, "lxml")
    listings = []

    for art in soup.select("article"):
        link = art.select_one('a[href*="/art/"]')
        if not link:
            continue
        href = link.get("href")
        name_el = link.select_one("p") or link
        name = re.sub(r"\s+", " ", name_el.get_text(" ", strip=True)).strip()
        if not name or not href:
            continue

        text = art.get_text(" ", strip=True)
        price_m = PRICE_RE.search(text)
        if not price_m:
            continue
        price = _to_float(price_m.group(1))
        if not price:
            continue

        regular = None
        orig_m = ORIG_RE.search(text)
        if orig_m:
            regular = _to_float(orig_m.group(1))

        url_full = href if href.startswith("http") else f"https://www.netonnet.se{href}"

        listings.append(
            Listing(
                source="NetOnNet",
                name=name,
                url=url_full,
                price=price,
                regular_price=regular,
                on_sale=bool(regular and price < regular),
            )
        )

    return listings
