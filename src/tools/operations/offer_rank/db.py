from uuid import UUID


def get_db_state(product_id: UUID):
    return {product_id: "hey"}
