import base64
from collections import Counter


def details(db, key, previous, category, minor, scale, parts, merchant, location, receipt):
    from ledger import amount, label
    db.execute("UPDATE transactions SET merchant=?,location=? WHERE id=?",
               (label(merchant) if merchant else "", label(location) if location else "", key))
    if parts and not category:
        raise ValueError("Only income and spending can be split.")
    if category:
        rows = [(int(category), minor)]
        if parts:
            rows = [(int(p["category"]), amount(p["value"], scale=scale)) for p in parts]
            if sum(n for _, n in rows) != minor or len(set(c for c, _ in rows)) != len(rows):
                raise ValueError("Use distinct categories and split the exact total.")
        for c, n in rows:
            if not db.execute("""SELECT 1 FROM categories c JOIN transactions t ON t.kind=c.kind
                WHERE t.id=? AND c.id=? AND NOT c.archived""", (key, c)).fetchone():
                raise ValueError("Choose active categories of the correct type.")
            db.execute("INSERT INTO allocations VALUES(?,?,?)", (key, c, n))
        db.execute("UPDATE transactions SET category=? WHERE id=?", (rows[0][0], key))
    if receipt:
        data = base64.b64decode(receipt["content"], validate=True)
        if len(data) > 2097152 or not data.startswith((b"%PDF-", b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")):
            raise ValueError("Attach a PDF, PNG or JPEG up to 2 MiB.")
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (key, label(receipt["name"], 200), data))
    elif receipt is None and previous:
        db.execute("INSERT INTO receipts SELECT ?,name,content FROM receipts WHERE tx=?", (key, previous))


def category_change(db, op, kind, name="", parent=None, key=None, target=None):
    from ledger import audit, label
    parent = int(parent) if parent else None
    if kind not in ("expense", "income"):
        raise ValueError("Invalid category type.")
    old = db.execute("SELECT * FROM categories WHERE id=? AND kind=?", (key, kind)).fetchone()
    if op != "create":
        if not old:
            raise ValueError("Choose an existing category.")
        parent = old["parent"]
    if op in ("create", "rename"):
        name = label(name, 48)
        if parent and not db.execute("""SELECT 1 FROM categories WHERE id=? AND parent IS NULL
                AND kind=? AND NOT archived""", (parent, kind)).fetchone():
            raise ValueError("Choose an active parent.")
        if db.execute("""SELECT 1 FROM categories WHERE name=? COLLATE NOCASE AND parent IS ?
                AND kind=? AND id IS NOT ?""", (name, parent, kind, key)).fetchone():
            raise ValueError("This category already exists.")
        if op == "create":
            key = db.execute("INSERT INTO categories(kind,name,parent) VALUES(?,?,?)", (kind,name,parent)).lastrowid
        else:
            db.execute("UPDATE categories SET name=? WHERE id=?", (name,key))
    elif op in ("archive", "restore"):
        if op == "restore" and parent and db.execute("SELECT archived FROM categories WHERE id=?", (parent,)).fetchone()[0]:
            raise ValueError("Restore the parent first.")
        db.execute("UPDATE categories SET archived=? WHERE id=?", (int(op=="archive"),key))
        if op == "archive":
            db.execute("UPDATE categories SET archived=1 WHERE parent=?", (key,))
    elif op == "merge":
        if not db.execute("""SELECT 1 FROM categories WHERE id=? AND kind=? AND id<>?
                AND parent IS ? AND NOT archived""", (target,kind,key,parent)).fetchone():
            raise ValueError("Merge into an active sibling category.")
        if db.execute("""SELECT 1 FROM categories a JOIN categories b ON a.name=b.name COLLATE NOCASE
                         WHERE a.parent=? AND b.parent=?""", (key,target)).fetchone():
            raise ValueError("Rename matching children first.")
        db.execute("UPDATE categories SET parent=? WHERE parent=?", (target,key))
        db.execute("""INSERT INTO allocations SELECT tx,?,minor FROM allocations WHERE category=?
                      ON CONFLICT(tx,category) DO UPDATE SET minor=minor+excluded.minor""", (target,key))
        db.execute("DELETE FROM allocations WHERE category=?", (key,))
        db.execute("UPDATE plans SET category=? WHERE category=?", (target,key))
        db.execute("UPDATE transactions SET category=? WHERE category=?", (target,key))
        db.execute("UPDATE categories SET archived=1 WHERE id=?", (key,))
    elif op == "delete":
        if any(db.execute(sql, (key,)).fetchone() for sql in (
                "SELECT 1 FROM plans WHERE category=?", "SELECT 1 FROM allocations WHERE category=?", "SELECT 1 FROM categories WHERE parent=?")):
            raise ValueError("Archive categories with history or children.")
        db.execute("DELETE FROM categories WHERE id=?", (key,))
    else:
        raise ValueError("Unknown category operation.")
    audit(db, "category", key, op, name=name, target=target, before=dict(old) if old else None)


def bulk(db, currency, ids, field, value=""):
    from ledger import audit, command, day, label
    if not ids or field not in ("day","description","merchant","location","void"):
        raise ValueError("Select transactions and an edit.")
    if isinstance(ids, dict):
        # A visible exchange can have two legs but only one transaction to edit.
        seen = set()
        for code, keys in ids.items():
            if not isinstance(keys, list) or not all(type(k) is int for k in keys):
                raise ValueError("Invalid transaction selection.")
            if len(set(keys)) != len(keys) or seen.intersection(keys):
                raise ValueError("Select each transaction only once.")
            seen.update(keys)
            bulk(db, code, keys, field, value)
        return
    for key in ids:
        if field == "void":
            command(db, "void", currency, id=key)
            continue
        row = db.execute(f"""SELECT t.{field} FROM transactions t JOIN postings p ON t.id=p.tx
            JOIN accounts a ON p.account=a.id WHERE t.id=? AND a.currency=? AND NOT voided
            AND NOT EXISTS(SELECT 1 FROM postings JOIN accounts ON account=id
                           WHERE tx=t.id AND deleted)""", (key,currency)).fetchone()
        if not row:
            raise ValueError("Unavailable transaction or deleted account.")
        new = day(value) if field=="day" else label(value)
        db.execute(f"UPDATE transactions SET {field}=? WHERE id=?", (new,key))
        audit(db,"transaction",key,"bulk",field=field,before=row[0],after=new)


def decorate(db, entries):
    parts = {}
    for tx, category, minor in db.execute("SELECT tx,category,minor FROM allocations"):
        parts.setdefault(tx, []).append(dict(category=category, minor=str(minor)))
    def signature(t):
        return t["day"], t["account"], t["kind"], t["minor"], t["other"]
    counts = Counter(map(signature, entries))
    for t in entries:
        t.update(parts=parts.get(t["id"], []), possibleDuplicate=counts[signature(t)]>1)
