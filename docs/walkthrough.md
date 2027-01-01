# From command prompt to database

Start in the project directory. For learning, use the demo. This guide follows the beta code, schema version 5.

```powershell
python server.py --demo
```

On Ubuntu use `/usr/bin/python3 server.py --demo`. Open http://127.0.0.1:8766/. Without `--demo`, the server opens the personal ledger on port 8765. Closing the browser leaves Python running. Ctrl+C in the terminal stops it.

## 1. Follow the first request

```mermaid
sequenceDiagram
    participant U as Terminal
    participant S as server.py
    participant B as Browser
    participant F as storage.py
    participant L as ledger.py
    participant D as SQLite in memory
    U->>S: python server.py --demo
    S->>F: Open or initialize demo store
    F->>D: Check schema and integrity
    B->>S: GET /
    S-->>B: HTML, then CSS and JavaScript on request
    B->>S: GET /api?currency=EUR&start=...
    S->>F: Store.read
    F->>D: Decrypt and deserialize
    F->>L: snapshot
    L->>D: Read accounts and postings
    L-->>S: Balances, entries, reports, plans via Store
    S-->>B: JSON
    B->>B: render
```

1. The shell starts the Python interpreter. Python imports the modules at the top of [server.py](../server.py) and executes its `if __name__ == "__main__"` block. Importing the same file from a test skips that block. This lets tests reuse the HTTP handler without starting the real personal server.
2. The main block parses flags, checks SQLite features, selects a file, and binds a server to the local computer. [storage.py](../storage.py) creates a Store for the selected ledger. The Store object retains the path, a lock, a revision token and an optional encrypted undo snapshot. A database connection lasts for a single operation.
3. For a new store, [database.py](../database.py) creates tables, inserts the default [categories](../categories.json), and applies migrations in order. Demo mode also calls `seed` once. For an older store the app backs up the old image before upgrading. The `--migrate-only` flag performs startup checks and exits.
4. The server waits for requests. The browser asks for [index.html](../web/index.html). Its stylesheet and deferred scripts trigger additional requests. The explicit FILES list in server.py prevents the web server from serving arbitrary project files.
5. The last deferred script, [app.js](../web/app.js), calls `boot()`, then `load()`. It requests JSON for the selected currencies and dates. For example, `currency=EUR&compare=USD,JPY` asks for EUR first, then USD and JPY. `Handler.handle_app` checks the request and hands it to `Store.read`. The Store decrypts the saved bytes once, loads them into SQLite and calls `ledger.snapshot` for each currency. The browser receives one data object. Its `views()` helper gives `render()` the separate currency sections to draw.

### Follow the migration command

With `--migrate-only`, the code takes a different path after constructing the Store. The schema version belongs to the whole database. [database.py](../database.py) applies each pending migration once. Then [server.py](../server.py) calls `Store.verify_currencies()` in [storage.py](../storage.py). The method opens the saved ledger and queries `SELECT code FROM currencies ORDER BY code`. Reading the currency table also finds currencies with no accounts yet.

For each code, the method calls [ledger.snapshot](../ledger.py) to calculate balances and reconcile the reports. For example, adding JPY to the default currencies makes the success message list `CNY, EUR, JPY, USD`. A failed calculation prevents the success message. Verification reads the saved data. An upgrade, if needed, has already run at this point.

## 2. Read the files by responsibility

| File | What to look for |
|---|---|
| [web/index.html](../web/index.html) | The sidebar, selectors, dashboard containers and reusable dialog. |
| [web/style.css](../web/style.css) | Layout, responsive rules, visual states, themes and icons. |
| [web/languages.js](../web/languages.js) | Offline label translations and the browser language preference. Stored user values and machine-readable form values are independent. |
| [web/app.js](../web/app.js) | Browser state, event handlers, HTTP calls, monetary formatting, dashboard, charts and transaction entry. |
| [web/manage.js](../web/manage.js) | Filters, category forms, receipt uploads, bulk actions and earlier split entries. |
| [web/planning.js](../web/planning.js) | Income, expenses, schedule forms and payment confirmation. |
| [web/reports.js](../web/reports.js) | Dashboard visibility, preferences, monthly views and CSV generation. |
| [server.py](../server.py) | Entry point, URL routing, request limits, status codes and JSON responses. |
| [storage.py](../storage.py) | File lifecycle, locking, revision checks, backup, undo, validation, Windows protection and encrypted file replacement. |
| [linux_storage.py](../linux_storage.py) | Ubuntu key management and authenticated encryption. Imported on Linux only. |
| [database.py](../database.py) | SQLite connections, migrations, initial categories and demo fixtures. |
| [ledger.py](../ledger.py) | Parses amounts, checks accounts, posts transactions, records audit events and computes balances. |
| [management.py](../management.py) | Category changes, receipt checks, allocations, bulk updates and duplicate indicators. |
| [planning.py](../planning.py) | Calendar rules, expectations, confirmed payments and averages. |
| [reports.py](../reports.py) | Monthly reconciliation, dated movements, net transfers by account pair and exchange summaries by direction. |
| [tests/](../tests/) and [browser_check.py](../browser_check.py) | Executable examples using disposable data. These files only run when you launch the tests. |

README, docs, brand.md and .gitignore are project documentation or Git configuration. They do not execute when you start the server.

## 3. Follow a write

Imagine two EUR accounts, A and B. Transfer €1,000 from A to B. The browser sends a POST to `/api` with a body like this. IDs are examples, and the version comes from the previous GET.

```json
{
  "action": "entry",
  "currency": "EUR",
  "kind": "transfer",
  "account": "1",
  "target": "2",
  "value": "1000.00",
  "description": "Move to savings",
  "when": "2024-01-15",
  "version": "example-only"
}
```

- In app.js, `openForm` prepares the dialog. `entryPayload` reads each fieldset. With several entries, the request uses action `batch` and an array of independent entries.
- In server.py, `handle_app` parses the request. In storage.py, `Store.write` acquires the lock and checks the version. An older tab cannot overwrite a newer save. The version is a concurrency check, not a password.
- The Store decrypts the current file, opens SQLite in memory and starts a database transaction. In ledger.py, `command` dispatches the action. `add_entry` checks the currency and both accounts, parses the amount and inserts a transaction header and two postings. `audit` records the change.
- The SQL transaction commits in memory if all entries succeed. `Store.save` checks integrity, serializes the whole SQLite database into bytes, encrypts them and verifies the result. `atomic_write` flushes and checks a temporary file before replacing the live file. A rejected entry leaves the saved ledger unchanged.
- The HTTP response reports success. The browser calls `load` again to show authoritative balances.

A **financial transaction** is one item in your history. A **SQLite transaction** is a group of database changes that succeed or fail together. A batch of five expenses creates five financial transactions inside one SQLite transaction. You can edit one afterward. Undo reverses the most recent saved batch.

### Trace an amount from the form to SQLite

Try following `12,5` for a EUR payment. The form sends a string. In [ledger.py](../ledger.py), `amount()` uses `re.fullmatch` to validate the entire string. The pattern `[.,]` accepts either separator. The function replaces a comma with a dot, splits the string into `12` and `5`, then pads the fraction to `50` for EUR. The result is `12 × 100 + 50 = 1250` cents. The same calculation works for `12.5`. Entering `1,234.56` fails validation because there are two separators.

Two paths can display the amount message. The browser can block a missing required value before the form sends anything. [app.js](../web/app.js) handles that validation event and clears the custom error when the user types. If the server rejects an amount, the same script translates the error in the HTTP response, keeping any batch row number. Both paths use [languages.js](../web/languages.js) and the language chosen in the header. An optional blank opening balance still becomes zero.

## 4. Understand SQLite through the transfer

SQLite runs inside Python via the [sqlite3 module](https://docs.python.org/3/library/sqlite3.html). Tables have rows and named columns. A primary key identifies a row. A foreign key links it to another table. For example, postings.account refers to accounts.id. A join follows those IDs to display the account name.

The first transfer creates one header and two rows in postings. A second transfer of €200 back creates another header and another pair of rows.

| postings.tx | postings.account | postings.minor | Meaning |
|---|---|---:|---|
| 41 | 1 | -100000 | A sent €1,000 |
| 41 | 2 | 100000 | B received €1,000 |
| 42 | 2 | -20000 | B returned €200 |
| 42 | 1 | 20000 | A received €200 |

The four signed amounts sum to zero. B gained €800 from A. The dashboard lists both transfers and computes the result per pair when you view the summary. It never counts either as spending. Currencies have their own decimal scales. EUR stores cents and a zero-decimal currency stores whole units.

| Table | Responsibility |
|---|---|
| currencies | Code and number of decimal places. |
| accounts | Name, currency and deletion marker. The unique constraint combines currency and name. |
| transactions | Date, kind, description, revision link and void status. |
| postings | The signed movement of each account, including marked account openings. |
| categories and allocations | The category tree and amounts assigned to each category. |
| receipts | Optional receipt bytes linked to a transaction. |
| plans | Expected future payments. Active settlements are linked from transactions. |
| audit | Timestamped events about changes. |

The full schema is the result of [schema.sql](../schema.sql), [migration.sql](../migration.sql), [phase3.sql](../phase3.sql), [phase4.sql](../phase4.sql) and [phase5.sql](../phase5.sql), in that order. SQLite's user_version records which migrations have run. Read the migrations alongside the initial schema.

### A safe experiment

Start Python from the project directory with `python` or `/usr/bin/python3`. Paste the following. It creates a throwaway demo only in memory. It never opens a personal file.

```python
from database import connect, initialize
db = connect(":memory:")
initialize(db, demo=True)
print(db.execute("PRAGMA user_version").fetchone()[0])
query = """
SELECT a.name, a.currency, SUM(p.minor) AS balance_minor
FROM accounts a
JOIN postings p ON p.account = a.id
JOIN transactions t ON t.id = p.tx
WHERE t.voided = 0 AND a.currency = ?
GROUP BY a.id
ORDER BY a.id
"""
print([dict(row) for row in db.execute(query, ("EUR",))])
db.close()
```

The question mark binds a parameter. GROUP BY produces one result per account. Filtering voided headers excludes removed or superseded entries. This learning query uses SQLite SUM on small demo values. The production code sums with Python integers to handle larger totals.

## 5. Backup, recovery and possible future import

The .sqlite filename identifies a ledger, but the file on disk is an encrypted envelope. A generic SQLite editor cannot open it directly. The real SQLite image exists temporarily in memory. Windows uses DPAPI and Ubuntu uses a separate Linux key. See the [recovery instructions](../README.md#backup-and-recovery).

- Personal and demo ledgers each have their own backup folder. Each snapshot covers all accounts, currencies, receipts and audit rows in that ledger. Categories are shared across currencies. A currency is a filter, not an independent database.
- Back up now saves the current encrypted image as a dated .atb file. The daily automatic copy is the previous state before the day's first successful write. Restore validates the selected snapshot, preserves a before-restore copy and updates the ledger. Undo has a separate one-step session limit.
- Storing revisions inside the same file can help reverse mistakes. A lost file would also lose those revisions. Keep separate recovery files and protect an off-device copy and the necessary credentials or keys. SQLite also provides a [backup API](https://sqlite.org/backup.html) for copying an open database.

**Design proposal only.** A portable export could package a validated SQLite snapshot in a password-protected format independent of the Windows profile or Linux key. A raw SQLite export would expose transactions and receipts and should require an explicit choice. CSV here contains monthly summaries only.

For imports, use a temporary isolated workspace, enforce conservative size limits, inspect the schema, reject unsupported versions, validate amounts, currencies, postings and references, preview changes and preserve a pre-import backup. Import only known data into trusted tables. Foreign schemas require mapping and duplicate handling. Never run supplied SQL scripts against the live ledger. See [SQLite guidance on untrusted database files](https://sqlite.org/security.html).

## 6. Practice tracing a request

Start the demo and use the browser developer tools Network tab. Filter for /api, then save an expense. Inspect the POST payload, its status and the following GET response. Compare the transaction ID, amount and account balance with what appears on screen. Avoid sharing these captures from a real ledger. Follow the same path in [test_functions.py](../tests/test_functions.py) to see how the expected results are checked automatically.
