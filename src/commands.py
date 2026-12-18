def poll_commands(storage,telegram,status,history):
    row=storage.db.execute("SELECT value FROM settings WHERE key='telegram_offset'").fetchone()
    offset=int(row[0]) if row else 0
    for update in telegram.call("getUpdates",offset=offset,timeout=0,allowed_updates=["message"]):
        message=update.get("message",{})
        if str(message.get("chat",{}).get("id"))==telegram.chat_id:
            command=message.get("text","").split("@")[0].strip()
            if command in ("/start","/help"):
                telegram.send("/status — текущие лимиты\n/history — последние замеры")
            elif command=="/status":
                telegram.send(status())
            elif command=="/history":
                telegram.send(history())
        with storage.db:
            storage.db.execute("INSERT OR REPLACE INTO settings VALUES ('telegram_offset',?)",(str(update["update_id"]+1),))
