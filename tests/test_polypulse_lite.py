import unittest

from polypulse_lite import quadratic_spread_weight, rank_micro_capital_pools


class PolyPulseLiteTests(unittest.TestCase):
    def test_quadratic_spread_weight_bounds_and_midpoint(self):
        self.assertAlmostEqual(quadratic_spread_weight(0.0, 4.0), 1.0)
        self.assertAlmostEqual(quadratic_spread_weight(2.0, 4.0), 0.25)
        self.assertEqual(quadratic_spread_weight(4.0, 4.0), 0.0)
        self.assertEqual(quadratic_spread_weight(-0.5, 4.0), 0.0)
        self.assertEqual(quadratic_spread_weight(1.0, 0.0), 0.0)

    def test_filters_closed_unrewarded_extreme_tail_and_oversized_pools(self):
        markets = [
            {
                "condition_id": "0xclosed",
                "accepting_orders": True,
                "closed": True,
                "rewards": {"min_size": 20, "max_spread": 4.5, "rates": [{"rewards_daily_rate": 50}]},
                "tokens": [{"price": 0.30}, {"price": 0.70}],
            },
            {
                "condition_id": "0xtail",
                "accepting_orders": True,
                "closed": False,
                "rewards": {"min_size": 20, "max_spread": 4.5, "rates": [{"rewards_daily_rate": 50}]},
                "tokens": [{"price": 0.03}, {"price": 0.97}],
            },
            {
                "condition_id": "0xexpensive",
                "accepting_orders": True,
                "closed": False,
                "rewards": {"min_size": 100, "max_spread": 4.5, "rates": [{"rewards_daily_rate": 80}]},
                "tokens": [{"price": 0.40}, {"price": 0.60}],
            },
            {
                "condition_id": "0xvalid_high",
                "accepting_orders": True,
                "closed": False,
                "rewards": {
                    "min_size": 20,
                    "max_spread": 5.0,
                    "rates": [{"rewards_daily_rate": 30}, {"rewards_daily_rate": 20}],
                },
                "tokens": [{"price": 0.25}, {"price": 0.75}],
            },
            {
                "condition_id": "0xvalid_low",
                "accepting_orders": True,
                "closed": False,
                "rewards": {"min_size": 50, "max_spread": 4.0, "rates": [{"rewards_daily_rate": 25}]},
                "tokens": [{"price": 0.30}, {"price": 0.70}],
            },
        ]
        ranked = rank_micro_capital_pools(markets)
        self.assertEqual([r["condition_id"] for r in ranked], ["0xvalid_high", "0xvalid_low"])
        self.assertEqual(ranked[0]["daily_reward_usd"], 50.0)
        self.assertEqual(ranked[0]["one_side_min_usd"], 5.0)
        self.assertAlmostEqual(ranked[0]["score"], 10.0)


if __name__ == "__main__":
    unittest.main()
