"""Reconcile per-currency monthly cash flow against closing account balances."""
from datetime import date
from decimal import Decimal


def movements(entries):
    """Keep dated movements and summarize transfers by pair and FX by direction."""
    transfers, net, outgoing, incoming = [], {}, [], []
    for row in entries:
        if row["kind"] not in ("transfer", "exchange"):
            continue
        amount = int(row["minor"])
        if row["kind"] == "transfer":
            # The ledger snapshot emits only the source leg of an internal move.
            source, target = row["account"], row["other"]
            transfers.append(dict(source=source,target=target,amount=str(-amount),day=row["day"]))
            pair = (min(source,target),max(source,target))
            net[pair] = net.get(pair,0) + (-amount if source < target else amount)
        else:
            source, target = row["account"], row["other"]
            if amount > 0:
                source, target = target, source
            bucket = outgoing if amount < 0 else incoming
            bucket.append(dict(source=source, target=target, day=row["day"],
                               code=row["other_code"], local=str(abs(amount)),
                               foreign=str(abs(int(row["counterpart"])))))

    def exchange_group(rows):
        totals = {}
        for row in rows:
            local, foreign = totals.get(row["code"], (0, 0))
            totals[row["code"]] = local + int(row["local"]), foreign + int(row["foreign"])
        return dict(rows=rows[::-1],
                    summary=[dict(code=code, local=str(local), foreign=str(foreign))
                             for code, (local, foreign) in sorted(totals.items())])

    summary = [dict(source=a if n>0 else b, target=b if n>0 else a, amount=str(abs(n)))
               for (a,b),n in net.items() if n]
    return dict(transfers=dict(rows=transfers[::-1], summary=summary),
                outgoing=exchange_group(outgoing), incoming=exchange_group(incoming))


def monthly(entries, opening, closing, start, end):
    first = date.fromisoformat(start or (entries[0]["day"] if entries else end))
    last = date.fromisoformat(end)
    months = {}
    for i in range(first.year*12+first.month-1, last.year*12+last.month):
        year, month = divmod(i,12)
        months[f"{year:04}-{month+1:02}"] = dict(income=0, spending=0, exchange=0, adjustment=0)
    for row in entries:
        kind = row["kind"]
        values = months[row["day"][:7]]
        if kind == "expense":
            values["spending"] -= int(row["minor"])
        elif kind == "opening":
            values["adjustment"] += int(row["minor"])
        elif kind != "transfer":
            values[kind] += int(row["minor"])
    result = []
    balance = opening
    for month, values in months.items():
        saved = values["income"] - values["spending"]
        values.update(opening=balance, savings=saved)
        balance += saved + values["exchange"] + values["adjustment"]
        rate = Decimal(saved)*100/values["income"] if values["income"] else None
        result.append(dict(month=month, closing=str(balance),
                           rate=f"{rate:.1f}" if rate is not None else None,
                           **{key:str(value) for key,value in values.items()}))
    if balance != closing:
        raise ValueError("Report does not reconcile with the ledger.")
    return result
