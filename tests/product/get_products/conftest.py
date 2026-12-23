"""Catalog-specific setup fixtures."""

from collections.abc import Callable
from typing import Any

import pytest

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
