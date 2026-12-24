"""Catalog-specific setup fixtures."""

from collections.abc import Callable
from operator import itemgetter
from typing import Any
from uuid import uuid4

import pytest

from helpers.models import ProductData
from tests.client import ApiClient


@pytest.fixture
def specification_factory(api: ApiClient,
                          reference_data: dict[str, dict[str, str]]) -> Callable[[dict[str, Any], str, str], None]:
    """Provide a factory for attaching specifications through the authenticated API.

    Args:
        api: API client with guest defaults.
        reference_data: Session-owned administrator credentials.

    Returns:
        A callable adding a specification to a product.
    """
    login_response = api.login(reference_data['admin'])
    token = login_response.json()['access_token']

    def create_specification(product: dict[str, Any], name: str, value: str) -> None:
        """Attach a specification to a previously created product.

        Args:
            product: Expected representation of an owned product.
            name: Specification name.
            value: Specification value.
        """
        api.store_product_spec(product['id'], {'spec_name': name, 'spec_value': value}, token=token)

    return create_specification


@pytest.fixture
def numbered_products(product_factory: Callable[..., list[dict[str, Any]]]) -> Callable[[int], list[dict[str, Any]]]:
    """Provide numbered catalog products for name sorting checks.

    Args:
        product_factory: API factory for creating a batch of products.

    Returns:
        A callable returning expected products in ascending name order.
    """

    def create_numbered_products(count: int) -> list[dict[str, Any]]:
        """Create even-numbered products first to distinguish name order from creation order.

        Args:
            count: Number of products to create.

        Returns:
            Expected products sorted by name.
        """
        marker = uuid4().hex
        numbers = list(range(2, count + 1, 2)) + list(range(1, count + 1, 2))
        products = product_factory(products=[ProductData(name=f'Product {marker}-{number:02}') for number in numbers])
        return sorted(products, key=itemgetter('name'))

    return create_numbered_products
