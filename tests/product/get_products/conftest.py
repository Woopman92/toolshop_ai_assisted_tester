"""Test-owned catalog data for the GET /products scenarios."""

from typing import Any
from uuid import uuid4

import pytest

from tests.client import ApiClient


@pytest.fixture
def expected_products(api: ApiClient, reference_data: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    """Create two products with distinct values in the empty test catalog.

    Args:
        api: Guest API client.
        reference_data: Session-owned reference data.

    Returns:
        Expected product representations derived from creation input and assigned IDs.
    """
    product_image = reference_data['image']
    marker = f'qa-{uuid4().hex}'
    brand_data = {'name': f'Brand {marker}', 'slug': f'brand-{marker}'}
    brand_response = api.store_brand(brand_data)
    brand_id = brand_response.json()['id']
    category_data = {'name': f'Category {marker}', 'slug': f'category-{marker}'}
    category_response = api.store_category(category_data)
    category_id = category_response.json()['id']

    expected = []
    for index, price, stock, rating, location_offer in [(1, 10.0, 5, 'A', True), (2, 25.0, 0, 'C', False)]:
        payload = {
            'name': f'Product {marker}-{index}',
            'description': f'Test product {index}',
            'price': price,
            'stock': stock,
            'co2_rating': rating,
            'is_location_offer': location_offer,
            'is_rental': False,
            'brand_id': brand_id,
            'category_id': category_id,
            'product_image_id': product_image['id'],
        }
        # Sprint 5 currently returns 201 for creation, although OpenAPI lists 200.
        response = api.store_product(payload, expected_status_code=201)
        product_id = response.json()['id']
        expected.append({
            'id': product_id,
            'name': payload['name'],
            'description': payload['description'],
            'price': price,
            'is_location_offer': location_offer,
            'is_rental': False,
            'in_stock': stock > 0,
            'co2_rating': rating,
            'is_eco_friendly': rating in {'A', 'B'},
            'brand': {'id': brand_id, 'name': brand_data['name']},
            'category': {'id': category_id, **category_data},
            'product_image': product_image.copy(),
        })
    return expected
