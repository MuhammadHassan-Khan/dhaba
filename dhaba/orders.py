"""Read the menu, place orders and change their status."""
import logging
from collections.abc import Iterator

from dhaba.database import connect
from dhaba.errors import BadOrder
from dhaba.models import Dish, Order, User

logger = logging.getLogger(__name__)


def get_menu() -> dict[str, Dish]:
    with connect() as db:
        rows = db.execute("SELECT * FROM menu").fetchall()
    return {
        row["name"]: Dish(row["name"], row["price"], row["cook_seconds"])
        for row in rows
    }


def place_order(user: User, dish_name: str, quantity: int = 1) -> Order:
    menu = get_menu()
    if dish_name not in menu:
        raise BadOrder(f"We do not sell {dish_name}")
    if not 1 <= quantity <= 20:
        raise BadOrder("Quantity must be from 1 to 20")
    total = menu[dish_name].price * quantity
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO orders (user_id, dish, quantity, total)"
            " VALUES (?, ?, ?, ?)",
            (user.id, dish_name, quantity, total),
        )
        new_id = cursor.lastrowid
    order = Order(new_id, user.id, dish_name, quantity, total)
    logger.info(
        "Order %d placed by %s: %d x %s = Rs %d",
        new_id, user.username, quantity, dish_name, total,
    )
    return order


def orders_of(user: User) -> list[Order]:
    """Only this user's orders. Never show someone else's."""
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY id",
            (user.id,),
        ).fetchall()
    return [
        Order(r["id"], r["user_id"], r["dish"], r["quantity"], r["total"], r["status"])
        for r in rows
    ]


def orders_with_status(status: str) -> list[Order]:
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM orders WHERE status = ? ORDER BY id",
            (status,),
        ).fetchall()
    return [
        Order(r["id"], r["user_id"], r["dish"], r["quantity"], r["total"], r["status"])
        for r in rows
    ]


def set_status(order: Order, status: str) -> None:
    order.status = status
    with connect() as db:
        db.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (status, order.id),
        )
    logger.info("Order %d -> %s", order.id, status)


def all_orders() -> Iterator[Order]:
    """Give one order at a time, so a big table does not fill the memory."""
    with connect() as db:
        rows = db.execute("SELECT * FROM orders ORDER BY id").fetchall()
        for row in rows:
            yield Order(
                row["id"], row["user_id"], row["dish"],
                row["quantity"], row["total"], row["status"],
            )
