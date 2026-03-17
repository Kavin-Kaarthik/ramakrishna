import requests
import logging

from config import settings

logger = logging.getLogger(__name__)


def get_news_mentions(company_name: str):

    if not settings.news_api_key:
        logger.warning("No NEWS_API_KEY found")
        return "Unknown"

    url = "https://newsapi.org/v2/everything"

    params = {
        "q": company_name,
        "language": "en",
        "sortBy": "relevancy",
        "apiKey": settings.news_api_key
    }

    try:

        response = requests.get(url, params=params, timeout=10)

        data = response.json()

        total = data.get("totalResults", 0)

        if total > 50:
            return "High"

        elif total > 10:
            return "Medium"

        else:
            return "Low"

    except Exception as e:
        logger.error(f"News API error: {e}")
        return "Unknown"