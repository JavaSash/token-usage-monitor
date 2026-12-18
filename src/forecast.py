def rate(samples):
    if len(samples)<2:
        return None
    start,end=samples[0],samples[-1]
    elapsed=(end[0]-start[0])/3600
    if elapsed<=0 or end[1]<start[1]:
        return None
    return (end[1]-start[1])/elapsed

def forecast(used,reset,now,speed):
    hours=max(0,(reset-now)/3600)
    remaining=100-used
    return {"speed":speed,"safe_rate":remaining/hours if hours else None,
            "exhaust_at":now+remaining/speed*3600 if speed and speed>0 else None,
            "balance":remaining-speed*hours if speed is not None else None}
