from typing import Any, TypedDict


class CoverLetterState(TypedDict, total=False):
    # inputs
    cv: dict[str, Any]
    vacancy: dict[str, Any]
    # writer <-> applicant loop
    attempt: int
    draft: str
    feedback: str
    history: list[dict[str, Any]]   # one entry per attempt: attempt, score, draft, review
    best_letter: str
    best_score: int
    # final output
    hr_review: dict[str, Any]
