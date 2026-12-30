BEGIN IMMEDIATE;
CREATE TABLE plans(
 id INTEGER PRIMARY KEY, account INTEGER NOT NULL REFERENCES accounts, kind TEXT NOT NULL,
 category INTEGER NOT NULL, description TEXT NOT NULL, first_day TEXT NOT NULL,
 frequency TEXT NOT NULL CHECK(frequency IN ('once','weekly','monthly','yearly')),
 net INTEGER NOT NULL CHECK(net>0), gross INTEGER CHECK(gross>=net),
 through TEXT, FOREIGN KEY(category,kind) REFERENCES categories(id,kind)
) STRICT;
ALTER TABLE transactions ADD COLUMN gross INTEGER CHECK(gross>0);
ALTER TABLE transactions ADD COLUMN plan INTEGER REFERENCES plans;
ALTER TABLE transactions ADD COLUMN due TEXT;
CREATE UNIQUE INDEX one_settlement ON transactions(plan,due) WHERE voided=0;
PRAGMA user_version=4;
