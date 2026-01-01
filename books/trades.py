import numpy as np

TRADE_ENDS = (
    ("A01_02", "Farming", "Products of forestry, logging and related services (02)"),
    ("A03", "Fishing", "Fish and other fishing products; services incidental of fishing (05)"),
    ("B", "Mining", "Chemical and fertilizer minerals, salt and other mining and quarrying products n.e.c."),
    ("C10T12", "Making food", "Tobacco products (16)"),
    ("C13T15", "Making clothes and shoes", "Leather and leather products (19)"),
    ("C16T18", "Making paper and wood", "Printed matter and recorded media (22)"),
    ("C19", "Refining fuel", "Nuclear fuel"),
    ("C20_21", "Making chemicals", "Other Liquid Biofuels"),
    ("C22", "Making rubber and plastic", "Rubber and plastic products (25)"),
    ("C23", "Making glass and cement", "Other non-metallic mineral products"),
    ("C24", "Making metal", "Foundry work services"),
    ("C25", "Making metal parts", "Fabricated metal products, except machinery and equipment (28)"),
    ("C28", "Building machines", "Machinery and equipment n.e.c. (29)"),
    ("C26", "Making electronics", "Office machinery and computers (30)"),
    ("C27", "Making electrical gear", "Electrical machinery and apparatus n.e.c. (31)"),
    ("C26", "Making electronics", "Medical, precision and optical instruments, watches and clocks (33)"),
    ("C29", "Building cars", "Motor vehicles, trailers and semi-trailers (34)"),
    ("C30", "Building ships and bikes", "Other transport equipment (35)"),
    ("C31T33", "Making furniture and toys", "Furniture; other manufactured goods n.e.c. (36)"),
    ("D_E", "Power and water", "Collected and purified water, distribution services of water (41)"),
    ("F", "Building", "Secondary construction material for treatment, Re-processing of secondary construction material into aggregates"),
    ("G", "Selling", "Retail  trade services, except of motor vehicles and motorcycles; repair services of personal and household goods (52)"),
    ("I", "Cooking and hosting", "Hotel and restaurant services (55)"),
    ("H", "Moving things", "Supporting and auxiliary transport services; travel agency services (63)"),
    ("J", "Phones and software", "Post and telecommunication services (64)"),
    ("K", "Banking and insurance", "Services auxiliary to financial intermediation (67)"),
    ("L", "Property", "Real estate services (70)"),
    ("M_N", "Office work", "Renting services of machinery and equipment without operator and of personal and household goods (71)"),
    ("J", "Phones and software", "Computer and related services (72)"),
    ("M_N", "Office work", "Other business services (74)"),
    ("O", "Government", "Public administration and defence services; compulsory social security services (75)"),
    ("P", "Teaching", "Education services (80)"),
    ("Q", "Health and care", "Health and social work services (85)"),
    ("D_E", "Power and water", "Wood waste for treatment: landfill"),
    ("R_S", "Other services", "Other services (93)"),
    ("T", "Housework for pay", "Private households with employed persons (95)"),
    ("R_S", "Other services", "Extra-territorial organizations and bodies"),
)
CODES = tuple(dict.fromkeys(code for code, _, _ in TRADE_ENDS))
NAMES = tuple(dict.fromkeys(name for _, name, _ in TRADE_ENDS))


def trade_of_products(products):
    trades, start = np.empty(len(products), dtype=int), 0
    for code, _, last in TRADE_ENDS:
        end = products.index(last) + 1
        assert end > start, last
        trades[start:end] = CODES.index(code)
        start = end
    assert start == len(products)
    return trades