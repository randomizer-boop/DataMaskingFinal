
# English data for ChinaShipments logistics case study
#Destination cities in Russia and Kazakhstan
CITY_TO_REGION = {
    "Moscow": "Central Russia",
    "Voronezh": "Central Russia",
    "Nizhny Novgorod": "Volga Region",
    "Kazan": "Volga Region",
    "Samara": "Volga Region",
    "Yekaterinburg": "Ural Region",
    "Chelyabinsk": "Ural Region",
    "Tyumen": "Ural Region",
    "Novosibirsk": "Siberia",
    "Barnaul": "Siberia",
    "Tomsk": "Siberia",
    "Omsk": "Siberia",
    "Krasnoyarsk": "Siberia",
    "Irkutsk": "Siberia",
    "Vladivostok": "Russian Far East",
    "Khabarovsk": "Russian Far East",
    "Almaty": "South Kazakhstan",
    "Shymkent": "South Kazakhstan",
    "Astana": "North Kazakhstan",
    "Karaganda": "Central Kazakhstan",
    "Aktobe": "West Kazakhstan",
    "Pavlodar": "North Kazakhstan",
    "Kostanay": "North Kazakhstan",
}

CITY_COUNTRY = {
    city: ("Kazakhstan" if city in {
        "Almaty", "Shymkent", "Astana", "Karaganda", "Aktobe", "Pavlodar", "Kostanay"
    } else "Russia")
    for city in CITY_TO_REGION
}

CITY_WEIGHTS = {
    "Moscow": 8, "Novosibirsk": 8, "Yekaterinburg": 5, "Vladivostok": 4,
    "Krasnoyarsk": 3, "Kazan": 3, "Almaty": 7, "Astana": 5,
    "Karaganda": 3, "Shymkent": 3, "Omsk": 2, "Irkutsk": 2,
    "Khabarovsk": 2, "Chelyabinsk": 2, "Samara": 2, "Pavlodar": 2,
    "Aktobe": 1, "Kostanay": 1, "Barnaul": 1, "Tomsk": 1,
    "Tyumen": 1, "Voronezh": 1, "Nizhny Novgorod": 1,
}

#Departure hubs in China
ORIGINS = ["Yiwu", "Guangzhou", "Shenzhen", "Shanghai", "Ningbo", "Qingdao"]

BUSINESSES = {
    "toys": {"description": "children's toys", "cargo": "children's toys",
             "category": "consumer goods", "kg": (50, 800), "usd_kg": (5, 12)},
    "phones": {"description": "smartphones and accessories", "cargo": "smartphones and accessories",
               "category": "electronics", "kg": (20, 300), "usd_kg": (60, 150)},
    "autoparts": {"description": "automotive spare parts", "cargo": "automotive spare parts",
                  "category": "industrial goods", "kg": (100, 3000), "usd_kg": (8, 20)},
    "clothes": {"description": "clothing", "cargo": "clothing",
                "category": "consumer goods", "kg": (50, 1000), "usd_kg": (10, 25)},
    "furniture": {"description": "furniture", "cargo": "furniture",
                  "category": "consumer goods", "kg": (300, 5000), "usd_kg": (3, 8)},
    "led": {"description": "LED lighting", "cargo": "LED lighting",
            "category": "electronics", "kg": (50, 600), "usd_kg": (15, 30)},
    "cosmetics": {"description": "cosmetics", "cargo": "cosmetics",
                  "category": "consumer goods", "kg": (30, 400), "usd_kg": (20, 50)},
    "tools": {"description": "power tools", "cargo": "power tools",
              "category": "industrial goods", "kg": (100, 1500), "usd_kg": (12, 25)},
    "sport": {"description": "sports equipment", "cargo": "sports equipment",
              "category": "consumer goods", "kg": (100, 1200), "usd_kg": (6, 15)},
    "appliances": {"description": "home appliances", "cargo": "home appliances",
                   "category": "electronics", "kg": (200, 3000), "usd_kg": (8, 18)},
}

PRODUCT_TERMS = {}
for item in BUSINESSES.values():
    PRODUCT_TERMS[item["cargo"]] = item["category"]

VALUE_BUCKETS = [
    (5000, "under 5,000 USD"),
    (20000, "5,000-20,000 USD"),
    (50000, "20,000-50,000 USD"),
    (float("inf"), "over 50,000 USD"),
]
WEIGHT_BUCKETS = [
    (100, "under 100 kg"),
    (500, "100-500 kg"),
    (2000, "500-2,000 kg"),
    (float("inf"), "over 2,000 kg"),
]

def value_bucket(usd):
    for upper, label in VALUE_BUCKETS:
        if usd < upper:
            return label
    return VALUE_BUCKETS[-1][1]


def weight_bucket(kg):
    for upper, label in WEIGHT_BUCKETS:
        if kg < upper:
            return label
    return WEIGHT_BUCKETS[-1][1]

ISSUES = {
    "certificate": {"text": "required conformity document is missing",
                    "keywords": ["conformity document", "certificate"]},
    "inspection": {"text": "shipment was selected for customs inspection",
                   "keywords": ["customs inspection", "inspection"]},
    "border": {"text": "shipment is waiting in a border crossing queue",
               "keywords": ["border crossing", "queue"]},
    "invoice": {"text": "invoice weight does not match the measured weight",
                "keywords": ["invoice", "weight mismatch"]},
    "damage": {"text": "packaging was damaged during handling",
               "keywords": ["damaged packaging", "damage"]},
}

FIRST_NAMES = [
    "Alex", "Daniel", "Michael", "David", "James", "Robert", "John", "William",
    "Richard", "Joseph", "Thomas", "Christopher", "Andrew", "Matthew", "Joshua",
    "Anthony", "Mark", "Steven", "Paul", "Kevin", "Sarah", "Anna", "Maria",
    "Emma", "Olivia", "Sofia", "Emily", "Natalie", "Grace", "Laura", "Julia",
    "Victoria", "Elizabeth", "Mia", "Chloe", "Lily", "Helen", "Diana", "Nina",
    "Kate", "Rachel", "Alice", "Rebecca", "Samantha", "Clara", "Megan", "Amy",
    "Isabella", "Eva", "Martha", "Leah", "Zoe", "Irene", "Lena", "Tanya",
    "Irina", "Mila", "Elena", "Oksana", "Alina", "Daria", "Polina", "Vera",
]
SURNAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis",
    "Garcia", "Rodriguez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore",
    "Jackson", "Martin", "Lee", "Perez", "Thompson", "White", "Harris",
    "Sanchez", "Clark", "Lewis", "Robinson", "Walker", "Young", "Allen",
    "King", "Wright", "Scott", "Green", "Baker", "Adams", "Nelson", "Hill",
    "Ramirez", "Campbell", "Mitchell", "Roberts", "Carter", "Phillips",
    "Evans", "Turner", "Torres", "Parker", "Collins", "Edwards", "Stewart",
    "Morris", "Morozov", "Ivanov", "Petrov", "Sokolov", "Kuznetsov",
    "Smirnov", "Volkov", "Lebedev", "Popov", "Novikov", "Kozlov", "Orlov",
    "Khan", "Kim", "Akhmetov", "Nurgaliyev", "Sadykov", "Omarov", "Aliyev",
    "Bekturov", "Iskakov", "Tulegenov", "Zhaksylykov", "Kassymov", "Bekov",
]

COMPANY_NAMES = [
    "East Bridge Trading", "North Star Imports", "Steppe Market Ltd",
    "Orion Wholesale", "Silk Road Supplies", "Vector Trade Group",
    "Blue River Commerce", "Golden Gate Imports", "Atlas Distribution",
    "Caspian Goods", "Meridian Retail", "Pioneer Components",
    "Eastline Partners", "Summit Wholesale", "Aral Trade House",
    "Nova Market", "Continental Supply", "Brightway Imports",
    "Central Asia Goods", "Pacific Retail Group", "Delta Commerce",
    "Everest Trading", "Union Distribution", "Silver Route Ltd",
    "Prime Cargo Buyers", "Horizon Supplies", "Alatau Market",
    "Boreal Trade", "Eastern Link", "Grand Bazaar Imports",
]

STREETS = [
    "Market Street", "Green Street", "Central Avenue", "River Road",
    "Park Lane", "Industrial Road", "Oak Street", "Main Avenue",
    "Lake Road", "Garden Street", "Station Road", "North Avenue",
    "Warehouse Lane", "Sunrise Street", "Victory Avenue",
]
PHONE_PREFIXES = {
    "Russia": ["903", "905", "916", "926", "950", "960", "983", "999", "914", "924"],
    "Kazakhstan": ["701", "702", "705", "707", "747", "771", "775", "776", "777", "778"],
}
EMAIL_DOMAINS = ["example.com", "mail.test", "logistics.test", "customer.test"]
MONTHS = ["", "January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
