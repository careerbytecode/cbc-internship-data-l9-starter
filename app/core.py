"""The core of the restock planner: what each store sold per category and month, learned from the year of sales of your
shop chain (your Level 2 cleaning, in plain Python, so it runs on any free host). No web code here."""
import math
import random
from collections import Counter

import retail_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the shop chain the planner learns from
TITLE = "Restock planner"
STORES = [f"S{i}" for i in range(1, DD.shop(SET)["stores"] + 1)]
FIELDS = {"store": {"type": "choice", "choices": STORES}, "category": {"type": "choice", "choices": list(DD.PRODUCTS)},
          "month": {"type": "int", "min": 1, "max": 12}, "stock": {"type": "int", "min": 0, "max": 2000},
          "lead_days": {"type": "int", "min": 1, "max": 14}}
_M = {}            # what was learned, made once per run


def model():
    """Clean once: drop repeated orders, orders of a store not in the list and one-off bulk lines (40+), then add up
    the units per store, category and month. Orders in the export fall on days 1 to 28, so units / 28 = a day."""
    if _M:
        return _M
    T = DD.tables(SET); known = {s["store_id"] for s in T["stores"]}; seen, orders = set(), {}
    for o in T["orders"]:
        if o["order_id"] in seen:
            _M["repeats"] = _M.get("repeats", 0) + 1; continue
        seen.add(o["order_id"])
        if o["store_id"] not in known:
            _M["unknown"] = _M.get("unknown", 0) + 1; continue
        orders[o["order_id"]] = o
    units = Counter(); bulk = 0
    for l in T["lines"]:
        o = orders.get(l["order_id"])
        if o is None:
            continue
        if l["qty"] >= 40:
            bulk += 1; continue
        units[(o["store_id"], l["category"], int(o["date"][5:7]))] += l["qty"]
    _M.update(orders=len(orders), bulk=bulk, daily={k: v / 28 for k, v in units.items()})
    return _M


def predict(x):
    """x = store, category, month, stock and lead_days. Returns label, score (days of stock, max 100) and the why."""
    daily = model()["daily"].get((x["store"], x["category"], x["month"]), 0.0)
    cover = x["stock"] / max(daily, 0.1)
    order = max(0, math.ceil(daily * (x["lead_days"] + 14)) - x["stock"])
    label = "reorder now" if cover < x["lead_days"] else "reorder soon" if cover < x["lead_days"] + 7 else "enough stock"
    why = [f"sells about {daily:.1f} a day in month {x['month']}", f"{cover:.0f} days of stock, {x['lead_days']} days to restock"]
    if label != "enough stock":
        why.append(f"order about {order} for 2 weeks after the delivery")
    return {"label": label, "score": int(min(100, cover)), "why": why}


def sample(s, k):
    """A real-looking input for set s: store, category and month of the chain, a stock count and a delivery time."""
    r = random.Random(4400 + 31 * s + k)
    return {"store": r.choice(STORES), "category": r.choice(list(DD.PRODUCTS)), "month": r.randint(1, 12),
            "stock": r.randint(0, 40), "lead_days": r.randint(2, 10)}


CASES = [   # 8 cases a senior store manager checked: an empty shelf is always "reorder now", a full store room is not
    ({"store": "S1", "category": "Fresh", "month": 12, "stock": 0, "lead_days": 2}, "reorder now"),
    ({"store": "S2", "category": "Grocery", "month": 10, "stock": 0, "lead_days": 5}, "reorder now"),
    ({"store": "S3", "category": "Snacks", "month": 11, "stock": 1, "lead_days": 7}, "reorder now"),
    ({"store": "S4", "category": "Home", "month": 9, "stock": 0, "lead_days": 3}, "reorder now"),
    ({"store": "S1", "category": "Personal", "month": 6, "stock": 2000, "lead_days": 3}, "enough stock"),
    ({"store": "S2", "category": "Fresh", "month": 12, "stock": 1800, "lead_days": 2}, "enough stock"),
    ({"store": "S3", "category": "Grocery", "month": 3, "stock": 1500, "lead_days": 10}, "enough stock"),
    ({"store": "S4", "category": "Snacks", "month": 1, "stock": 2000, "lead_days": 14}, "enough stock"),
]
