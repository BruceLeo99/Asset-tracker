# Asset Tracker architecture

## Scope and dependencies

The [requirements](../README.md) describe a single desktop browser app. Assume a trusted OS account, one local user and one running server. No cloud, CDN, background sync or external network needed. Use Windows with DPAPI or Ubuntu with Python cryptography. Both require SQLite serialization support and CPython 3.12+ with SQLite 3.37+ (STRICT tables), SQL, HTML5, CSS and ES2022 in a current desktop Edge, Chrome or Firefox. Node is optional for syntax checks.

## Modules and directory plan

- server.py binds IPv4 loopback, serves an explicit file list and handles JSON requests. Reject foreign Host and cross-origin writes. Local HTTP is for this desktop only.
- web/ holds index.html, style.css and app.js. Render server state, format minor units exactly and keep display preferences in the browser. No financial records in localStorage.
- ledger.py validates commands and derives summaries. Keep one write transaction per command including its audit event. Read a consistent snapshot per request.
- management.py handles allocations, receipt validation, category administration and bulk actions. planning.py expands calendar occurrences and computes complete-period averages. reports.py reconciles the monthly roll-forward. Browser modules manage.js, planning.js and reports.js handle these views.
- database.py owns SQLite connections, schema.sql initialization and demo creation. Use user_version for incremental migrations, refuse unknown versions and back up before future upgrades.
- storage.py loads an encrypted SQLite image into memory. Windows keeps personal and demo files in the ignored data/ directory and preserves the existing [DPAPI format](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata). The server has no login. Local processes can access the running API. Audit is for recovery and review, not tamper evidence.
- Linux uses linux_storage.py and the [cryptography AESGCM API](https://cryptography.io/en/latest/hazmat/primitives/aead/). The versioned header is authenticated as associated data. Each encryption has a fresh 12-byte random nonce. The server separates data and owner-only keys under the Linux home directory, including in WSL. Missing keys on encrypted files, authentication failure and foreign formats stop loading. There is no plaintext fallback or cross-platform data conversion. The [runbook](../README.md) lists paths and recovery requirements.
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
  transactions ||--o{ allocations : splits
  categories ||--o{ allocations : assigns
  transactions ||--o| receipts : attaches
  accounts ||--o{ plans : funds
  categories ||--o{ plans : classifies
  plans o|--o{ transactions : settles
```

See [base DDL](../schema.sql) and [v2 migration](../migration.sql) for keys and constraints. An account has one immutable currency. The journal header carries the local effective day, kind, description, optional category and void status. Each posting is a signed account change. Single-account entries have one posting. Paired moves share one header. Editing voids the original and links one replacement through transactions.replaces in the same commit. Account deletion is reversible and requires zero current balance. Closed accounts retain their names and block revisions until reopened. This is a cash ledger, without artificial counterparty accounts. Audit events identify entity type and ID, action, UTC timestamp and JSON details. Soft deletion preserves the original rows. No stored running totals.

[Migration 3](../phase3.sql) adds allocations and encrypted-in-store receipt blobs per transaction revision. [Migration 4](../phase4.sql) adds gross income, plans and a unique active settlement per plan and due date. Phase 5 computes reports on demand. See the [beta guide](beta.md) for calculation boundaries, undo and migration details.

## Financial contract

One read can request an active currency and additional codes, for example `/api?currency=EUR&compare=USD,JPY`. The store uses one lock, decrypted database, date range and revision token. The active snapshot carries the shared currency scales, account directory and categories. Each additional snapshot in `others` carries its own code, balances, postings, charts, plans and reports. Repeated codes and additional codes removed by undo or restore are ignored. The client formats each amount in its own currency. No combined balance is calculated.

Transaction filters match any checked value within a group and require every nonempty group to match. The client checks both accounts and all allocations. Bulk edits group transaction IDs by currency for validation, deduplicate exchange rows by ID and submit a single command. The server rejects duplicate IDs across groups and rolls back all groups on failure.

The dashboard lists transfers and exchanges individually. The optional transfer summary subtracts opposite directions within each unordered account pair and omits zero results. Exchange summaries aggregate actual debit and credit by other currency, with incoming and outgoing groups kept separate. The monthly balance report continues to use signed net changes. Deleted accounts remain resolvable. Deletion eligibility uses today's balance even when viewing a historical close.

[Schema v5](../phase5.sql) marks opening postings separately so they can be zero. Opening balances appear as adjustments for reconciliation and never count as earnings. The migration recognizes old opening adjustments from the matching creation audit. Older zero openings lack reliable dates, so the migration does not invent them. The batch command creates separate headers in one SQLite transaction. Existing allocations and gross metadata are retained for compatibility.

- EUR, CNY and USD initially have two decimals. A single dot or comma denotes the decimal point. Reject grouping, repeated or mixed separators, excess digits, zero transactions and exponents. Allow 12 whole digits and the registered 0–4 fractional digits. Store integer minor units, sum in Python integers, serialize as strings and display via BigInt. Only chart coordinates use approximate values. Currency codes are user-defined and immutable.
- Opening balance is a dated adjustment. Negative balances are allowed. Income is net cash received, positive. Expenses are entered positive, posted negative. Adjustments accept either sign. A void excludes all legs from every report, including historical reports.
- Balance through day D = sum of all active postings through D. Total = sum of those accounts in the selected currency. Each chart point is a closing balance, carrying forward prior days. Period income and spending count only their own kinds, spending as positive magnitude. Savings = income less spending. Savings rate is undefined for zero income. No future actuals. Local calendar boundaries are inclusive, weeks begin Monday. Rolling N days includes today.
- Transfers debit and credit equal amounts in distinct same-currency accounts atomically. Treat cross-currency transfers as exchanges. Debit the actual source and credit the actual target. The README's 100 CNY credit contradicts the supplied 750 CNY. Use 750 CNY for 100 EUR. Derive target major units divided by source major units from both exact legs, display half-even to six decimals (retain significant digits for tiny rates) and never reconstruct amounts from rounded rates. Record separate fees as expenses if explicitly itemized. Neither movement counts as income or spending.
- Category shares use integer arithmetic rounded half up to one percentage decimal. Analytics shows active months. Reports includes empty months. Last 12 months includes this month and the preceding eleven calendar months. Averages include zero days, divide by elapsed calendar days for daily averages and use complete calendar periods for other averages. Label partial periods separately. Averages and report rates use half-even rounding. Growth truncates to tenths of a percent.

## Open product decisions

Currency selection filters independent books. Consolidation needs an explicit valuation policy. Tracked cash excludes unrecorded debt, securities and property, so avoid claiming comprehensive net worth. Confirm additional currency scales, refunds, overdraft restrictions, fee treatment, fiscal year, recurring holidays, timezone changes, audit retention and off-device backup policy.
