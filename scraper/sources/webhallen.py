"""Webhallen has a real JSON search API used by their own frontend, so this
talks to it directly instead of rendering pages. Much more reliable than
scraping HTML."""

from urllib.parse import quote

import requests

from .base import Listing

BASE = "https://www.webhallen.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PCDealTracker/1.0)"}


def fetch(query: str, max_pages: int = 2) -> list[Listing]:
    listings = []
    seen_ids = set()
    for page in range(max_pages):
        url = f"{BASE}/api/productdiscovery/search/{quote(query)}?page={page}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=20)
            resp.raise_for_status()
            data = resp.json()
        except Exception:
            break

        products = data.get("products", [])
        if not products:
            break

        for p in products:
            pid = p.get("id")
            if pid is None or pid in seen_ids:
                continue
            seen_ids.add(pid)

            name = p.get("name") or p.get("mainTitle") or ""
            price_obj = p.get("price") or {}
            regular_obj = p.get("regularPrice") or {}

            try:
                price = float(price_obj.get("price") or 0)
            except (TypeError, ValueError):
                continue
            if price <= 0:
                continue

            try:
                regular = float(regular_obj.get("price") or 0) or None
            except (TypeError, ValueError):
                regular = None

            on_sale = price_obj.get("type") == "campaign" and bool(regular) and price < regular

            listings.append(
                Listing(
                    source="Webhallen",
                    name=name,
                    url=f"{BASE}/se/product/{pid}",
                    price=price,
                    regular_price=regular,
                    on_sale=on_sale,
                )
            )

        if len(products) < 20:
            break

    return listings
