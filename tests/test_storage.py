import unittest
from src.storage import Storage
from src.collector import Limit
class StorageTest(unittest.TestCase):
    def test_jitter(self):
        s=Storage(":memory:")
        self.addCleanup(s.close)
        a,_=s.record(Limit(300,17,1000),1)
        b,p=s.record(Limit(300,18,999),2)
        self.assertEqual((a,17),(b,p))
        c,_=s.record(Limit(300,1,2000),3)
        self.assertNotEqual(a,c)
