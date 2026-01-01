PLACES = {
    "AT": ("Austria", "AUT", "EUR", 20, 10), "BE": ("Belgium", "BEL", "EUR", 21, 6),
    "BG": ("Bulgaria", "BGR", "BGN", 20, 20), "CY": ("Cyprus", "CYP", "EUR", 19, 5),
    "CZ": ("Czechia", "CZE", "CZK", 21, 15), "DE": ("Germany", "DEU", "EUR", 19, 7),
    "DK": ("Denmark", "DNK", "DKK", 25, 25), "EE": ("Estonia", "EST", "EUR", 20, 20),
    "ES": ("Spain", "ESP", "EUR", 21, 10), "FI": ("Finland", "FIN", "EUR", 24, 14),
    "FR": ("France", "FRA", "EUR", 20, 5.5), "GR": ("Greece", "GRC", "EUR", 24, 13),
    "HR": ("Croatia", "HRV", "EUR", 25, 13), "HU": ("Hungary", "HUN", "HUF", 27, 18),
    "IE": ("Ireland", "IRL", "EUR", 23, 0), "IT": ("Italy", "ITA", "EUR", 22, 10),
    "LT": ("Lithuania", "LTU", "EUR", 21, 21), "LU": ("Luxembourg", "LUX", "EUR", 17, 3),
    "LV": ("Latvia", "LVA", "EUR", 21, 21), "MT": ("Malta", "MLT", "EUR", 18, 0),
    "NL": ("the Netherlands", "NLD", "EUR", 21, 9), "PL": ("Poland", "POL", "PLN", 23, 5),
    "PT": ("Portugal", "PRT", "EUR", 23, 6), "RO": ("Romania", "ROU", "RON", 19, 9),
    "SE": ("Sweden", "SWE", "SEK", 25, 12), "SI": ("Slovenia", "SVN", "EUR", 22, 9.5),
    "SK": ("Slovakia", "SVK", "EUR", 20, 20), "GB": ("the United Kingdom", "GBR", "GBP", 20, 0),
    "US": ("the United States", "USA", "USD", 0, 0), "JP": ("Japan", "JPN", "JPY", 10, 8),
    "CN": ("China", "CHN", "CNY", 13, 9), "CA": ("Canada", "CAN", "CAD", 0, 0),
    "KR": ("South Korea", "KOR", "KRW", 10, 0), "BR": ("Brazil", "BRA", "BRL", 18, 7),
    "IN": ("India", "IND", "INR", 18, 5), "MX": ("Mexico", "MEX", "MXN", 16, 0),
    "RU": ("Russia", "RUS", "RUB", 20, 10), "AU": ("Australia", "AUS", "AUD", 10, 0),
    "CH": ("Switzerland", "CHE", "CHF", 7.7, 2.5), "TR": ("Turkey", "TUR", "TRY", 18, 8),
    "TW": ("Taiwan", "TWN", "", 5, 5), "NO": ("Norway", "NOR", "NOK", 25, 15),
    "ID": ("Indonesia", "IDN", "IDR", 10, 0), "ZA": ("South Africa", "ZAF", "ZAR", 15, 15),
    "WA": ("the rest of Asia and the Pacific", "", "", 0, 0), "WL": ("the rest of Latin America", "", "", 0, 0),
    "WE": ("the rest of Europe", "", "", 0, 0), "WF": ("the rest of Africa", "", "", 0, 0),
    "WM": ("the Middle East", "", "", 0, 0),
}
LATE_EURO = {"HRV": 7.5345}
EUROSTAT_NAMES = {"GR": "EL"}
SHOPPERS = tuple(region for region, place in PLACES.items() if place[2])


def place_name(region):
    return PLACES[region][0]


def country_code(region):
    return PLACES[region][1]


def currency(region):
    return PLACES[region][2]


def sales_tax(region, food):
    return PLACES[region][4 if food else 3] / 100