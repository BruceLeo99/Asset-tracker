import tempfile
import unittest
from pathlib import Path
from storage import Store
from database import ROOT, connect


class Managed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(Path(folder.name)/"test.sqlite")
        self.save("account", name="Cash", opening="0", when="2024-01-01")
        self.flow = dict(kind="income", description="Job", value="10", account=1, category=1,
                         when="2024-02-01", merchant="Office", location="Berlin",
                         parts=[dict(category=1,value="7"),dict(category=2,value="3")])

    def save(self, action, **p):
        self.store.write(action,"EUR",self.store.version,**p)

    def state(self):
        return self.store.read(currency="EUR")

    def test_splits(self):
        with self.assertRaises(ValueError):
            self.save("entry", **dict(self.flow,value="11"))
        self.save("entry", **self.flow)
        self.save("category", kind="income", op="merge", key=1, target=2)
        self.assertEqual(self.state()["entries"][0]["parts"], [dict(category=2,minor="1000")])
        self.save("undo")
        self.assertEqual(len(self.state()["entries"][0]["parts"]),2)

    def test_bulk(self):
        for _ in range(2):
            self.save("entry",**self.flow)
        self.assertTrue(self.state()["entries"][0]["possibleDuplicate"])
        with self.assertRaises(ValueError):
            self.save("bulk",ids=[2,99],field="void")
        self.assertEqual(self.state()["total"],"2000")
        self.save("bulk",ids=[2,3],field="merchant",value="Client")
        self.assertEqual([e["merchant"] for e in self.state()["entries"] if not e["opening"]],["Client"]*2)

    def test_receipt_restore(self):
        receipt=dict(name="work.pdf",content="JVBERi0xLjQ=")
        self.save("entry",**self.flow,receipt=receipt)
        self.save("backup")
        name=self.store.backups()[0]
        self.save("void",id=2)
        self.save("restore",name=name)
        self.assertEqual(self.store.receipt(2),receipt)
        self.assertFalse(self.state()["undo"])

    def test_encrypted_phase_two_upgrade(self):
        db=connect(":memory:")
        self.addCleanup(db.close)
        db.executescript((ROOT/"schema.sql").read_text())
        db.executescript((ROOT/"migration.sql").read_text())
        db.executescript("""
            INSERT INTO accounts VALUES(1,'Cash','EUR',0);
            INSERT INTO categories VALUES(1,'income','Interest',NULL);
            INSERT INTO transactions VALUES(1,'2024-01-01','income','Interest',1,0,NULL);
            INSERT INTO postings VALUES(1,1,123);
        """)
        path=self.store.path.with_name("legacy.sqlite")
        encrypted=self.store.protect(db.serialize())
        path.write_bytes(encrypted)
        upgraded=Store(path)
        self.assertEqual((upgraded.folder/upgraded.backups()[0]).read_bytes(),encrypted)
        state=upgraded.read(currency="EUR")
        self.assertEqual(state["entries"][0]["parts"],[dict(category=1,minor="123")])
        self.assertEqual(state["total"],"123")
