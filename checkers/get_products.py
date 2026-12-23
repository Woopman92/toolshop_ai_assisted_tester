"""Separate schema and value checks for the product catalog."""

from operator import itemgetter
from typing import Any

import allure
from jsonschema import Draft202012Validator
from jsonschema import validate
from requests import Response

from constants import PRODUCTS_PER_PAGE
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
    *,
    check_order: bool = False
) -> None:
    """
    Args:
        body: Response body already validated against the product page schema.
        expected_products: Expected product representations for this page.
        expected_page: Requested page number.
        expected_total: Total number of matching products.
        check_order: Whether the product order must match the expected list.

    Raises:
        AssertionError: Pagination or product values differ from the expectations.
        ValueError: The expected products contain duplicate IDs or do not match pagination.
    """
    first = (expected_page - 1) * PRODUCTS_PER_PAGE + 1
    last = min(expected_page * PRODUCTS_PER_PAGE, expected_total)
    if len(expected_products) != last - first + 1:
        raise ValueError('Expected product count does not match pagination')
    if len({product['id'] for product in expected_products}) != len(expected_products):
        raise ValueError('Expected products must have unique IDs')
    expected_body = {
        'current_page': expected_page,
        'data': expected_products,
        'from': first,
        'last_page': (expected_total + PRODUCTS_PER_PAGE - 1) // PRODUCTS_PER_PAGE,
        'per_page': PRODUCTS_PER_PAGE,
        'to': last,
        'total': expected_total,
    }
    if not check_order:
        body = {**body, 'data': sorted(body['data'], key=itemgetter('id'))}
        expected_body['data'] = sorted(expected_products, key=itemgetter('id'))
    assert body == expected_body


@allure.step('Validate the product catalog response')
def check_get_products_response(
    response: Response,
    expected_products: list[dict[str, Any]],
    expected_page: int,
    expected_total: int,
    *,
    check_order: bool = False
) -> None:
    """
    Args:
        response: Catalog response with a validated HTTP status.
        expected_products: Expected product representations for this page.
        expected_page: Requested page number.
        expected_total: Total number of matching products.
        check_order: Whether the product order must match the expected list.

    Raises:
        AssertionError: The media type or response values are incorrect.
        requests.exceptions.JSONDecodeError: The response is not valid JSON.
        jsonschema.exceptions.ValidationError: The response schema does not match.
        jsonschema.exceptions.SchemaError: The response schema is invalid.
        ValueError: The expected products contain duplicate IDs or do not match pagination.
    """
    content_type = response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
    assert content_type == 'application/json'
    body = response.json()
    check_get_products_schema(body)
    check_get_products_values(body, expected_products, expected_page, expected_total, check_order=check_order)
