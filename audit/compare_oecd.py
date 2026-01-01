import numpy as np

from books.measured import LUMPED, use_measured_work
from books.neighbours import jobs_behind_demand, read_jobs_serving
from books.shelf import read_region_of_country
from books.world import read_reach, read_world

ENOUGH_JOBS = 10.0


def our_jobs(world, reach):
    return jobs_behind_demand(world, reach).sum(1)


def their_jobs(world):
    region_of_country = read_region_of_country()
    table = np.zeros((len(world.regions), len(world.regions)))
    for country, jobs in read_jobs_serving(world).items():
        if region_of_country[country] not in LUMPED:
            table[world.regions.index(region_of_country[country])] += jobs.sum(0)
    return table


def describe(name, ours, theirs, pairs):
    gap = np.log(ours[pairs] / theirs[pairs])
    away = np.exp(np.abs(gap))
    middle, wide = np.percentile(away, [50, 90])
    rank = np.corrcoef(np.log(ours[pairs]), np.log(theirs[pairs]))[0, 1]
    print(f"{name:<22}{middle:>10.2f}x{wide:>10.2f}x{np.exp(np.median(gap)):>10.2f}x{rank:>10.3f}")


def compare():
    world = read_world()
    reach = read_reach(world)
    booked = our_jobs(world, reach)
    world, _ = use_measured_work(world)
    measured = our_jobs(world, reach)
    theirs = their_jobs(world)
    named = np.array([region not in LUMPED for region in world.regions])
    pairs = (theirs > ENOUGH_JOBS) & named[:, None] & named[None, :] & ~np.eye(len(named), dtype=bool)
    print(f"{pairs.sum()} country pairs with more than {ENOUGH_JOBS:.0f} thousand jobs")
    print(f"{'':<22}{'typical gap':>11}{'worst tenth':>11}{'lean':>11}{'match':>10}")
    describe("EXIOBASE as published", booked, theirs, pairs)
    describe("Many Hands", measured, theirs, pairs)
    abroad = ~np.eye(len(named), dtype=bool) & named[None, :]
    print("\nJobs serving buyers abroad, thousands")
    print(f"{'':<10}{'here':>10}{'OECD':>10}")
    counted = (theirs * abroad).sum(1)
    for row in np.argsort(-counted)[:12]:
        print(f"{world.regions[row]:<10}{(measured * abroad)[row].sum():>10.0f}{counted[row]:>10.0f}")


if __name__ == "__main__":
    compare()