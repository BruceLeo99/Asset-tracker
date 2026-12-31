# Beta user guide

## Viewing several currencies

Open the currency code in the header. Check currencies to display them together, or choose **Only** beside a code to show just that one. At least one stays selected. With several checked, **Active currency** controls the header's **Add account** or **Add transaction** button. The active currency appears first. The selection follows you between pages. Reloading starts with the default currency in Settings.

Each currency uses its own precision, account balances, chart, history, plans, analytics and monthly CSV. The date range applies to all of them. Categories, Settings and Backups are shared and display separate currency totals above their controls. Restoring a backup still replaces the entire ledger.

**Between accounts**, **Converted from** and **Converted to** list the newest movements first. Each card has its own **Transaction summary** button. Transfers between the same two accounts offset one another. Exchanges show actual amounts sent and received per currency pair in each direction. For example, sending €100 for $110 and €50 for $54 gives €150 → $164 in Converted from EUR. A later USD → EUR exchange appears separately in Converted to EUR.

## Phase 3 · Ledger management

Use Transactions to search descriptions, merchants and locations. Check several options in any filter. For example, selecting two accounts and Groceries shows grocery transactions in either account. Account matching includes both ends of a transfer or exchange. Category matching includes any allocation in a split. The **All** option clears that filter. Search, filters and sorting apply to each currency's table. Amount sorting uses magnitude within that currency. The balance, income and spending cards reflect the full date range even when you narrow the list.

Check rows and choose Edit selected to change a common date, description, merchant or location, or remove all selected records atomically. An exchange appears in both currency tables when both are visible. Checking either row selects the same transaction, so it is edited once. Individual edits create revisions. Bulk field edits log before and after values. Copy makes an editable new entry dated today without the receipt. Possible duplicate flags mean the same day, type, account, signed amount and counterparty account appear again in the current selection.

Use Add more transactions to append a complete entry with its own amount, type, account, date and optional receipt. Save once. Each receives its own ID and can be edited or removed individually. Undo reverses the batch. Older split entries retain their allocations when edited. Attach one PDF, JPEG or PNG up to 2 MiB per revision. Total JSON request size including encoded files is capped at 3 MB. Downloads leave the encrypted store. The signature check does not scan for malware.

Categories are global. Add a root or a child, rename, archive or restore. Archive cascades down, restore children separately. Delete unused leaves only. Merge into an active sibling moves history and children, combines overlapping splits and archives the source. Rename clashing children first.

Undo restores the immediately preceding ledger-wide state during this server session. It saves the undone state and its audit trail as a before-undo backup. Restore and restart clear undo. Use Backups for older changes. Switching branches does not switch databases. Back up before starting beta. Older code cannot read a newer schema.

[Schema v3](../phase3.sql) adds category archive status, transaction merchant and location, allocations and receipt blobs. Historical flows are backfilled. The header references a representative category and reports use the allocation rows. The migration runs on a decrypted memory copy after an encrypted snapshot. Tests used temporary stores only. Phase 3 passed 19 tests and Chrome including copy, splits, search and undo.

## Phase 4 · Planning

Open Income or Expenses. Use Add transaction for a one-time actual, or Add plan for an expectation. Schedules repeat once, weekly, monthly or yearly. Monthly and yearly dates use the original anchor, clamped to the last available day. Set end includes that date. To replace a schedule, end it and create another.

Scheduled amounts never change balances by themselves. Confirm each due occurrence with Receive or Pay, entering the actual net amount and date. The due list groups by expected date. Cash flow uses posting date. A later receipt stays outstanding in earlier as-of reports. Remove a posting to reopen that occurrence. Reopen archived categories and deleted accounts before confirmation. The interface now uses net amounts only. Existing gross data remains in the ledger.

[Schema v4](../phase4.sql) links plans to accounts and categories. A partial unique index allows one live transaction per schedule and due date across edits. Averages include zero days and use complete weeks starting Monday, calendar months and years. Missing complete periods show a dash. All time starts with the first selected-currency posting. Growth uses the previous equal-length interval, with no percentage for a zero baseline. Tests passed for leap dates, clamped months, missing periods, gross validation, repeat submission, edit and reopening. Chrome confirmed the plan workflow. 22 tests passed.

## Phase 5 · Insights and preferences

Choose Custom dates to set both inclusive endpoints through today. Transactions, summaries, due dates and reports use the same period. Account balances carry all activity through the end date. Category definitions, schedules, backups and settings are global within their respective scopes.

Reports shows monthly savings, tracked cash history, category spending and closing balances by account. Opening is the balance before the first selected day. Closing equals opening plus income less spending plus signed exchange and adjustment postings. Transfers cancel. Each month carries its closing into the next month, including inactive months. Boundary months use only selected days. Savings rate is undefined without income. Each report checks the final closing against the ledger. An all-time report starts at the first posted transaction. No debts, property or investments are inferred.

Export monthly CSV writes a plaintext summary in the selected currency. Store it privately. Settings controls widget visibility, default currency and theme for this browser origin. These preferences stay outside ledger backups. The removed Net savings dashboard block stays removed.

26 automated tests passed including month reconciliation, empty periods and encrypted upgrade from v2 with backfilled allocations. JavaScript syntax and the Chrome workflow passed. Browser checks cover custom range display, widget settings and CSV link creation, without saving a file to Downloads. Full visual, keyboard and mobile testing remains open. Mobile and connected services are separate future decisions.
