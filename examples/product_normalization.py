
import logging

logger = logging.getLogger(__name__)


def normalize_price(raw_price: object) -> float | None:
    try:
        return float(raw_price)
    except (ValueError, TypeError) as exc:
        logger.warning("Invalid price %r: %s", raw_price, exc)
        return None

def normalize_product(raw_product: dict) -> dict:
    name = raw_product.get("name") or raw_product.get("product_name")

    price = raw_product.get("price")
    if price is None:
        price = raw_product.get("cost")

    return {
        "name": name,
        "price": normalize_price(price),
    }