import unittest

import numpy as np

from books.goods import GOODS
from books.measured import by_trade, use_measured_work
from books.places import SHOPPERS
from books.till import Till
from books.trades import CODES, trade_of_products
from books.world import read_reach, read_world

CLOSE = 1e-3
JOBS_WITHIN = 0.02


class Books(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = read_world()
        cls.reach = read_reach(cls.world)
        cls.world, cls.measured_jobs = use_measured_work(cls.world)
        cls.till = Till(cls.world)

    def test_every_euro_ends_as_wages_owners_or_taxes(self):
        ends = self.world.wages + self.world.owners + self.world.taxes
        sold = self.world.output > 1
        self.assertLess(np.abs(ends @ self.reach - 1)[sold].max(), CLOSE)

    def test_hours_bought_equal_hours_worked(self):
        made = self.reach @ self.world.demand.sum(1)
        self.assertAlmostEqual((self.world.hours @ made) / (self.world.hours @ self.world.output), 1, delta=CLOSE)

    def test_jobs_add_up_to_the_measured_total(self):
        self.assertAlmostEqual((self.world.jobs @ self.world.output) / self.measured_jobs.sum(), 1, delta=JOBS_WITHIN)

    def test_nobody_works_negative_hours_or_gets_negative_wages(self):
        self.assertGreaterEqual(self.world.hours.min(), 0)
        self.assertGreaterEqual(self.world.wages.min(), 0)

    def test_each_price_is_split_completely(self):
        for shopper in SHOPPERS:
            for good in GOODS:
                basket, tax = self.till.basket(good, shopper)
                self.assertAlmostEqual(basket.sum() + tax, 1, places=6)
                self.assertGreaterEqual(basket.min(), 0)

    def test_each_product_belongs_to_one_trade(self):
        self.assertEqual(set(trade_of_products(self.world.products)), set(range(len(CODES))))
        self.assertAlmostEqual(by_trade(self.world, self.world.jobs).sum() / (self.world.jobs @ self.world.output), 1)


if __name__ == "__main__":
    unittest.main()