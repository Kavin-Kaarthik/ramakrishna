import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from services.mca_service import load_mca_dataset

from models.trust_model import StartupHealthCard
from agents.claim_extraction_agent import extract_claims
from agents.verification_agent import verify_claims
from agents.innovation_agent import evaluate_innovation
from agents.cyber_hygiene_agent import evaluate_cyber_hygiene
from agents.trust_score_agent import evaluate_trust_score


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Trust Engine",
    description="Agentic AI System for Startup Reliability Evaluation"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Load MCA dataset when API server starts
    """
    load_mca_dataset()
    logger.info("MCA dataset loaded successfully")


class AnalysisRequest(BaseModel):
    startup_url: str


@app.post("/analyze-startup", response_model=StartupHealthCard)
async def analyze_startup(request: AnalysisRequest):

    url = request.startup_url
    logger.info(f"Starting analysis for {url}")

    if not url.startswith("http"):
        raise HTTPException(
            status_code=400,
            detail="Invalid format. Please include http/https."
        )

    try:

        # Agent 1: Claim Extraction
        claims = extract_claims(url)

        # Agent 2: Verification
        verification = verify_claims(claims)

        # Agent 3: Innovation
        innovation = evaluate_innovation(
            url,
            claims,
            html_text=""
        )

        # Agent 4: Cyber Hygiene
        cyber_hygiene = evaluate_cyber_hygiene(url)

        # Agent 5: Trust Score
        trust_score_result = evaluate_trust_score(
            claims,
            verification,
            innovation,
            cyber_hygiene
        )

        logger.info(
            f"Analysis complete for {url}. "
            f"Trust Score: {trust_score_result.trust_score}"
        )

        return StartupHealthCard(
            claims=claims.model_dump(),
            verification=verification.model_dump(),
            innovation=innovation.model_dump(),
            cyber_hygiene=cyber_hygiene.model_dump(),
            trust_score=trust_score_result.trust_score
        )

    except Exception as e:

        logger.error(
            f"Error analyzing startup {url}: {e}",
            exc_info=True
        )

        raise HTTPException(
            status_code=500,
            detail="Internal server error during analysis"
        )


if __name__ == "__main__":

    import uvicorn
    from config import settings

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.app_port,
        reload=True
    )