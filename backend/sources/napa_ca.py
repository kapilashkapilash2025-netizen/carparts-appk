# backend/sources/napa_ca.py

from typing import List, Dict, Tuple
from backend.models import PartItem


def search_napa_ca(query: str) -> Tuple[List[PartItem], Dict]:
    """
    NAPA Canada placeholder source.
    இப்போக்கு dummy static results.
    Real scraping later add பண்ணலாம்.
    """
    q = query.lower().strip()
    items: List[PartItem] = []

    # --- Sample items (dummy) ---
    if "brake" in q:
        items.append(
            PartItem(
                title="NAPA Premium Brake Pads (Sample)",
                position=None,
                price_text="$99.99",
                price_cad=99.99,
                url="https://www.napacanada.com/en/c/brake-pads",
                image=None,
                source="napa_ca",
            )
        )
    if "alternator" in q:
        items.append(
            PartItem(
                title="NAPA Alternator (Sample)",
                position=None,
                price_text="$349.99",
                price_cad=349.99,
                url="https://www.napacanada.com/en/c/alternators",
                image=None,
                source="napa_ca",
            )
        )
    if "spark" in q or "spark plug" in q:
        items.append(
            PartItem(
                title="NAPA Spark Plug (Sample)",
                position=None,
                price_text="$12.99",
                price_cad=12.99,
                url="https://www.napacanada.com/en/c/spark-plugs",
                image=None,
                source="napa_ca",
            )
        )

    debug: Dict = {
        "method": "static_sample_napa_v1",
        "items_found": len(items),
        "blocked_or_empty": len(items) == 0,
    }
    return items, debug
