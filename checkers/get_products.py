"""Separate schema and value checks for the product catalog."""

from typing import Any

import allure
from jsonschema import Draft202012Validator
from jsonschema import validate
from requests import Response

from schemas.get_products import GET_PRODUCTS_SCHEMA


@allure.step('Validate the product page JSON schema')
def check_get_products_schema(body: Any) -> None:
    """
    Args:
        body: Parsed JSON response.

    Raises:
        jsonschema.exceptions.ValidationError: The response does not match the schema.
        jsonschema.exceptions.SchemaError: The schema itself is invalid.
    """
    validate(instance=body, schema=GET_PRODUCTS_SCHEMA, cls=Draft202012Validator)


@allure.step('Validate product page values')
def check_get_products_values(
    body: dict[str, Any],
    expected_products: list[dict[str, Any]],
    expected_page: int,
    expected_total: int,
    expected_per_page: int
) -> None:
    """
    Args:
        body: Response body already validated against the product page schema.
        expected_products: Expected product representations for this page.
        expected_page: Requested page number.
        expected_total: Total number of matching products.
        expected_per_page: Expected page size.

    Raises:
        AssertionError: Pagination or product values differ from the expectations.
    """
    products = body['data']
    assert body['current_page'] == expected_page
    assert body['per_page'] == expected_per_page
    assert body['total'] == expected_total
    assert body['last_page'] == (expected_total + expected_per_page - 1) // expected_per_page
    assert body['from'] == (expected_page - 1) * expected_per_page + 1
    assert body['to'] == min(expected_page * expected_per_page, expected_total)
    assert body['to'] - body['from'] + 1 == len(products)
    assert len(products) == len(expected_products)
    expected_by_id = {product['id']: product for product in expected_products}
    actual_by_id = {product['id']: product for product in products}
    assert len(actual_by_id) == len(products)
    assert actual_by_id.keys() == expected_by_id.keys()
    for product_id, expected in expected_by_id.items():
        actual = actual_by_id[product_id]
        for field, value in expected.items():
            actual_value = actual[field]
            if isinstance(value, dict):
                actual_value = {key: actual_value[key] for key in value}
            assert actual_value == value, f'Product {product_id}: unexpected {field}'


@allure.step('Validate the product catalog response')
def check_get_products_response(
    response: Response,
    expected_products: list[dict[str, Any]],
    expected_page: int,
    expected_total: int,
    expected_per_page: int
) -> None:
    """
    Args:
        response: Catalog response with a validated HTTP status.
        expected_products: Expected product representations for this page.
        expected_page: Requested page number.
        expected_total: Total number of matching products.
        expected_per_page: Expected page size.

    Raises:
        AssertionError: The media type or response values are incorrect.
        requests.exceptions.JSONDecodeError: The response is not valid JSON.
        jsonschema.exceptions.ValidationError: The response schema does not match.
        jsonschema.exceptions.SchemaError: The response schema is invalid.
    """
    content_type = response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
    assert content_type == 'application/json'
    body = response.json()
    check_get_products_schema(body)
    check_get_products_values(body, expected_products, expected_page, expected_total, expected_per_page)
