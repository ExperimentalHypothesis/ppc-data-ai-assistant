import logging
from uuid import UUID

import requests

from src.config import settings

logger = logging.getLogger(__name__)


def get_api_state(product_id: UUID) -> dict:
    """
    Fetch offer ranking state from OOR API.

    Calls the production OOR service to get the current offer ranking
    for a given product as computed by the live system.
    """
    url = f"{settings.OOR_API_URL}/v1/offer-ranks/product-detail"

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "product_id": str(product_id),
    }

    try:
        logger.info(f"Fetching OOR API state for product_id={product_id}")
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10,  # 10 second timeout
        )
        response.raise_for_status()  # Raise exception for 4xx/5xx status codes

        api_data = response.json()
        logger.info(f"Successfully fetched OOR API state for product_id={product_id}")
        return api_data

    except requests.exceptions.Timeout:
        logger.error(f"Timeout fetching OOR API state for product_id={product_id}")
        raise
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error fetching OOR API state: {e.response.status_code} - {e.response.text}")
        raise
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error fetching OOR API state: {str(e)}")
        raise
    except ValueError as e:
        logger.error(f"JSON decode error from OOR API: {str(e)}")
        raise

