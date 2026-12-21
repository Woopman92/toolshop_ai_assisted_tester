"""Client for the Toolshop Sprint 5 API."""

from dataclasses import dataclass
from typing import Any

from requests import Response

from constants import BRANDS_PATH
from constants import CATEGORIES_PATH
from constants import HEALTH_TIMEOUT
from constants import PRODUCTS_PATH
from constants import STATUS_PATH
from tests.session import ApiSession


@dataclass
class ApiClient:
    """Send requests with a bounded timeout and validate the HTTP status."""

    session: ApiSession
    base_url: str
    timeout: float

    def _request(
        self,
        method: str,
        path: str,
        expected_status_code: int,
        *,
        timeout: float | None = None,
        params: dict[str, str | int] | None = None,
        payload: dict[str, Any] | None = None
    ) -> Response:
        """Send an API request and validate the HTTP status.

        Args:
            method: HTTP method.
            path: Endpoint path.
            expected_status_code: Required HTTP status.
            timeout: Optional request timeout override in seconds.
            params: Optional query parameters.
            payload: Optional JSON request body.

        Returns:
            The response with the expected status.

        Raises:
            AssertionError: The response status differs from the expected status.
            requests.RequestException: The request fails.
        """
        response = self.session.request(
            method,
            f'{self.base_url}{path}',
            params=params,
            json=payload,
            timeout=self.timeout if timeout is None else timeout,
            allow_redirects=False
        )
        assert response.status_code == expected_status_code, (
            f'{method} {path}: expected HTTP {expected_status_code}, received HTTP {response.status_code}'
        )
        return response

    def get_status(self, *, expected_status_code: int = 200) -> Response:
        """Return the API readiness response.

        Args:
            expected_status_code: Required HTTP status.

        Returns:
            The status response.
        """
        return self._request('GET', STATUS_PATH, expected_status_code, timeout=HEALTH_TIMEOUT)

    def get_products(self, *, params: dict[str, str | int] | None = None, expected_status_code: int = 200) -> Response:
        """Return a page of products.

        Args:
            params: Optional pagination, sorting or filtering criteria.
            expected_status_code: Required HTTP status.

        Returns:
            The product page response.
        """
        return self._request('GET', PRODUCTS_PATH, expected_status_code, params=params)

    def store_brand(self, payload: dict[str, Any], *, expected_status_code: int = 201) -> Response:
        """Create a brand.

        Args:
            payload: Brand creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', BRANDS_PATH, expected_status_code, payload=payload)

    def store_category(self, payload: dict[str, Any], *, expected_status_code: int = 201) -> Response:
        """Create a category.

        Args:
            payload: Category creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', CATEGORIES_PATH, expected_status_code, payload=payload)

    def store_product(self, payload: dict[str, Any], *, expected_status_code: int = 200) -> Response:
        """Create a product.

        Args:
            payload: Product creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', PRODUCTS_PATH, expected_status_code, payload=payload)
