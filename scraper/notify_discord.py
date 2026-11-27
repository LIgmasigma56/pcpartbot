import requests

CATEGORY_LABELS = {"ram": "RAM", "cpu": "CPU", "motherboard": "Moderkort"}


def send_deal_notification(webhook_url: str, deal: dict) -> None:
    label = "\U0001f7e2 Nytt lägsta pris" if deal.get("is_new_low") else "\U0001f3f7️ Rea"

    price = deal["price"]
    regular = deal.get("regular_price")
    desc = f"**{price:,.0f} kr**".replace(",", " ")
    if regular and regular > price:
        desc += f"  ~~{regular:,.0f} kr~~".replace(",", " ")

    embed = {
        "title": deal["name"][:256],
        "url": deal["url"],
        "description": desc,
        "footer": {"text": f"{deal['source']} · {CATEGORY_LABELS.get(deal['category'], deal['category'])}"},
        "color": 0x57F287,
    }

    resp = requests.post(webhook_url, json={"content": label, "embeds": [embed]}, timeout=15)
    resp.raise_for_status()
