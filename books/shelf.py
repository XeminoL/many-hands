import csv
import io
import json
import struct
import time
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SHELF = Path(__file__).parent / "shelf"
YEAR = 2019
AGENT = {"User-Agent": "many-hands/1.0"}
EXIOBASE = f"https://zenodo.org/api/records/5589597/files/IOT_{YEAR}_pxp.zip/content"
EXIOBASE_PARTS = ("A.txt", "Y.txt", "x.txt", "satellite/S.txt")
OECD = "https://sdmx.oecd.org/public/rest/data/OECD.STI.PIE,DSD_TIM_2025@DF_TIM_2025,1.0"
TRADES = (
    "A01_02", "A03", "B", "C10T12", "C13T15", "C16T18", "C19", "C20_21", "C22", "C23", "C24", "C25", "C26",
    "C27", "C28", "C29", "C30", "C31T33", "D_E", "F", "G", "H", "I", "J", "K", "L", "M_N", "O", "P", "Q", "R_S", "T",
)
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/naio_10_cp15"
PRICE_COLUMNS = ("OTTM", "D21X31", "TS_PP", "TS_BP")
WORLD_BANK = "https://api.worldbank.org/v2/country/all/indicator"
WORLD_BANK_SERIES = {
    "exchange": "PA.NUS.FCRF",
    "prices": "FP.CPI.TOTL",
    "workforce": "SL.TLF.TOTL.IN",
    "unemployed": "SL.UEM.TOTL.ZS",
    "in_farming": "SL.AGR.EMPL.ZS",
    "in_industry": "SL.IND.EMPL.ZS",
    "in_services": "SL.SRV.EMPL.ZS",
}
REGIONS = "https://raw.githubusercontent.com/IndEcol/country_converter/master/country_converter/country_data.tsv"
BLOCK = 8 << 20
DOWNLOADS_AT_ONCE = 4
TRIES = 6
GIVE_UP = (404, 429)


def fetch(url, headers=None):
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, headers={**AGENT, **(headers or {})})
            with urllib.request.urlopen(request, timeout=90) as reply:
                return reply.read(), reply.headers
        except OSError as problem:
            if attempt == TRIES - 1 or getattr(problem, "code", None) in GIVE_UP:
                raise
            time.sleep(3 * (attempt + 1))


def fetch_range(first, last):
    body, _ = fetch(EXIOBASE, {"Range": f"bytes={first}-{last}"})
    assert len(body) == last - first + 1
    return body


class RemoteFile(io.RawIOBase):
    def __init__(self, size):
        self.size, self.position = size, 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (0, self.position, self.size)[whence]
        return self.position

    def read(self, count=-1):
        left = self.size - self.position
        count = left if count < 0 else min(count, left)
        if count <= 0:
            return b""
        body = fetch_range(self.position, self.position + count - 1)
        self.position += count
        return body


def fetch_member(member):
    header = fetch_range(member.header_offset, member.header_offset + 29)
    first = member.header_offset + 30 + sum(struct.unpack("<HH", header[26:30]))
    end = first + member.compress_size
    blocks = [(start, min(start + BLOCK, end) - 1) for start in range(first, end, BLOCK)]
    with ThreadPoolExecutor(DOWNLOADS_AT_ONCE) as pool:
        packed = b"".join(pool.map(lambda block: fetch_range(*block), blocks))
    body = zlib.decompress(packed, -15) if member.compress_type else packed
    assert zlib.crc32(body) == member.CRC
    return body


def fetch_exiobase():
    missing = [part for part in EXIOBASE_PARTS if not (SHELF / Path(part).name).exists()]
    if not missing:
        return
    _, headers = fetch(EXIOBASE, {"Range": "bytes=0-0"})
    archive = zipfile.ZipFile(RemoteFile(int(headers["Content-Range"].split("/")[1])))
    for part in missing:
        body = fetch_member(archive.getinfo(f"IOT_{YEAR}_pxp/{part}"))
        (SHELF / Path(part).name).write_bytes(body)
        print(f"{part:<20}{len(body) / 1e6:>8.0f} MB")


def fetch_oecd(name, key):
    target = SHELF / f"{name}.csv"
    if not target.exists():
        period = f"startPeriod={YEAR}&endPeriod={YEAR}&dimensionAtObservation=AllDimensions"
        body, _ = fetch(f"{OECD}/{key}?{period}", {"Accept": "application/vnd.sdmx.data+csv"})
        target.write_bytes(body)


def fetch_jobs_abroad():
    countries = "+".join(oecd_countries())
    fetch_oecd("jobs_abroad", f"FFD_DEM.{countries}.{'+'.join(TRADES)}..PS.A")


def fetch_shelf_prices():
    target = SHELF / "shelf_prices.json"
    if not target.exists():
        columns = "".join(f"&ind_impv={column}" for column in PRICE_COLUMNS)
        target.write_bytes(fetch(f"{EUROSTAT}?format=JSON&time={YEAR}&unit=MIO_EUR{columns}")[0])


def fetch_world_bank():
    for name, series in WORLD_BANK_SERIES.items():
        target = SHELF / f"{name}.json"
        if not target.exists():
            body, _ = fetch(f"{WORLD_BANK}/{series}?format=json&date={YEAR}:2025&per_page=3000")
            target.write_bytes(body)


def fetch_regions():
    target = SHELF / "regions.tsv"
    if not target.exists():
        target.write_bytes(fetch(REGIONS)[0])


def read_oecd(name):
    with open(SHELF / f"{name}.csv", encoding="utf-8") as lines:
        return list(csv.DictReader(lines))


def read_region_of_country():
    with open(SHELF / "regions.tsv", encoding="utf-8") as lines:
        return {row["ISO3"]: row["EXIO3"] for row in csv.DictReader(lines, delimiter="\t")}


def read_world_bank(name):
    values = {}
    for row in json.loads((SHELF / f"{name}.json").read_text(encoding="utf-8"))[1]:
        if row["value"] is not None:
            values.setdefault(row["countryiso3code"], {})[int(row["date"])] = row["value"]
    return values


def read_shelf_prices():
    table = json.loads((SHELF / "shelf_prices.json").read_text(encoding="utf-8"))
    places = {name: table["dimension"][name]["category"]["index"] for name in table["id"]}

    def lookup(column, product, country):
        wanted = {"ind_impv": column, "prd_amo": product, "geo": country}
        position = 0
        for name, size in zip(table["id"], table["size"]):
            entry = wanted.get(name, next(iter(places[name])))
            if entry not in places[name]:
                return None
            position = position * size + places[name][entry]
        return table["value"].get(str(position))

    return lookup, [country for country in places["geo"] if len(country) == 2]


def oecd_countries():
    known = read_region_of_country()
    counted = {row["REF_AREA"] for row in read_oecd("jobs") if row["MEASURE"] == "EMPN"}
    return sorted(counted & known.keys())


def fetch_all():
    SHELF.mkdir(exist_ok=True)
    fetch_regions()
    fetch_world_bank()
    fetch_oecd("jobs", "EMPN+LABR.....")
    fetch_shelf_prices()
    fetch_exiobase()
    fetch_jobs_abroad()


if __name__ == "__main__":
    fetch_all()