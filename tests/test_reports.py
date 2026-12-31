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
        self.assertEqual(snapshot(self.db,"USD","2024-03-01","2024-03-31")["months"][0]["exchange"],"2500")

    def test_invalid_dates(self):
        with self.assertRaises(ValueError):
            snapshot(self.db,"EUR","2024-02-01","2024-01-01")

    def test_no_activity(self):
        row=snapshot(self.db,"EUR","2024-02-29","2024-02-29")["months"][0]
        self.assertEqual(row["opening"],row["closing"])
        self.assertEqual(row["savings"],"0")

    def test_movements_by_direction_and_currency(self):
        for code,source,target,amount,received in [
                ("EUR",1,3,"10","12.50"), ("USD",3,1,"5","4")]:
            command(self.db,"entry",code,kind="exchange",account=source,target=target,
                    when="2024-03-02",value=amount,received=received)
        command(self.db,"entry","EUR",kind="transfer",account=1,target=2,
                when="2024-03-02",value="7")
        command(self.db,"entry","EUR",kind="transfer",account=2,target=1,
                when="2024-03-02",value="5")
        movements=snapshot(self.db,"EUR")["movements"]
        self.assertNotIn("total",movements["transfers"])
        self.assertEqual([r["amount"] for r in movements["transfers"]["rows"]],["500","700","3000"])
        self.assertEqual(movements["transfers"]["summary"],[dict(source=1,target=2,amount="3200")])
        self.assertNotIn("total", movements["outgoing"])
        self.assertNotIn("total", movements["incoming"])
        self.assertEqual(movements["outgoing"]["rows"],[
            dict(code="USD",local="1000",foreign="1250",source=1,target=3,day="2024-03-02"),
            dict(code="USD",local="2000",foreign="2500",source=1,target=3,day="2024-03-01")])
        self.assertEqual(movements["incoming"]["rows"],[
            dict(code="USD",local="400",foreign="500",source=3,target=1,day="2024-03-02")])
        self.assertEqual(movements["outgoing"]["summary"],[dict(code="USD",local="3000",foreign="3750")])
        self.assertEqual(movements["incoming"]["summary"],[dict(code="USD",local="400",foreign="500")])
        selected=snapshot(self.db,"USD","2024-03-01","2024-03-01")["movements"]
        self.assertEqual(selected["incoming"]["summary"],[dict(code="EUR",local="2500",foreign="2000")])
        self.assertEqual(selected["outgoing"],dict(rows=[],summary=[]))
        self.assertEqual(selected["transfers"]["rows"],[])

    def test_exchange_summary_keeps_pairs_and_precision_separate(self):
        command(self.db,"currency","EUR",code="JPY",decimals=0)
        command(self.db,"account","JPY",name="Cash",when="2024-01-01")
        command(self.db,"entry","EUR",account=1,target=4,kind="exchange",
                when="2024-03-02",value="10.05",received="1600")
        outgoing=snapshot(self.db,"EUR")["movements"]["outgoing"]
        self.assertEqual(outgoing["summary"],[dict(code="JPY",local="1005",foreign="1600"),
                                              dict(code="USD",local="2000",foreign="2500")])
        command(self.db,"void","JPY",id=snapshot(self.db,"JPY")["entries"][0]["id"])
        remaining=snapshot(self.db,"EUR")["movements"]["outgoing"]
        self.assertEqual(remaining["rows"],outgoing["rows"][1:])
        self.assertEqual(remaining["summary"],outgoing["summary"][1:])

    def test_deletion_uses_current_balance_and_keeps_history(self):
        bank=snapshot(self.db,"EUR",end="2024-01-01")["accounts"][1]
        self.assertEqual((bank["balance"],bank["current"]),("0","3000"))
        self.assertTrue(bank["deleteBlocker"])
        with self.assertRaises(ValueError):
            command(self.db,"delete_account","EUR",id=2)
        command(self.db,"entry","EUR",kind="transfer",account=2,target=1,
                when="2024-03-04",value="30")
        command(self.db,"delete_account","EUR",id=2)
        current=snapshot(self.db,"EUR")
        self.assertEqual(len(current["accounts"]),1)
        self.assertTrue(current["directory"][1]["deleted"])
        self.assertEqual(current["movements"]["transfers"]["summary"],[])
        self.assertEqual(len([t for t in current["entries"] if t["kind"]=="transfer"]),2)
        self.assertEqual(snapshot(self.db,"EUR",end="2024-02-01")["accounts"][1]["balance"],"3000")

    def test_negative_balance_and_voided_transfer(self):
        command(self.db,"entry","EUR",kind="transfer",account=2,target=1,
                when="2024-03-04",value="30.01")
        state=snapshot(self.db,"EUR")
        self.assertTrue(state["accounts"][1]["deleteBlocker"])
        with self.assertRaises(ValueError):
            command(self.db,"delete_account","EUR",id=2)
        command(self.db,"void","EUR",id=state["entries"][0]["id"])
        self.assertEqual(snapshot(self.db,"EUR")["movements"]["transfers"]["summary"][0]["amount"],"3000")
