import re
from typing import List, Tuple, Dict, Any, Optional

from .base import fetch_html, soupify


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def clean_price(text: str) -> Optional[str]:
    if not text:
        return None
    m = re.search(r"(?:CA\s*)?\$[\d.,]+", text.replace(",", ""), re.I)
    return m.group(0).replace("CA", "").strip() if m else text.strip()


# NOTE:
# PartsAvatar has bot-protection. So we keep this source safe:
# - try light static scrape
# - if empty -> return [] with meta (no crash)

CATEGORY_MAP = {
    "brake pad": "https://partsavatar.ca/brake-pads",
    "brake pads": "https://partsavatar.ca/brake-pads",
}

PRICE_RE = re.compile(r"(?:CA\s*)?\$[\d.,]+", re.I)
GENERIC_TITLES = {
    "brake pads", "brake pad", "pads", "brakes", "brake",
    "ceramic brake pads", "front brake pads", "rear brake pads",
}


async def _scrape_static_listing(url: str, query: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    html = await fetch_html(url)
    soup = soupify(html)

    results: List[Dict[str, Any]] = []
    seen = set()
    qnorm = norm(query)

    # try any product-like anchor cards
    for a in soup.select("a[href]"):
        href = a.get("href")
        if not href:
            continue
        if href.startswith("/"):
            href = "https://partsavatar.ca" + href

        # keep likely product URLs only
        if "/products/" not in href and "/product/" not in href:
            continue

        if href in seen:
            continue
        seen.add(href)

        title = a.get_text(" ", strip=True)
        if not title:
            continue

        tnorm = norm(title)
        if tnorm in GENERIC_TITLES:
            continue

        if "brake pad" in qnorm and ("pad" not in tnorm and "pads" not in tnorm):
            continue

        # price near anchor / parent
        price_text = ""
        text_block = a.parent.get_text(" ", strip=True) if a.parent else a.get_text(" ", strip=True)
        mpr = PRICE_RE.search(text_block or "")
        if mpr:
            price_text = clean_price(mpr.group(0))

        if not price_text:
            continue

        position = "front" if "front" in tnorm else "rear" if "rear" in tnorm else None

        results.append({
            "title": title,
            "position": position,
            "price_text": price_text,
            "url": href,
            "image": None,
            "source": "partsavatar_ca",
        })

        if len(results) >= 20:
            break

    return results, {
        "items_found": len(results),
        "method": "static_fallback_v3",
        "listing_url": url,
        "html_len": len(html),
    }


# ✅ MAIN EXPORT (இந்த பெயர்தான் main.py import பண்ணும்)
async def search_partsavatar_ca(query: str):
    qnorm = norm(query)

    for key, listing_url in CATEGORY_MAP.items():
        if key in qnorm:
            items, meta = await _scrape_static_listing(listing_url, query)
            return items, meta

    return [], {"items_found": 0, "method": "not_supported_query_partsavatar"}
