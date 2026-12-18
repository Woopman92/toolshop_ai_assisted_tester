"""Positive scenarios for retrieving the product catalog."""

import allure
import pytest

from checkers.get_products import check_get_products_response
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return the first product page without query parameters')
    def test_get_products_without_parameters(self, api: ApiClient) -> None:
        response = api.get_products()
        check_get_products_response(response, expected_page=1)
