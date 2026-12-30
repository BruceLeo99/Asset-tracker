"""Reconcile per-currency monthly cash flow against closing account balances."""
from datetime import date
from decimal import Decimal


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
