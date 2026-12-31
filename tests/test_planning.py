import unittest
from datetime import date

from database import connect, initialize
from planning import occurrences, averages
from ledger import command, snapshot


class Planning(unittest.TestCase):
    def test_calendar(self):
        plan = dict(first_day="2024-01-31",through=None,frequency="monthly")
        self.assertEqual(list(occurrences(plan,date(2024,3,31))),
                         ["2024-01-31","2024-02-29","2024-03-31"])
        plan.update(first_day="2024-02-29",frequency="yearly")
        self.assertEqual(list(occurrences(plan,date(2028,3,1)))[-2:],["2027-02-28","2028-02-29"])

    def test_empty_month(self):
        rows=[dict(day="2024-01-10",kind="income",minor="1001")]
        result=averages(rows,"2024-01-01","2024-02-29")["income"]
        self.assertEqual(result,dict(day="17",week="125",month="500",year=None))

    def test_confirm_once(self):
        db=connect(":memory:")
        self.addCleanup(db.close)
        initialize(db)
        def save(action,**p):
            with db:
                command(db,action,"EUR",**p)
        save("account",name="Salary",opening="0",when="2024-01-01")
        save("plan",account=1,category=1,kind="income",description="Pay",first_day="2024-01-31",
             frequency="monthly",net="100",gross="120")
        self.assertEqual(snapshot(db,"EUR")["total"],"0")
        payment=dict(key=1,due="2024-02-29",when="2024-02-29",value="99",gross="120")
        with self.assertRaises(ValueError):
            save("settle",**dict(payment,gross="20"))
        save("settle",**payment)
        with self.assertRaises(ValueError):
            save("settle",**payment)
        self.assertEqual(snapshot(db,"EUR")["total"],"9900")
        save("edit",id=2,kind="income",category=1,account=1,when="2024-03-01",value="98",description="Pay")
        self.assertEqual(snapshot(db,"EUR",end="2024-03-01")["dues"][0]["actual"],"9800")
        save("void",id=3)
        save("settle",**payment)
        save("stop",key=1,through="2024-03-30")
        self.assertEqual(len(snapshot(db,"EUR")["dues"]),2)
