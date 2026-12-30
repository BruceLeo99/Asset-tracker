import json
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from ledger import command

ROOT = Path(__file__).parent


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


VERSION = 4


def initialize(db, demo=False):
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == VERSION:
        return
    if 2 <= version < VERSION:
        with db:
            db.executescript((ROOT / f"phase{version+1}.sql").read_text())
        return initialize(db)
    if version == 1:
        db.execute("PRAGMA foreign_keys=OFF")
        try:
            with db:
                db.executescript((ROOT / "migration.sql").read_text())
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("Invalid references during migration.")
        finally:
            db.execute("PRAGMA foreign_keys=ON")
        return initialize(db)
    if version:
        raise RuntimeError("Unsupported database version")
    with db:
        db.executescript("BEGIN IMMEDIATE;\n" + (ROOT / "schema.sql").read_text())
        groups = json.loads((ROOT / "categories.json").read_text())
        for kind, parents in groups.items():
            for parent, children in parents.items():
                key = db.execute("INSERT INTO categories(kind,name) VALUES(?,?)", (kind, parent)).lastrowid
                db.executemany("INSERT INTO categories(kind,name,parent) VALUES(?,?,?)",
                               [(kind, child, key) for child in children])
    initialize(db)
    if demo:
        with db:
            seed(db)


def seed(db):
    def ago(n):
        return (date.today() - timedelta(days=n)).isoformat()

    for name, opening in [("Checking", "3240.50"), ("Savings", "8000"), ("Cash", "240")]:
        command(db, "account", "EUR", name=name, opening=opening, when=ago(40))
    for days, account, title, category, value in [
        (28, 1, "Monthly salary", "Salary", "3250"), (26, 1, "Apartment rent", "Rent", "1150"),
        (23, 3, "Farmers market", "Groceries", "36.40"), (21, 1, "Intercity rail", "Train", "114"),
        (18, 1, "Design project", "Freelancing", "680"), (16, 1, "Power bill", "Electricity", "78.20"),
        (14, 1, "Weekly shop", "Groceries", "124"), (10, 1, "Website update", "Freelancing", "450"),
        (8, 1, "Gym membership", "Sports", "65"), (6, 1, "Concert tickets", "Events", "158"),
        (4, 2, "Savings interest", "Interest", "24.50"), (3, 1, "Market Square", "Groceries", "82.10"),
        (2, 1, "Illustration commission", "Freelancing", "320"), (1, 1, "Metro pass", "Public transportation", "49"),
        (0, 3, "Corner Cafe", "Coffee", "4.50")
    ]:
        key, kind = db.execute("SELECT id,kind FROM categories WHERE name=?", (category,)).fetchone()
        command(db, "entry", "EUR", account=account, kind=kind, value=value,
                description=title, when=ago(days), category=key)
