import unittest

from database import connect, initialize
from ledger import command, snapshot


class Reports(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)
        for currency,name,value in [("EUR","Cash","10"),("EUR","Bank","0"),("USD","Travel","0")]:
            command(self.db,"account",currency,name=name,opening=value,when="2023-12-30")
        for kind,day,value,extra in [
                ("income","2024-01-15","100",dict(category=1)),
                ("transfer","2024-01-17","30",dict(target=2)),
                ("exchange","2024-03-01","20",dict(target=3,received="25")),
                ("expense","2024-03-02","40",dict(category=12)),
                ("adjustment","2024-03-02","-3",{}),
                ("income","2024-03-03","999",dict(category=1))]:
            command(self.db,"entry","EUR",account=1,kind=kind,when=day,description=kind,value=value,**extra)

    def test_partial_and_empty_months(self):
        state=snapshot(self.db,"EUR","2024-01-15","2024-03-02")
        jan,feb,mar=state["months"]
        self.assertEqual((jan["opening"],jan["rate"],jan["closing"]),("1000","100.0","11000"))
        self.assertEqual((feb["opening"],feb["closing"],feb["rate"]),("11000","11000",None))
        self.assertEqual((mar["closing"],mar["savings"],mar["exchange"],mar["adjustment"]),
                         ("4700","-4000","-2000","-300"))
        self.assertEqual(sum(int(a["balance"]) for a in state["accounts"]),4700)
        self.assertEqual(state["savings"],"6000")
        self.assertEqual(snapshot(self.db,"USD")["months"][0]["exchange"],"2500")

    def test_invalid_dates(self):
        with self.assertRaises(ValueError):
            snapshot(self.db,"EUR","2024-02-01","2024-01-01")

    def test_no_activity(self):
        row=snapshot(self.db,"EUR","2024-02-29","2024-02-29")["months"][0]
        self.assertEqual(row["opening"],row["closing"])
        self.assertEqual(row["savings"],"0")
