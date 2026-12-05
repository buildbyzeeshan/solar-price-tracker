import json
import time

import requests
from bs4 import BeautifulSoup

URL = "https://standardstores.pk/collections/solar-products"
HEADERS = {"User-Agent": "Mozilla/5.0"}
MAX_RETRIES = 3
DELAY = 5


def clean_price(text):
    if not text:
        return None
    cleaned = text.replace("Rs.", "").replace(",", "").strip()
    if cleaned == "":
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def get_html():
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(URL, headers=HEADERS, timeout=10)
            if response.status_code == 200:
                print("Live page loaded")
                return response.text
            if response.status_code == 404:
                print("Page not found (404). The store may have changed this URL.")
                break
            print(f"Attempt {attempt}: status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt}: request error - {e}")

        if attempt < MAX_RETRIES:
            time.sleep(DELAY)

    print("Live page failed, trying saved page.html")
    try:
        with open("page.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print("page.html not found. No data available.")
        return None


html = get_html()

if html is None:
    print("Stopping. products.json was not changed.")
    raise SystemExit

soup = BeautifulSoup(html, "html.parser")
cards = soup.select("div.productitem")
print("Total cards:", len(cards))

products = []

for card in cards:
    title_tag = card.select_one("h2.productitem--title a")
    sale_tag = card.select_one("div.price__current span.money")
    old_tag = card.select_one("span.price__compare-at--single")

    if title_tag is None or sale_tag is None:
        continue

    sale_price = clean_price(sale_tag.get_text(strip=True))
    old_price = clean_price(old_tag.get_text(strip=True)) if old_tag else None

    if old_price and sale_price:
        discount = round((old_price - sale_price) / old_price * 100, 1)
    else:
        discount = 0

    product = {
        "title": title_tag.get_text(strip=True),
        "sale_price": sale_price,
        "old_price": old_price,
        "discount_percent": discount,
    }
    products.append(product)

print("Products scraped:", len(products))

if len(products) == 0:
    print("No products found. products.json was not changed.")
    raise SystemExit

for product in products:
    print(product["title"], "|", product["sale_price"], "|", product["discount_percent"], "%")

with open("products.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=4, ensure_ascii=False)

print("Saved to products.json")