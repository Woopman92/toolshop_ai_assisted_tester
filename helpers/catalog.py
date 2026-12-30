"""Expected guest catalog pages."""

from operator import itemgetter
from typing import Any

from constants import PRODUCTS_PER_PAGE
from helpers.models import ObservedProductOrder
from helpers.models import ProductSort


def prepare_expected_product_page(
    products: list[dict[str, Any]],
    page: int,
    sort: ProductSort | None,
    *,
    expected_order: ObservedProductOrder | None = None
) -> list[dict[str, Any]]:
    """Sort all matching products before selecting the expected page.

    Args:
        products: Complete matching set before pagination.
        page: One-based page number.
        sort: Explicit sort criterion from the request.
        expected_order: Observed ascending order for a filter when sort is omitted.

    Returns:
        Expected products in response order without modifying the input.

    Raises:
        ValueError: Both an explicit sort and an observed order were supplied.
    """
    if sort is not None and expected_order is not None:
        raise ValueError('Specify either sort or expected_order')
    # OpenAPI leaves the default order unspecified. Use the observed filter order or ascending IDs.
    field, direction = (sort or 'id,asc').split(',')
    if expected_order == 'category.id':
        ordered = sorted(products, key=lambda product: product['category']['id'])
    else:
        ordered = sorted(products, key=itemgetter(expected_order or field), reverse=direction == 'desc')
    start = (page - 1) * PRODUCTS_PER_PAGE
    return ordered[start:start + PRODUCTS_PER_PAGE]
