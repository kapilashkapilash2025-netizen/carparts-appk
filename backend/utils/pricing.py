import re
from typing import Optional

def parse_price_to_float(price_text: str) -> Optional[float]:
    """
    Extract first numeric price from strings like '$23.99', 'CAD 45.50', '23.99'
    Returns float or None.
    """
    if not price_text:
        return None
    txt = price_text.replace(",", "")
    m = re.search(r"[\d.]+", txt)
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None

def clean_price_text(price_text: str) -> str:
    if not price_text:
        return ""
    return price_text.strip()
