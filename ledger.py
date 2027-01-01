import reports
import planning
import management
from decimal import Decimal
import json
import re
from datetime import date, timedelta


def amount(value, signed=False, scale=2):
    if not isinstance(value, str) or not re.fullmatch(r"[+-]?[0-9]{1,12}(?:[.,][0-9]{1,4})?", value):
        raise ValueError("Amount cannot be empty. Enter up to 12 digits and up to four decimals.")
    whole, _, fraction = value.lstrip("+-").replace(",", ".").partition(".")
    if len(fraction) > scale:
        raise ValueError(f"This currency allows {scale} decimal places.")
    minor = int(whole) * 10**scale + int(fraction.ljust(scale, "0") or "0")
    if value.startswith("-"):
        minor = -minor
    if not signed and minor <= 0:
        raise ValueError("Enter an amount greater than zero.")
    return minor


def label(value, limit=80):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError(f"Enter a name or description of 1–{limit} characters.")
    return value.strip()


def day(value):
    if (not isinstance(value, str) or not re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", value)
            or date.fromisoformat(value) > date.today()):
        raise ValueError("Choose a valid date through today.")
    return value


def audit(db, entity, key, action, **details):
    db.execute("INSERT INTO audit(entity,record_id,action,details) VALUES(?,?,?,?)",
               (entity, key, action, json.dumps(details)))


def require_currency(db, code):
    if not db.execute("SELECT 1 FROM currencies WHERE code=?", (code,)).fetchone():
        raise ValueError("Choose a supported currency.")


def account_info(db, key):
    row = db.execute("""SELECT a.id,c.code,c.decimals FROM accounts a
        JOIN currencies c ON a.currency=c.code WHERE a.id=? AND NOT deleted""", (key,)).fetchone()
    if not row:
        raise ValueError("Choose an active account.")
    return row


def add_entry(db, currency, account, kind, value, when, description="", category=None,
              target=None, received=None, replaces=None, parts=None, merchant="", location="", receipt=None, gross=None):
    source, code, scale = account_info(db, account)
    if code != currency:
        raise ValueError("Choose an account in this currency.")
    minor = amount(value, kind == "adjustment", scale)
    if not minor:
        raise ValueError("Adjustments must be nonzero.")
    legs = [(source, minor)]
    if kind in ("income", "expense"):
        if not db.execute("SELECT 1 FROM categories WHERE id=? AND kind=?", (category, kind)).fetchone():
            raise ValueError("Choose a matching category.")
        if kind == "expense":
            legs = [(source, -minor)]
    elif kind in ("adjustment", "transfer", "exchange"):
        if category is not None:
            raise ValueError("This type cannot have a category.")
        description = description.strip() or ("Balance Adjustment" if kind == "adjustment" else kind.title())
        if kind != "adjustment":
            dest, other, digits = account_info(db, target)
            if dest == source or (code == other) != (kind == "transfer"):
                raise ValueError("Transfers need distinct accounts in one currency. Exchanges need different currencies.")
            credit = minor if kind == "transfer" else amount(received, scale=digits)
            legs = [(source, -minor), (dest, credit)]
    else:
        raise ValueError("Choose a transaction type.")
    key = db.execute("""INSERT INTO transactions(day,kind,description,category,replaces)
                        VALUES(?,?,?,?,?)""", (day(when), kind, label(description), category, replaces)).lastrowid
    db.executemany("INSERT INTO postings(tx,account,minor) VALUES(?,?,?)", [(key, a, n) for a, n in legs])
    gross_minor = planning.gross_amount(gross, kind, minor, scale)
    db.execute("UPDATE transactions SET gross=? WHERE id=?", (gross_minor,key))
    if replaces:
        if gross is None and kind == "income":
            db.execute("UPDATE transactions SET gross=(SELECT gross FROM transactions WHERE id=?) WHERE id=?",
                       (replaces,key))
        origin = db.execute("SELECT kind,plan,due FROM transactions WHERE id=?", (replaces,)).fetchone()
        if origin["plan"]:
            if kind!=origin["kind"]:
                raise ValueError("Keep the scheduled transaction type or remove the payment.")
            db.execute("UPDATE transactions SET plan=?,due=? WHERE id=?", (origin["plan"],origin["due"],key))
    management.details(db, key, replaces, category, minor, scale, parts, merchant, location, receipt)
    audit(db, "transaction", key, "create", legs=legs, replaces=replaces)
    return key


def deletion_blocker(balance, open_plan):
    if balance:
        return "Transfer or adjust the current balance to zero before deleting."
    if open_plan:
        return "End open plans in Income or Expenses before deleting."
    return ""


def command(db, action, currency, **p):
    require_currency(db, currency)
    if action == "batch":
        rows = p["entries"]
        if not isinstance(rows, list) or not rows:
            raise ValueError("Enter at least one transaction.")
        for i, row in enumerate(rows, 1):
            try:
                add_entry(db, currency, replaces=None, **row)
            except ValueError as exc:
                raise ValueError(f"#{i} · {exc}") from exc
    elif action in ("plan","settle","stop"):
        planning.manage(db,currency,action,p)
    elif action == "category":
        management.category_change(db, **p)
    elif action == "bulk":
        management.bulk(db, currency, **p)
    elif action == "currency":
        code = label(p["code"], 3).upper()
        digits = str(p["decimals"])
        if not re.fullmatch("[A-Z]{3}", code) or digits not in "01234" or len(digits) != 1:
            raise ValueError("Use a three-letter currency code and 0–4 decimal places.")
        if db.execute("SELECT 1 FROM currencies WHERE code=?", (code,)).fetchone():
            raise ValueError("Currency already exists.")
        key = db.execute("INSERT INTO currencies VALUES(?,?)", (code, int(digits))).lastrowid
        audit(db, "currency", key, "create", code=code, decimals=int(digits))
    elif action == "account":
        name = label(p["name"], 40)
        digits = db.execute("SELECT decimals FROM currencies WHERE code=?", (currency,)).fetchone()[0]
        opening = amount(p.get("opening", "").strip() or "0", True, digits)
        when = day(p["when"])
        key = db.execute("INSERT INTO accounts(name,currency) VALUES(?,?)", (name, currency)).lastrowid
        audit(db, "account", key, "create", name=name, currency=currency)
        tx = db.execute("""INSERT INTO transactions(day,kind,description)
                           VALUES(?,'adjustment','Account opening')""", (when,)).lastrowid
        db.execute("INSERT INTO postings(tx,account,minor,opening) VALUES(?,?,?,1)", (tx,key,opening))
        audit(db, "transaction", tx, "create", legs=[(key,opening)], opening=True)
    elif action in ("delete_account", "reopen"):
        key = p["id"]
        balance = sum(r[0] for r in db.execute("""SELECT minor FROM postings JOIN transactions ON tx=id
            WHERE account=? AND NOT voided""", (key,)))
        open_plan = db.execute("SELECT 1 FROM plans WHERE account=? AND through IS NULL", (key,)).fetchone()
        blocker = deletion_blocker(balance, action == "delete_account" and open_plan)
        if blocker:
            raise ValueError(blocker)
        deleted = int(action == "delete_account")
        if not db.execute("UPDATE accounts SET deleted=? WHERE id=? AND currency=? AND deleted<>?",
                          (deleted, key, currency, deleted)).rowcount:
            raise ValueError("Account unavailable.")
        audit(db, "account", key, action)
    elif action in ("entry", "edit", "void"):
        previous = None
        if action != "entry":
            previous = p.pop("id")
            rows = db.execute("""SELECT currency,deleted,minor FROM postings JOIN accounts ON account=id
                                 WHERE tx=?""", (previous,)).fetchall()
            if any(r["deleted"] for r in rows):
                raise ValueError("Reopen deleted accounts before changing their history.")
            if not any(r["currency"] == currency for r in rows) or not db.execute(
                    "UPDATE transactions SET voided=1 WHERE id=? AND NOT voided", (previous,)).rowcount:
                raise ValueError("Transaction unavailable. Refresh and try again.")
            audit(db, "transaction", previous, action)
            if action == "void":
                return
            currency = next((r["currency"] for r in rows if r["minor"] < 0), currency)
        add_entry(db, currency, replaces=previous, **p)
    else:
        raise ValueError("Unknown operation.")


def snapshot(db, currency, start="", end=""):
    require_currency(db, currency)
    end = day(end or date.today().isoformat())
    if start and day(start) > end:
        raise ValueError("Start must precede or equal end.")
    accounts = {r["id"]: dict(r) for r in db.execute(
        "SELECT id,name,deleted FROM accounts WHERE currency=? ORDER BY id", (currency,))}
    currencies = dict(db.execute("SELECT code,decimals FROM currencies ORDER BY code"))
    directory = [dict(r) for r in db.execute("SELECT id,name,currency,deleted FROM accounts ORDER BY id")]
    balances = dict.fromkeys(accounts, 0)
    entries, history = [], {}
    opening = total = income = spending = 0
    previous_income = previous_spending = 0
    previous = None
    if start:
        first = date.fromisoformat(start)
        days = (date.fromisoformat(end) - first).days + 1
        if first.toordinal() > days:
            previous = (first - timedelta(days=days)).isoformat()
    for row in db.execute("""SELECT t.id,t.day,CAST(t.gross AS TEXT) AS gross,t.plan,t.due,t.merchant,t.location,(SELECT name FROM receipts WHERE tx=t.id) AS receipt,t.description,t.kind,t.category,p.account,p.minor,p.opening,q.account AS other,q.minor AS counterpart,b.currency AS other_code
        FROM transactions t JOIN postings p ON t.id=p.tx JOIN accounts a ON p.account=a.id
        LEFT JOIN postings q ON q.tx=t.id AND q.account<>p.account LEFT JOIN accounts b ON b.id=q.account
        WHERE NOT t.voided AND a.currency=? AND t.day<=? ORDER BY t.day,t.id""", (currency, end)):
        value = row["minor"]
        balances[row["account"]] += value
        total += value
        if row["day"] < start:
            opening = total
            history[start] = str(total)
            if previous and row["day"] >= previous:
                if row["kind"] == "income":
                    previous_income += value
                elif row["kind"] == "expense":
                    previous_spending -= value
            continue
        history[row["day"]] = str(total)
        if row["kind"] == "income":
            income += value
        if row["kind"] == "expense":
            spending -= value
        if row["kind"] == "transfer" and value > 0:
            continue
        entry = dict(row, minor=str(value))
        if row["opening"]:
            entry.update(kind="opening", description="Account opening")
        if row["other"]:
            entry["counterpart"] = str(row["counterpart"])
            if row["kind"] == "exchange":
                here = Decimal(abs(value)).scaleb(-currencies[currency])
                there = Decimal(abs(row["counterpart"])).scaleb(-currencies[row["other_code"]])
                rate = there / here if value < 0 else here / there
                entry["rate"] = f"{rate:.6f}" if rate >= Decimal("0.000001") else str(rate)
        entries.append(entry)
    management.decorate(db, entries)
    history[end] = str(total)
    current = balances.copy()
    if end < date.today().isoformat():
        for account, minor in db.execute("""SELECT p.account,p.minor FROM postings p
                JOIN transactions t ON t.id=p.tx JOIN accounts a ON a.id=p.account
                WHERE NOT t.voided AND a.currency=? AND t.day>?""", (currency,end)):
            current[account] += minor
    open_plans = {r[0] for r in db.execute("SELECT account FROM plans WHERE through IS NULL")}
    for key in accounts:
        accounts[key]["balance"] = str(balances[key])
        accounts[key]["current"] = str(current[key])
        accounts[key]["deleteBlocker"] = deletion_blocker(current[key], key in open_plans)
    return dict(months=reports.monthly(entries,opening,total,start,end),start=start,end=end,
                movements=reports.movements(entries),
                **planning.expectations(db,currency,start,end), averages=planning.averages(entries,start,end), currencies=currencies, directory=directory,
                comparison=dict(start=previous, end=(first-timedelta(days=1)).isoformat(),
                                income=str(previous_income), expense=str(previous_spending)) if previous else None,
                accounts=[a for a in accounts.values() if not a["deleted"] or balances[a["id"]]], entries=entries[::-1], history=history,
                categories=[dict(r) for r in db.execute("""SELECT c.id,c.kind,c.archived,c.parent,c.name AS title,
                coalesce(p.name || ' / ', '') || c.name AS name
                FROM categories c LEFT JOIN categories p ON c.parent=p.id ORDER BY c.id""")],
                total=str(total), income=str(income), spending=str(spending), savings=str(income-spending))
