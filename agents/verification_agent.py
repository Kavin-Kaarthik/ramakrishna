import requests
import socket
import ssl
import whois

from datetime import datetime
from urllib.parse import urlparse

from services.mca_service import verify_company
from models.verification_model import VerificationResult


def verify_claims(claims):

    company_name = claims.company_name
    website = claims.website

    score = 0
    evidence = []
    risks = []

    # -------------------------
    # MCA COMPANY VERIFICATION
    # -------------------------

    mca_data = verify_company(company_name)

    if mca_data["exists"]:

        score += 40

        evidence.append(
            f"Company verified in MCA registry (CIN: {mca_data['cin']})"
        )

        if mca_data["status"]:
            evidence.append(
                f"Company status: {mca_data['status']}"
            )

    else:

        risks.append(
            "Company not found in MCA registry"
        )

    # -------------------------
    # WEBSITE CHECK
    # -------------------------

    try:

        r = requests.get(website, timeout=6)

        if r.status_code == 200:
            score += 15
            evidence.append("Website reachable")

    except Exception:

        risks.append("Website not reachable")

    # -------------------------
    # SSL CHECK
    # -------------------------

    try:

        parsed = urlparse(website)

        if parsed.scheme == "https":

            hostname = parsed.hostname

            context = ssl.create_default_context()

            with socket.create_connection((hostname, 443), timeout=5) as sock:

                with context.wrap_socket(sock, server_hostname=hostname) as ssock:

                    cert = ssock.getpeercert()

                    expiry = cert["notAfter"]

                    expire_date = datetime.strptime(
                        expiry,
                        "%b %d %H:%M:%S %Y %Z"
                    )

                    if expire_date > datetime.utcnow():

                        score += 10
                        evidence.append("Valid SSL certificate")

    except Exception:

        risks.append("SSL verification failed")

    # -------------------------
    # DOMAIN AGE CHECK
    # -------------------------

    try:

        parsed = urlparse(website)
        domain = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]

        domain_info = whois.whois(domain)

        creation_date = domain_info.creation_date

        if isinstance(creation_date, list):
            creation_date = creation_date[0]

        if creation_date:
            
            # Check if creation_date is offset-aware
            if creation_date.tzinfo is not None:
                now = datetime.now(creation_date.tzinfo)
            else:
                now = datetime.utcnow()

            age_days = (now - creation_date).days

            if age_days > 365:

                score += 15
                evidence.append("Domain older than 1 year")

            else:

                risks.append("Very new domain")

    except Exception:

        risks.append("Domain age verification failed")

    return VerificationResult(
        verification_score=min(score, 100),
        evidence=evidence,
        risks=risks
    )