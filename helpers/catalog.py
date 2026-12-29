"""Expected guest catalog pages."""

from operator import itemgetter
from typing import Any

from constants import PRODUCTS_PER_PAGE
from helpers.models import ProductSort


def prepare_expected_product_page(products: list[dict[str, Any]], page: int,
                                  sort: ProductSort | None) -> list[dict[str, Any]]:
    """Sort all matching products before selecting the expected page.

    Args:
        products: Complete matching set before pagination.
        page: One-based page number.
        sort: Explicit sort criterion or None for the assumed default.

    Returns:
        Expected products in response order without modifying the input.
    """
    # Assume ascending IDs without sort. OpenAPI leaves the order unspecified and filters can change it.
    field, direction = (sort or 'id,asc').split(',')
    ordered = sorted(products, key=itemgetter(field), reverse=direction == 'desc')
    start = (page - 1) * PRODUCTS_PER_PAGE
    return ordered[start:start + PRODUCTS_PER_PAGE]
