import asyncio
import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120 Safari/537.36"
    ),
    "Accept-Language": "en-CA,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Referer": "https://autoshack.ca/",
}

# ---------------------------
# HTML FETCH (with retry)
# ---------------------------
async def fetch_html(url: str, params=None, retries: int = 3, timeout: int = 25) -> str:
    last_err = None
    async with httpx.AsyncClient(
        headers=HEADERS,
        timeout=timeout,
        follow_redirects=True,
    ) as client:
        for i in range(retries):
            try:
                r = await client.get(url, params=params)
                r.raise_for_status()
                return r.text
            except Exception as e:
                last_err = e
                await asyncio.sleep(2 * (i + 1))
    raise last_err

# ---------------------------
# SOUPIFY (the missing function)
# ---------------------------
def soupify(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")

