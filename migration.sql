BEGIN IMMEDIATE;
CREATE TABLE updated_currencies(code TEXT PRIMARY KEY, decimals INTEGER NOT NULL CHECK(decimals BETWEEN 0 AND 4)) STRICT;
INSERT INTO updated_currencies SELECT * FROM currencies;
DROP TABLE currencies;
ALTER TABLE updated_currencies RENAME TO currencies;

ALTER TABLE accounts ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0 CHECK(deleted IN (0,1));
CREATE TABLE updated_transactions(
 id INTEGER PRIMARY KEY, day TEXT NOT NULL, kind TEXT NOT NULL,
 description TEXT NOT NULL, category INTEGER, voided INTEGER NOT NULL DEFAULT 0 CHECK(voided IN (0,1)),
 replaces INTEGER UNIQUE REFERENCES updated_transactions(id),
 FOREIGN KEY(category,kind) REFERENCES categories(id,kind),
 CHECK((kind IN ('adjustment','transfer','exchange') AND category IS NULL) OR
       (kind IN ('income','expense') AND category IS NOT NULL))
) STRICT;
INSERT INTO updated_transactions SELECT *,NULL FROM transactions;
DROP TABLE transactions;
ALTER TABLE updated_transactions RENAME TO transactions;
PRAGMA user_version=2;
