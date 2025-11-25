from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any


class PartItem(BaseModel):
    title: str

    # front / rear / தெரியாத போது None
    position: Optional[str] = Field(
        default=None,
        description="பாகம் எந்த இடத்துக்கானது என்று (front / rear / None)"
    )

    price_text: str = Field(
        ...,
        description="Original site-ல் இருந்த price string (உதா: '$20.99')"
    )

    price_cad: Optional[float] = Field(
        default=None,
        description="CAD-க்கு மாற்றிய numeric மதிப்பு (எடுத்தால்)"
    )

    url: HttpUrl

    image: Optional[HttpUrl] = Field(
        default=None,
        description="பொருளின் image URL (இருந்தால் மட்டும்)"
    )

    source: str = Field(
        ...,
        description="இந்த item எந்த website-லிருந்து எடுத்தது (உதா: autoshack, partsource)"
    )


class SearchResponse(BaseModel):
    query: str
    debug: Dict[str, Any]       # ஒவ்வொரு site-க்கும் debug / method info
    raw_count: int              # merge செய்வதற்குமுன் கிடைத்த total count
    count: int                  # final results count
    results: List[PartItem]     # அனைத்து product results பட்டியல்
