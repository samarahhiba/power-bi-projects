import unittest
from datetime import datetime, timezone
from stream import normalize, event_batches, anomaly, clean_zone

class TestEvents(unittest.TestCase):
    def test_invalid(self):
        for x in (None,float("nan"),float("inf"),-3):
            self.assertIsNone(normalize(dict(trip_distance=x,total_amount=10),"demo"))
    def test_zone_clean(self):
        self.assertEqual(clean_zone(999),0)
        self.assertEqual(clean_zone("161"),161)
    def test_anomaly(self):
        self.assertEqual(anomaly(2,175),"Fare above $100 and $20/mile")
        self.assertIsNone(anomaly(2,20))
        self.assertIsNotNone(anomaly(0,35))
    def test_normalize_and_timestamp(self):
        d=normalize(dict(PULocationID=161,DOLocationID=132,passenger_count=float("nan"),trip_distance=2,total_amount=10,tpep_pickup_datetime="2025-01-01 10:00:00"),"tlc_replay",datetime(2026,1,1,tzinfo=timezone.utc))
        self.assertEqual(d["pickup_zone_id"],161)
        self.assertIsNone(d["passenger_count"])
        self.assertEqual(d["original_pickup"],"2025-01-01 10:00:00")
        self.assertTrue(d["emitted_at"].startswith("2026-01-01"))
    def test_batches(self):
        batches=list(event_batches(rate=5,limit=13))
        self.assertEqual([len(b) for b in batches],[5,5,3])
        ids=[e["event_id"] for b in batches for e in b]
        self.assertEqual(len(set(ids)),13)
if __name__=="__main__":unittest.main()
