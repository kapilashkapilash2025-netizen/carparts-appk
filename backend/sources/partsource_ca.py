import re
from typing import List, Tuple, Dict, Any, Optional
from urllib.parse import urlencode

from .base import fetch_html, soupify


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


PRICE_RE = re.compile(r"\$[\d.,]+")
GENERIC_TITLES = {"partsource", "collections", "products", "brakes", "alternators"}


def clean_price(text: str) -> Optional[str]:
    if not text:
        return None
    m = PRICE_RE.search(text.replace(",", ""))
    return m.group(0) if m else None


async def _scrape_partsource_search(url: str, query: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    html = await fetch_html(url)
    soup = soupify(html)

    results: List[Dict[str, Any]] = []
    seen = set()
    qn = norm(query)

    # PartSource search pages usually list products with /products/ links
    candidates = soup.select("a[href*='/products/']")

    for a in candidates:
        href = a.get("href")
        if not href:
            continue
        if href.startswith("/"):
            href = "https://partsource.ca" + href

        if href in seen:
            continue
        seen.add(href)

        title = a.get_text(" ", strip=True)
        if not title:
            continue

        tn = norm(title)
        if tn in GENERIC_TITLES:
            continue

        # relevance check
        if len(qn) >= 3 and (qn not in tn):
            q_words = qn.split()
            if not any(w in tn for w in q_words):
                continue

        # price from parent card
        parent_text = a.parent.get_text(" ", strip=True) if a.parent else ""
        price_text = None
        mpr = PRICE_RE.search(parent_text or "")
        if mpr:
            price_text = clean_price(mpr.group(0))

        if not price_text:
            price_el = a.find_next(string=PRICE_RE)
            if price_el:
                price_text = clean_price(str(price_el))

        position = "front" if "front" in tn else "rear" if "rear" in tn else None

        results.append({
            "title": title,
            "position": position,
            "price_text": price_text,
            "url": href,
            "image": None,
            "source": "partsource_ca",
        })

        if len(results) >= 30:
            break

    return results, {
        "items_found": len(results),
        "method": "site_search_partsource_v1",
        "listing_url": url,
        "html_len": len(html),
    }


# ✅ MAIN EXPORT
async def search_partsource_ca(query: str):
    params = urlencode({"q": query})
    search_url = f"https://partsource.ca/search?{params}"

    items, meta = await _scrape_partsource_search(search_url, query)

    if not items:
        return [], {**meta, "blocked_or_empty": True}

    return items, meta
