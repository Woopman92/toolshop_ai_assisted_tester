"""Client for the Toolshop Sprint 5 API."""

from dataclasses import dataclass

from requests import Response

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

    def _get(
        self,
        path: str,
        expected_status_code: int,
        timeout: float,
        params: dict[str, str | int] | None = None
    ) -> Response:
        """Send a GET request and validate the HTTP status.

        Args:
            path: Endpoint path.
            expected_status_code: Required HTTP status.
            timeout: Request timeout in seconds.
            params: Optional query parameters.

        Returns:
            The response with the expected status.

        Raises:
            AssertionError: The response status differs from the expected status.
            requests.RequestException: The request fails.
        """
        response = self.session.get(f'{self.base_url}{path}', params=params, timeout=timeout, allow_redirects=False)
        assert response.status_code == expected_status_code, (
            f'GET {path}: expected HTTP {expected_status_code}, received HTTP {response.status_code}'
        )
        return response

    def get_status(self, *, expected_status_code: int = 200) -> Response:
        """Return the API readiness response.

        Args:
            expected_status_code: Required HTTP status.

        Returns:
            The status response.
        """
        return self._get(STATUS_PATH, expected_status_code, HEALTH_TIMEOUT)

    def get_products(self, *, params: dict[str, str | int] | None = None, expected_status_code: int = 200) -> Response:
        """Return a page of products.

        Args:
            params: Optional pagination, sorting or filtering criteria.
            expected_status_code: Required HTTP status.

        Returns:
            The product page response.
        """
        return self._get(PRODUCTS_PATH, expected_status_code, self.timeout, params)
