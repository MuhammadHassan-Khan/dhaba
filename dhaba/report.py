"""Turn all orders into one summary."""
import json
from collections import Counter
from collections.abc import Iterable

from dhaba.models import Order


def build_report(orders: Iterable[Order]) -> dict:
    orders = list(orders)
    by_status = Counter(o.status for o in orders)
    delivered = [o for o in orders if o.status == "delivered"]
    revenue = sum(o.total for o in delivered)
    dish_counts = Counter(o.dish for o in delivered)
    best_seller = dish_counts.most_common(1)[0][0] if dish_counts else None
    return {
        "orders": len(orders),
        "by_status": dict(by_status),
        "revenue": revenue,
        "best_seller": best_seller,
    }


def save_report(report: dict, path: str = "report.json") -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
