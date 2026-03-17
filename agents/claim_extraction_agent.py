import logging
import json
import re
from urllib.parse import urlparse

from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

from models.claims_model import StartupClaims
from services.scraper_service import scrape_website
from services.search_service import search_company_info
from services.wiki_service import get_wikipedia_summary
from utils.text_processing import clean_html_text

logger = logging.getLogger(__name__)


EXTRACTION_PROMPT = """
You are an AI system that extracts structured startup information from combined text sources.

The text below comes from multiple sources: the company website, Google search results, and Wikipedia.

Return ONLY valid JSON.

Do not include explanations.
Do not include markdown.
Do not include text outside the JSON.

If a field is missing return "Not Found".

Required JSON format:

{{
 "company_name": "",
 "founded_year": "",
 "employees": "",
 "company_location": "",
 "product_description": "",
 "industry": "",
 "technology": []
}}

Combined Text:
{text}
"""


def _extract_domain_name(url: str) -> str:
    """Extract a human-readable company name guess from the URL domain."""
    parsed = urlparse(url)
    domain = parsed.netloc if parsed.netloc else parsed.path

    # Remove www. prefix and TLD
    if domain.startswith("www."):
        domain = domain[4:]

    # Take the first part before the TLD
    name = domain.split(".")[0]

    return name.capitalize()


def extract_claims(startup_url: str) -> StartupClaims:
    """
    Agent 1: Extract startup claims using multi-source OSINT aggregation.

    Sources:
    1. Website scraping (main domain + paths + subdomains)
    2. Google search snippets (Serper API)
    3. Wikipedia summary
    """

    logger.info(f"Agent 1: Extracting claims for {startup_url}")

    # --- Source 1: Scrape website (includes subdomains) ---
    website_text = scrape_website(startup_url)

    if website_text:
        website_text = clean_html_text(website_text)
    else:
        website_text = ""

    # Derive a company name guess from the domain for enrichment lookups
    company_name_guess = _extract_domain_name(startup_url)

    logger.info(f"Using company name guess: {company_name_guess}")

    # --- Source 2: Google search snippets ---
    search_text = ""
    try:
        search_text = search_company_info(company_name_guess)
        if search_text:
            logger.info(f"Google snippets: {len(search_text)} chars")
    except Exception as e:
        logger.warning(f"Google search failed: {e}")

    # --- Source 3: Wikipedia summary ---
    wiki_text = ""
    try:
        wiki_text = get_wikipedia_summary(company_name_guess)
        if wiki_text:
            logger.info(f"Wikipedia summary: {len(wiki_text)} chars")
    except Exception as e:
        logger.warning(f"Wikipedia lookup failed: {e}")

    # --- Merge all sources ---
    combined_text = ""

    if website_text:
        combined_text += f"[WEBSITE] {website_text} "

    if search_text:
        combined_text += f"[GOOGLE] {search_text} "

    if wiki_text:
        combined_text += f"[WIKIPEDIA] {wiki_text} "

    if not combined_text.strip():
        logger.warning("No content from any source")

        return StartupClaims(
            company_name="Not Found",
            website=startup_url,
            founded_year="Not Found",
            employees="Not Found",
            company_location="Not Found",
            product_description="Not Found",
            industry="Not Found",
            technology=["Not Found"]
        )

    # Cap at 6000 characters for LLM context
    combined_text = combined_text[:6000]

    logger.info(f"Combined text length: {len(combined_text)} chars")

    try:

        # Initialize LLM
        llm = OllamaLLM(
            model="llama3",
            temperature=0,
            base_url="http://localhost:11434"
        )

        prompt = PromptTemplate.from_template(EXTRACTION_PROMPT)

        chain = prompt | llm

        response = chain.invoke({
            "text": combined_text
        })

        logger.info("LLM response received")

        # Extract JSON safely
        json_match = re.search(r"\{.*\}", response, re.DOTALL)

        if not json_match:
            raise ValueError("LLM did not return valid JSON")

        json_str = json_match.group()

        data = json.loads(json_str)

        logger.info("Successfully parsed LLM JSON output")

        # Normalize empty fields
        for key, value in data.items():
            if value == "" or value == []:
                data[key] = "Not Found"

        data["website"] = startup_url

        return StartupClaims(**data)

    except Exception as e:

        logger.error(f"Error during claim extraction LLM step: {e}")

        return StartupClaims(
            company_name="Not Found",
            website=startup_url,
            founded_year="Not Found",
            employees="Not Found",
            company_location="Not Found",
            product_description="Not Found",
            industry="Not Found",
            technology=["Not Found"]
        )