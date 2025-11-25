# backend/sources/canadiantire_ca.py

from typing import List, Dict, Tuple
from backend.models import PartItem


def search_canadiantire_ca(query: str) -> Tuple[List[PartItem], Dict]:
    """
    Canadian Tire placeholder source.
    இப்போக்கு fully static / sample data மட்டும்.
    Later real scraping logic add பண்ணலாம்.
    """
    q = query.lower().strip()
    items: List[PartItem] = []

    # --- Sample items (dummy) ---
    if "brake" in q:
        items.append(
            PartItem(
                title="MOTOMASTER Ceramic Brake Pads (Sample)",
                position=None,
                price_text="$89.99",
                price_cad=89.99,
                url="https://www.canadiantire.ca/en/auto/brake-system/brake-pads.html",
                image=None,
                source="canadiantire_ca",
            )
        )
    if "alternator" in q:
        items.append(
            PartItem(
                title="Alternator - Canadian Tire (Sample)",
                position=None,
                price_text="$329.99",
                price_cad=329.99,
                url="https://www.canadiantire.ca/en/auto/electrical-charging/alternators.html",
                image=None,
                source="canadiantire_ca",
            )
        )
    if "spark" in q or "spark plug" in q:
        items.append(
            PartItem(
                title="Spark Plug 4-Pack (Sample)",
                position=None,
                price_text="$24.99",
                price_cad=24.99,
                url="https://www.canadiantire.ca/en/auto/ignition/spark-plugs.html",
                image=None,
                source="canadiantire_ca",
            )
        )

    debug: Dict = {
        "method": "static_sample_canadiantire_v1",
        "items_found": len(items),
        "blocked_or_empty": len(items) == 0,
    }
    return items, debug
