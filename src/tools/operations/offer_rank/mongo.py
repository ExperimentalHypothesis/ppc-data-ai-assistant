from uuid import UUID


def get_mongo_state(product_id: UUID):
    return {product_id: "hola"}