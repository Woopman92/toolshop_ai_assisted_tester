"""Shared typed test data models."""

from dataclasses import dataclass
from typing import Literal

ProductSort = Literal['name,asc', 'name,desc', 'price,asc', 'price,desc']

ObservedProductOrder = Literal['price', 'category.id', 'co2_rating']


@dataclass
class ProductData:
    """Product creation fields with valid defaults for catalog scenarios."""

    name: str | None = None
    description: str | None = None
    price: float = 20.0
    stock: int = 5
    co2_rating: str = 'C'
    is_location_offer: bool = False
    is_rental: bool = False
    id: str | None = None
