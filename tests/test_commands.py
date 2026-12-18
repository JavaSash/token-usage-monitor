import unittest
from src.storage import Storage
from src.commands import poll_commands
class Fake:
    chat_id="1"
    def __init__(self): self.sent=[]
    def call(self,*a,**k): return [{"update_id":1,"message":{"chat":{"id":2},"text":"/status"}}]
    def send(self,text): self.sent.append(text)
class CommandsTest(unittest.TestCase):
    def test_unauthorized(self):
        s=Storage(":memory:")
        self.addCleanup(s.close)
        t=Fake()
        poll_commands(s,t,lambda:"secret",lambda:"secret")
        self.assertEqual([],t.sent)
