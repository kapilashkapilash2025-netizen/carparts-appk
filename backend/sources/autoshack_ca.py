from __future__ import annotations

from typing import List, Dict, Tuple, Optional
from urllib.parse import urljoin

from .base import fetch_html, soupify


def _parse_price_to_cad(price_text: str | None) -> Optional[float]:
    """
    '$262.49', '262.49 CAD' மாதிரி text-லிருந்து float price எடுக்க ஒரு simple helper.
    """
    if not price_text:
        return None
    import re

    cleaned = "".join(re.findall(r"[0-9.]", price_text))
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


async def search_autoshack_ca(query: str) -> Tuple[List[Dict], Dict]:
    """
    AutoShack site search (generic, theme-independent approach).

    1) https://autoshack.ca/search?q=<query> page-ஐ fetch பண்ணும்
    2) அந்த pageல /products/ உள்ள எல்லா <a> link-களையும் product-ஆ treat பண்ணும்
    3) அந்த link-ஐ சுற்றிய card-லிருந்து title / price / image எடுத்து results return பண்ணும்
    """
    debug: Dict = {
        "method": "site_search_autoshack_generic_v2",
        "listing_url": None,
        "html_len": 0,
        "items_found": 0,
        "blocked_or_empty": False,
    }

    base_url = "https://autoshack.ca/search"
    params = {"q": query}

    # 1) HTML fetch
    html = await fetch_html(base_url, params=params)
    debug["listing_url"] = f"{base_url}?q={query}"
    debug["html_len"] = len(html) if html else 0

    soup = soupify(html)

    results: List[Dict] = []
    seen_urls: set[str] = set()

    # 2) எல்லா anchor-ங்களையும் எடுத்துட்டு, /products/ கொண்டு filter பண்ணலாம்
    all_links = soup.find_all("a", href=True)
    for a in all_links:
        href: str = a.get("href", "")
        if "/products/" not in href:
            continue

        url = urljoin("https://autoshack.ca", href)

        # duplicate avoid
        if url in seen_urls:
            continue
        seen_urls.add(url)

        # title – anchor text-லிருந்து
        title_text = a.get_text(strip=True)
        if not title_text:
            # சில theme-களில் inner span-ல இருக்கலாம்
            span = a.find("span")
            if span:
                title_text = span.get_text(strip=True)

        if not title_text:
            continue

        # card = anchor-ஐ சுற்றிய parent block (max 3 level climb)
        card = a
        for _ in range(3):
            if card and card.parent:
                card = card.parent
            else:
                break

        # price – card-க்குள் "price" / "Price" கிளாஸ் கொண்ட elements search
        price_el = None

        # selector based
        if hasattr(card, "select_one"):
            price_el = card.select_one(
                ".price-item--regular, .price__regular, .price .money, .price-item"
            )
            if not price_el:
                # generic price-like classes
                price_el = card.select_one("[class*='price'], [class*='Price']")

        # still not found: nearby element
        if not price_el:
            # next siblings / neighbours
            next_price = a.find_next(
                ["span", "div"],
                class_=lambda c: c and ("price" in c.lower() if isinstance(c, str) else False),
            )
            price_el = next_price

        price_text = price_el.get_text(strip=True) if price_el else None
        price_cad = _parse_price_to_cad(price_text)

        # image – card-ல இருந்து அல்லது anchor அருகில்
        img_el = None
        if hasattr(card, "select_one"):
            img_el = card.select_one("img")
        if not img_el:
            img_el = a.find_next("img")

        img_src = None
        if img_el:
            img_src = img_el.get("data-src") or img_el.get("src")
            if img_src and img_src.startswith("//"):
                img_src = "https:" + img_src

        results.append(
            {
                "title": title_text,
                "position": None,  # AutoShack search-ல் front/rear info தெரியாது
                "price_text": price_text,
                "price_cad": price_cad,
                "url": url,
                "image": img_src,
                "source": "autoshack_ca",
            }
        )

        # safety: ஒரு search-க்கு அதிகமா வேண்டாம், e.g. 40 items வரை மட்டும்
        if len(results) >= 40:
            break

    debug["items_found"] = len(results)
    debug["blocked_or_empty"] = len(results) == 0

    return results, debug
