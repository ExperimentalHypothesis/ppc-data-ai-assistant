from datetime import datetime


# 1. Define the tools as simple Python functions
def get_current_time() -> str:
    """Returns the current time."""
    return datetime.now().isoformat()


def search_product(product_name: str) -> str:
    """Provides details for a given product name."""
    return f"Here are the dummy details for the product: {product_name}"


# A simple mapping to find the function from its name
DUMMY_TOOL_MAPPING = {
    "get_current_time": get_current_time,
    "search_product": search_product,
}

# 2. Manually define the JSON schemas for the tools in the exact format
#    the OpenAI API expects.
DUMMY_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_product",
            "description": "Provides details for a given product name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The name of the product to search for.",
                    }
                },
                "required": ["product_name"],
            },
        },
    },
]
