import numpy as np

from books.shelf import YEAR, read_oecd, read_region_of_country, read_world_bank
from books.trades import CODES, trade_of_products

BROAD = {"in_farming": ("A01_02", "A03"), "in_industry": ("B", "C", "D_E", "F")}
LUMPED = ("WA", "WL", "WE", "WF", "WM")
FEWEST_JOBS = 1.0
SHORTEST_YEAR, LONGEST_YEAR = 1.0, 3.0


def broad_sector(code):
    for sector, starts in BROAD.items():
        if code.startswith(starts):
            return sector
    return "in_services"


def per_trade(world, amounts):
    trades = trade_of_products(world.products)
    table = amounts.reshape(len(world.regions), len(world.products))
    return np.stack([table[:, trades == trade].sum(1) for trade in range(len(CODES))], 1)


def by_trade(world, rate):
    return per_trade(world, rate * world.output)


def ratio(top, bottom, otherwise):
    known = (top > 0) & (bottom > 0)
    return np.where(known, top / np.where(known, bottom, 1), otherwise)


def read_measured(world):
    region_of_country = read_region_of_country()
    euros_per_dollar = read_world_bank("exchange")["DEU"][YEAR]
    shape = (len(world.regions), len(CODES))
    jobs, pay, value = np.zeros(shape), np.zeros(shape), np.zeros(shape)
    pay_of, share_of = {}, {}
    for row in read_oecd("jobs"):
        region = region_of_country.get(row["REF_AREA"])
        if region not in world.regions or row["ACTIVITY"] not in CODES or not row["OBS_VALUE"]:
            continue
        cell = (world.regions.index(region), CODES.index(row["ACTIVITY"]))
        amount = float(row["OBS_VALUE"])
        if row["MEASURE"] == "EMPN":
            jobs[cell] += amount
        elif row["UNIT_MEASURE"] == "USD":
            pay_of[row["REF_AREA"], cell] = amount * euros_per_dollar
        else:
            share_of[row["REF_AREA"], cell] = amount / 100
    for (country, cell), amount in pay_of.items():
        if share_of.get((country, cell), 0) > 0:
            pay[cell] += amount
            value[cell] += amount / share_of[country, cell]
    return jobs, pay, value


def lumped_jobs(region):
    members = [country for country, home in read_region_of_country().items() if home == region]
    series = {name: read_world_bank(name) for name in ("workforce", "unemployed", "in_farming", "in_industry", "in_services")}
    totals = dict.fromkeys(("in_farming", "in_industry", "in_services"), 0.0)
    for country in members:
        figures = {name: values.get(country, {}).get(YEAR) for name, values in series.items()}
        if None in figures.values():
            continue
        working = figures["workforce"] * (1 - figures["unemployed"] / 100) / 1000
        for sector in totals:
            totals[sector] += working * figures[sector] / 100
    return totals


def fill_lumped(world, jobs, pay, value):
    sectors = np.array([broad_sector(code) for code in CODES])
    booked = by_trade(world, world.jobs)
    booked_pay = by_trade(world, world.wages)
    booked_value = by_trade(world, world.wages + world.owners)
    for region in LUMPED:
        row = world.regions.index(region)
        for sector, total in lumped_jobs(region).items():
            inside = sectors == sector
            jobs[row, inside] = total * booked[row, inside] / booked[row, inside].sum()
        pay[row], value[row] = booked_pay[row], booked_value[row]


def use_measured_work(world):
    jobs, pay, value = read_measured(world)
    fill_lumped(world, jobs, pay, value)
    country = [ratio(jobs.sum(1), value.sum(1), 0)[:, None], ratio(pay.sum(1), value.sum(1), 0)[:, None]]
    jobs_per_euro = ratio(np.where(jobs > FEWEST_JOBS, jobs, 0), value, country[0])
    pay_share = np.clip(ratio(pay, value, country[1]), 0, 1)
    booked_hours, booked_jobs = by_trade(world, world.hours), by_trade(world, world.jobs)
    usual_year = (booked_hours.sum(1) / booked_jobs.sum(1))[:, None]
    year = np.clip(ratio(booked_hours, booked_jobs, usual_year), SHORTEST_YEAR, LONGEST_YEAR)

    def spread(table):
        return table[:, trade_of_products(world.products)].reshape(-1)

    earned = world.wages + world.owners
    world.jobs = np.maximum(earned, 0) * spread(jobs_per_euro)
    world.hours = world.jobs * spread(year)
    world.wages = np.where(earned > 0, earned * spread(pay_share), world.wages)
    world.owners = earned - world.wages
    return world, jobs