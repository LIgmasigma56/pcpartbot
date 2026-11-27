import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from playwright.sync_api import sync_playwright

from classify import classify
from config import SEARCH_TERMS
from notify_discord import send_deal_notification
from sources import elgiganten, netonnet, webhallen
from store import DATA_DIR, load_json, save_json

HISTORY_PATH = os.path.join(DATA_DIR, "price_history.json")
DEALS_PATH = os.path.join(DATA_DIR, "deals.json")
NOTIFICATIONS_PATH = os.path.join(DATA_DIR, "notifications.json")


def collect_listings():
    listings = []

    for terms in SEARCH_TERMS.values():
        for term in terms:
            try:
                listings += webhallen.fetch(term)
            except Exception as e:
                print(f"[webhallen] '{term}' failed: {e}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for terms in SEARCH_TERMS.values():
            for term in terms:
                try:
                    listings += elgiganten.fetch(term, browser)
                except Exception as e:
                    print(f"[elgiganten] '{term}' failed: {e}")
                try:
                    listings += netonnet.fetch(term, browser)
                except Exception as e:
                    print(f"[netonnet] '{term}' failed: {e}")
        browser.close()

    return listings


def run():
    history = load_json(HISTORY_PATH, {})
    notifications = load_json(NOTIFICATIONS_PATH, [])
    now = datetime.now(timezone.utc).isoformat()

    listings = collect_listings()

    # The same product often matches several of our search terms (e.g. a
    # motherboard showing up for both "AM5 moderkort B650" and "...X670").
    # Dedupe by URL before comparing against history, otherwise the second
    # occurrence would see the first occurrence's fresh history entry as
    # "previous" and wrongly think the price just dropped.
    deduped = {}
    for listing in listings:
        deduped.setdefault(listing.url, listing)
    listings = list(deduped.values())

    baseline_history = {k: dict(v) for k, v in history.items()}

    results = {"ram": [], "cpu": [], "motherboard": []}
    new_deals = []

    for listing in listings:
        category = classify(listing.name)
        if not category:
            continue

        key = listing.url
        prev = baseline_history.get(key)
        is_new_low = prev is not None and listing.price < prev["lowest_price"]

        if prev is None:
            history[key] = {"lowest_price": listing.price, "name": listing.name, "first_seen": now}
        elif listing.price < prev["lowest_price"]:
            history[key]["lowest_price"] = listing.price

        entry = {
            "name": listing.name,
            "source": listing.source,
            "url": listing.url,
            "price": listing.price,
            "regular_price": listing.regular_price,
            "on_sale": listing.on_sale,
            "is_new_low": is_new_low,
            "checked_at": now,
        }
        results[category].append(entry)

        # A retailer-flagged sale is worth surfacing immediately, even on the
        # very first run. A "new historical low" needs a prior baseline
        # though, otherwise every product would count as one on day one.
        if listing.on_sale or (prev is not None and is_new_low):
            new_deals.append({**entry, "category": category})

    for cat_listings in results.values():
        cat_listings.sort(key=lambda x: x["price"])

    save_json(HISTORY_PATH, history)
    save_json(DEALS_PATH, {"updated_at": now, "categories": results})

    for deal in new_deals:
        notifications.insert(0, {**deal, "id": f"{deal['url']}|{now}"})
    notifications = notifications[:200]
    save_json(NOTIFICATIONS_PATH, notifications)

    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if webhook_url:
        for deal in new_deals:
            try:
                send_deal_notification(webhook_url, deal)
            except Exception as e:
                print(f"Discord notify failed for {deal['name']}: {e}")

    matched = sum(len(v) for v in results.values())
    print(f"Checked {len(listings)} listings, matched {matched} against your specs, found {len(new_deals)} new deal(s).")


if __name__ == "__main__":
    run()
