"""Response checkers with pytest assertion introspection."""

import pytest

pytest.register_assert_rewrite('checkers.get_products')
