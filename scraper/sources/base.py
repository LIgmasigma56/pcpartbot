from dataclasses import dataclass
from typing import Optional


@dataclass
class Listing:
    source: str
    name: str
    url: str
    price: float
    regular_price: Optional[float]
    on_sale: bool
    in_stock: bool = True
