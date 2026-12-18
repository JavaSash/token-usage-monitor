import unittest
from src.adaptive import adaptive_rate
class AdaptiveTest(unittest.TestCase):
    def test_insufficient(self):
        self.assertIsNone(adaptive_rate([],0,3600))
