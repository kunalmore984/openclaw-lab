import pytest
from examples.product_normalization import normalize_price, normalize_product

@pytest.mark.parametrize(
    "raw_price, expected",
    [
        (100, 100.0),
        (49.99, 49.99),
        ("49.99", 49.99),
        ("invalid", None),
        (None, None),
        (0, 0.0),
        ("free", None),
    ],

)

def test_normalize_price(raw_price, expected):
    assert normalize_price(raw_price) == expected

@pytest.mark.parametrize(
    "raw_product, expected",
    [
        ({"name": "Keyboard", "price": "49.99"},
         {"name": "Keyboard", "price": 49.99}),
        ({"product_name": "Mouse", "cost": 25},
         {"name": "Mouse", "price": 25.0}),
        ({"name": "Keyboard", "price": 0, "cost": 49.99},
         {"name": "Keyboard", "price": 0.0}),
        ({"name": "Monitor"},
         {"name": "Monitor", "price": None}),
         ({"name": "Keyboard", "price": None, "cost": 49.99},
        {"name": "Keyboard", "price": 49.99}),
    ],
        ids=[
        "price-string",
        "fallback-to-cost",
        "keep-zero-price",
        "missing-price",
        "none-price-fallback",
    ],
)
def test_normalize_product(raw_product, expected):
    assert normalize_product(raw_product) == expected