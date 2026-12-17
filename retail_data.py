"""Practice dataset of the Data internship, Level 2 (CareerByteCode). Works offline, needs only pandas (already in Google
Colab; on a laptop: pip install -r requirements.txt). SQLite comes with Python.
Every set (1-20) is one practice shop chain with a full year of sales (Jan to Dec 2025) in 4 tables, like a real company
export: stores, customers, orders and order lines. It has the problems real exports have: a few orders of a store that is
not in the store list, the same order sent twice, and lines with a price of 0. Nothing here is about a real person."""
import datetime as _dt
import random

CHAINS = ["Anna Stores", "Kaveri Mart", "Sri Ram Retail", "Lotus Bazaar", "Nila Shoppe", "Green Basket", "Vision Mart",
          "Star Retail", "Ganga Stores", "Pearl Mart", "Orbit Bazaar", "Sunrise Retail", "Bright Mart", "Royal Stores",
          "Coral Bazaar", "Summit Retail", "Lakeview Mart", "Maple Stores", "Horizon Bazaar", "Unity Retail"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
AREAS = ["Central", "North", "South", "East", "West", "Highway"]
PRODUCTS = {   # category: [(product, price in rupees)]
    "Grocery": [("rice 5 kg", 420), ("dal 1 kg", 140), ("oil 1 l", 180), ("atta 5 kg", 260), ("sugar 1 kg", 48)],
    "Snacks": [("chips", 30), ("biscuits", 25), ("namkeen", 60), ("chocolate", 50), ("cold drink", 40)],
    "Home": [("detergent", 210), ("dish soap", 90), ("floor cleaner", 160), ("tissue pack", 120), ("bulb", 99)],
    "Personal": [("shampoo", 180), ("soap pack", 120), ("toothpaste", 95), ("face wash", 150), ("hair oil", 130)],
    "Fresh": [("milk 1 l", 60), ("curd", 40), ("bread", 45), ("eggs 6", 48), ("paneer", 90)],
}
FESTIVAL = {1: 1.0, 2: 0.95, 3: 1.0, 4: 1.05, 5: 1.0, 6: 0.95, 7: 0.95, 8: 1.05, 9: 1.1, 10: 1.45, 11: 1.3, 12: 1.15}


def shop(s):
    """The practice shop chain of set s (the name 'shop' keeps every internship's helper the same)."""
    s = max(1, min(20, int(s))); r = random.Random(6100 + s)
    return {"set": s, "biz": CHAINS[s - 1], "city": CITIES[s - 1], "kind": "shop chain with a year of sales",
            "stores": 4 + s % 3, "customers": 900 + 10 * s, "coupon_off": r.choice([10, 15, 20])}


def _tables(s):
    s = max(1, min(20, int(s))); A = shop(s); r = random.Random(8800 + 53 * s)
    stores = [{"store_id": f"S{i}", "area": AREAS[i - 1], "opened": f"20{14 + (i * s) % 9}"} for i in range(1, A["stores"] + 1)]
    pull = [r.uniform(0.6, 1.6) for _ in stores]
    customers, orders, lines = [], [], []
    loyal = {}
    for c in range(1, A["customers"] + 1):
        first = r.randint(1, 12)
        customers.append({"customer_id": f"C{c:04d}", "joined": f"2025-{first:02d}-{r.randint(1, 28):02d}",
                          "home_store": r.choices([x["store_id"] for x in stores], weights=pull)[0]})
        loyal[c] = r.random()
    oid = 0
    cats = list(PRODUCTS)
    for c in range(1, A["customers"] + 1):
        cu = customers[c - 1]; m0 = int(cu["joined"][5:7]); d0 = int(cu["joined"][8:10])
        for m in range(m0, 13):
            visits = 1 if m == m0 else (r.random() < 0.25 + 0.6 * loyal[c]) * (1 + (r.random() < loyal[c] * FESTIVAL[m] - 0.5))
            for _ in range(int(visits)):
                day = d0 if m == m0 else r.randint(1, 28)
                oid += 1
                st = cu["home_store"] if r.random() < 0.85 else r.choice(stores)["store_id"]
                coupon = int(r.random() < 0.18)
                orders.append({"order_id": f"O{oid:05d}", "date": _dt.date(2025, m, day).isoformat(), "customer_id": cu["customer_id"],
                               "store_id": st, "coupon": coupon, "returned": 0})
                k = 1 + int(r.random() < 0.6) + int(r.random() < 0.3)
                pick = r.sample(cats, k)
                if "Snacks" in pick and r.random() < 0.6 and "Fresh" not in pick:
                    pick.append("Fresh")
                for cat in pick:
                    name, price = r.choice(PRODUCTS[cat])
                    q = 1 + int(r.random() < 0.3) + int(r.random() < 0.1)
                    if r.random() < 0.004:
                        q = r.randint(40, 80)         # a bulk order (a caterer or a small shop)
                    lines.append({"order_id": f"O{oid:05d}", "category": cat, "product": name, "qty": q,
                                  "price": int(round(price * (1 - (A["coupon_off"] / 100 if coupon else 0))))})
                if r.random() < 0.03:
                    orders[-1]["returned"] = 1
    for k in r.sample(range(len(orders)), 5):          # a store that is not in the store list
        orders[k]["store_id"] = "S9"
    for k in r.sample(range(len(lines)), 6):           # a price of 0 (a free sample typed as a sale)
        lines[k]["price"] = 0
    for k in r.sample(range(len(orders)), 8):          # the same order sent twice
        orders.append(dict(orders[k]))
    orders.sort(key=lambda o: (o["date"], o["order_id"]))
    return {"stores": stores, "customers": customers, "orders": orders, "lines": lines}


def tables(s):
    """{'stores': [...], 'customers': [...], 'orders': [...], 'lines': [...]} of set s (lists of dicts)."""
    return _tables(s)


def ensure(s, root="."):
    """Writes data/stores.csv, customers.csv, orders.csv and lines.csv of set s when they are missing. Returns the folder."""
    import csv, os
    folder = os.path.join(root, "data")
    os.makedirs(folder, exist_ok=True)
    if all(os.path.exists(os.path.join(folder, n + ".csv")) for n in ("stores", "customers", "orders", "lines")):
        return folder
    for name, rows in _tables(s).items():
        with open(os.path.join(folder, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader(); w.writerows(rows)
    return folder
