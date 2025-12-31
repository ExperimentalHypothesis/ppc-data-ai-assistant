from uuid import UUID


def get_api_state(product_id: UUID):
    return {product_id: "hello"}

