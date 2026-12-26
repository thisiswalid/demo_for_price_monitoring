import csv
import json
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

SITE_NAME = "Demo Tech Store"

PRODUCTS_URL = "https://raw.githubusercontent.com/thisiswalid/demo_for_price_monitoring/main/products.json"


def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        requests.post(url, data={"chat_id": chat_id, "text": message}, timeout=20)
    except requests.exceptions.RequestException as error:
        print("Telegram alert failed:", error)
    time.sleep(1)


def check_prices():
    # The time value stops GitHub from serving a cached old price.
    try:
        response = requests.get(PRODUCTS_URL, params={"t": int(time.time())}, timeout=20)
    except requests.exceptions.RequestException as error:
        print("Could not fetch products:", error)
        return
    print("Status:", response.status_code)
    data = response.json()

    # Save all products to a CSV file (data extraction output).
    with open("products.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "name", "price", "stock"])
        for product in data["products"]:
            writer.writerow([product["id"], product["name"], product["price"], product["stock"]])
    print("Saved products.csv")

    new_prices = {}
    for product in data["products"]:
        new_prices[str(product["id"])] = {
            "title": product["name"],
            "price": product["price"],
            "stock": product["stock"],
        }

    if not os.path.exists("old_prices.json"):
        with open("old_prices.json", "w", encoding="utf-8") as file:
            json.dump(new_prices, file, ensure_ascii=False, indent=2)
        print("Today's prices saved to old_prices.json.")
        print("Run again later to see price changes.")
        return

    with open("old_prices.json", "r", encoding="utf-8") as file:
        old_prices = json.load(file)

    changed = 0
    for product_id, product in new_prices.items():
        if product_id not in old_prices:
            print("New product:", product["title"], product["price"])
            changed += 1
        elif old_prices[product_id]["price"] != product["price"]:
            old_price = old_prices[product_id]["price"]
            print("Price changed:", product["title"], old_price, "->", product["price"])
            message = (
                f"Price changed on {SITE_NAME}\n"
                f"Product: {product['title']}\n"
                f"Old price: ${old_price}\n"
                f"New price: ${product['price']}"
            )
            send_telegram(message)
            changed += 1
        elif old_prices[product_id].get("stock") != product["stock"]:
            print("Stock changed:", product["title"], old_prices[product_id].get("stock"), "->", product["stock"])
            changed += 1

    if changed == 0:
        print("No price changes found.")

    with open("old_prices.json", "w", encoding="utf-8") as file:
        json.dump(new_prices, file, ensure_ascii=False, indent=2)


while True:
    check_prices()
    print("Waiting for next check...")
    time.sleep(10)