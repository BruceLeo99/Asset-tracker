import sqlite3
import unittest

from database import ROOT, connect, initialize
from ledger import command, snapshot


class Functions(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)

    def save(self, action, code="EUR", **params):
        with self.db:
            command(self.db, action, code, **params)

    def test_currency_scoped_openings(self):
        self.save("account", name="Savings", when="2024-01-01")
        self.save("account", "USD", name="Savings", when="2024-01-01", opening="123.40")
        self.save("account", name="Current", when="2024-01-02", opening="")
        with self.assertRaises(sqlite3.IntegrityError):
            self.save("account", name="savings", when="2024-01-01")
        euro = snapshot(self.db, "EUR")
        dollar = snapshot(self.db, "USD")
        self.assertEqual((euro["total"],dollar["total"]),("0","12340"))
        self.assertEqual([t["minor"] for t in euro["entries"]],["0","0"])
        self.assertEqual(dollar["income"],"0")
        for t in euro["entries"]+dollar["entries"]:
            self.assertEqual((t["kind"], t["description"]), ("opening","Account opening"))
        with self.assertRaises(ValueError):
            self.save("entry",account=1,kind="adjustment",value="0",when="2024-01-01")

    def test_batch_rollback_and_independent_changes(self):
        self.save("account", name="A", when="2024-01-01")
        row = dict(kind="expense",description="Rent",value="10.50",category=12,account=1,when="2024-01-01")
        with self.assertRaisesRegex(ValueError,"#2"):
            self.save("batch",entries=[row,dict(row,value="0")])
        self.assertEqual(snapshot(self.db,"EUR")["total"],"0")
        self.save("batch",entries=[row,dict(row,description="Electricity",value="5.10")])
        state = snapshot(self.db,"EUR")
        self.assertEqual(len(state["entries"]),3)
        self.assertEqual(state["spending"],"1560")
        self.save("void",id=state["entries"][0]["id"])
        self.assertEqual(snapshot(self.db,"EUR")["spending"],"1050")

    def test_pairwise_summary_and_dates(self):
        for name in "ABC":
            self.save("account", name=name, when="2024-01-01")
        for src,dst,value,when in [(1,2,"1000","2024-01-01"),(2,1,"200","2024-01-02"),
                                   (3,2,"50","2024-01-03")]:
            self.save("entry",kind="transfer",account=src,target=dst,value=value,when=when)
        def transfers(start,end):
            return snapshot(self.db,"EUR",start,end)["movements"]["transfers"]
        first = transfers("2024-01-01","2024-01-02")
        self.assertEqual(len(first["rows"]),2)
        self.assertNotIn("total",first)
        self.assertEqual(first["summary"],[dict(source=1,target=2,amount="80000")])
        self.assertEqual(transfers("2024-01-02","2024-01-03")["summary"],
                         [dict(source=2,target=1,amount="20000"),dict(source=3,target=2,amount="5000")])

    def test_migration_only_relabels_verified_opening(self):
        db=connect(":memory:")
        self.addCleanup(db.close)
        for file in ("schema.sql","migration.sql","phase3.sql","phase4.sql"):
            db.executescript((ROOT/file).read_text())
        db.executescript("""
            INSERT INTO accounts VALUES(1,'Cash','EUR',0);
            INSERT INTO transactions(id,kind,day,description) VALUES
              (1,'adjustment','2024-01-01','Opening balance'),(2,'adjustment','2024-01-02','Opening balance');
            INSERT INTO postings VALUES(1,1,100),(2,1,200);
            INSERT INTO audit(entity,record_id,action,details) VALUES
              ('account',1,'create','{}'),('transaction',1,'create','{}'),('transaction',2,'create','{}');
        """)
        initialize(db)
        initialize(db)
        state=snapshot(db,"EUR")
        self.assertEqual(state["total"],"300")
        self.assertEqual([t["kind"] for t in state["entries"]],["adjustment","opening"])
