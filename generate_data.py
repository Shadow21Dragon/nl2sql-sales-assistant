"""Creates sales.db: a SYNTHETIC D2C beauty-brand dataset (customers, products, orders, order_items)."""
import random
import sqlite3
from datetime import date, timedelta

random.seed(42)
con = sqlite3.connect("sales.db")
cur = con.cursor()
cur.executescript("""
DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;    DROP TABLE IF EXISTS customers;
CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, name TEXT, city TEXT, signup_date TEXT, channel TEXT);
CREATE TABLE products(product_id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, cost REAL);
CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, status TEXT);
CREATE TABLE order_items(order_id INTEGER, product_id INTEGER, quantity INTEGER, discount REAL);
""")
cities = ["Delhi", "Mumbai", "Bengaluru", "Chandigarh", "Pune", "Hyderabad", "Kolkata"]
channels = ["Instagram", "Google Ads", "Organic", "Referral", "Marketplace"]
cats = {"Skincare": (299, 899), "Haircare": (249, 749), "Wellness": (349, 999)}
start = date(2024, 1, 1)

for i in range(1, 501):
    cur.execute("INSERT INTO customers VALUES(?,?,?,?,?)",
        (i, f"Customer {i}", random.choice(cities), str(start + timedelta(days=random.randint(0, 600))), random.choice(channels)))
pid = 1
for cat, (lo, hi) in cats.items():
    for k in range(1, 13):
        price = round(random.uniform(lo, hi), 0)
        cur.execute("INSERT INTO products VALUES(?,?,?,?,?)", (pid, f"{cat} Product {k}", cat, price, round(price * random.uniform(0.3, 0.5), 0)))
        pid += 1
oid = 1
for _ in range(4000):
    d = start + timedelta(days=random.randint(0, 700))
    cur.execute("INSERT INTO orders VALUES(?,?,?,?)",
        (oid, random.randint(1, 500), str(d), random.choices(["delivered", "returned", "cancelled"], [85, 8, 7])[0]))
    for p in random.sample(range(1, pid), random.randint(1, 3)):
        cur.execute("INSERT INTO order_items VALUES(?,?,?,?)", (oid, p, random.randint(1, 3), random.choice([0, 0, 0.1, 0.2])))
    oid += 1
con.commit()
print("sales.db created")
