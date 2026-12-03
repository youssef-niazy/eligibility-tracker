from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from eligibility import check
from extract import extract_voted

app = FastAPI(title="Internship Eligibility Tracker")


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

@app.get("/")
def home():
    return FileResponse("static/index.html")