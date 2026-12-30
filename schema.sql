CREATE TABLE currencies(code TEXT PRIMARY KEY, decimals INTEGER NOT NULL CHECK(decimals=2)) STRICT;
INSERT INTO currencies VALUES ('EUR',2),('USD',2),('CNY',2);
CREATE TABLE accounts(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, currency TEXT NOT NULL REFERENCES currencies,
 UNIQUE(currency,name COLLATE NOCASE)
) STRICT;
CREATE TABLE categories(
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('income','expense')),
 name TEXT NOT NULL, parent INTEGER REFERENCES categories,
 UNIQUE(id,kind), FOREIGN KEY(parent,kind) REFERENCES categories(id,kind)
) STRICT;
CREATE TABLE transactions(
 id INTEGER PRIMARY KEY, day TEXT NOT NULL, kind TEXT NOT NULL,
 description TEXT NOT NULL, category INTEGER, voided INTEGER NOT NULL DEFAULT 0 CHECK(voided IN (0,1)),
 FOREIGN KEY(category,kind) REFERENCES categories(id,kind),
 CHECK((kind='adjustment' AND category IS NULL) OR
       (kind IN ('income','expense') AND category IS NOT NULL))
) STRICT;
CREATE TABLE postings(
 tx INTEGER REFERENCES transactions, account INTEGER REFERENCES accounts,
 minor INTEGER NOT NULL CHECK(minor<>0), PRIMARY KEY(tx,account)
) STRICT;
CREATE TABLE audit(
 id INTEGER PRIMARY KEY, entity TEXT NOT NULL, record_id INTEGER NOT NULL,
 action TEXT NOT NULL, details TEXT NOT NULL, created_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
PRAGMA user_version=1;
