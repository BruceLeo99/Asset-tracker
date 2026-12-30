"""Calendar-based expectations. No automatic postings."""
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
from itertools import count


def occurrences(plan, end):
    first = date.fromisoformat(plan["first_day"])
    if plan["through"]:
        end = min(end, date.fromisoformat(plan["through"]))
    for n in count():
        if first > end:
            return
        if plan["frequency"] == "weekly":
            if 7*n > (end-first).days:
                return
            due = first + timedelta(days=7*n)
        elif plan["frequency"] == "once":
            if n:
                return
            due = first
        else:
            offset = n * (12 if plan["frequency"] == "yearly" else 1)
            years, m = divmod(first.month-1+offset, 12)
            year = first.year+years
            if year > end.year:
                return
            due = date(year,m+1,min(first.day,monthrange(year,m+1)[1]))
        if due > end:
            return
        yield due.isoformat()


def manage(db, currency, action, p):
    from ledger import account_info, amount, audit, label, add_entry
    if action == "plan":
        account, code, scale = account_info(db, p["account"])
        first = date.fromisoformat(p["first_day"]).isoformat()
        kind = p["kind"]
        if code != currency or not db.execute("SELECT id FROM categories WHERE id=? AND kind=? AND NOT archived",
                                               (p["category"],kind)).fetchone():
            raise ValueError("Choose a matching active category and account.")
        net = amount(p["net"],scale=scale)
        gross = gross_amount(p.get("gross"),kind,net,scale)
        if p["frequency"] not in ("once","weekly","monthly","yearly"):
            raise ValueError("Invalid frequency.")
        key = db.execute("""INSERT INTO plans(account,kind,category,description,first_day,frequency,net,gross)
            VALUES(?,?,?,?,?,?,?,?)""", (account,kind,p["category"],label(p["description"]),first,
                                          p["frequency"],net,gross)).lastrowid
        audit(db,"plan",key,"create",frequency=p["frequency"])
        return
    plan = db.execute("""SELECT p.*,a.currency,c.decimals FROM plans p JOIN accounts a ON p.account=a.id
        JOIN currencies c ON c.code=a.currency WHERE p.id=? AND a.currency=?""",(p["key"],currency)).fetchone()
    if not plan:
        raise ValueError("Unknown plan.")
    if action == "stop":
        through = date.fromisoformat(p["through"]).isoformat()
        if db.execute("SELECT 1 FROM transactions WHERE plan=? AND NOT voided AND due>?",(p["key"],through)).fetchone():
            raise ValueError("End date cannot precede a confirmed occurrence.")
        db.execute("UPDATE plans SET through=? WHERE id=?", (through,p["key"]))
        audit(db,"plan",p["key"],"stop",through=through)
        return
    due = p["due"]
    if due not in occurrences(plan,date.today()) or db.execute(
            "SELECT 1 FROM transactions WHERE plan=? AND due=? AND NOT voided",(p["key"],due)).fetchone():
        raise ValueError("Payment already recorded or not yet due.")
    key = add_entry(db,currency,plan["account"],plan["kind"],p["value"],p["when"],
                    plan["description"],plan["category"],gross=p.get("gross"))
    db.execute("UPDATE transactions SET plan=?,due=? WHERE id=?", (plan["id"],due,key))
    audit(db,"plan",plan["id"],"settle",tx=key,due=due)


def gross_amount(value, kind, net, scale):
    from ledger import amount
    if not value:
        return None
    gross = amount(value,scale=scale)
    if kind!="income" or gross<net:
        raise ValueError("Gross income must be at least the net amount.")
    return gross


def expectations(db,currency,start,end):
    plans, dues = [], []
    actual = {(r[0],r[1]):str(abs(r[2])) for r in db.execute("""SELECT plan,due,minor FROM transactions
        JOIN postings ON tx=id WHERE NOT voided AND plan IS NOT NULL AND day<=?""",(end,))}
    for row in db.execute("""SELECT p.* FROM plans p JOIN accounts a ON a.id=p.account
        WHERE currency=? ORDER BY p.id DESC""",(currency,)):
        plan = dict(row,net=str(row["net"]),gross=str(row["gross"]) if row["gross"] else None)
        plans.append(plan)
        for due in occurrences(row,date.fromisoformat(end)):
            if due>=start:
                dues.append(dict(plan=plan["id"],due=due,actual=actual.get((plan["id"],due))))
    return dict(plans=plans,dues=sorted(dues,key=lambda d:d["due"],reverse=True))


def averages(entries, start, end):
    first = date.fromisoformat(start or (entries[0]["day"] if entries else end))
    last = date.fromisoformat(end)
    days = (last-first).days+1
    # Include zero periods. Only count full Monday weeks, calendar months and years.
    week = (-first.weekday())%7
    month0 = first.year*12+first.month+int(first.day!=1)
    month1 = last.year*12+last.month-int(last.day!=monthrange(last.year,last.month)[1])
    year0 = first.year+int((first.month,first.day)!=(1,1))
    year1 = last.year-int((last.month,last.day)!=(12,31))
    periods = dict(day=days,week=max(0,(days-week)//7),month=max(0,month1-month0+1),year=max(0,year1-year0+1))
    sums = {k:dict.fromkeys(periods,0) for k in ("income","expense")}
    for row in entries:
        if row["kind"] not in sums:
            continue
        totals = sums[row["kind"]]
        d = date.fromisoformat(row["day"])
        n = abs(int(row["minor"]))
        totals["day"] += n
        if week <= (d-first).days < week+periods["week"]*7:
            totals["week"] += n
        if month0<=d.year*12+d.month<=month1:
            totals["month"] += n
        if year0<=d.year<=year1:
            totals["year"] += n
    return {kind:{k:str(round(Decimal(n)/periods[k])) if periods[k] else None
                  for k,n in totals.items()} for kind,totals in sums.items()}
