import unittest
from src.forecast import rate,forecast
class ForecastTest(unittest.TestCase):
    def test_deficit(self):
        self.assertEqual(20,rate([(0,40),(3600,60)]))
        self.assertEqual(-20,forecast(60,10800,0,20)["balance"])
