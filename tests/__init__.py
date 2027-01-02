"""Toolshop API test suite."""

import pytest

pytest.register_assert_rewrite('tests.client', 'helpers.database', 'checkers')
