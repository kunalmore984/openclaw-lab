import pytest
from examples.product_validation import validate_product


@pytest.mark.parametrize(
    "product, expected",
    [
        ({"name": "Keyboard", "price": 56.10}, True),
        ({"name": None, "price": 56.10}, False),
        ({"name": "", "price": 56.10}, False),
        ({"name": "Keyboard", "price": None}, False),
        ({"name": "Keyboard", "price": -56.0}, False),
        ({"name": "Keyboard", "price": 0.0}, True),
        ({"name": 12, "price": 56.10}, False),
        ({"name": "Keyboard", "price": "56.10"}, False),
        ({"name": "Keyboard", "price": 56}, True),
        ({"name": "Keyboard", "price": True}, False),
    ],
    ids=[
        "valid-product",
        "missing-name",
        "empty-name",
        "missing-price",
        "negative-price",
        "zero-price",
        "numeric-name",
        "string-price",
        "int-price",
        "bool-price",
    ],
)
def test_validate_product(product, expected):
    assert validate_product(product) == expected