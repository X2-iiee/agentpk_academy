import re
import pandas as pd

POPULAR_INSTITUTES_DATA = [
    {
        "name": "NUST (National University of Sciences & Technology)",
        "short": "NUST",
        "city": "Islamabad",
        "sector": "Public",
        "entry_test": "NET",
        "est_year": 1991,
        "approx_semester_fee_pkr": 165000,
        "website": "https://nust.edu.pk",
        "aliases": ["nust", "national university of sciences"],
    },
    {
        "name": "LUMS (Lahore University of Management Sciences)",
        "short": "LUMS",
        "city": "Lahore",
        "sector": "Private",
        "entry_test": "LCAT / SAT",
        "est_year": 1984,
        "approx_semester_fee_pkr": 650000,
        "website": "https://lums.edu.pk",
        "aliases": ["lums", "lahore university of management"],
    },
    {
        "name": "FAST-NUCES",
        "short": "FAST-NUCES",
        "city": "Islamabad / Karachi / Lahore",
        "sector": "Private",
        "entry_test": "NU Test / NAT / SAT",
        "est_year": 2000,
        "approx_semester_fee_pkr": 160000,
        "website": "https://nu.edu.pk",
        "aliases": ["fast", "nuces", "fast-nuces", "national university of computer"],
    },
    {
        "name": "IBA Karachi",
        "short": "IBA",
        "city": "Karachi",
        "sector": "Public",
        "entry_test": "IBA Test / SAT",
        "est_year": 1955,
        "approx_semester_fee_pkr": 310000,
        "website": "https://iba.edu.pk",
        "aliases": ["iba", "iba karachi", "institute of business administration"],
    },
    {
        "name": "UET Lahore",
        "short": "UET Lahore",
        "city": "Lahore",
        "sector": "Public",
        "entry_test": "ECAT",
        "est_year": 1921,
        "approx_semester_fee_pkr": 75000,
        "website": "https://uet.edu.pk",
        "aliases": ["uet", "uet lahore", "university of engineering and technology lahore"],
    },
    {
        "name": "NED University of Engineering & Technology",
        "short": "NED",
        "city": "Karachi",
        "sector": "Public",
        "entry_test": "NED Entry Test",
        "est_year": 1921,
        "approx_semester_fee_pkr": 55000,
        "website": "https://neduet.edu.pk",
        "aliases": ["ned", "neduet", "ned university"],
    },
    {
        "name": "Sir Syed University of Engineering & Technology (SSUET)",
        "short": "SSUET",
        "city": "Karachi",
        "sector": "Private",
        "entry_test": "SSUET Test",
        "est_year": 1993,
        "approx_semester_fee_pkr": 125000,
        "website": "https://ssuet.edu.pk",
        "aliases": ["ssuet", "sir syed", "sir syed university", "sirsyed"],
    },
    {
        "name": "Institute of Industrial Electronics Engineering (IIEE-PCSIR)",
        "short": "IIEE-PCSIR",
        "city": "Karachi",
        "sector": "Public (PCSIR / NED Affiliated)",
        "entry_test": "IIEE / NED Test",
        "est_year": 1989,
        "approx_semester_fee_pkr": 65000,
        "website": "https://iiee.edu.pk",
        "aliases": ["iiee", "pcsir", "industrial electronics", "iiee-pcsir"],
    },
    {
        "name": "COMSATS University Islamabad",
        "short": "COMSATS",
        "city": "Islamabad / Lahore / Karachi",
        "sector": "Public",
        "entry_test": "NTS NAT",
        "est_year": 1998,
        "approx_semester_fee_pkr": 115000,
        "website": "https://comsats.edu.pk",
        "aliases": ["comsats", "cui"],
    },
    {
        "name": "Aga Khan University (AKU)",
        "short": "AKU",
        "city": "Karachi",
        "sector": "Private",
        "entry_test": "AKU Entry Test",
        "est_year": 1983,
        "approx_semester_fee_pkr": 850000,
        "website": "https://aku.edu",
        "aliases": ["aku", "aga khan", "agha khan"],
    },
    {
        "name": "GIKI (Ghulam Ishaq Khan Institute)",
        "short": "GIKI",
        "city": "Topi, KPK",
        "sector": "Private",
        "entry_test": "GIKI Test",
        "est_year": 1993,
        "approx_semester_fee_pkr": 420000,
        "website": "https://giki.edu.pk",
        "aliases": ["giki", "ghulam ishaq khan"],
    },
    {
        "name": "Quaid-i-Azam University (QAU)",
        "short": "QAU",
        "city": "Islamabad",
        "sector": "Public",
        "entry_test": "Departmental / Merit",
        "est_year": 1967,
        "approx_semester_fee_pkr": 45000,
        "website": "https://qau.edu.pk",
        "aliases": ["qau", "quaid-i-azam", "quaid e azam"],
    },
    {
        "name": "University of the Punjab",
        "short": "PU",
        "city": "Lahore",
        "sector": "Public",
        "entry_test": "PU Entry Test",
        "est_year": 1882,
        "approx_semester_fee_pkr": 35000,
        "website": "https://pu.edu.pk",
        "aliases": ["punjab university", "university of the punjab", "pu lahore"],
    },
    {
        "name": "University of Karachi (KU)",
        "short": "KU",
        "city": "Karachi",
        "sector": "Public",
        "entry_test": "KU Entry Test",
        "est_year": 1951,
        "approx_semester_fee_pkr": 30000,
        "website": "https://uok.edu.pk",
        "aliases": ["ku", "uok", "university of karachi", "karachi university"],
    },
]


def get_institutes_df() -> pd.DataFrame:
    return pd.DataFrame(POPULAR_INSTITUTES_DATA)


def find_popular_institute(user_text: str):
    """Returns the matching institute dict using exact/word-boundary matching."""
    cleaned = user_text.strip().lower()
    if not cleaned:
        return None

    # 1. Exact match on full name or short code first
    for inst in POPULAR_INSTITUTES_DATA:
        if cleaned == inst["name"].lower() or cleaned == inst["short"].lower():
            return inst

    # 2. Whole-word boundary match on aliases (prevents 'uet' from matching 'ssuet')
    for inst in POPULAR_INSTITUTES_DATA:
        for alias in inst["aliases"]:
            pattern = r"\b" + re.escape(alias.lower()) + r"\b"
            if re.search(pattern, cleaned):
                return inst

    return None
