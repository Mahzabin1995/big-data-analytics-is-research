"""Independent offline event-time illustration of real-time analytics concepts.
SQLite is local; no broker, cloud or production performance claim.
"""
from contextlib import closing
from dataclasses import dataclass
import sqlite3
import random
import math
from pathlib import Path

@dataclass(frozen=True)
class Event:
    event_id:str
    time_seconds:int
    sector:str
    value:float

def events(n=120,seed=42):
    r=random.Random(seed)
    if n<1: raise ValueError("Positive count required")
    return [Event(f"fake-event-{i}",i*5,("retail","manufacturing","logistics")[i%3],
                  r.uniform(0,100)) for i in range(n)]

def process(seq,db_path,window=60,alert_threshold=70):
    """Idempotent append, out-of-order event-time buckets, aggregate alerts."""
    if window<1 or not math.isfinite(alert_threshold): raise ValueError("Invalid window/threshold")
    db_path=Path(db_path)
    # sqlite3's own context manager only commits/rolls back; it never closes the
    # file, which stays locked on Windows. closing() releases the handle.
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, t INTEGER NOT NULL, sector TEXT NOT NULL, value REAL NOT NULL)")
        for e in seq:
            if not e.event_id or e.time_seconds<0 or not e.sector or not math.isfinite(e.value):
                raise ValueError("Invalid synthetic event")
            prior=conn.execute("SELECT t,sector,value FROM events WHERE id=?",(e.event_id,)).fetchone()
            if prior is not None and prior!=(e.time_seconds,e.sector,e.value):
                raise ValueError("Conflicting event ID")
            conn.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?)",
                         (e.event_id,e.time_seconds,e.sector,e.value))
        rows=conn.execute("""SELECT (t / ?) * ? AS start, sector, COUNT(*), AVG(value)
                             FROM events GROUP BY start, sector ORDER BY start, sector""",
                          (window,window)).fetchall()
    return [dict(window_start=x,sector=s,event_count=n,mean_value=v,
                 illustrative_alert=v>=alert_threshold) for x,s,n,v in rows]
