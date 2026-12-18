import os
import time
import logging
from datetime import datetime
from src.collector import Collector
from src.storage import Storage
from src.thresholds import enqueue,deliver
from src.notifier import Telegram
from src.forecast import rate,forecast
from src.commands import poll_commands
from src.adaptive import adaptive_rate

def fmt_time(ts):
    return datetime.fromtimestamp(ts).astimezone().strftime("%d.%m %H:%M %Z")

def describe(s,wid):
    minutes,reset=s.db.execute("SELECT minutes,reset FROM windows WHERE id=?",(wid,)).fetchone()
    samples=s.history(wid)
    ts,used=samples[-1]
    speed=rate([x for x in samples if x[0]>=ts-(3600 if minutes==300 else 604800)])
    now=time.time()
    rows=s.db.execute("SELECT s.ts,s.used,s.window_id FROM samples s JOIN windows w ON w.id=s.window_id WHERE w.minutes=? AND s.ts>=? ORDER BY s.ts",(minutes,now-90*86400)).fetchall()
    adaptive=adaptive_rate(rows,now,reset)
    if adaptive is not None:
        speed=adaptive
    f=forecast(used,reset,now,speed)
    text=f"{'5 часов' if minutes==300 else 'Неделя'}: {used:g}% | остаток {100-used:g}%\nСброс: {fmt_time(reset)}\nЗамер: {fmt_time(ts)}"
    if f["balance"] is not None:
        b=f["balance"]
        text+=f"\nМодель: {'адаптивная' if adaptive is not None else 'линейная'}\nСкорость: {speed:.2f} п.п./ч\nПрогноз {'остатка' if b>=0 else 'дефицита'}: {abs(b):.1f} п.п."
        if b<0 and f["exhaust_at"]:
            text+="\nИсчерпание: "+fmt_time(f["exhaust_at"])
    else:
        text+="\nНедостаточно данных для прогноза"
    if f["safe_rate"] is not None:
        text+=f"\nДопустимый темп: {f['safe_rate']:.2f} п.п./ч"
    return text

def status(s):
    ids=s.db.execute("SELECT max(id) FROM windows GROUP BY minutes").fetchall()
    return "\n\n".join(describe(s,w[0]) for w in ids) or "Нет замеров"

def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    s=Storage(os.environ.get("MONITOR_DB","data/usage.db"))
    try:
        t=Telegram(os.environ["TELEGRAM_BOT_TOKEN"],os.environ["TELEGRAM_CHAT_ID"])
        interval=max(30,int(os.environ.get("MONITOR_INTERVAL","300")))
        while True:
            try:
                with Collector() as c:
                    while True:
                        for limit in c.read():
                            wid,previous=s.record(limit)
                            enqueue(s,wid,previous,limit.used)
                        try:
                            deliver(s,t,lambda wid,ns:"Пороги: "+", ".join(map(str,ns))+"%\n"+describe(s,wid))
                        except RuntimeError:
                            logging.warning("Notification delivery failed")
                        deadline=time.monotonic()+interval
                        while time.monotonic()<deadline:
                            try:
                                poll_commands(s,t,lambda:status(s),lambda:status(s)+"\nПоследние замеры:\n"+str(s.db.execute("SELECT ts,used FROM samples ORDER BY ts DESC LIMIT 10").fetchall()))
                            except RuntimeError:
                                logging.warning("Telegram polling failed")
                            time.sleep(min(5,max(0,deadline-time.monotonic())))
            except Exception as exc:
                logging.warning("Monitor retry: %s",type(exc).__name__)
                time.sleep(30)
    finally:
        s.close()

if __name__=="__main__":
    main()
