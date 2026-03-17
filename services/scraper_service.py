import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urljoin, urlparse
import time

from services.subdomain_service import get_subdomains

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Connection": "keep-alive"
}

def extract_text_from_html(html: str) -> str:
    """
    Convert HTML into readable text.
    """

    soup = BeautifulSoup(html, "html.parser")

    # Remove unwanted tags
    for tag in soup(["script", "style", "noscript", "header", "footer"]):
        tag.decompose()

    text = soup.get_text(separator=" ")

    # Remove extra whitespace
    text = " ".join(text.split())

    return text


def scrape_page(url: str) -> str:
    """
    Scrape a single page.
    """

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)

        response.raise_for_status()

        text = extract_text_from_html(response.text)

        logger.info(f"Scraped {url} successfully")

        return text

    except requests.RequestException as e:

        logger.warning(f"Failed to scrape {url}: {e}")

        return ""


def scrape_website(url: str) -> str:
    """
    Scrape multiple important pages from a website,
    including automatically discovered subdomains.
    """

    if not url.startswith("http"):
        url = "https://" + url

    # --- Part 1: Scrape main domain paths ---
    important_paths = [
        "",
        "/about",
        "/about-us",
        "/company",
        "/who-we-are",
        "/products"
    ]

    all_text = ""

    for path in important_paths:

        time.sleep(1)

        page_url = urljoin(url, path)

        text = scrape_page(page_url)

        if text:
            all_text += " " + text

    # --- Part 2: Discover and scrape subdomains ---
    parsed = urlparse(url)
    domain = parsed.netloc if parsed.netloc else parsed.path

    # Remove www. prefix for cleaner subdomain lookup
    if domain.startswith("www."):
        domain = domain[4:]

    logger.info(f"Discovering subdomains for {domain}")

    subdomains = get_subdomains(domain)

    # Limit to first 5 subdomains to keep runtime fast
    for subdomain in subdomains[:5]:

        time.sleep(1)

        subdomain_url = f"https://{subdomain}"

        text = scrape_page(subdomain_url)

        if text:
            all_text += " " + text

    # Cap combined text
    all_text = all_text[:5000]

    if not all_text:
        logger.warning("No text extracted from website")

    return all_text