import os
from dataclasses import dataclass
from multiprocessing import Pool

import numpy as np

from books.shelf import SHELF

PARSERS = 4
PIECES = 12
SKILLS = ("Low-skilled", "Medium-skilled", "High-skilled")
TRADE = (
    "Wholesale trade and commission trade services, except of motor vehicles and motorcycles (51)",
    "Retail  trade services, except of motor vehicles and motorcycles; repair services of personal and household goods (52)",
)


@dataclass
class World:
    regions: list
    products: list
    output: np.ndarray
    recipe: np.ndarray
    demand: np.ndarray
    hours: np.ndarray
    jobs: np.ndarray
    wages: np.ndarray
    owners: np.ndarray
    taxes: np.ndarray

    def rows_of(self, product):
        return self.products.index(product) + len(self.products) * np.arange(len(self.regions))


def read_rows(name, header_rows):
    with open(SHELF / name, encoding="utf-8") as lines:
        header = [next(lines).rstrip("\n").split("\t") for _ in range(header_rows)]
        return header, [line.rstrip("\n").split("\t") for line in lines if line.strip()]


def parse_piece(span):
    first, end = span
    with open(SHELF / "A.txt", "rb") as source:
        source.seek(first)
        lines = source.read(end - first).split(b"\n")
    return np.stack([
        np.array(line.split(b"\t")[2:], dtype=np.float64).astype(np.float32) for line in lines if line.strip()
    ])


def parse_recipe():
    size = os.path.getsize(SHELF / "A.txt")
    with open(SHELF / "A.txt", "rb") as source:
        for _ in range(3):
            source.readline()
        cuts = [source.tell()]
        for piece in range(1, PIECES):
            source.seek(cuts[0] + (size - cuts[0]) * piece // PIECES)
            source.readline()
            cuts.append(source.tell())
    with Pool(PARSERS) as pool:
        return np.concatenate(pool.map(parse_piece, list(zip(cuts, cuts[1:] + [size])), chunksize=1))


def read_recipe():
    cache = SHELF / "A.npy"
    if not cache.exists():
        np.save(cache, parse_recipe())
    return np.load(cache)


def read_world():
    _, output = read_rows("x.txt", 1)
    regions = list(dict.fromkeys(row[0] for row in output))
    products = [row[1] for row in output[:len(output) // len(regions)]]
    (buyers, _, _), purchases = read_rows("Y.txt", 3)
    bought = np.array([row[2:] for row in purchases], dtype=float)
    buyers = np.array(buyers[2:])
    _, rates = read_rows("S.txt", 3)
    rate = {row[0]: np.array(row[1:], dtype=float) for row in rates[:23]}

    def total(start, skip="Vulnerable"):
        return sum(values for name, values in rate.items() if name.startswith(start) and skip not in name)

    return World(
        regions=regions,
        products=products,
        output=np.array([row[-1] for row in output], dtype=float),
        recipe=read_recipe(),
        demand=np.stack([bought[:, buyers == r].sum(1) for r in regions], 1),
        hours=total("Employment hours:"),
        jobs=total("Employment:"),
        wages=total("Compensation of employees"),
        owners=total("Operating surplus"),
        taxes=total("Taxes less subsidies") + total("Other net taxes"),
    )


def read_reach(world):
    cache = SHELF / "reach.npy"
    if not cache.exists():
        identity = np.eye(len(world.output))
        np.save(cache, np.linalg.inv(identity - world.recipe).astype(np.float32))
    return np.load(cache)