"""
FastAPI server — API endpoints for the local OJ system.
"""

import os
import sys
from pathlib import Path

# Ensure backend/ is on sys.path for direct imports
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from problems import list_problems, load_problem
from judge import judge

app = FastAPI(title="Local OJ", version="1.0.0")

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Models ---

class SubmitRequest(BaseModel):
    problem_id: str
    language: str
    code: str


# --- API Routes ---

@app.get("/api/problems")
def api_list_problems():
    """List all available problems."""
    return list_problems()


@app.get("/api/problems/{problem_id}")
def api_get_problem(problem_id: str):
    """Get full problem detail including test cases."""
    problem = load_problem(problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem


@app.post("/api/judge")
def api_judge(req: SubmitRequest):
    """Submit code for judging."""
    problem = load_problem(req.problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    result = judge(
        problem_id=req.problem_id,
        language=req.language,
        source_code=req.code,
        testcases=problem.get("testcases", []),
        time_limit_ms=problem.get("time_limit_ms", 2000),
    )
    return result


# --- Serve frontend (production) ---
FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")


# --- Entry point ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
