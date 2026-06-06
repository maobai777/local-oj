"""
Problem loader — reads problem definitions from the problems/ directory.
"""

import json
import os
from pathlib import Path

PROBLEMS_DIR = Path(__file__).parent.parent / "problems"


def load_problem(problem_id: str) -> dict | None:
    """Load a single problem by ID."""
    problem_dir = PROBLEMS_DIR / problem_id
    problem_file = problem_dir / "problem.json"
    testcase_file = problem_dir / "testcases.json"

    if not problem_file.exists():
        return None

    with open(problem_file, "r", encoding="utf-8") as f:
        problem = json.load(f)

    # Load test cases
    testcases = []
    if testcase_file.exists():
        with open(testcase_file, "r", encoding="utf-8") as f:
            tc_data = json.load(f)
            testcases = tc_data.get("testcases", [])

    problem["testcases"] = testcases
    # Override id with folder name to ensure consistency
    problem["id"] = problem_id
    return problem


def list_problems() -> list[dict]:
    """List all problems (summary only, no test cases)."""
    problems = []
    if not PROBLEMS_DIR.exists():
        return problems

    for entry in sorted(PROBLEMS_DIR.iterdir()):
        if entry.is_dir():
            problem_file = entry / "problem.json"
            if problem_file.exists():
                with open(problem_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                problems.append({
                    "id": entry.name,  # use folder name as ID
                    "display_id": data.get("id", entry.name),
                    "title": data["title"],
                    "difficulty": data.get("difficulty", "Unknown"),
                })

    # Sort by ID
    problems.sort(key=lambda p: p["id"])
    return problems


def get_all_ids() -> list[str]:
    """Get all problem IDs."""
    return [p["id"] for p in list_problems()]
