"""Positive scenarios for retrieving the product catalog."""

from collections.abc import Callable
from typing import Any

import allure
import pytest

from checkers.get_products import check_get_products_response
from helpers.models import ProductData
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return the first product page without query parameters')
    def test_get_products_without_parameters(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        expected_products = product_factory(
            products=[
                ProductData(price=10.0, stock=5, co2_rating='A', is_location_offer=True),
                ProductData(price=25.0, stock=0, co2_rating='C', is_location_offer=False),
            ]
        )
        response = api.get_products()
        check_get_products_response(response, expected_products, expected_page=1, expected_total=2)
