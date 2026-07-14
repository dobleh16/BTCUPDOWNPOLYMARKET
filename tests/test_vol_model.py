import unittest
import math
from src.vol_model import normal_cdf, calculate_volatility, calculate_fair_probability

class TestVolModel(unittest.TestCase):
    def test_normal_cdf(self):
        # 0 gives 50% probability
        self.assertAlmostEqual(normal_cdf(0.0), 0.5)
        # approx 97.5% at +1.96 standard deviations
        self.assertAlmostEqual(normal_cdf(1.96), 0.9750, places=3)
        # approx 2.5% at -1.96 standard deviations
        self.assertAlmostEqual(normal_cdf(-1.96), 0.0250, places=3)
        
    def test_calculate_volatility_empty_or_flat(self):
        prices_flat = [10000.0] * 70
        vol = calculate_volatility(prices_flat)
        self.assertEqual(vol, 0.0)
        
        # Empty should return None
        self.assertIsNone(calculate_volatility([]))
        # Not enough data should return None
        self.assertIsNone(calculate_volatility([10000.0] * 50))
        
    def test_calculate_fair_probability(self):
        # Delta = 0, prob should be 0.5
        p = calculate_fair_probability(0.0, 0.01, 10000.0, 60)
        self.assertAlmostEqual(p, 0.5)
        
        # Delta > 0, price is up. If sigma is high, probability of staying up is > 0.5
        p_up = calculate_fair_probability(10.0, 0.001, 10000.0, 60)
        self.assertTrue(p_up > 0.5)

if __name__ == '__main__':
    unittest.main()
