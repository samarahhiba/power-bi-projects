import unittest
from itertools import islice
from stream import demo_rows, anomaly
class TestDemoQuality(unittest.TestCase):
    def test_all_rule_categories(self):
        rows=list(islice(demo_rows(), 10000))
        flags=[anomaly(row["trip_distance"],row["total_amount"]) for row in rows]
        reasons=set(flags)-{None}
        self.assertEqual(reasons,{"Zero-distance trip above $25","Fare above $100 and $20/mile","Trip distance above 50 mi"})
        rate=sum(x is not None for x in flags)/len(flags)
        self.assertGreater(rate,.025)
        self.assertLess(rate,.045)
if __name__=="__main__":unittest.main()
