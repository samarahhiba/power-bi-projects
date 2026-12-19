"""Replay yellow-taxi events into PostgreSQL directly or through Kafka."""
from __future__ import annotations
import argparse, csv, json, math, os, random, time, uuid
from datetime import datetime, timezone
from pathlib import Path

ZONES = (132, 138, 161, 230, 237, 186, 79, 43)
TOPIC = "yellow-taxi-events"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://taxi_admin:taxi_admin_demo@localhost:5432/taxi")
BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
INSERT = """INSERT INTO trip_events
(event_id,emitted_at,original_pickup,source,pickup_zone_id,dropoff_zone_id,
 passenger_count,trip_distance,total_amount,anomaly_reason)
VALUES (%(event_id)s,%(emitted_at)s,%(original_pickup)s,%(source)s,%(pickup_zone_id)s,
%(dropoff_zone_id)s,%(passenger_count)s,%(trip_distance)s,%(total_amount)s,%(anomaly_reason)s)
ON CONFLICT(event_id) DO NOTHING"""

def now_utc():
    return datetime.now(timezone.utc)

def anomaly(distance: float, amount: float) -> str | None:
    if distance == 0 and amount > 25:
        return "Zero-distance trip above $25"
    if amount > 100 and distance >= 1 and amount / distance > 20:
        return "Fare above $100 and $20/mile"
    if distance > 50:
        return "Trip distance above 50 mi"
    return None

def clean_zone(value):
    try:
        zone = int(value)
        return zone if 1 <= zone <= 265 else 0
    except (ValueError, TypeError, OverflowError):
        return 0

def normalize(row, source, emitted=None):
    try:
        distance, amount = float(row["trip_distance"]), float(row["total_amount"])
        if not (math.isfinite(distance) and math.isfinite(amount) and 0 <= distance < 1000000 and 0 <= amount < 1000000):
            return None
    except (ValueError, TypeError, KeyError, OverflowError):
        return None
    p = row.get("passenger_count")
    try:
        p = int(p)
        if p < 0 or p > 9:
            p = None
    except (ValueError, TypeError, OverflowError):
        p = None
    d,a = round(distance,2),round(amount,2)
    original = row.get("tpep_pickup_datetime")
    return dict(event_id=str(uuid.uuid4()), emitted_at=(emitted or now_utc()).isoformat(),
        original_pickup=str(original) if original is not None else None, source=source,
        pickup_zone_id=clean_zone(row.get("PULocationID")),
        dropoff_zone_id=clean_zone(row.get("DOLocationID")), passenger_count=p,
        trip_distance=d,total_amount=a,anomaly_reason=anomaly(d,a))

def demo_rows(seed=42):
    rng = random.Random(seed)
    while True:
        distance = round(min(45, max(.1, rng.gammavariate(2,1.8))),2)
        total = round(5 + 3.2*distance + rng.uniform(0,8),2)
        # Intentional, labeled outliers for demonstrating the rule.
        # Preserve the ~3.5% injection probability but exercise all three
        # outlier rule categories so the quality dashboard has useful examples.
        outlier = rng.random()
        if outlier < .021:
            distance,total = 2.0,175.0
        elif outlier < .028:
            distance,total = 0.0,42.0
        elif outlier < .035:
            distance,total = 62.0,185.0
        yield dict(PULocationID=rng.choices(ZONES,weights=[7,5,25,20,9,14,12,8])[0],
            DOLocationID=rng.choice(ZONES), passenger_count=rng.choices([1,2,3,4,5,6],[55,25,10,6,3,1])[0],
            trip_distance=distance,total_amount=total)

def parquet_rows(path):
    import pyarrow.parquet as pq
    required=["tpep_pickup_datetime","PULocationID","DOLocationID","passenger_count","trip_distance","total_amount"]
    f=pq.ParquetFile(path)
    missing=set(required)-set(f.schema_arrow.names)
    if missing:
        raise ValueError(f"Missing TLC columns: {sorted(missing)}")
    for batch in f.iter_batches(batch_size=8192,columns=required):
        yield from batch.to_pylist()

def event_batches(source="demo", rate=10, path=None, limit=0):
    if not 1<=rate<=1000:
        raise ValueError("RATE must be 1–1000 events/sec")
    rows = demo_rows() if source=="demo" else parquet_rows(path)
    count=0; batch=[]; skipped=0
    for row in rows:
        event=normalize(row, "demo" if source=="demo" else "tlc_replay")
        if event is None:
            skipped+=1
            continue
        batch.append(event);count+=1
        if len(batch)>=rate or (limit and count>=limit):
            yield batch
            batch=[]
        if limit and count>=limit: break
    if batch:yield batch
    print(f"Replay ended; emitted={count}, skipped={skipped}",flush=True)

def connect():
    import psycopg
    for i in range(30):
        try: return psycopg.connect(DATABASE_URL)
        except psycopg.OperationalError:
            if i==29: raise
            time.sleep(2)

def save(conn, batch):
    with conn.transaction():
        with conn.cursor() as cur: cur.executemany(INSERT,batch)

def prune(conn):
    with conn.transaction():
        conn.execute("DELETE FROM trip_events WHERE received_at < CURRENT_TIMESTAMP - INTERVAL '24 hours'")

def paced_batches(source,rate,path,limit):
    for batch in event_batches(source,rate,path,limit):
        start=time.monotonic()
        yield batch
        time.sleep(max(0,1-(time.monotonic()-start)))

def direct(args):
    with connect() as conn:
        for i,batch in enumerate(paced_batches(args.source,args.rate,args.path,args.limit)):
            save(conn,batch)
            if i%60==0:prune(conn)
            print(f"Committed {len(batch)} events",flush=True)

def get_producer():
    from kafka import KafkaProducer
    for i in range(45):
        try:
            return KafkaProducer(bootstrap_servers=BOOTSTRAP,acks="all",
                value_serializer=lambda d:json.dumps(d).encode("utf-8"))
        except Exception:
            if i==44:raise
            time.sleep(2)

def produce(args):
    p=get_producer()
    try:
        for batch in paced_batches(args.source,args.rate,args.path,args.limit):
            futures=[p.send(TOPIC,key=e["event_id"].encode(),value=e) for e in batch]
            for f in futures: f.get(timeout=30)
            print(f"Published {len(batch)} events",flush=True)
    finally:p.close()

def consume(args):
    from kafka import KafkaConsumer
    for i in range(45):
        try:
            c=KafkaConsumer(TOPIC,bootstrap_servers=BOOTSTRAP,group_id="taxi-writer-v1",
                enable_auto_commit=False,auto_offset_reset="earliest",
                value_deserializer=lambda v:json.loads(v.decode("utf-8")))
            break
        except Exception:
            if i==44:raise
            time.sleep(2)
    try:
        with connect() as conn:
            last_prune=0
            while True:
                batches=c.poll(timeout_ms=1000,max_records=1000)
                events=[m.value for records in batches.values() for m in records]
                if events:
                    save(conn,events)
                    # Database transaction commits first; replay is idempotent by UUID.
                    c.commit()
                    print(f"Committed {len(events)} Kafka events",flush=True)
                if time.monotonic()-last_prune>60:
                    prune(conn); last_prune=time.monotonic()
    finally:c.close()

def zones(args):
    path=Path(args.zone_csv)
    with path.open(encoding="utf-8-sig",newline="") as f, connect() as conn:
        entries=[]
        for row in csv.DictReader(f):
            id_=clean_zone(row["LocationID"])
            if id_:
                entries.append((row["Zone"],row["Borough"],id_))
        with conn.transaction():
            with conn.cursor() as cur:
                cur.executemany("UPDATE dim_zone SET zone_name=%s,borough=%s WHERE zone_id=%s",entries)
        print(f"Updated {len(entries)} zone labels")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["direct","produce","consume","zones"])
    p.add_argument("--source", choices=["demo","replay"],default=os.getenv("SOURCE","demo"))
    p.add_argument("--rate",type=int,default=int(os.getenv("RATE","10")))
    p.add_argument("--path",default=os.getenv("PARQUET_PATH","data/yellow.parquet"))
    p.add_argument("--zone-csv",default="/data/taxi_zone_lookup.csv")
    p.add_argument("--limit",type=int,default=0)
    args=p.parse_args()
    if args.source not in ("demo","replay"):p.error("SOURCE must be demo or replay")
    if not 1<=args.rate<=1000 or args.limit<0:p.error("Invalid rate or limit")
    {"direct":direct,"produce":produce,"consume":consume,"zones":zones}[args.mode](args)
if __name__=="__main__": main()
