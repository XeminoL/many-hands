import json
from pathlib import Path

import numpy as np

from books.goods import GOODS
from books.measured import by_trade, per_trade, use_measured_work
from books.neighbours import COUNTRY_NAMES, neighbour_shares, read_pay_per_job
from books.places import SHOPPERS, currency, place_name
from books.plain_words import DOING
from books.till import Till, euros_then_per_coin_now
from books.trades import CODES, NAMES
from books.world import read_reach, read_world

STOCK = Path(__file__).parent.parent / "counter" / "stock"
SMALLEST_LINE = 0.004
LINES_KEPT = 12
TRADES_NAMED = 3
SUPPLIERS_KEPT = 12
MAKERS_KEPT = 6
DIGITS = 4


def short(value):
    return float(f"{value:.{DIGITS}g}")


def write_json(name, content):
    (STOCK / name).write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def name_places(world, reached, neighbours, shopper):
    column = world.regions.index(shopper)
    shares, pay_per_job = neighbours
    tables = [per_trade(world, rate * reached) for rate in (world.hours, world.wages, world.jobs)]
    lines = {}
    for region, hours, pay, jobs in zip(world.regions, *tables):
        for country, share in shares.get(region, {}).items():
            part = share[:, column]
            lines[COUNTRY_NAMES[country]] = hours * part, jobs * part * pay_per_job[country]
        named = sum((share[:, column] for share in shares.get(region, {}).values()), np.zeros(len(CODES)))
        unnamed = np.maximum(1 - named, 0)
        lines[place_name(region)] = hours * unnamed, pay * unnamed
    return {place: row[0] for place, row in lines.items()}, {place: row[1] for place, row in lines.items()}


def receipt(world, good, shopper, reached, neighbours, basket, tax_part, behind):
    hours, pay = name_places(world, reached, neighbours, shopper)
    total = sum(row.sum() for row in hours.values())
    ordered = sorted(hours, key=lambda place: -hours[place].sum())
    kept = [place for place in ordered if hours[place].sum() > SMALLEST_LINE * total][:LINES_KEPT]
    lines = [
        [place, short(hours[place].sum()), short(pay[place].sum()),
         [int(trade) for trade in np.argsort(-hours[place])[:TRADES_NAMED] if hours[place][trade] > 0.05 * hours[place].sum()]]
        for place in kept
    ]
    all_pay = sum(row.sum() for row in pay.values())
    owners = ((world.wages + world.owners) * reached).sum() - all_pay
    makers = np.argsort(-basket * behind)[:MAKERS_KEPT]
    return {
        "hours": short(total),
        "pay": short(all_pay),
        "owners": short(owners),
        "tax": short(tax_part + (world.taxes * reached).sum()),
        "lines": lines,
        "others": [short(total - sum(line[1] for line in lines)), short(all_pay - sum(line[2] for line in lines)), len(ordered) - len(kept)],
        "makers": [[int(node), short(basket[node])] for node in makers if basket[node] > 0],
    }


def print_receipts(world, reach, neighbours):
    till = Till(world)
    behind = work_behind(world, reach)
    hourly_pay = by_trade(world, world.wages).sum(1) / by_trade(world, world.hours).sum(1)
    shops = {}
    for shopper in SHOPPERS:
        baskets, tax_parts = zip(*(till.basket(good, shopper) for good in GOODS))
        reached = reach @ np.stack(baskets, 1).astype(np.float32)
        euros, year = euros_then_per_coin_now(shopper)
        shops[shopper] = {
            "name": place_name(shopper), "currency": currency(shopper), "euros": short(euros), "year": year,
            "hourlyPay": short(hourly_pay[world.regions.index(shopper)] / euros),
        }
        write_json(f"{shopper}.json", [
            receipt(world, good, shopper, reached[:, index].astype(float), neighbours, baskets[index], tax_parts[index], behind)
            for index, good in enumerate(GOODS)
        ])
    return shops


def work_behind(world, reach):
    return world.hours.astype(np.float32) @ reach


def print_suppliers(world, reach):
    behind = work_behind(world, reach)
    weight = world.recipe * behind[:, None]
    top = np.argpartition(-weight, SUPPLIERS_KEPT, axis=0)[:SUPPLIERS_KEPT]
    order = np.argsort(-np.take_along_axis(weight, top, 0), axis=0)
    top = np.take_along_axis(top, order, 0)
    amounts = np.take_along_axis(world.recipe, top, 0)
    with open(STOCK / "suppliers.bin", "wb") as target:
        target.write(world.hours.astype("<f4").tobytes())
        target.write(behind.astype("<f4").tobytes())
        target.write(amounts.T.astype("<f4").tobytes())
        target.write(top.T.astype("<u2").tobytes())


def print_books():
    STOCK.mkdir(parents=True, exist_ok=True)
    world = read_world()
    assert len(DOING) == len(world.products)
    reach = read_reach(world)
    world, _ = use_measured_work(world)
    shops = print_receipts(world, reach, (neighbour_shares(world, reach), read_pay_per_job()))
    print_suppliers(world, reach)
    write_json("index.json", {
        "shops": shops,
        "goods": [{"name": good.name, "euros": good.price, "countedAs": good.counted_as} for good in GOODS],
        "trades": NAMES,
        "regions": [place_name(region) for region in world.regions],
        "doing": DOING,
        "suppliersKept": SUPPLIERS_KEPT,
    })


if __name__ == "__main__":
    print_books()