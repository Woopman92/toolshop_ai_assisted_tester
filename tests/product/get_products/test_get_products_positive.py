"""Positive scenarios for retrieving the product catalog."""

from typing import Any

import allure
import pytest

from checkers.get_products import check_get_products_response
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return the first product page without query parameters')
    def test_get_products_without_parameters(self, api: ApiClient, expected_products: list[dict[str, Any]]) -> None:
        response = api.get_products()
        check_get_products_response(response, expected_products, expected_page=1, expected_total=2, expected_per_page=9)
