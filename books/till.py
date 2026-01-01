from functools import cache
from statistics import median

import numpy as np

from books.places import EUROSTAT_NAMES, LATE_EURO, country_code, sales_tax
from books.shelf import YEAR, read_shelf_prices, read_world_bank
from books.world import TRADE


class Till:
    def __init__(self, world):
        self.world = world
        self.lookup, self.countries = read_shelf_prices()

    def share(self, column, code, country):
        part, whole = self.lookup(column, code, country), self.lookup("TS_PP", code, country)
        return part / whole if part is not None and whole else None

    def usual_share(self, column, good, region):
        country = EUROSTAT_NAMES.get(region, region)
        for code in filter(None, (good.shop_code, good.wider_code)):
            own = self.share(column, code, country) if country in self.countries else None
            if own is not None:
                return own
        return median(filter(None, (self.share(column, good.shop_code, other) for other in self.countries)))

    def split_price(self, good, region):
        tax = sales_tax(region, good.food)
        tax_part = tax / (1 + tax)
        shop_part = max(self.usual_share("OTTM", good, region), 0) if good.shop_code else 0
        return 1 - tax_part - shop_part, shop_part, tax_part

    @cache
    def used_in_each_country(self, product):
        world = self.world
        rows = world.rows_of(product)
        bought = world.recipe[rows] * world.output
        bought = bought.reshape(len(rows), len(world.regions), len(world.products))
        by_other_firms = bought.sum(2) - bought[:, :, world.products.index(product)]
        return np.maximum(by_other_firms, 0) + np.maximum(world.demand[rows], 0)

    def sources(self, product, region):
        used = self.used_in_each_country(product)[:, self.world.regions.index(region)]
        return self.world.rows_of(product), used / used.sum()

    def basket(self, good, region):
        maker_part, shop_part, tax_part = self.split_price(good, region)
        basket = np.zeros(len(self.world.output))
        rows, mix = self.sources(good.product, region)
        basket[rows] += maker_part * mix
        for service in TRADE:
            rows, mix = self.sources(service, region)
            basket[rows] += shop_part * mix / len(TRADE)
        return basket, tax_part


def euros_then_per_coin_now(region):
    code = country_code(region)
    exchange, prices = read_world_bank("exchange"), read_world_bank("prices")
    latest = max(prices[code])
    coins_per_dollar = exchange[code][YEAR] / (LATE_EURO.get(code, 1) if exchange[code][YEAR] > 2 else 1)
    euros_per_dollar = exchange["DEU"][YEAR]
    return euros_per_dollar / coins_per_dollar * prices[code][YEAR] / prices[code][latest], latest