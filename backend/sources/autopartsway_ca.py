import re
from typing import List, Tuple, Dict, Any, Optional

from .base import fetch_html, soupify


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def clean_price(text: str) -> Optional[str]:
    if not text:
        return None
    m = re.search(r"\$[\d.,]+", text.replace(",", ""))
    return m.group(0) if m else text.strip()


# ✅ We ONLY use category page (stable). No Playwright search.
CATEGORY_MAP = {
    "brake pad": "https://www.autopartsway.ca/category/Brake",
    "brake pads": "https://www.autopartsway.ca/category/Brake",
}

PRICE_RE = re.compile(r"\$[\d.,]+")
GENERIC_TITLES = {
    "brake", "brakes", "brake parts", "pads", "brake pads",
    "brake pad", "brake accessories"
}


async def _scrape_static_category(url: str, query: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Static scrape from category page only.
    If it returns 0, we do NOT fallback to search (to avoid timeouts/bot checks).
    """
    html = await fetch_html(url)
    soup = soupify(html)

    results: List[Dict[str, Any]] = []
    seen = set()
    qnorm = norm(query)

    # product cards in different layouts
    cards = soup.select("div.product, div.product-item, div.item, article, li")

    for card in cards:
        title_el = (
            card.select_one("h2") or
            card.select_one("h3") or
            card.select_one(".title") or
            card.select_one("a[title]")
        )
        title = title_el.get_text(" ", strip=True) if title_el else ""
        if not title:
            continue

        tnorm = norm(title)
        if tnorm in GENERIC_TITLES:
            continue

        if "brake pad" in qnorm and ("pad" not in tnorm and "pads" not in tnorm):
            continue

        link_el = card.select_one("a[href]")
        href = link_el["href"] if link_el and link_el.has_attr("href") else None
        if not href:
            continue
        if href.startswith("/"):
            href = "https://www.autopartsway.ca" + href

        if href in seen:
            continue
        seen.add(href)

        price_el = card.select_one(".price") or card.find(string=PRICE_RE)
        price_text = price_el.get_text(strip=True) if hasattr(price_el, "get_text") else (price_el.strip() if price_el else "")
        price_text = clean_price(price_text)
        if not price_text:
            continue

        img = None
        img_el = card.select_one("img")
        if img_el and img_el.get("src"):
            img = img_el["src"]

        position = "front" if "front" in tnorm else "rear" if "rear" in tnorm else None

        results.append({
            "title": title,
            "position": position,
            "price_text": price_text,
            "url": href,
            "image": img,
            "source": "autopartsway_ca",
        })

        if len(results) >= 30:
            break

    return results, {
        "items_found": len(results),
        "method": "static_category_autopartsway_v2",
        "listing_url": url,
        "html_len": len(html),
    }


async def search_autopartsway_ca(query: str):
    qnorm = norm(query)

    for key, listing_url in CATEGORY_MAP.items():
        if key in qnorm:
            items, meta = await _scrape_static_category(listing_url, query)
            return items, meta

    # Unknown queries not supported yet
    return [], {"items_found": 0, "method": "not_supported_query_autopartsway_v2"}
