BEGIN IMMEDIATE;
CREATE TABLE new_postings(
 tx INTEGER REFERENCES transactions, account INTEGER REFERENCES accounts,
 minor INTEGER NOT NULL, opening INTEGER NOT NULL DEFAULT 0 CHECK(opening IN (0,1)),
 CHECK(minor<>0 OR opening=1), PRIMARY KEY(tx,account)
) STRICT;
-- Recognize old opening adjustments only with the matching account creation audit.
INSERT INTO new_postings
SELECT p.tx,p.account,p.minor, t.kind='adjustment' AND t.description='Opening balance'
 AND EXISTS(SELECT 1 FROM audit a JOIN audit b ON b.id=a.id+1
            WHERE a.entity='account' AND a.action='create' AND a.record_id=p.account
              AND b.entity='transaction' AND b.action='create' AND b.record_id=p.tx)
FROM postings p JOIN transactions t ON t.id=p.tx;
DROP TABLE postings;
ALTER TABLE new_postings RENAME TO postings;
PRAGMA user_version=5;
