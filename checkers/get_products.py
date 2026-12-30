"""Separate schema and value checks for the product catalog."""

from operator import itemgetter
from typing import Any

import allure
from jsonschema import Draft202012Validator
from jsonschema import validate
from requests import Response

from checkers.errors import ProductOrderMismatchError
from constants import PRODUCTS_PER_PAGE
from helpers.catalog import prepare_expected_product_page
from helpers.models import ObservedProductOrder
from helpers.models import ProductSort
from schemas.get_products import GET_PRODUCTS_EMPTY_PAGE_SCHEMA
from schemas.get_products import GET_PRODUCTS_SCHEMA


@allure.step('Validate the product page JSON schema')
def check_get_products_schema(body: Any, *, empty_page: bool = False) -> None:
    """
    Args:
        body: Parsed JSON response.
        empty_page: Whether the agreed observed empty-page representation is expected.

    Raises:
        jsonschema.exceptions.ValidationError: The response does not match the schema.
        jsonschema.exceptions.SchemaError: The schema itself is invalid.
    """
    schema = GET_PRODUCTS_EMPTY_PAGE_SCHEMA if empty_page else GET_PRODUCTS_SCHEMA
    validate(instance=body, schema=schema, cls=Draft202012Validator)


@allure.step('Validate product page values')
def check_get_products_values(
    body: dict[str, Any],
    expected_products: list[dict[str, Any]],
    expected_page: int = 1,
    *,
    sort: ProductSort | None = None,
    expected_order: ObservedProductOrder | None = None
) -> None:
    """
    Args:
        body: Response body already validated against the product page schema.
        expected_products: All matching products before sorting and pagination.
        expected_page: Requested page number.
        sort: Explicit sort from the request.
        expected_order: Observed ascending order for a filter when sort is omitted.

    Raises:
        AssertionError: Pagination or product values differ from the expectations.
        ProductOrderMismatchError: Only the order of the expected products differs.
        ValueError: Duplicate expected IDs, invalid page number or conflicting order arguments.
    """
    if expected_page < 1:
        raise ValueError('Expected page must be positive')
    expected_total = len(expected_products)
    first = (expected_page - 1) * PRODUCTS_PER_PAGE + 1
    last = min(expected_page * PRODUCTS_PER_PAGE, expected_total)
    page_count = max(0, last - first + 1)
    if len({product['id'] for product in expected_products}) != len(expected_products):
        raise ValueError('Expected products must have unique IDs')
    expected_body = {
        'current_page': expected_page,
        'data': prepare_expected_product_page(expected_products, expected_page, sort, expected_order=expected_order),
        'from': first if page_count else None,
        'last_page': max(1, (expected_total + PRODUCTS_PER_PAGE - 1) // PRODUCTS_PER_PAGE),
        'per_page': PRODUCTS_PER_PAGE,
        'to': last if page_count else None,
        'total': expected_total,
    }
    actual_ids = [product['id'] for product in body['data']]
    expected_ids = [product['id'] for product in expected_body['data']]
    if actual_ids != expected_ids:
        # Only a permutation of the complete expected page can qualify as an order mismatch.
        assert sorted(actual_ids) == sorted(expected_ids)
        actual_by_id = {**body, 'data': sorted(body['data'], key=itemgetter('id'))}
        expected_by_id = {**expected_body, 'data': sorted(expected_body['data'], key=itemgetter('id'))}
        assert actual_by_id == expected_by_id
        raise ProductOrderMismatchError(f'Expected product IDs {expected_ids}, received {actual_ids}')
    assert body == expected_body


@allure.step('Validate the product catalog response')
def check_get_products_response(
    response: Response,
    expected_products: list[dict[str, Any]],
    expected_page: int = 1,
    *,
    sort: ProductSort | None = None,
    expected_order: ObservedProductOrder | None = None
) -> None:
    """
    Args:
        response: Catalog response with a validated HTTP status.
        expected_products: All matching products before sorting and pagination.
        expected_page: Requested page number.
        sort: Explicit sort from the request.
        expected_order: Observed ascending order for a filter when sort is omitted.

    Raises:
        AssertionError: The media type or response values are incorrect.
        requests.exceptions.JSONDecodeError: The response is not valid JSON.
        jsonschema.exceptions.ValidationError: The response schema does not match.
        jsonschema.exceptions.SchemaError: The response schema is invalid.
        ProductOrderMismatchError: Only the order of the expected products differs.
        ValueError: Duplicate expected IDs, invalid page number or conflicting order arguments.
    """
    content_type = response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
    assert content_type == 'application/json'
    body = response.json()
    empty_page = (expected_page - 1) * PRODUCTS_PER_PAGE >= len(expected_products)
    check_get_products_schema(body, empty_page=empty_page)
    check_get_products_values(body, expected_products, expected_page, sort=sort, expected_order=expected_order)
