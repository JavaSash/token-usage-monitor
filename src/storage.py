import sqlite3
from pathlib import Path
import time

class Storage:
    def __init__(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS windows(id INTEGER PRIMARY KEY, minutes INTEGER, reset INTEGER);
        CREATE TABLE IF NOT EXISTS samples(window_id INTEGER, ts REAL, used REAL);
        CREATE INDEX IF NOT EXISTS samples_window ON samples(window_id,ts);
        CREATE TABLE IF NOT EXISTS events(window_id INTEGER, threshold INTEGER, sent INTEGER DEFAULT 0, PRIMARY KEY(window_id,threshold));
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
        """)
    def record(self,limit,now=None):
        now=time.time() if now is None else now
        with self.db:
            row=self.db.execute("SELECT id,reset FROM windows WHERE minutes=? ORDER BY id DESC LIMIT 1",(limit.minutes,)).fetchone()
            if not row or abs(row[1]-limit.reset)>60:
                wid=self.db.execute("INSERT INTO windows(minutes,reset) VALUES (?,?)",(limit.minutes,limit.reset)).lastrowid
            else:
                wid=row[0]
                self.db.execute("UPDATE windows SET reset=? WHERE id=?",(limit.reset,wid))
            previous=self.db.execute("SELECT used FROM samples WHERE window_id=? ORDER BY rowid DESC LIMIT 1",(wid,)).fetchone()
            self.db.execute("INSERT INTO samples VALUES (?,?,?)",(wid,now,limit.used))
            return wid,previous[0] if previous else None
    def history(self,wid,since=0):
        return self.db.execute("SELECT ts,used FROM samples WHERE window_id=? AND ts>=? ORDER BY ts",(wid,since)).fetchall()
    def close(self):
        self.db.close()
