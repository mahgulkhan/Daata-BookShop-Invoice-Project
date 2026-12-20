"""Database layer (SQLite). No Flask code here."""
import json
import logging
import sqlite3
import time
from contextlib import closing

import config

log = logging.getLogger("invoice.db")


def _conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(_conn()) as c, c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS invoices ("
            "id TEXT PRIMARY KEY, saved INTEGER NOT NULL, data TEXT NOT NULL)"
        )
    log.info("Database ready at %s", config.DB_PATH)


def _to_dict(row):
    d = json.loads(row["data"])
    d["id"], d["saved"] = row["id"], row["saved"]
    return d


def list_invoices():
    with closing(_conn()) as c:
        rows = c.execute("SELECT * FROM invoices ORDER BY saved DESC").fetchall()
    return [_to_dict(r) for r in rows]


def get_invoice(inv_id):
    with closing(_conn()) as c:
        row = c.execute("SELECT * FROM invoices WHERE id = ?", (inv_id,)).fetchone()
    return _to_dict(row) if row else None


def save_invoice(inv_id, data):
    """Insert or update. Returns the saved invoice."""
    now = int(time.time() * 1000)
    with closing(_conn()) as c, c:
        c.execute(
            "INSERT INTO invoices (id, saved, data) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET saved = excluded.saved, data = excluded.data",
            (inv_id, now, json.dumps(data)),
        )
    return get_invoice(inv_id)


def delete_invoice(inv_id):
    with closing(_conn()) as c, c:
        cur = c.execute("DELETE FROM invoices WHERE id = ?", (inv_id,))
    return cur.rowcount > 0
