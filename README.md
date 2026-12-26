# Demo Tech Store — Price Monitor Demo

A small demo store with live product prices in `products.json`, plus a Python
monitor that checks prices every minute and sends a Telegram alert when a
price changes. Built to demonstrate price/stock monitoring with instant alerts.

## Files
- `index.html` — the store page, loads prices from `products.json`
- `products.json` — product data (the "API" the monitor reads)
- `price_monitor.py` — checks prices, compares with the last saved prices,
  sends a Telegram alert on change

## Run the monitor
1. Create a `.env` file with `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`
   (never commit this file — it is in `.gitignore`).
2. Set `PRODUCTS_URL` in `price_monitor.py` to the live `products.json` link.
3. Run: `python price_monitor.py`

First run saves today's prices. Later runs alert on any change.
