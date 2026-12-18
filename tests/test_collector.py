import unittest
from src.collector import parse_limits

class CollectorTest(unittest.TestCase):
    def test_windows(self):
        data={"rateLimits":{"primary":{"windowDurationMins":300,"usedPercent":18,"resetsAt":123},"secondary":{"windowDurationMins":10080,"usedPercent":16,"resetsAt":456}}}
        self.assertEqual([18,16],[x.used for x in parse_limits(data)])
