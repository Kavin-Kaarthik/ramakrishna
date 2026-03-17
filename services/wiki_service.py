import requests
import logging

logger = logging.getLogger(__name__)


def get_wikipedia_summary(company_name: str) -> str:
    """
    Retrieve a company summary from the Wikipedia REST API.
    Returns the extract text, or an empty string on failure.
    """

    # Normalize the name for Wikipedia URL format
    formatted_name = company_name.strip().replace(" ", "_")

    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_name}"

    try:
        response = requests.get(url, timeout=10, headers={
            "User-Agent": "TrustEngine/1.0"
        })

        if response.status_code == 200:
            data = response.json()
            extract = data.get("extract", "")

            if extract:
                logger.info(f"Wikipedia summary retrieved for {company_name}")
                return extract

        logger.warning(f"No Wikipedia article found for {company_name}")
        return ""

    except Exception as e:
        logger.warning(f"Wikipedia API failed for {company_name}: {e}")
        return ""
