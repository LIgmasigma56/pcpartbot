# AM5 Upgrade Deal Tracker

Checks Swedish retailers once a day for deals on the parts you need for an
AM4 → AM5 upgrade: DDR5 32GB RAM, a CPU in the 9800X3D/7900X3D tier (to match
an RX 9070 XT), and a matching AM5 motherboard. Posts new deals to Discord
and shows everything on a small website with a notifications tab.

## How it works

- `scraper/` — a Python script that checks each retailer, classifies results
  against your target specs (`scraper/config.py`), tracks the lowest price
  ever seen per product, and writes the results to `docs/data/*.json`.
- `docs/` — a static website (plain HTML/JS) that reads those JSON files.
  Deployed via GitHub Pages straight from this repo, no build step.
- `.github/workflows/check-deals.yml` — runs the scraper once a day on
  GitHub's free Actions runners, commits the updated data, and (if
  configured) posts new deals to a Discord webhook.

### Retailers covered

| Retailer | Method | Reliability |
|---|---|---|
| Webhallen | Official JSON search API | High |
| Elgiganten | Headless-browser render + structured product data | High |
| NetOnNet | Headless-browser render + text parsing | Good, may need small fixes if they redesign |

**Inet, Komplett, Proshop and Dustin are not included.** All four sit behind
bot-protection (Cloudflare/Akamai "just a moment" challenges) that blocks
even a real headless Chromium from GitHub Actions' shared IPs — this was
tested directly. Getting past that reliably needs paid residential proxies
and/or CAPTCHA-solving services, which doesn't fit a free daily job. If you
later want to add Prisjakt.nu (which aggregates most Swedish retailers), the
same blocker applies there too.

### Deal detection

A product is flagged as a deal (and pushed to Discord) when either:
- the retailer itself marks it as on sale/campaign, or
- its price is lower than the lowest price this tracker has ever seen for it
  (requires at least one prior run as a baseline — the very first run won't
  spam you with every product as a "deal").

## One-time setup

1. **Push this to a GitHub repo** (public repo recommended — GitHub Pages
   and Actions minutes are free for public repos).

2. **Enable GitHub Pages**: repo Settings → Pages → Source: "Deploy from a
   branch" → Branch: `main`, folder: `/docs`. Your site will appear at
   `https://<you>.github.io/<repo>/`.

3. **(Optional) Discord notifications**: in Discord, go to a server →
   channel settings → Integrations → Webhooks → New Webhook → copy the URL.
   Then in your GitHub repo: Settings → Secrets and variables → Actions →
   New repository secret → name it `DISCORD_WEBHOOK_URL`, paste the URL.
   Without this secret the site still updates daily, you just won't get
   Discord pings.

4. **Run it once manually** to populate data instead of waiting for the
   first scheduled run: repo → Actions tab → "Check PC part deals" →
   "Run workflow".

## Customizing what it looks for

Edit `scraper/config.py`:
- `SEARCH_TERMS` — the search queries sent to each retailer.
- `ALLOWED_CPU_MODELS` — CPU models considered a match (defaults to
  9800X3D/7900X3D/9900X3D/9950X3D/7950X3D).
- `MOBO_CHIPSETS` — AM5 chipsets considered a match (B650 through X870/B850
  families).

RAM matching (in `scraper/classify.py`) looks for DDR5 desktop kits totaling
32GB (either a single 32GB stick or a 2x16GB kit), excluding SO-DIMM/laptop
and ECC memory.

## Running locally

```bash
pip install -r requirements.txt
python -m playwright install --with-deps chromium
python scraper/main.py
```

This writes/updates `docs/data/deals.json`, `docs/data/notifications.json`
and `docs/data/price_history.json`. Open `docs/index.html` in a browser (or
run a local static server) to preview the site.
