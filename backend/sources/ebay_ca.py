from .base import fetch_html, soupify

async def search_autoshack_ca(query: str):
    # AutoShack search URL pattern:
    url = "https://autoshack.ca/en/search"
    html = await fetch_html(url, params={"q": query})
    soup = soupify(html)

    results = []

    # NOTE: Autoshack is JS-heavy, selectors may need tuning.
    # Try likely card patterns:
    cards = soup.select("[data-testid='product-card']") or soup.select("a[href*='/en/']")

    for c in cards:
        title_el = c.select_one("h2, h3, .chakra-heading")
        price_el = c.select_one("[data-testid='price'], .chakra-text")
        link_el  = c if c.name == "a" else c.select_one("a[href]")
        img_el   = c.select_one("img")

        title = title_el.get_text(" ", strip=True) if title_el else None
        price = price_el.get_text(" ", strip=True) if price_el else None
        link  = link_el["href"] if link_el and link_el.has_attr("href") else None
        img   = img_el["src"] if img_el and img_el.has_attr("src") else None

        if not title or not price or not link:
            continue

        if link.startswith("/"):
            link = "https://autoshack.ca" + link

        results.append({
            "title": title,
            "price": price,
            "url": link,
            "image": img,
            "source": "autoshack_ca"
        })

    return results, {"html_len": len(html), "items_found": len(results)}
