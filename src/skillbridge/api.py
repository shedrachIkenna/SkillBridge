"""SkillBridge backend: upload a CV PDF, get the 10 closest UK job ads."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

import anthropic
from fastapi import FastAPI, HTTPException, UploadFile

from skillbridge.cv import pdf_to_text
from skillbridge.embed_client import EndpointWarming, embed_remote
from skillbridge.match import load_index, top_k
from skillbridge.skills import extract_skills, ground, load_prompt

JOBS_PATH = Path(os.environ.get("JOBS_PARQUET", "data/processed/job_embeddings_v2.parquet"))
MAX_BYTES = 5_000_000
NO_SKILLS = "No hard skills found in this CV. Try listing tools, methods or qualifications."
WARMING = "The matching service is warming up. Please try again in 1 to 2 minutes."


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.index = load_index(JOBS_PATH)
    load_prompt()  # fetch the prompt once at start up, not on the first request
    yield


app = FastAPI(title="SkillBridge", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "jobs": len(app.state.index.jobs)}


@app.post("/match")
def match(file: UploadFile) -> dict:
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF is larger than 5 MB")
    try:
        text = pdf_to_text(data)
    except ValueError as err:
        raise HTTPException(400, str(err)) from None
    try:
        skills, _ = ground(extract_skills(text), text)
    except (anthropic.APIError, RuntimeError, ValueError):
        raise HTTPException(502, "Skill extraction failed. Please try again.") from None
    if not skills:
        return {"skills": [], "matches": [], "message": NO_SKILLS}
    try:
        vector = embed_remote([", ".join(skills)])[0]
    except EndpointWarming:
        raise HTTPException(503, WARMING, headers={"Retry-After": "60"}) from None
    return {"skills": skills, "matches": top_k(app.state.index, vector)}