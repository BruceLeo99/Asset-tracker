"""Reconcile per-currency monthly cash flow against closing account balances."""
from datetime import date
from decimal import Decimal


def movements(entries):
    """Summarize the selected currency without netting opposite directions."""
    transfers, outgoing, incoming = {}, {}, {}
    for row in entries:
        if row["kind"] not in ("transfer", "exchange"):
            continue
        amount = int(row["minor"])
        if row["kind"] == "transfer":
            # The ledger snapshot emits only the source leg of an internal move.
            pair = (row["account"], row["other"])
            transfers[pair] = transfers.get(pair, 0) + abs(amount)
        else:
            bucket = outgoing if amount < 0 else incoming
            code = row["other_code"]
            local, foreign = bucket.get(code, (0, 0))
            bucket[code] = local + abs(amount), foreign + abs(int(row["counterpart"]))

    def exchange_group(bucket):
        return dict(total=str(sum(local for local, _ in bucket.values())),
                    rows=[dict(code=code, local=str(local), foreign=str(foreign))
                          for code, (local, foreign) in sorted(bucket.items())])

    return dict(transfers=dict(total=str(sum(transfers.values())),
                               rows=[dict(source=a, target=b, amount=str(n))
                                     for (a, b), n in transfers.items()]),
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
