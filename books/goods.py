from dataclasses import dataclass


@dataclass(frozen=True)
class Good:
    name: str
    price: int
    product: str
    counted_as: str
    shop_code: str = ""
    wider_code: str = ""
    food: bool = False


GOODS = (
    Good("Phone", 500, "Radio, television and communication equipment and apparatus (32)", "phones, TVs, radios and the chips and network gear around them", "CPA_C26"),
    Good("Laptop", 900, "Office machinery and computers (30)", "computers and office machines", "CPA_C26"),
    Good("Clothes", 40, "Wearing apparel; furs (18)", "clothes", "CPA_C14", "CPA_C13-15"),
    Good("Shoes or bag", 70, "Leather and leather products (19)", "shoes, bags and leather goods", "CPA_C15", "CPA_C13-15"),
    Good("Towels or sheets", 30, "Textiles (17)", "cloth and household textiles", "CPA_C13", "CPA_C13-15"),
    Good("Furniture or toys", 150, "Furniture; other manufactured goods n.e.c. (36)", "furniture, toys, sports gear and jewellery", "CPA_C31_32"),
    Good("Glasses or watch", 120, "Medical, precision and optical instruments, watches and clocks (33)", "glasses, watches and medical devices", "CPA_C26"),
    Good("Fridge or washer", 450, "Machinery and equipment n.e.c. (29)", "home appliances and other machines", "CPA_C28"),
    Good("Lamp or cable", 25, "Electrical machinery and apparatus n.e.c. (31)", "lamps, batteries, cables and other electrical gear", "CPA_C27"),
    Good("Pots and pans", 40, "Fabricated metal products, except machinery and equipment (28)", "things made of metal", "CPA_C25"),
    Good("Plates and cups", 30, "Ceramic goods", "ceramics", "CPA_C23"),
    Good("Plastic or rubber things", 15, "Rubber and plastic products (25)", "plastic and rubber goods", "CPA_C22"),
    Good("Soap or shampoo", 8, "Chemicals nec", "soap, cosmetics, medicine and other chemicals", "CPA_C20"),
    Good("Bike", 400, "Other transport equipment (35)", "bikes, boats, trains and planes", "CPA_C30"),
    Good("Car", 22000, "Motor vehicles, trailers and semi-trailers (34)", "cars and trailers", "CPA_C29"),
    Good("Fruit and vegetables", 10, "Vegetables, fruit, nuts", "vegetables, fruit and nuts", "CPA_A01", food=True),
    Good("Coffee, bread or sweets", 5, "Food products nec", "coffee, bread, sweets and other packed food", "CPA_C10", "CPA_C10-12", True),
    Good("Beef", 15, "Products of meat cattle", "beef", "CPA_C10", "CPA_C10-12", True),
    Good("Pork", 10, "Products of meat pigs", "pork", "CPA_C10", "CPA_C10-12", True),
    Good("Chicken", 8, "Products of meat poultry", "chicken and other poultry", "CPA_C10", "CPA_C10-12", True),
    Good("Fish", 12, "Fish products", "fish products", "CPA_C10", "CPA_C10-12", True),
    Good("Milk or cheese", 5, "Dairy products", "dairy", "CPA_C10", "CPA_C10-12", True),
    Good("Drinks", 6, "Beverages", "drinks", "CPA_C11", "CPA_C10-12"),
    Good("Meal out", 25, "Hotel and restaurant services (55)", "restaurants and hotels"),
    Good("Plane ticket", 200, "Air transport services (62)", "air travel"),
    Good("Bus or taxi", 10, "Other land transportation services", "buses, taxis and trucking"),
    Good("Phone bill", 30, "Post and telecommunication services (64)", "phone, internet and post"),
    Good("Cinema or gym", 12, "Recreational, cultural and sporting services (92)", "culture and sport"),
    Good("Haircut or laundry", 20, "Other services (93)", "haircuts, laundry and other personal services"),
)