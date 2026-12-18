import unittest
from src.thresholds import crossed
class ThresholdTest(unittest.TestCase):
    def test_crossed(self):
        self.assertEqual([20,30],crossed(18,32))
        self.assertEqual([],crossed(None,32))
