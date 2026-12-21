"""
api.py
------
Exposes the multi-agent crew as an HTTP service, since a real internship
project should show you can ship something usable, not just a script.

Run: uvicorn src.api:app --reload
Docs: http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.crew import run_review

app = FastAPI(
    title="AI Multi-Agent Code Review Service",
    description="LangChain + CrewAI powered code review, security audit, doc-gen, and test suggestion API.",
    version="1.0.0",
)


class ReviewRequest(BaseModel):
    code: str
    repo_path: str | None = None


class ReviewResponse(BaseModel):
    report_markdown: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/review", response_model=ReviewResponse)
def review(req: ReviewRequest):
    if not req.code.strip():
        raise HTTPException(status_code=400, detail="`code` field cannot be empty")
    try:
        report = run_review(req.code, repo_path=req.repo_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return ReviewResponse(report_markdown=report)
