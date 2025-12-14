"""
Generate synthetic dataset CSVs:
- books.csv: book_id, title, publisher, published_date, page_count, average_rating, ratings_count, language, list_price, buyable, search_category
- orders.csv: order_id, order_date, customer_id, book_id, quantity, unit_price, currency, discount_pct
- customers.csv: customer_id, country, signup_date, marketing_channel
- returns.csv: return_id, order_id, book_id, return_date, reason

Usage:
    python "scripts/generate_dataset.py"

Options at top of file allow adjusting number of rows.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT_DIR = Path('.')
NUM_BOOKS = 200
NUM_CUSTOMERS = 150
NUM_ORDERS = 1200
MAX_RETURNS = 80

publishers = [
    "HarperCollins", "Penguin Random House", "Simon & Schuster", "Hachette", "Macmillan",
    "O'Reilly Media", "Packt", "No Starch Press", "Springer", "Wiley"
]
languages = ["en", "es", "fr", "de", "it", "pt", "zh", "ja"]
search_categories = [
    "Fiction", "Non-Fiction", "Self-Help", "Technology", "Data Science", "History", "Biography", "Children"
]
countries = ["US", "GB", "CA", "AU", "DE", "FR", "ES", "IT"]
marketing_channels = ["Email", "Social", "Ads", "Organic", "Affiliate"]
reasons = ["Damaged", "Not as described", "Changed mind", "Late delivery", "Wrong item"]
currencies = ["USD", "EUR", "GBP"]

adjectives = ["Hidden", "Lost", "Modern", "Ancient", "Practical", "Essential", "Quick", "Deep"]
nouns = ["Guide", "Secrets", "Principles", "Handbook", "Journey", "Stories", "Techniques"]

def rand_date(start_year=2000, end_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    return (start + timedelta(days=random.randint(0, delta.days))).date().isoformat()


def make_books(n):
    books = []
    for i in range(1, n+1):
        book_id = f"B{i:05d}"
        title = f"{random.choice(adjectives)} {random.choice(nouns)} {i}"
        publisher = random.choice(publishers)
        published_date = rand_date(1990, 2024)
        page_count = random.randint(50, 900)
        average_rating = round(random.uniform(1.0, 5.0), 2)
        ratings_count = random.randint(0, 10000)
        language = random.choice(languages)
        list_price = round(random.uniform(5.0, 120.0), 2)
        buyable = random.choice(["yes", "no"]) if random.random() < 0.05 else "yes"
        search_category = random.choice(search_categories)
        books.append({
            "book_id": book_id,
            "title": title,
            "publisher": publisher,
            "published_date": published_date,
            "page_count": page_count,
            "average_rating": average_rating,
            "ratings_count": ratings_count,
            "language": language,
            "list_price": list_price,
            "buyable": buyable,
            "search_category": search_category,
        })
    return books


def make_customers(n):
    customers = []
    for i in range(1, n+1):
        customer_id = f"C{i:06d}"
        country = random.choice(countries)
        signup_date = rand_date(2015, 2025)
        marketing_channel = random.choice(marketing_channels)
        customers.append({
            "customer_id": customer_id,
            "country": country,
            "signup_date": signup_date,
            "marketing_channel": marketing_channel,
        })
    return customers


def make_orders(num_orders, customers, books):
    orders = []
    for i in range(1, num_orders+1):
        order_id = f"O{i:07d}"
        order_date = rand_date(2019, 2025)
        customer = random.choice(customers)
        book = random.choice(books)
        quantity = random.randint(1, 5)
        base = book["list_price"]
        unit_price = round(max(0.5, random.uniform(0.85, 1.15) * base), 2)
        currency = random.choice(currencies)
        discount_pct = random.choice([0, 5, 10, 15, 20, 25]) if random.random() < 0.3 else 0
        orders.append({
            "order_id": order_id,
            "order_date": order_date,
            "customer_id": customer["customer_id"],
            "book_id": book["book_id"],
            "quantity": quantity,
            "unit_price": unit_price,
            "currency": currency,
            "discount_pct": discount_pct,
        })
    return orders


def make_returns(orders, max_returns):
    num_returns = min(max_returns, int(len(orders) * 0.06) + random.randint(0, 5))
    returns = []
    sampled = random.sample(orders, k=num_returns) if num_returns > 0 else []
    for i, ordrow in enumerate(sampled, start=1):
        return_id = f"R{i:06d}"
        order_id = ordrow["order_id"]
        book_id = ordrow["book_id"]
        order_dt = datetime.fromisoformat(ordrow["order_date"]) if isinstance(ordrow["order_date"], str) else ordrow["order_date"]
        rdate = (order_dt + timedelta(days=random.randint(1, 40))).date().isoformat()
        reason = random.choice(reasons)
        returns.append({
            "return_id": return_id,
            "order_id": order_id,
            "book_id": book_id,
            "return_date": rdate,
            "reason": reason,
        })
    return returns


def write_csv(path, rows, fieldnames):
    path = OUT_DIR / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {path}")


def main():
    books = make_books(NUM_BOOKS)
    customers = make_customers(NUM_CUSTOMERS)
    orders = make_orders(NUM_ORDERS, customers, books)
    returns = make_returns(orders, MAX_RETURNS)

    write_csv("books.csv", books, [
        "book_id", "title", "publisher", "published_date", "page_count", "average_rating", "ratings_count", "language", "list_price", "buyable", "search_category"
    ])

    write_csv("customers.csv", customers, [
        "customer_id", "country", "signup_date", "marketing_channel"
    ])

    write_csv("orders.csv", orders, [
        "order_id", "order_date", "customer_id", "book_id", "quantity", "unit_price", "currency", "discount_pct"
    ])

    write_csv("returns.csv", returns, [
        "return_id", "order_id", "book_id", "return_date", "reason"
    ])

    print("Done. Modify top constants to change sizes or OUT_DIR to write elsewhere.")

if __name__ == "__main__":
    main()
