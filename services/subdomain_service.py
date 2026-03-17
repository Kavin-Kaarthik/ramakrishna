import requests
import logging

logger = logging.getLogger(__name__)


def get_subdomains(domain: str) -> list:
    """
    Discover subdomains using certificate transparency logs via crt.sh.
    Returns a list of unique subdomain strings.
    """

    url = f"https://crt.sh/?q=%25.{domain}&output=json"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        data = response.json()

        # Extract unique subdomain names
        subdomains = set()

        for entry in data:
            name = entry.get("name_value", "")

            # crt.sh can return wildcard or multi-line entries
            for sub in name.split("\n"):
                sub = sub.strip().lower()

                # Skip wildcards and the root domain itself
                if sub and not sub.startswith("*") and sub != domain:
                    subdomains.add(sub)

        result = sorted(subdomains)

        logger.info(f"Discovered {len(result)} subdomains for {domain}")

        return result

    except Exception as e:
        logger.warning(f"Subdomain discovery failed for {domain}: {e}")
        return []
