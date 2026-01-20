import logging
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def _serialize_value(value):
    """
    Convert PostgreSQL-specific types to JSON-serializable formats.

    Handles: NumericRange, UUID, datetime, Decimal, and other non-serializable types.
    """
    # Skip functions, methods, and other callables
    if callable(value):
        return None

    # Handle None
    if value is None:
        return None

    # Handle PostgreSQL range types
    if hasattr(value, 'lower') and hasattr(value, 'upper') and not callable(value):
        # NumericRange, DateRange, etc.
        return {
            'lower': _serialize_value(value.lower),
            'upper': _serialize_value(value.upper),
            'lower_inc': getattr(value, 'lower_inc', True),
            'upper_inc': getattr(value, 'upper_inc', False),
        }
    # Handle UUID
    elif isinstance(value, UUID):
        return str(value)
    # Handle datetime
    elif isinstance(value, datetime):
        return value.isoformat()
    # Handle Decimal
    elif isinstance(value, Decimal):
        return float(value)
    # Handle basic types
    elif isinstance(value, (str, int, float, bool)):
        return value
    # Unknown type - convert to string as fallback
    else:
        logger.warning(f"Unknown type {type(value)} for value {value}, converting to string")
        return str(value)


def get_db_state(oor_engine: Engine, product_id: UUID) -> dict:
    """
    Fetch offer ranking state from OOR production database.

    Executes a simplified version of the production query to retrieve
    offer data for a given product. Returns raw offer ranking data
    as stored in the database.

    Args:
        oor_engine: SQLAlchemy engine for OOR production database
        product_id: UUID of the product to fetch offers for

    Returns:
        Dict with 'offers' list containing offer data from database
    """
    # Simplified production query - explicit column selection to avoid SQLAlchemy mapping issues
    query = text("""
        SELECT
            offers.id as offer_id,
            offers.product_id,
            offers.shop_id,
            offers.regular_price,
            offers.created_at as offer_created_at,
            offers.updated_at as offer_updated_at,
            products.id as product_db_id,
            products.category_id,
            products.name as product_name,
            shops.id as shop_db_id,
            shops.name as shop_name,
            shops.certificate as shop_certificate,
            shops.review_rating as shop_review_rating,
            shops.review_count as shop_review_count,
            shops.enabled as shop_enabled,
            shops.paying as shop_paying,
            cpc_prices.cost as price_list_click_price,
            cpc_prices.price_range as cpc_price_range
        FROM offers
        JOIN shops ON shops.id = offers.shop_id
        JOIN products ON products.id = offers.product_id
        LEFT JOIN cpc_prices ON cpc_prices.category_id = products.category_id
        WHERE offers.product_id = :product_id
            AND shops.enabled = TRUE
        ORDER BY offers.id
        LIMIT 10
    """)

    try:
        logger.info(f"Fetching OOR DB state for product_id={product_id}")
        with oor_engine.connect() as conn:
            result = conn.execute(query, {"product_id": product_id})
            rows = result.mappings().all()

        # Convert rows to list of dicts and serialize PostgreSQL types
        offers = []
        for row in rows:
            serialized_row = {}
            for key, value in row.items():
                try:
                    serialized_row[key] = _serialize_value(value)
                except Exception as e:
                    logger.warning(f"Failed to serialize column '{key}' with value '{value}' (type: {type(value)}): {e}")
                    serialized_row[key] = None
            offers.append(serialized_row)

        logger.info(f"Successfully fetched {len(offers)} offers from OOR DB for product_id={product_id}")

        return {
            "offers": offers,
            "count": len(offers),
        }

    except Exception as e:
        logger.error(f"Error fetching OOR DB state for product_id={product_id}: {str(e)}")
        raise
