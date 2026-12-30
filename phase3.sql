BEGIN IMMEDIATE;
ALTER TABLE categories ADD COLUMN archived INTEGER NOT NULL DEFAULT 0;
ALTER TABLE transactions ADD COLUMN merchant TEXT NOT NULL DEFAULT '';
ALTER TABLE transactions ADD COLUMN location TEXT NOT NULL DEFAULT '';
CREATE TABLE allocations(
 tx INTEGER REFERENCES transactions, category INTEGER REFERENCES categories,
 minor INTEGER NOT NULL CHECK(minor>0), PRIMARY KEY(tx,category)
) STRICT;
INSERT INTO allocations SELECT id,category,abs(minor) FROM transactions JOIN postings ON id=tx WHERE category IS NOT NULL;
CREATE TABLE receipts(tx INTEGER PRIMARY KEY REFERENCES transactions, name TEXT NOT NULL, content BLOB NOT NULL) STRICT;
PRAGMA user_version=3;
