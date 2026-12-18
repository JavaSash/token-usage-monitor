import json
import urllib.request

class Telegram:
    def __init__(self,token,chat_id):
        self.url="https://api.telegram.org/bot"+token+"/"
        self.chat_id=str(chat_id)
    def call(self,method,**params):
        req=urllib.request.Request(self.url+method,json.dumps(params).encode(),{"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=15) as response:
                result=json.load(response)
        except Exception:
            raise RuntimeError("Telegram request failed") from None
        if not result.get("ok"):
            raise RuntimeError("Telegram rejected request")
        return result["result"]
    def send(self,message):
        return self.call("sendMessage",chat_id=self.chat_id,text=message)
