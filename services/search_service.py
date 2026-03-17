import requests
import logging

from config import settings

logger = logging.getLogger(__name__)


def search_company_info(company_name: str) -> str:
    """
    Use Serper API to retrieve Google search snippets
    containing company information.
    """

    api_key = settings.serper_api_key

    if not api_key:
        logger.warning("No Serper API key configured")
        return ""

    url = "https://google.serper.dev/search"

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "q": f"{company_name} company founded employees headquarters industry"
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()

        # Extract snippets from organic results
        snippets = []

        for result in data.get("organic", []):
            snippet = result.get("snippet", "")
            if snippet:
                snippets.append(snippet)

        # Also grab the knowledge graph if available
        kg = data.get("knowledgeGraph", {})
        if kg:
            desc = kg.get("description", "")
            if desc:
                snippets.append(desc)

            # Extract attributes like founding date, headquarters, etc.
            for attr in kg.get("attributes", {}).items():
                snippets.append(f"{attr[0]}: {attr[1]}")

        combined = " ".join(snippets)

        logger.info(f"Serper returned {len(snippets)} snippets for {company_name}")

        return combined

    except Exception as e:
        logger.warning(f"Serper API failed for {company_name}: {e}")
        return ""
