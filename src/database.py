"""SQLite helpers for the sample store."""

import os
import sqlite3
from pathlib import Path

DB_PATH = os.getenv(
    "DB_PATH", str(Path(__file__).resolve().parent.parent / "resources" / "store.db")
)


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def list_products(query: str = "") -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, name, category, price, description, is_organic FROM products "
            "WHERE name LIKE ? OR category LIKE ? OR description LIKE ? ORDER BY name",
            tuple([f"%{query}%"] * 3),
        ).fetchall()
    return [dict(row) for row in rows]


def find_product(name: str) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, category, price, description, is_organic FROM products "
            "WHERE lower(name) = lower(?) OR lower(name) LIKE lower(?) ORDER BY "
            "CASE WHEN lower(name) = lower(?) THEN 0 ELSE 1 END LIMIT 1",
            (name.strip(), f"%{name.strip()}%", name.strip()),
        ).fetchone()
    return dict(row) if row else None


def place_order(product_name: str, user_id: int | None = None) -> dict | None:
    product = find_product(product_name)
    if not product:
        return None
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO orders (product_id, product_name, price, user_id) VALUES (?, ?, ?, ?)",
            (product["id"], product["name"], product["price"], user_id),
        )
        order_id = cursor.lastrowid
    return {"order_id": order_id, **product}


def add_review(
    product_id: int,
    rating: float,
    reviewer_name: str,
    review_text: str,
    user_id: int | None = None,
) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO reviews (product_id, rating, reviewer_name, review_text, user_id) "
            "VALUES (?, ?, ?, ?, ?)",
            (product_id, rating, reviewer_name.strip() or "Customer", review_text.strip(), user_id),
        )


def list_reviews(product_id: int, limit: int = 5) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT reviewer_name, rating, review_text FROM reviews WHERE product_id = ? "
            "ORDER BY RANDOM() LIMIT ?",
            (product_id, min(max(limit, 1), 5)),
        ).fetchall()
    return [dict(row) for row in rows]
