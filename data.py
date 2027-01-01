import re
import pandas as pd

# ... (keep POPULAR_INSTITUTES_DATA as is) ...

def find_popular_institute(user_text: str):
    """Returns the matching institute dict using exact/word-boundary matching."""
    cleaned = user_text.strip().lower()
    if not cleaned:
        return None

    # 1. Check exact match on full name or short code first
    for inst in POPULAR_INSTITUTES_DATA:
        if cleaned == inst["name"].lower() or cleaned == inst["short"].lower():
            return inst

    # 2. Check whole-word boundary matches on aliases (prevents 'uet' matching 'ssuet')
    for inst in POPULAR_INSTITUTES_DATA:
        for alias in inst["aliases"]:
            pattern = r"\b" + re.escape(alias.lower()) + r"\b"
            if re.search(pattern, cleaned):
                return inst

    return None
