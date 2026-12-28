def validate_product(product: dict) -> bool:
    name = product.get("name")
    if not isinstance(name, str) or not name:
        return False
    price = product.get("price")
    if not isinstance(price, (float, int)) or isinstance(price, bool) or price < 0:
        return False

    return True
