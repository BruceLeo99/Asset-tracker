# Delivery plan

The README has no phase boundaries. Start with a usable cash ledger before adding multi-account operations and advanced analysis.

1. **Local foundation · delivered** — SQLite, isolated demo, create accounts and opening balances, default category tree, add and void income, expenses and adjustments, audit records, per-currency dashboard with balance history, basic date filters, account and transaction views, collapsible navigation and themes. Verify exact sums, isolation, restart persistence and validation.
2. **Money movement and recovery · delivered** — dated SQLite backups, integrity-checked restore with rollback, atomic transfers and exchanges. Test interrupted writes, inverse voids, currency scales and snapshot round trips. Expanded per request to include transaction revision editing, Windows encryption, daily backups, account deletion and reopening, currency registration, automatic adjustment labels, period comparisons, monthly flows and category analytics. Removed the Net savings dashboard card. Verified with 16 automated tests, JavaScript syntax checking and the Chrome workflow.
3. **Ledger management** — undo, duplicate, bulk operations, search, sort, advanced filters, split allocations, category CRUD, merge and archive, merchant, location, receipt storage and duplicate warnings. Verify history, file backup coverage and allocation conservation.
4. **Income and expense planning** — dedicated pages, recurring and one-time flows, expected versus received, gross versus net, source breakdowns, averages and growth. Test calendar boundaries, missing periods and idempotent scheduling.
5. **Insights and preferences** — custom date ranges, reports, settings, configurable widgets, spending breakdowns, savings and net worth history. Extend current date filters to new reports. Reconcile every report against ledger fixtures. Consider mobile and opt-in integrations separately.

At each phase run all automated tests and smoke-test prior workflows offline. Update the runbook, schema, decision notes, feature summary and known gaps. Do not start the next phase automatically.
