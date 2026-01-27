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
    """

    query = text("""
        SELECT * FROM (
                SELECT DISTINCT ON (offers.shop_id)
                    offers.*, products.category_id,
                    cpc_prices.cost as price_list_click_price,
                    buyable.buyable,
                    shops.certificate as SHOPS_CERTIFICATE,
                    shops.review_rating as SHOPS_REVIEW_RATING,
                    shops.review_count as SHOPS_REVIEW_COUNT,
                    shops.rank_score_sameprice as shops_rank_score_sameprice,
                    shops.rank_score_bid as  shop_rank_score_bid,
                    shops.rank_score_sameprice as  shops_rank_score_sameprice,
                    shops.review_count_last_period as shops_review_count_last_period,
                    shops.name as shop_name,
                    shops.simple_bidding as simple_bidding,

                    (offers.rank_score_sameprice + shops.rank_score_sameprice) AS rank_score,
                    NOT shops.paying as is_free,

         offers.max_cpc_price < ROUND(cpc_prices.cost * (
             CASE
                 WHEN shops.underbidding
                 THEN 0.8
                 ELSE 1.1
             END
         ), 3)
      as is_freeloader,
                    shops.underbidding as is_underbidding,
                    COUNT(*) OVER (PARTITION BY offers.shop_id) AS variant_count,
                    delivery_from_offer.min_delivery_price AS delivery_price,
                    availability.availability AS availability
                FROM offers
                JOIN shops ON shops.id = offers.shop_id
                JOIN products ON products.id = offers.product_id
                JOIN cpc_prices ON cpc_prices.category_id = products.category_id
                                AND ROUND(offers.regular_price::numeric, 2) <@ cpc_prices.price_range
                LEFT JOIN buyable ON buyable.id = offers.id
                LEFT JOIN availability ON availability.id = offers.id
                LEFT JOIN delivery_from_offer ON delivery_from_offer.id = offers.id

                 WHERE product_id = :product_id
                 AND shops.enabled = TRUE
                  AND shops.paying = TRUE
                ORDER BY offers.shop_id, availability.availability, regular_price, rank_score DESC, offers.id
            ) offers
            ORDER BY regular_price, rank_score DESC, offers.id
            OFFSET 0 LIMIT 100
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
