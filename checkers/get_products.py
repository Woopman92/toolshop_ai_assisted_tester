"""Schema and value checks for the product catalog."""

from typing import Any

import allure
from requests import Response


def _parse_page(response: Response) -> dict[str, Any]:
    """Decode the catalog response and validate shared pagination fields.

    Args:
        response: Catalog response with a validated HTTP status.

    Returns:
        A JSON object with validated pagination metadata and a product array.

    Raises:
        AssertionError: The media type or shared schema is invalid.
        requests.exceptions.JSONDecodeError: The response is not valid JSON.
    """
    content_type = response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
    assert content_type == 'application/json'
    body = response.json()
    assert isinstance(body, dict)
    for field in ('current_page', 'last_page', 'per_page', 'total'):
        assert type(body.get(field)) is int, field
    assert isinstance(body.get('data'), list)
    return body


@allure.step('Validate a product page and its records')
def check_get_products_response(response: Response, expected_page: int) -> list[dict[str, Any]]:
    """
    Args:
        response: Nonempty catalog response with a validated HTTP status.
        expected_page: Requested page number.

    Returns:
        Validated product records for additional scenario assertions.

    Raises:
        AssertionError: The page or a product is inconsistent.
    """
    body = _parse_page(response)
    products = body['data']
    relation_fields = {
        'brand': ('id', 'name'),
        'category': ('id', 'name', 'slug'),
        'product_image': ('id', 'by_name', 'by_url', 'source_name', 'source_url', 'file_name', 'title'),
    }
    assert type(body.get('from')) is int
    assert type(body.get('to')) is int
    for product in products:
        assert isinstance(product, dict)
        for field in ('id', 'name', 'description', 'co2_rating'):
            assert isinstance(product.get(field), str), field
        for field in ('is_location_offer', 'is_rental', 'in_stock', 'is_eco_friendly'):
            assert type(product.get(field)) is bool, field
        assert type(product.get('price')) in (int, float)
        for relation, fields in relation_fields.items():
            related = product.get(relation)
            assert isinstance(related, dict), relation
            for field in fields:
                assert isinstance(related.get(field), str), f'{relation}.{field}'

    assert body['current_page'] == expected_page
    assert body['current_page'] <= body['last_page']
    assert 0 < len(products) <= body['per_page']
    assert 0 < body['from'] <= body['to'] <= body['total']
    assert body['last_page'] == (body['total'] + body['per_page'] - 1) // body['per_page']
    assert body['from'] == (body['current_page'] - 1) * body['per_page'] + 1
    assert body['to'] == min(body['current_page'] * body['per_page'], body['total'])
    assert body['to'] - body['from'] + 1 == len(products)
    assert len({product['id'] for product in products}) == len(products)
    return products


@allure.step('Validate the observed empty product page')
def check_get_products_empty_response(response: Response) -> None:
    """
    Args:
        response: Catalog response with a validated HTTP status.

    Raises:
        AssertionError: The response does not represent an empty page.
    """
    body = _parse_page(response)
    assert 'from' in body and body['from'] is None
    assert 'to' in body and body['to'] is None
    assert body['data'] == []
    assert body['total'] == 0
    assert body['current_page'] == body['last_page'] == 1
    assert body['per_page'] > 0
