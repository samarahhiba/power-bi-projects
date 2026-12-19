import importlib.util
import tempfile
import unittest
from pathlib import Path
from datetime import datetime
from stream import event_batches

@unittest.skipUnless(importlib.util.find_spec("pyarrow"),"install requirements to test Parquet replay")
class TestParquetReplay(unittest.TestCase):
    def test_valid_rows_and_invalid_negative(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"yellow.parquet"
            table=pa.table({"tpep_pickup_datetime":[datetime(2025,1,1)]*3,
                "PULocationID":[161,132,138],"DOLocationID":[132,138,161],
                "passenger_count":[1,2,None],"trip_distance":[2.3,5.0,0.1],
                "total_amount":[20.0,-5.0,12.5]})
            pq.write_table(table,p)
            out=[e for batch in event_batches("replay",rate=2,path=p) for e in batch]
            self.assertEqual(len(out),2)
            self.assertTrue(all(e["source"]=="tlc_replay" for e in out))
            self.assertIsNone(out[1]["passenger_count"])
            self.assertEqual(out[0]["original_pickup"],"2025-01-01 00:00:00")
