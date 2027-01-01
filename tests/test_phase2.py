import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database import ROOT, connect
from ledger import snapshot
from storage import Store


class PhaseTwo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "personal.sqlite"
        self.store = Store(self.path)
        self.write("account", name="Cash", opening="120", when="2024-01-01")
        self.write("account", name="Reserve", opening="0", when="2024-01-01")
        self.write("account", "CNY", name="Travel", opening="0", when="2024-01-01")

    def write(self, action, code="EUR", **params):
        self.store.write(action, code, self.store.version, **params)

    def state(self, code="EUR"):
        return self.store.read(currency=code)

    def move(self, kind="transfer", target=2, **params):
        self.write("entry", kind=kind, account=1, target=target,
                   value="100", when="2024-02-01", **params)

    def test_transfer_conservation(self):
        self.move()
        state = self.state()
        self.assertEqual([a["balance"] for a in state["accounts"]], ["2000", "10000"])
        self.assertEqual((state["total"], state["income"], state["spending"]), ("12000","0","0"))
        self.assertEqual(len(state["entries"]), 3)
        self.write("void", id=state["entries"][0]["id"])
        self.assertEqual([a["balance"] for a in self.state()["accounts"]], ["12000", "0"])

    def test_simultaneous_currencies(self):
        self.move("exchange",3,received="765.43")
        result = self.store.read(currency="EUR", compare="CNY,USD,EUR,CNY,ZZZ",
                                 start="2024-02-01",end="2024-02-01")
        views = [result, *result["others"]]
        self.assertEqual([(v["code"],v["total"]) for v in views],
                         [("EUR","2000"),("CNY","76543"),("USD","0")])
        for view in views:
            self.assertEqual(view["start"],view["end"])
            self.assertEqual(view["months"][-1]["closing"],view["total"])
        self.assertEqual(views[1]["entries"][0]["id"],result["entries"][0]["id"])
        self.assertEqual(views[2]["entries"],[])
        self.assertEqual(self.state()["others"],[])

    def test_multi_currency_bulk_atomicity(self):
        self.move("exchange",3,received="765.43")
        key = self.state()["entries"][0]["id"]
        self.write("entry","CNY",kind="adjustment",account=3,value="1",when="2024-02-02")
        other = self.state("CNY")["entries"][0]["id"]
        before = self.path.read_bytes()
        for ids in ({"EUR":[key],"CNY":[key]}, {"CNY":[other],"EUR":[999]}):
            with self.assertRaises(ValueError):
                self.write("bulk",ids=ids,field="void")
            self.assertEqual(self.path.read_bytes(),before)
        self.write("bulk",ids={"EUR":[key],"CNY":[other]},field="void")
        self.assertEqual((self.state()["total"],self.state("CNY")["total"]),("12000","0"))
        self.write("undo")
        self.assertEqual((self.state()["total"],self.state("CNY")["total"]),("2000","76643"))

    def test_comparison(self):
        self.write("entry", kind="income", account=1, category=1, value="7.54",
                   description="Salary", when="2024-01-31")
        self.move()
        self.write("entry", kind="expense", account=1, category=12, value="3.21",
                   description="Rent", when="2024-02-01")
        s = self.store.read(currency="EUR", start="2024-02-01", end="2024-02-01")
        self.assertEqual(s["comparison"], dict(start="2024-01-31", end="2024-01-31",
                                               income="754", expense="0"))
        self.assertEqual((s["income"], s["spending"]), ("0", "321"))

    def test_exchange_edit_and_void(self):
        self.move("exchange", 3, received="750")
        original = self.state("CNY")["entries"][0]
        self.assertEqual(original["rate"], "7.500000")
        self.assertEqual(self.state("CNY")["total"], "75000")
        self.write("edit", "CNY", id=original["id"], kind="exchange", account=1, target=3,
                   value="50", received="375", when="2024-02-02")
        self.assertEqual(self.state()["total"], "7000")
        self.assertEqual(self.state("CNY")["total"], "37500")
        with self.store.open(self.store.unlock(self.path.read_bytes())) as db:
            self.assertEqual(db.execute("SELECT replaces FROM transactions WHERE kind='exchange' AND NOT voided").fetchone()[0], original["id"])
        self.write("void", "CNY", id=self.state("CNY")["entries"][0]["id"])
        self.assertEqual(self.state()["total"], "12000")
        self.assertEqual(self.state("CNY")["total"], "0")

    def test_validation_and_failed_edit(self):
        for kind, target in [("transfer",1),("exchange",2),("transfer",3),("exchange",3)]:
            with self.assertRaises(ValueError):
                self.move(kind,target)
        self.move()
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.write("edit", id=self.state()["entries"][0]["id"], kind="transfer",
                       account=1, target=1, value="20", when="2024-02-01")
        self.assertEqual(self.path.read_bytes(), before)

    def test_precision_and_rate(self):
        for code, scale in [("JPY",0),("KWD",3)]:
            self.store.write("currency","EUR",self.store.version,code=code,decimals=scale)
            self.write("account",code,name="Cash",opening="0",when="2024-01-01")
        with self.assertRaises(ValueError):
            self.move("exchange",4,received="12.1")
        self.move("exchange",5,received="31,125")
        self.assertEqual(self.state("KWD")["total"],"31125")
        self.assertEqual(self.state()["entries"][0]["rate"],"0.311250")

    def test_account_and_adjustment(self):
        with self.assertRaises(ValueError):
            self.write("delete_account",id=1)
        self.write("entry",account=1,kind="adjustment",description=" ",value="-120",when="2024-01-02")
        self.assertEqual(self.state()["entries"][0]["description"],"Balance Adjustment")
        self.write("delete_account",id=1)
        self.assertEqual(len(self.state()["accounts"]),1)
        with self.assertRaises(ValueError):
            self.write("void",id=1)
        self.write("reopen",id=1)
        self.assertEqual(len(self.state()["accounts"]),2)

    def test_backup_restore_and_rollback(self):
        self.assertEqual(len(self.store.backups()),1)
        self.write("backup")
        name = self.store.backups()[0]
        self.move("exchange",3,received="750")
        self.write("restore",name=name)
        self.assertEqual(self.state("CNY")["total"],"0")
        self.write("restore",name=self.store.backups()[0])
        self.assertEqual(self.state("CNY")["total"],"75000")
        self.assertFalse(self.path.read_bytes().startswith(b"SQLite"))
        self.assertEqual(Store(self.path).read(currency="EUR")["total"],"2000")

    def test_corrupt_backup_and_stale_write(self):
        name = self.store.backups()[0]
        path = self.store.folder / name
        path.write_bytes(path.read_bytes()[:100])
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            self.write("restore",name=name)
        with self.assertRaises(ValueError):
            self.store.write("void","EUR","stale",id=1)
        self.assertEqual(self.path.read_bytes(),before)

    def test_failed_replace(self):
        before = self.path.read_bytes()
        with patch("storage.os.replace",side_effect=OSError("interrupted")), self.assertRaises(OSError):
            self.move()
        self.assertEqual(self.path.read_bytes(),before)

    def test_verify_every_currency_without_writing(self):
        self.store.write("currency","EUR",self.store.version,code="KWD",decimals=3)
        self.write("account","KWD",name="Cash",opening="12,345",when="2024-01-01")
        before = self.path.read_bytes()
        backups = self.store.backups()
        expected = ["CNY", "EUR", "KWD", "USD"]
        with patch("storage.snapshot", wraps=snapshot) as read:
            self.assertEqual(self.store.verify_currencies(), expected)
            self.assertEqual([call.args[1] for call in read.call_args_list], expected)
        self.assertEqual(self.state("KWD")["total"], "12345")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.store.backups(), backups)

    def test_verification_reports_non_euro_failure(self):
        def verify(db, code):
            if code == "USD":
                raise ValueError("Invalid report.")
            return snapshot(db, code)

        with patch("storage.snapshot", side_effect=verify), self.assertRaisesRegex(ValueError, "USD"):
            self.store.verify_currencies()

    def test_phase_one_migration(self):
        path = self.path.with_name("old.sqlite")
        with closing(connect(path)) as db:
            db.executescript((ROOT / "schema.sql").read_text() + """
                INSERT INTO accounts VALUES(1,'Cash','EUR');
                INSERT INTO transactions VALUES(1,'2024-01-01','adjustment','Start',NULL,0);
                INSERT INTO postings VALUES(1,1,123);
                INSERT INTO accounts VALUES(2,'Travel','USD');
                INSERT INTO transactions VALUES(2,'2024-01-01','adjustment','Start',NULL,0);
                INSERT INTO postings VALUES(2,2,456);
            """)
        old = path.read_bytes()
        store = Store(path)
        self.assertEqual(store.verify_currencies(), ["CNY", "EUR", "USD"])
        self.assertEqual(store.read(currency="USD")["total"],"456")
        self.assertEqual(store.read(currency="EUR")["total"],"123")
        self.assertEqual(store.unlock((store.folder/store.backups()[0]).read_bytes()),old)
        store.write("restore","EUR",store.version,name=store.backups()[0])
        self.assertEqual(store.read(currency="EUR")["total"],"123")
