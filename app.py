from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from eligibility import check
from extract import extract_voted
from typing import Literal
import database

app = FastAPI(title="Internship Eligibility Tracker")
database.init_db()   # creates the table the first time the server starts

class CheckRequest(BaseModel):
    text: str


@app.post("/api/check")
def check_posting(req: CheckRequest):
    text = req.text.strip()

    # Guardrails: reject input that can't be a posting, and cap cost
    if len(text) < 200:
        raise HTTPException(400, "That doesn't look like a full job posting. Paste the whole page.")
    if len(text) > 60_000:
        raise HTTPException(400, "That's too long for one posting. Paste just the job description.")

    posting, uncertain = extract_voted(text)
    result = check(posting, uncertain)
    return {
        "posting": posting.model_dump(),
        "verdict": result.verdict,
        "blockers": result.blockers,
        "warnings": result.warnings,
        "uncertain": uncertain,
    }
class SaveRequest(BaseModel):
    posting: dict
    verdict: str
    blockers: list[str]
    warnings: list[str]
    uncertain: list[str] = []


class StatusUpdate(BaseModel):
    status: Literal["Not started", "Applied", "Interviewing", "Offer", "Rejected"]


@app.post("/api/postings")
def save_posting(req: SaveRequest):
    return {"id": database.add_posting(req.model_dump())}


@app.get("/api/postings")
def get_postings():
    return database.list_postings()


@app.patch("/api/postings/{posting_id}")
def set_status(posting_id: int, update: StatusUpdate):
    if not database.update_status(posting_id, update.status):
        raise HTTPException(404, "Posting not found")
    return {"ok": True}


@app.delete("/api/postings/{posting_id}")
def remove_posting(posting_id: int):
    if not database.delete_posting(posting_id):
        raise HTTPException(404, "Posting not found")
    return {"ok": True}
    
@app.get("/")
def home():
    return FileResponse("static/index.html")