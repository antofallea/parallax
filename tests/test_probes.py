import unittest

from parallax.probes import Probe, read_probes


class Measurements(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(read_probes({"a": {"expr": "a", "cost": 2}}), (Probe("a", "a", 2),))

    def test_invalid_prices(self):
        for price in (-1, 0, True, 0.2, "one"):
            with self.assertRaises(ValueError):
                Probe("a", True, price)
        with self.assertRaises(ValueError):
            read_probes({"bad": {"expr": "a", "coast": 3}})
