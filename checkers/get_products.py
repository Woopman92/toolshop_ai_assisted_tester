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


@allure.step('Validate nonempty product page values')
def check_get_products_values(body: dict[str, Any], expected_page: int) -> None:
    """
    Args:
        body: Response body already validated against the product page schema.
        expected_page: Requested page number.

    Raises:
        AssertionError: The response has inconsistent pagination or duplicate product IDs.
    """
    products = body['data']
    per_page = body['per_page']
    total = body['total']

    assert body['current_page'] == expected_page
    assert 1 <= body['current_page'] <= body['last_page']
    assert 0 < len(products) <= per_page
    assert 0 < body['from'] <= body['to'] <= total
    assert body['last_page'] == (total + per_page - 1) // per_page
    assert body['from'] == (expected_page - 1) * per_page + 1
    assert body['to'] == min(expected_page * per_page, total)
    assert body['to'] - body['from'] + 1 == len(products)
    assert len({product['id'] for product in products}) == len(products)


@allure.step('Validate the product catalog response')
def check_get_products_response(response: Response, expected_page: int) -> None:
    """
    Args:
        response: Catalog response with a validated HTTP status.
        expected_page: Requested page number.

    Raises:
        AssertionError: The media type or response values are incorrect.
        requests.exceptions.JSONDecodeError: The response is not valid JSON.
        jsonschema.exceptions.ValidationError: The response does not match the schema.
        jsonschema.exceptions.SchemaError: The response schema is invalid.
    """
    content_type = response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
    assert content_type == 'application/json'
    body = response.json()
    check_get_products_schema(body)
    check_get_products_values(body, expected_page)
