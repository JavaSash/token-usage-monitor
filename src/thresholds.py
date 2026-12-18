def crossed(previous,current):
    if previous is None:
        return []
    return [n for n in range(10,101,10) if previous<n<=current]

def enqueue(storage,wid,previous,current):
    with storage.db:
        storage.db.executemany("INSERT OR IGNORE INTO events(window_id,threshold) VALUES (?,?)",[(wid,n) for n in crossed(previous,current)])

def deliver(storage,telegram,format_message):
    rows=storage.db.execute("SELECT window_id,threshold FROM events WHERE sent=0 ORDER BY window_id,threshold").fetchall()
    for wid in sorted({r[0] for r in rows}):
        thresholds=[n for w,n in rows if w==wid]
        telegram.send(format_message(wid,thresholds))
        with storage.db:
            storage.db.executemany("UPDATE events SET sent=1 WHERE window_id=? AND threshold=?",[(wid,n) for n in thresholds])
