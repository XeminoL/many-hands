import numpy as np

from books.measured import LUMPED, per_trade
from books.shelf import YEAR, read_oecd, read_region_of_country, read_world_bank
from books.trades import CODES

COUNTRY_NAMES = {
    "ARG": "Argentina", "CHL": "Chile", "COL": "Colombia", "CRI": "Costa Rica", "EGY": "Egypt", "ISL": "Iceland",
    "ISR": "Israel", "KAZ": "Kazakhstan", "LAO": "Laos", "MAR": "Morocco", "MMR": "Myanmar", "MYS": "Malaysia",
    "NGA": "Nigeria", "NZL": "New Zealand", "PAK": "Pakistan", "PER": "Peru", "PHL": "the Philippines",
    "SAU": "Saudi Arabia", "SEN": "Senegal", "SGP": "Singapore", "THA": "Thailand", "TUN": "Tunisia",
    "UKR": "Ukraine", "VNM": "Viet Nam",
}


def read_jobs_serving(world):
    region_of_country = read_region_of_country()
    serving = {}
    for row in read_oecd("jobs_abroad"):
        buyer = region_of_country.get(row["COUNTERPART_AREA"])
        if buyer in world.regions and row["ACTIVITY"] in CODES and row["OBS_VALUE"]:
            table = serving.setdefault(row["REF_AREA"], np.zeros((len(CODES), len(world.regions))))
            table[CODES.index(row["ACTIVITY"]), world.regions.index(buyer)] += float(row["OBS_VALUE"])
    return serving


def read_pay_per_job():
    euros_per_dollar = read_world_bank("exchange")["DEU"][YEAR]
    jobs, pay = {}, {}
    for row in read_oecd("jobs"):
        if row["REF_AREA"] in COUNTRY_NAMES and row["ACTIVITY"] in CODES and row["OBS_VALUE"]:
            cell = (row["REF_AREA"], CODES.index(row["ACTIVITY"]))
            if row["MEASURE"] == "EMPN":
                jobs[cell] = float(row["OBS_VALUE"])
            elif row["UNIT_MEASURE"] == "USD":
                pay[cell] = float(row["OBS_VALUE"]) * euros_per_dollar
    table = {}
    for country in {country for country, _ in jobs}:
        per_trade = np.zeros((2, len(CODES)))
        for trade in range(len(CODES)):
            per_trade[:, trade] = pay.get((country, trade), 0), jobs.get((country, trade), 0)
        usual = per_trade[0].sum() / per_trade[1].sum()
        table[country] = np.where(per_trade.min(0) > 0, per_trade[0] / np.maximum(per_trade[1], 1e-9), usual)
    return table


def jobs_behind_demand(world, reach):
    jobs = world.jobs[:, None] * (reach @ world.demand.astype(np.float32))
    return np.stack([per_trade(world, buyer) for buyer in jobs.T], 2)


def neighbour_shares(world, reach):
    region_of_country = read_region_of_country()
    serving = read_jobs_serving(world)
    behind = jobs_behind_demand(world, reach)
    shares = {}
    for region in LUMPED:
        members = [country for country in COUNTRY_NAMES if region_of_country[country] == region and country in serving]
        counted = np.array([serving[country] for country in members]).reshape(-1, len(CODES), len(world.regions))
        whole = np.maximum(behind[world.regions.index(region)], counted.sum(0))
        shares[region] = {
            country: np.divide(table, whole, out=np.zeros_like(table), where=whole > 0)
            for country, table in zip(members, counted)
        }
    return shares