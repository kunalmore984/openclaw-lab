
def validate_product(product: dict) -> bool:

    if product.get("name") is None:
        return False
    if product.get("price") is None:
        return False
    if product.get("price") is None or product.get("price") < 0:
        return False
    if not product.get("name"):
        return False
    
    return True