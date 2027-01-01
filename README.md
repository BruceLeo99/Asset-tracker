# Asset Tracker · Beta · Phases 1–5

One codebase runs on Windows and Ubuntu. Use Python 3.12+ with SQLite 3.37+ and sqlite3 serialization support. The app runs offline.

## Ubuntu

Tested with Ubuntu 24.04.2 under WSL 2, system Python 3.12.3, SQLite 3.45.1 and cryptography 41.0.7. From the project directory, check the installed dependencies and start the demo.

```bash
/usr/bin/python3 -c "import sqlite3, cryptography; print(sqlite3.sqlite_version, cryptography.__version__)"
/usr/bin/python3 server.py --demo
```

Open [the demo](http://127.0.0.1:8766/). Run `/usr/bin/python3 server.py` for [your personal ledger](http://127.0.0.1:8765/). Ubuntu needs the Python package provided by `python3-cryptography`. A virtual environment may hide this system package. The app never installs dependencies.

Linux keeps `personal.sqlite`, `demo.sqlite` and the `backups/` directory in `~/.local/share/asset-tracker/`. The matching keys live in `~/.config/asset-tracker/personal.key` and `~/.config/asset-tracker/demo.key`. Use the same non-root Linux user each time. **Back up each key separately and privately.** Keep it owned by your account with permissions 600. Anyone with both files can read the ledger. Losing a key makes the corresponding database and backups unreadable.

Windows and Ubuntu use separate ledgers even in a shared WSL checkout. Git does not synchronize records. A Windows-encrypted file cannot be opened on Ubuntu or vice versa.

## Windows

Run in PowerShell. No third-party Python packages are needed.

| Purpose | Command | Open in a browser | Encrypted file |
|---|---|---|---|
| Personal | `python server.py` | http://127.0.0.1:8765/ | data/personal.sqlite |
| Sample data | `python server.py --demo` | http://127.0.0.1:8766/ | data/demo.sqlite |

Keep the terminal open. Stop with Ctrl+C. Both ledgers persist independently. Demo records are seeded once. Choose All time for older samples.

**Before using beta** stop the old server. Git branches on the same platform share the ledger directory. Beta automatically backs up and upgrades each older ledger on its first launch. Older versions cannot open the upgraded file. Try the demo first.

## New in beta

See the [beta guide](docs/beta.md) for detailed behavior and limits. Read [From command prompt to database](docs/walkthrough.md) to follow the code.

- **Add transaction → Add more transactions** saves each entry separately in one atomic operation. A failed line cancels the entire submission. Undo covers the last change during the current session, including an entire batch.
- **Income and Expenses** track expected and actual payments, recurring schedules, net income, averages and growth. Confirm payments to change balances.
- **Language** in the header changes the main interface and is remembered in this browser. English, Simplified Chinese, French, Italian, Spanish, Russian, Hindi, Hungarian, Polish, Dutch and German are available. Ledger data, category names, CSV headers, some guidance and validation messages stay in their original language.
- **Reports and Settings** add custom dates, monthly savings and tracked net worth, CSV export and browser-local widget preferences. Downloaded receipts and CSV files are outside encrypted storage.

## Using the ledger

- Open the **currency menu** in the header and check each currency you want to see. Balances, income and spending stay separate across all pages. **Active currency** sets the currency for the header's add button. Choose **Only** beside a code to return to a single currency.
- On **Transactions**, check any combination of types, accounts and categories. A row must match at least one choice in each menu you use. Choose **All types**, **All accounts** or **All categories** to clear that menu.
- Select a currency, or use **+** beside the selector to register a unique three-letter code with 0–4 decimal places. Confirm the scale before saving. Currency definitions are permanent. EUR and USD can each have an independent Savings account. Each new account records **Account opening**, even if the amount is blank or zero.
- Enter income and spending as positive amounts. Adjustments use signed changes. A blank adjustment description becomes **Balance Adjustment**.
- Use a dot or comma for decimals. For example, `1234.50` and `1234,50` mean the same amount. Omit thousands separators. You can enter up to 12 whole digits and as many fractional digits as the currency permits, up to four. The empty or malformed amount message follows the selected language.
- Under **Add transaction**, choose Transfer for same-currency accounts or Currency exchange for different currencies. Create both accounts first. Enter positive source and received amounts for exchange. The rate is calculated automatically.
- **Edit** saves a revision. Removing or editing a movement affects both accounts. Earlier revisions remain in the audit history. Reload stale tabs before saving.
- **Accounts → Delete** requires a zero current balance and no open plans. If a date filter shows a different balance, the Accounts page also shows the current amount. Under **Deleted accounts**, choose **View history** for all transactions or **Reopen** to use the account again. A deleted name remains reserved. No transaction history is removed.
- **Dashboard → Transfers and exchanges** lists dated movements. Use **Transaction summary** on each card to see net transfers by account pair or amounts sent and received by currency pair. **Show transactions** returns that card to the individual records. Toggle the panel under **Settings**.
- **Analytics** groups spending by category and income by source. It compares each filtered period with the immediately preceding equal number of days. All time has no comparison. Monthly cash flow counts only the selected days in each active month. Transfers, exchanges and adjustments are excluded. The dashboard shows income and spending alongside balance history.

## Backup and recovery

Windows DPAPI protects the database and backups for the current Windows profile. Keep access to that profile and machine. Ubuntu uses AES-256-GCM and the matching Linux key described above. There is no app password. Other processes running as you or clients accessing the running local server may read your data. Use a trusted desktop.

On first launch, older files are upgraded automatically after a verified encrypted migration backup. Stop the app before running `python server.py --migrate-only` for personal data or `python server.py --demo --migrate-only` for demo data. The command applies any pending upgrades, checks every currency registered in that ledger, prints the verified codes and exits without serving the app. Never open these encrypted files in a raw SQLite editor.

The first successful change of each local day saves the previous ledger. Use **Backups → Back up now** for a dated snapshot including today's changes. The Backups page covers every currency in the open ledger. Select **Restore** to replace the entire ledger after validation. A before-restore snapshot preserves the state you are leaving. Restore that snapshot to roll back. Backups accumulate under `backups/personal/` or `backups/demo/` inside the platform's ledger directory. No automatic pruning or off-device copy is performed.

If the live file is unreadable, stop the server. Preserve the damaged file separately, then copy a known good encrypted .atb snapshot into the matching live file path above and restart with the original Windows profile or the matching Ubuntu key. Use the in-app restore for a migration snapshot. Older plaintext copies elsewhere are outside this migration.

## Verification

Run `python -B -m unittest discover -s tests -v` on Windows or `/usr/bin/python3 -B -m unittest discover -s tests -v` on Ubuntu. All 44 tests run on Linux, with four Linux-specific tests skipped on Windows. The optional `browser_check.py` uses installed Chrome or Chromium and a disposable encrypted demo and profile. Full accessibility and responsive visual testing remain open.

See [architecture and financial rules](docs/architecture.md), [base schema](schema.sql), [Phase 2 migration](migration.sql) and [milestones](docs/roadmap.md). The original requirements below cover the full product.

# 1. Basic idea:

Develop a personal finance and asset tracking web application that allows
users to manage their income, expenses, savings, and overall financial situation in one place.

The application should help users answer the following questions:

- How much money do I currently have?
- Where is my money distributed?
- How much money am I earning and spending?
- What am I spending my money on?
- How much money am I saving?
- How is my net worth developing over time?

The application should prioritize simplicity, privacy, ease of use,
customizability and informative data visualization.

The application should also allow users to switch between currencies and each currencies should work _independently_.


# 2. UI and layout

## 2.1 UI

- Web-based application accessible through a browser.
    - Start with the PC only, we can expand the idea to mobile phone later.
- Modern, minimalistic financial dashboard.
    - Support both light mode and dark mode.
- Collapsible navigation sidebar.
- Interactive charts with hover information.
- Customizable dashboard widgets.
- Global date range selector.
- Global display currency selector.
- Quick-add button for recording transactions.
    - Transactions can be one of the five types:
        - Earning: any sources of income
        - Spending
        - Transfer between accounts: money that is transferred between each account (e.g.: from regular pocket money to saving)
        - Currency exchange
        - Balance adjustment
    - Each transaction is marked with a different colour

- For all applicable widgets, support the following time intervals.
    - Today
    - This week
    - This month
    - This quarter
    - This year
    - Last 7 days
    - Last 30 days
    - Last 12 months
    - All time
    - Custom date range

## 2.2 Navigation sidebar

- Dashboard (Home)
- Transactions
- Accounts (For different purpose of savings)
- Income
- Expenses
- Analytics
- Reports
- Settings
 
# 3. transaction managements

## 3.1 Income
Track income by source, frequency, account and time period.

Default income categories:

- Salary
- Part-time employment
- Freelancing
- Research grants and scholarships
- Business income
- Rental income
- Interest
- Dividends
- Gifts
- Government benefits
- Other

Functions:

- Create custom income categories.
- Record recurring and one-time income.
- Distinguish gross income from net income.
- Track expected versus received income.
- Analyze income growth over time.
- Calculate average daily, weekly, monthly and yearly income.
- Visualize income distribution by source.

## 3.2 Expense
Track expenses by category, account, merchant, location and time period.

Default expense categories:

- Housing
    - Rent
    - Electricity
    - Water
    - Gas
    - Internet
    - Maintenance

- Food and drinks
    - Groceries
    - Restaurants
    - Coffee
    - Food delivery

- Transportation
    - Public transportation
    - Train
    - Flight
    - Fuel
    - Parking
    - Vehicle maintenance

- Healthcare
    - Health insurance
    - Medication
    - Medical appointments

- Entertainment
    - Events
    - Nightlife
    - Hobbies
    - Sports
    - Subscriptions

- Shopping
    - Clothing
    - Electronics
    - Household products

- Education
    - Books
    - Courses
    - Tuition

- Travel
    - Accommodation
    - Transportation
    - Tourist attractions

- Administration
    - Residence permits
    - Government fees
    - Banking fees

- Taxes
- Gifts
- Other

Allow users to create, rename, merge and archive categories
and subcategories.

## 3.3 Transfer between accounts
Allow users to transfer money between active account to saving account, or to an account with different currency, and vice versa. 

An in-between transfer is considered a different category because the money is not spent to anywhere else. 

The transfer between accounts is added manally by the user, and the amounts between two accounts shall be adjusted automatically. E.g.: if an user transfers 50 euros from _saving_ to _active_, then:
- mark _saving_ as -50
- mark _active_ as +50

## 3.4 Currency exchange
Allow users to manually type in information of currency exchange. 

To make a currency exchange, users shall fill in and define the following information:
- source: The source currency that the users exchange from (including from which account)
- target: The target currency that the users exchange to (including to which account)
- source amount: The amount of source currency that the users spent to change
- target amount: The amount of target currency that the users received 

Important to note thtat there is _no need_ to let users enter the exchange rate, because exchange rate is highly dynamic, the goal is to care the ultimate source and target amounts only. 

The exchange rate shall be calculated by the amounts that users typed in.

E.g.:
Suppose a user converted 100 EUR to 750 CNY, from EUR saving account to CNY active account (assume the user is on a vacation and just withdrew 100 EUR), then, in the app. the user should fill in:
- 100 EUR as source from EUR saving account
- 750 CNY as target to CNY active account

Then,
- App deducts 100 EUR from EUR saving
- App adds 100 CNY to CNY active
- App calculates and records that the exchange rate was: 1 EUR = 7.5 CNY.



## 3.4 Balance Adjustment
Allow users to manually adjust the balance of any of their accounts.

Adjust by manually typing in an amount, where positive stands for adding money, and negative stands for subsctracting money. 

Users should have full control of each balance adjustment, any adjustment can be added or deleted, and the amount of money in each account shall be dynamically adjusted.

## 3.5 Functions of each transaction

- Add, edit and delete transactions.
- Duplicate existing transactions.
- Bulk edit transactions.
- Search, sort and filter transactions.
- Split one transaction into multiple categories.
- Attach receipts.
- Detect potential duplicate transactions.
- Undo accidental changes.

# 4. Technical requirements
- The application should run locally and be accessible through a browser.
- The application should work offline for all core features.
- Store financial data locally in a persistent SQLite database.
- No mandatory cloud services or external accounts.
- External API integrations should be optional.
- Use decimal arithmetic or integer minor units for monetary calculations.
- Avoid floating-point arithmetic for financial records.
- Separate frontend, backend, database and business logic.
- Implement input validation and meaningful error messages.
- Support database backup and restoration based on the dates.
- Maintain an audit history of financial record modifications.
- Provide realistic sample data for development and demonstration.
- Keep sample data separate from actual user data.
