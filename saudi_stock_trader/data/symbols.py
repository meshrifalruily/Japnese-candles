"""Saudi main market (TASI) symbols in Yahoo Finance format.

Nomu / Parallel Market symbols are intentionally excluded. This bundled list
is a practical fallback. If the sibling "Stock market analysis" project exists,
its cached `data/tasi_universe.csv` is used first because it is broader and
contains Arabic company names.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

NOMU_PREFIXES = ("95", "96")
DEFAULT_EXTERNAL_UNIVERSE = (
    Path.home() / "Documents" / "Stock market analysis" / "data" / "tasi_universe.csv"
)

TASI_SYMBOLS = {
    "1010.SR": "Riyad Bank",
    "1020.SR": "Bank AlJazira",
    "1030.SR": "Saudi Investment Bank",
    "1050.SR": "Saudi Awwal Bank",
    "1060.SR": "Saudi British Bank",
    "1080.SR": "Arab National Bank",
    "1120.SR": "Al Rajhi Bank",
    "1140.SR": "Bank Albilad",
    "1150.SR": "Alinma Bank",
    "1180.SR": "Saudi National Bank",
    "1182.SR": "Amlak International",
    "1183.SR": "Saudi Home Loans",
    "1201.SR": "Takween",
    "1202.SR": "MEPCO",
    "1210.SR": "Basic Chemical Industries",
    "1211.SR": "Saudi Arabian Mining",
    "1212.SR": "Astra Industrial",
    "1213.SR": "Naseej",
    "1214.SR": "Al Hassan Ghazi Ibrahim Shaker",
    "1301.SR": "United Wire Factories",
    "1302.SR": "Bawan",
    "1303.SR": "Electrical Industries",
    "1304.SR": "Al Yamamah Steel",
    "1320.SR": "Saudi Steel Pipe",
    "1321.SR": "East Pipes",
    "1322.SR": "Almasane Alkobra Mining",
    "1810.SR": "Seera Group",
    "1820.SR": "Abdulmohsen Alhokair Group",
    "1830.SR": "Leejam Sports",
    "1831.SR": "Maharah",
    "1832.SR": "Sadr Logistics",
    "1833.SR": "Elm",
    "1834.SR": "Saudi Manpower Solutions",
    "2001.SR": "Methanol Chemicals",
    "2010.SR": "SABIC",
    "2020.SR": "SABIC Agri-Nutrients",
    "2030.SR": "Saudi Arabia Refineries",
    "2040.SR": "Saudi Ceramic",
    "2050.SR": "Savola Group",
    "2060.SR": "National Industrialization",
    "2070.SR": "Saudi Pharmaceutical",
    "2080.SR": "National Gas and Industrialization",
    "2081.SR": "Alkhorayef Water and Power",
    "2082.SR": "ACWA Power",
    "2083.SR": "The Power and Water Utility Company",
    "2084.SR": "Miahona",
    "2090.SR": "National Gypsum",
    "2100.SR": "Wafrah",
    "2110.SR": "Saudi Cable",
    "2120.SR": "Saudi Advanced Industries",
    "2130.SR": "Saudi Industrial Development",
    "2140.SR": "AYYAN Investment",
    "2150.SR": "The National Company for Glass Industries",
    "2160.SR": "Saudi Arabian Amiantit",
    "2170.SR": "Alujain",
    "2180.SR": "Filing and Packing Materials",
    "2190.SR": "Saudi Industrial Services",
    "2200.SR": "Arabian Pipes",
    "2210.SR": "Nama Chemicals",
    "2220.SR": "National Metal Manufacturing",
    "2222.SR": "Saudi Aramco",
    "2230.SR": "Saudi Chemical",
    "2240.SR": "Zamil Industrial",
    "2250.SR": "Saudi Industrial Investment Group",
    "2270.SR": "Saudia Dairy and Foodstuff",
    "2280.SR": "Almarai",
    "2281.SR": "Tanmiya Food",
    "2282.SR": "Nadec",
    "2283.SR": "First Milling",
    "2284.SR": "Modern Mills",
    "2290.SR": "Yanbu Cement",
    "2300.SR": "Saudi Paper Manufacturing",
    "2310.SR": "Sahara International Petrochemical",
    "2320.SR": "Al-Babtain Power",
    "2330.SR": "Advanced Petrochemical",
    "2340.SR": "Al Abdullatif Industrial",
    "2350.SR": "Saudi Kayan",
    "2360.SR": "Saudi Vitrified Clay Pipes",
    "2370.SR": "Middle East Specialized Cables",
    "2380.SR": "Rabigh Refining and Petrochemical",
    "2381.SR": "Arabian Drilling",
    "2382.SR": "Ades Holding",
    "3001.SR": "Hail Cement",
    "3002.SR": "Najran Cement",
    "3003.SR": "City Cement",
    "3004.SR": "Northern Region Cement",
    "3005.SR": "Umm Al-Qura Cement",
    "3007.SR": "Zahrat Al Waha",
    "3008.SR": "Al Kathiri Holding",
    "3010.SR": "Arabian Cement",
    "3020.SR": "Yamama Cement",
    "3030.SR": "Saudi Cement",
    "3040.SR": "Qassim Cement",
    "3050.SR": "Southern Province Cement",
    "3060.SR": "Yanbu Cement",
    "3080.SR": "Eastern Province Cement",
    "3090.SR": "Tabuk Cement",
    "3091.SR": "Al Jouf Cement",
    "4001.SR": "Abdullah Al Othaim Markets",
    "4002.SR": "Mouwasat Medical Services",
    "4003.SR": "United Electronics",
    "4004.SR": "Dallah Healthcare",
    "4005.SR": "National Medical Care",
    "4006.SR": "Saudi Marketing",
    "4007.SR": "Al Hammadi Holding",
    "4008.SR": "Saudi Company for Hardware",
    "4009.SR": "Middle East Healthcare",
    "4011.SR": "Lazurde",
    "4012.SR": "Thob Al Aseel",
    "4013.SR": "Dr. Sulaiman Al Habib Medical",
    "4014.SR": "Scientific and Medical Equipment House",
    "4015.SR": "Jamjoom Pharma",
    "4016.SR": "Middle East Pharmaceutical",
    "4020.SR": "Saudi Real Estate",
    "4030.SR": "National Shipping Company",
    "4031.SR": "Saudi Ground Services",
    "4040.SR": "Saudi Public Transport",
    "4050.SR": "Saudi Automotive Services",
    "4051.SR": "Baazeem Trading",
    "4061.SR": "Anaam International",
    "4070.SR": "Tihama Advertising",
    "4071.SR": "Arabian Contracting Services",
    "4072.SR": "MBC Group",
    "4080.SR": "Aseer Trading",
    "4081.SR": "Nayifat Finance",
    "4082.SR": "Morabaha Marina Financing",
    "4090.SR": "Taiba Investments",
    "4100.SR": "Makkah Construction",
    "4110.SR": "Batic Investments",
    "4130.SR": "Al Baha Investment",
    "4140.SR": "Saudi Industrial Export",
    "4141.SR": "Al-Omran Industrial",
    "4142.SR": "Riyadh Cables",
    "4143.SR": "Taleem REIT",
    "4144.SR": "Saudi Networkers Services",
    "4145.SR": "Al Majed Oud",
    "4150.SR": "Arriyadh Development",
    "4160.SR": "Thimar",
    "4161.SR": "BinDawood Holding",
    "4162.SR": "Almunajem Foods",
    "4163.SR": "Al Dawaa Medical Services",
    "4164.SR": "Nahdi Medical",
    "4165.SR": "Al Majed for Oud",
    "4170.SR": "Tourism Enterprise",
    "4180.SR": "Fitaihi Holding",
    "4190.SR": "Jarir Marketing",
    "4191.SR": "Abdullah Saad Mohammed Abo Moati",
    "4192.SR": "Al Saif Stores",
    "4193.SR": "Nice One",
    "4200.SR": "Aldrees Petroleum",
    "4210.SR": "Saudi Research and Media",
    "4220.SR": "Emaar The Economic City",
    "4230.SR": "Red Sea International",
    "4240.SR": "Fawaz Abdulaziz Alhokair",
    "4250.SR": "Jabal Omar Development",
    "4260.SR": "United International Transportation",
    "4261.SR": "Theeb Rent a Car",
    "4262.SR": "Lumi Rental",
    "4263.SR": "Saudi Cargo",
    "4270.SR": "Saudi Printing and Packaging",
    "4280.SR": "Kingdom Holding",
    "4290.SR": "Alkhaleej Training",
    "4291.SR": "National Company for Learning",
    "4292.SR": "Ataa Educational",
    "4300.SR": "Dar Alarkan",
    "4310.SR": "Knowledge Economic City",
    "4320.SR": "Alandalus Property",
    "4321.SR": "Arabian Centres",
    "4322.SR": "Retal Urban Development",
    "4323.SR": "Sumou Real Estate",
    "4330.SR": "Riyad REIT",
    "4331.SR": "Aljazira REIT",
    "4332.SR": "Jadwa REIT Saudi",
    "4333.SR": "Taleem REIT",
    "4334.SR": "Al Maather REIT",
    "4335.SR": "Musharaka REIT",
    "4336.SR": "Mulkia Gulf REIT",
    "4337.SR": "SICO Saudi REIT",
    "4338.SR": "AlAhli REIT 1",
    "4339.SR": "Derayah REIT",
    "4340.SR": "Al Rajhi REIT",
    "4342.SR": "Jadwa REIT Al Haramain",
    "4344.SR": "SEDCO Capital REIT",
    "4345.SR": "Swicorp Wabel REIT",
    "4346.SR": "MEFIC REIT",
    "4347.SR": "Bonyan REIT",
    "4348.SR": "Alkhabeer REIT",
    "4349.SR": "Alinma Retail REIT",
    "5110.SR": "Saudi Electricity",
    "6001.SR": "Halwani Bros",
    "6002.SR": "Herfy Food Services",
    "6004.SR": "Saudi Airlines Catering",
    "6010.SR": "National Agricultural Development",
    "6012.SR": "Raydan Food",
    "6013.SR": "Development Works Food",
    "6014.SR": "Alamar Foods",
    "6015.SR": "Americana Restaurants",
    "6020.SR": "Al Gassim Investment",
    "6040.SR": "Tabuk Agricultural",
    "6050.SR": "Saudi Fisheries",
    "6060.SR": "Ash-Sharqiyah Development",
    "6070.SR": "Al-Jouf Agricultural",
    "6090.SR": "Jazan Energy and Development",
    "7010.SR": "Saudi Telecom",
    "7020.SR": "Etihad Etisalat",
    "7030.SR": "Mobile Telecommunication Saudi",
    "7040.SR": "Etihad Atheeb Telecommunication",
    "7200.SR": "Al Moammar Information Systems",
    "7201.SR": "Arab Sea Information Systems",
    "7202.SR": "Arabian Internet and Communications Services",
    "7203.SR": "Elm",
    "7204.SR": "Perfect Presentation",
    "8010.SR": "The Company for Cooperative Insurance",
    "8012.SR": "Aljazira Takaful",
    "8020.SR": "Malath Insurance",
    "8030.SR": "Mediterranean and Gulf Insurance",
    "8040.SR": "Allianz Saudi Fransi",
    "8050.SR": "Salama Cooperative Insurance",
    "8060.SR": "Walaa Cooperative Insurance",
    "8070.SR": "Arabian Shield Cooperative Insurance",
    "8100.SR": "Saudi Arabian Cooperative Insurance",
    "8120.SR": "Gulf Union Alahlia",
    "8150.SR": "Allied Cooperative Insurance",
    "8160.SR": "Arabia Insurance Cooperative",
    "8170.SR": "Al-Etihad Cooperative Insurance",
    "8180.SR": "Al Sagr Cooperative Insurance",
    "8190.SR": "United Cooperative Assurance",
    "8200.SR": "Saudi Reinsurance",
    "8210.SR": "Bupa Arabia",
    "8230.SR": "Al Rajhi Takaful",
    "8240.SR": "Chubb Arabia",
    "8250.SR": "Gulf Insurance Group",
    "8260.SR": "Gulf General Cooperative Insurance",
    "8270.SR": "Buruj Cooperative Insurance",
    "8280.SR": "Al Alamiya Insurance",
    "8300.SR": "Wataniya Insurance",
    "8310.SR": "Amana Insurance",
    "8311.SR": "Saudi Enaya",
    "8313.SR": "Rasan",
}


def classify_market(symbol: str) -> str:
    code = str(symbol).replace(".SR", "").strip()
    if code.startswith(NOMU_PREFIXES):
        return "نمو"
    return "السوق الرئيسي"


def normalize_saudi_symbol(symbol: str) -> str:
    symbol = str(symbol).strip()
    if symbol.endswith(".SR"):
        return symbol
    if symbol.isdigit():
        return f"{symbol}.SR"
    return symbol


def load_external_tasi_symbols() -> dict[str, str]:
    universe_path = Path(os.getenv("TASI_UNIVERSE_PATH", str(DEFAULT_EXTERNAL_UNIVERSE)))
    if not universe_path.exists():
        return {}

    try:
        df = pd.read_csv(universe_path)
    except Exception:
        return {}

    required = {"symbol", "name"}
    if df.empty or not required.issubset(df.columns):
        return {}

    symbols: dict[str, str] = {}
    for _, row in df.iterrows():
        symbol = normalize_saudi_symbol(row["symbol"])
        if not symbol.endswith(".SR"):
            continue
        if classify_market(symbol) != "السوق الرئيسي":
            continue

        name = row.get("name_arabic") or row.get("name") or symbol
        symbols[symbol] = str(name).strip()

    return dict(sorted(symbols.items()))


def get_full_tasi_universe() -> dict[str, str]:
    external = load_external_tasi_symbols()
    if external:
        return external
    return dict(sorted(TASI_SYMBOLS.items()))


def get_tasi_symbols(limit: int | None = None) -> dict[str, str]:
    items = get_full_tasi_universe()
    if limit is None:
        return items
    return dict(list(items.items())[:limit])
