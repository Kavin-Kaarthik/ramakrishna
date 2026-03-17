import requests
import logging
from typing import Dict, Any, List

from config import settings

logger = logging.getLogger(__name__)


def search_github_repos(keywords: List[str]) -> Dict[str, Any]:
    """
    Searches GitHub repositories related to the given technology keywords
    and calculates an activity score.
    """

    headers = {
        "User-Agent": "trust-engine-agent"
    }

    if settings.github_token:
        headers["Authorization"] = f"token {settings.github_token}"

    total_stars = 0
    repo_count = 0

    try:

        for keyword in keywords[:3]:  # limit queries
            url = f"https://api.github.com/search/repositories?q={keyword}&sort=stars&order=desc&per_page=5"

            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                continue

            data = response.json()

            items = data.get("items", [])

            for repo in items:
                total_stars += repo.get("stargazers_count", 0)
                repo_count += 1

        if repo_count == 0:
            return {"activity_score": 0.0}

        avg_stars = total_stars / repo_count

        # Normalize score (0–100)
        activity_score = min(avg_stars / 50 * 100, 100)

        return {
            "activity_score": round(activity_score, 2)
        }

    except Exception as e:
        logger.error(f"GitHub search error: {e}")
        return {"activity_score": 0.0}