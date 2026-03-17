import ssl
import socket
import requests
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def check_ssl(domain: str) -> str:
    """
    Checks if the domain has a valid SSL certificate.
    """
    if "://" in domain:
        domain = domain.split("://")[1].split("/")[0]
        
    context = ssl.create_default_context()
    try:
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=domain):
                return "Valid"
    except Exception as e:
        logger.warning(f"SSL check failed for {domain}: {e}")
        return "Invalid/Missing"

def check_exposed_files(base_url: str) -> str:
    """
    Checks for common exposed sensitive files.
    """
    if not base_url.startswith("http"):
        base_url = "https://" + base_url
        
    sensitive_paths = ["/.env", "/.git/HEAD", "/config.json", "/admin"]
    exposed = []
    
    for path in sensitive_paths:
        try:
            # Setting timeout low to avoid hanging on timeouts
            response = requests.get(base_url.rstrip("/") + path, timeout=3, allow_redirects=False)
            if response.status_code in [200, 401, 403]: # Even a 403 indicates it exists
                 if ".git/HEAD" in path and "ref:" not in response.text:
                     continue # false positive for git
                 exposed.append(path)
        except requests.RequestException:
            pass
            
    if exposed:
        return f"Exposed: {', '.join(exposed)}"
    return "None"

def evaluate_security_risk(ssl_status: str, exposed_files: str) -> str:
    """
    Determines overall security risk based on checks.
    """
    if exposed_files != "None" or ssl_status != "Valid":
        return "High"
    return "Low"
