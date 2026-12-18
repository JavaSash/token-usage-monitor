from collections import defaultdict
from datetime import datetime
from statistics import median

def adaptive_rate(rows,now,reset):
    """Estimate demand by local weekday/weekend and hour from observed intervals."""
    buckets=defaultdict(list)
    for (a,x,wa),(b,y,wb) in zip(rows,rows[1:]):
        dt=(b-a)/3600
        if wa!=wb or not 0<dt<=0.5 or y<x:
            continue
        d=datetime.fromtimestamp(a)
        if datetime.fromtimestamp(b).hour!=d.hour:
            continue
        buckets[(d.weekday()>=5,d.hour)].append((y-x)/dt)
    if sum(map(len,buckets.values()))<24 or reset<=now:
        return None
    total=0
    cursor=now
    while cursor<reset:
        d=datetime.fromtimestamp(cursor)
        values=buckets.get((d.weekday()>=5,d.hour),[])
        if len(values)<3:
            return None
        step=min(reset-cursor,3600-d.minute*60-d.second)
        total+=median(values)*step/3600
        cursor+=step
    return total/((reset-now)/3600)
