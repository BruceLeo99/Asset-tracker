import json
import sqlite3
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path

from database import connect, initialize
from ledger import amount, command, snapshot
from server import Handler, ThreadingHTTPServer, Store


class LedgerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.sqlite"
        self.db = connect(self.path)
        self.addCleanup(self.db.close)
        initialize(self.db)
        with self.db:
            command(self.db, "account", "EUR", name="Cash", opening="10", when="2024-01-01")

    def entry(self, kind, value, category=None):
        with self.db:
            command(self.db, "entry", "EUR", kind=kind, value=value, category=category,
                    account=1, description="Test", when="2024-02-29")

    def test_exact_input(self):
        self.assertEqual(amount("999999999999.99"), 99999999999999)
        for value in ["1.001", "1,001", "0", "-2", "1e2", "inf", 0.1, "1000000000000"]:
            with self.assertRaises(ValueError):
                amount(value)

    def test_decimal_separators(self):
        for separator in (".", ","):
            self.assertEqual(amount("1" + separator + "23"), 123)
            self.assertEqual(amount("-0" + separator + "5", signed=True), -50)
            self.assertEqual(amount("999999999999" + separator + "9999", scale=4), 9999999999999999)
            with self.assertRaisesRegex(ValueError, "0 decimal places"):
                amount("1" + separator + "0", scale=0)

    def test_empty_or_malformed_amount(self):
        message = "Amount cannot be empty. Enter up to 12 digits and up to four decimals."
        for value in ("", " ", None, "1,234.56", "1.234,56", "1,,2", "1.2.3", "1,",
                      "1 000,00", "0,12345", "1234567890123,1"):
            with self.subTest(value=value), self.assertRaises(ValueError) as error:
                amount(value, scale=4)
            self.assertEqual(str(error.exception), message)

    def test_period_and_carry(self):
        self.entry("income", "0.10", 1)
        self.entry("income", "0.20", 1)
        self.entry("expense", "0.04", 12)
        self.entry("adjustment", "-1")
        s = snapshot(self.db, "EUR", "2024-02-29", "2024-02-29")
        self.assertEqual((s["income"], s["spending"], s["savings"], s["total"]), ("30","4","26","926"))
        self.assertEqual(snapshot(self.db, "EUR", end="2024-02-28")["total"], "1000")
        self.assertEqual(snapshot(self.db, "EUR", "2024-03-01")["entries"], [])

    def test_rollback(self):
        for kind, value, category in [("expense","1",1),("adjustment","0",None),("income","-1",1)]:
            with self.assertRaises(ValueError):
                self.entry(kind, value, category)
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            command(self.db, "account", "EUR", name="cash", opening="1", when="2024-01-01")
        self.assertEqual(self.db.execute("SELECT count(*) FROM audit").fetchone()[0], 2)

    def test_isolation_and_void(self):
        with self.db:
            command(self.db, "account", "CNY", name="Cash", opening="750", when="2024-01-01")
        with self.assertRaises(ValueError), self.db:
            command(self.db, "void", "CNY", id=1)
        with self.db:
            command(self.db, "void", "EUR", id=1)
        with self.assertRaises(ValueError), self.db:
            command(self.db, "void", "EUR", id=1)
        db = connect(self.path)
        self.addCleanup(db.close)
        initialize(db)
        self.assertEqual(snapshot(db,"EUR")["total"],"0")
        self.assertEqual(snapshot(db,"CNY")["total"],"75000")
        self.assertEqual(db.execute("SELECT count(*) FROM audit WHERE action='void'").fetchone()[0], 1)
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_demo(self):
        db = connect(":memory:")
        self.addCleanup(db.close)
        initialize(db, True)
        initialize(db, True)
        self.assertEqual(snapshot(db,"EUR")["total"], "1434380")
        self.assertEqual(snapshot(self.db,"EUR")["total"], "1000")

    def test_api(self):
        server = ThreadingHTTPServer(("127.0.0.1",0), Handler)
        self.db.close()
        server.store = Store(self.path)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        client = HTTPConnection(*server.server_address, timeout=5)
        self.addCleanup(client.close)
        for path, status in [("/",200),("/app.js",200),("/style.css",200),("/data/personal.sqlite",404)]:
            client.request("GET",path)
            self.assertEqual(client.getresponse().status,status)
        for origin, status in [({"Origin":"https://example.org"},403),({},200),({},400)]:
            client.request("POST","/api",json.dumps(dict(action="void",currency="EUR",id=1,version=server.store.version)),
                           {"Content-Type":"application/json", **origin})
            self.assertEqual(client.getresponse().status,status)
        client.request("GET","/api?currency=EUR")
        self.assertEqual(json.load(client.getresponse())["total"],"0")
