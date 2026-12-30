# Asset Tracker architecture

## Scope and dependencies

The [requirements](../README.md) describe a single desktop browser app. Assume a trusted OS account, one local user and one running server. No cloud, CDN, background sync or network permission needed. Use Windows with DPAPI, SQLite serialization support and CPython 3.12+ with bundled SQLite 3.37+ (STRICT tables), SQL, HTML5, CSS and ES2022 in a current desktop Edge, Chrome or Firefox. Development machine has Python 3.14.0 and SQLite 3.50.4. Node 24.14.1 is optional for syntax checks. No package manager, compiler, standalone SQLite or installation required.

## Modules and directory plan

- server.py binds IPv4 loopback, serves an explicit file list and handles JSON requests. Reject foreign Host and cross-origin writes. Local HTTP is for this desktop only.
- web/ holds index.html, style.css and app.js. Render server state, format minor units exactly and keep display preferences in the browser. No financial records in localStorage.
- ledger.py validates commands and derives summaries. Keep one write transaction per command including its audit event. Read a consistent snapshot per request.
- database.py owns SQLite connections, schema.sql initialization and demo creation. Use user_version for incremental migrations, refuse unknown versions and back up before future upgrades.
- data/ holds ignored, separate personal and demo files. storage.py loads a Windows DPAPI-protected SQLite image into memory. See [Microsoft DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata). The server has no login. Local processes can access the running API. Audit is for recovery and review, not tamper evidence.
- tests/ uses isolated temporary databases. docs/ contains decisions and [delivery plan](roadmap.md).

## Storage lifecycle

One server per file. A process lock serializes requests and a per-save revision token rejects stale writes. Each command commits in memory, checks SQLite integrity, foreign keys and posting shapes, encrypts and verifies the image, flushes a same-directory temporary file and atomically replaces the live file. A failed replace leaves the original intact. Full-image processing favors small personal ledgers. Reassess memory and write costs before supporting large receipt archives.

Backups include an encrypted personal/demo marker and local timestamp in the filename. A daily snapshot captures state before the first change. Manual, pre-migration and pre-restore snapshots are separate. Restore validates the candidate before replacing the current image and audits the rollback filename. See the [runbook](../README.md) for recovery. No cross-device key recovery, retention schedule or secure erasure of prior plaintext.

## Relationships

```mermaid
erDiagram
  currencies ||--o{ accounts : denominates
  accounts ||--o{ postings : receives
  transactions ||--|{ postings : contains
  categories o|--o{ transactions : classifies
  categories o|--o{ categories : groups
```

See [base DDL](../schema.sql) and [v2 migration](../migration.sql) for keys and constraints. An account has one immutable currency. The journal header carries the local effective day, kind, description, optional category and void status. Each posting is a signed account change. Single-account entries have one posting. Paired moves share one header. Editing voids the original and links one replacement through transactions.replaces in the same commit. Account deletion is reversible and requires zero current balance. Closed accounts retain their names and block revisions until reopened. This is a cash ledger, without artificial counterparty accounts. Audit events identify entity type and ID, action, UTC timestamp and JSON details. Soft deletion preserves the original rows. No stored running totals.

Later add allocations(transaction_id, category_id, minor) for split flows, backfilling from the header and checking the total before commit. Recurring schedules generate uniquely keyed occurrences, with separate expected receipts and gross amounts. Attachments reference transaction IDs. Add category archive flags and merge history. Index and paginate larger histories when measured.

## Financial contract

- EUR, CNY and USD initially have two decimals. Parse plain decimal strings, reject excess digits, zero transactions, ambiguous separators and exponents. Allow 12 whole digits and the registered 0–4 fractional digits. Store integer minor units, sum in Python integers, serialize as strings and display via BigInt. Only chart coordinates use approximate values. Currency codes are user-defined and immutable.
- Opening balance is a dated adjustment. Negative balances are allowed. Income is net cash received, positive. Expenses are entered positive, posted negative. Adjustments accept either sign. A void excludes all legs from every report, including historical reports.
- Balance through day D = sum of all active postings through D. Total = sum of those accounts in the selected currency. Each chart point is a closing balance, carrying forward prior days. Period income and spending count only their own kinds, spending as positive magnitude. Savings = income less spending. Savings rate is undefined for zero income. No future actuals. Local calendar boundaries are inclusive, weeks begin Monday. Rolling N days includes today.
- Transfers debit and credit equal amounts in distinct same-currency accounts atomically. Treat cross-currency transfers as exchanges. Debit the actual source and credit the actual target. The README's 100 CNY credit contradicts the supplied 750 CNY. Use 750 CNY for 100 EUR. Derive target major units divided by source major units from both exact legs, display half-even to six decimals (retain significant digits for tiny rates) and never reconstruct amounts from rounded rates. Record separate fees as expenses if explicitly itemized. Neither movement counts as income or spending.
- Category shares use integer arithmetic rounded half up to one percentage decimal. Monthly reports aggregate active months by local date. Last 12 months includes this month and the preceding eleven calendar months. For future averages include zero days, divide by elapsed calendar days for daily averages and use complete calendar periods for other averages. Label partial periods separately. Round only displayed ratios and averages half-even.

## Open product decisions

Currency selection filters independent books. Consolidation needs an explicit valuation policy. Tracked cash excludes unrecorded debt, securities and property, so avoid claiming comprehensive net worth. Confirm additional currency scales, refunds, overdraft restrictions, fee treatment, fiscal year, recurring holidays, timezone changes, audit retention and off-device backup policy.
