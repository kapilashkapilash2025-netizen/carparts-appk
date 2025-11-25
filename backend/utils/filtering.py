import re
from typing import Optional

PART_RULES = {
    "brake pad": {
        "include": [
            "brake pad", "brake pads", "pad set",
            "disc brake pad", "disc brake pads",
            "ceramic pad", "ceramic pads"
        ],
        "exclude": [
            "rotor", "disc rotor", "caliper",
            "drum", "shoe"
        ]
    },
    "brake rotor": {
        "include": ["brake rotor", "rotor", "disc rotor", "brake disc"],
        "exclude": ["pad", "pads", "caliper"]
    }
}

def normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()

def detect_rule(query: str) -> tuple[Optional[str], Optional[dict]]:
    q = normalize_text(query)
    for part, rule in PART_RULES.items():
        if part in q:
            return part, rule
    return None, None

def filter_items(items: list[dict], query: str) -> list[dict]:
    part, rule = detect_rule(query)
    qnorm = normalize_text(query)

    # If no rule, do light filtering only
    if rule is None:
        return items

    inc = rule["include"]
    exc = rule["exclude"]

    filtered = []
    for it in items:
        t = normalize_text(it.get("title"))

        ok_inc = any(k in t for k in inc)

        # fallback partial matching
        if not ok_inc:
            q_words = [w for w in qnorm.split() if len(w) > 2]
            ok_inc = sum(1 for w in q_words if w in t) >= max(1, len(q_words)//2)

        ok_exc = any(b in t for b in exc)

        if ok_inc and not ok_exc:
            filtered.append(it)

    return filtered
