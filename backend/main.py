# backend/main.py

from typing import List, Dict, Any, Tuple, Callable
import inspect

from fastapi import FastAPI, Query
from fastapi.middleware.cors  import CORSMiddleware

from backend.models import PartItem, SearchResponse

# ---- Source functions import ----
from backend.sources.autoshack_ca import search_autoshack_ca
from backend.sources.partsavatar_ca import search_partsavatar_ca
from backend.sources.autopartsway_ca import search_autopartsway_ca
from backend.sources.partsource_ca import search_partsource_ca
from backend.sources.canadiantire_ca import search_canadiantire_ca
from backend.sources.napa_ca import search_napa_ca


# type alias
SourceFn = Callable[[str], Tuple[List[Dict[str, Any]], Dict[str, Any]]]

SOURCE_FUNCTIONS: Dict[str, SourceFn] = {
    "search_autoshack_ca": search_autoshack_ca,
    "search_partsavatar_ca": search_partsavatar_ca,
    "search_autopartsway_ca": search_autopartsway_ca,
    "search_partsource_ca": search_partsource_ca,
    "search_canadiantire_ca": search_canadiantire_ca,
    "search_napa_ca": search_napa_ca,
}


# ---- Helpers ----

def _parse_price(price_text: Any) -> float | None:
    """
    "$134.99" → 134.99
    "134.99 CAD" → 134.99
    None / invalid → None
    """
    if not isinstance(price_text, str):
        return None
    stripped = price_text.replace("$", "").replace(",", "").strip()
    parts = stripped.split()
    if not parts:
        return None
    try:
        return float(parts[0])
    except ValueError:
        return None


def _merge_and_sort_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Dict-ஆனா வந்த items (ஒவ்வொரு site-லிருந்து) எல்லாவற்றையும்:
      - source+url மூலம் de-duplicate பண்ணி
      - price_cad இல்லாதா parse பண்ணி
      - price கம்மியா இருந்து அதிகம் வரிசைப்படுத்தி.
    """
    dedup: Dict[str, Dict[str, Any]] = {}

    for item in items:
        if not isinstance(item, dict):
            # safety: தவறான type வந்தா skip
            continue

        source = item.get("source", "")
        url = item.get("url", "")
        if not source or not url:
            # key கம்மியானா skip
            continue

        key = f"{source}:{url}"

        # price_cad இல்லாதா, price_text-லிருந்து எடுத்துடறோம்
        if item.get("price_cad") is None and item.get("price_text"):
            parsed = _parse_price(item.get("price_text"))
            if parsed is not None:
                item["price_cad"] = parsed

        dedup[key] = item

    # sort: price_cad இருக்கும் items முன்னாடி, கம்மி price முதல்
    def sort_key(obj: Dict[str, Any]):
        price = obj.get("price_cad")
        if price is None:
            return (1, 0.0)
        return (0, float(price))

    return sorted(dedup.values(), key=sort_key)


async def _call_source(
    name: str,
    func: SourceFn,
    query: str,
) -> tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
    """
    ஒவ்வொரு source-ஐயும் safe-ஆ call பண்ணி:
      - items (list[dict])
      - debug info
    return பண்ணும்.
    """
    debug_entry: Dict[str, Any] = {}
    items: List[Dict[str, Any]] = []

    try:
        if inspect.iscoroutinefunction(func):
            raw_items, debug_data = await func(query)
        else:
            raw_items, debug_data = func(query)

        items = list(raw_items or [])
        debug_entry.update(debug_data or {})
        debug_entry.setdefault("items_found", len(items))
        debug_entry.setdefault("blocked_or_empty", len(items) == 0)

    except Exception as exc:  # noqa: BLE001
        debug_entry["error"] = str(exc)
        debug_entry.setdefault("blocked_or_empty", True)
        debug_entry.setdefault("items_found", 0)

    return name, items, debug_entry


# ---- FastAPI app ----

app = FastAPI(
    title="EXTRA CARE AUTO REPAIRS – Parts Search API",
    version="1.0.0",
)

# CORS: frontend (Vite) vs backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(..., alias="q", min_length=1, max_length=100),
) -> SearchResponse:
    """
    Universal search endpoint:
      - q = 'brake pad' / 'alternator' / 'spark plug' etc.
      - Nanna sites (AutoShack, PartSource, Canadian Tire, NAPA…) எல்லாத்திலிருந்தும்
        data fetch + merge + sort.
    """
    query = q.strip()
    debug: Dict[str, Any] = {}
    all_items: List[Dict[str, Any]] = []

    # ஒவ்வொரு source-யும் sequential-ஆ call பண்ணுறோம்
    for name, func in SOURCE_FUNCTIONS.items():
        src_name, items, debug_entry = await _call_source(name, func, query)
        debug[src_name] = debug_entry
        all_items.extend(items)

    merged_dict_items = _merge_and_sort_items(all_items)

    # dict → PartItem convert (Pydantic validation)
    result_items: List[PartItem] = []
    for item in merged_dict_items:
        try:
            result_items.append(PartItem(**item))
        except Exception as exc:  # noqa: BLE001
            debug.setdefault("validation_errors", [])
            debug["validation_errors"].append(
                {"item": item, "error": str(exc)}
            )

    return SearchResponse(
        query=query,
        debug=debug,
        raw_count=len(all_items),
        count=len(result_items),
        results=result_items,
    )
