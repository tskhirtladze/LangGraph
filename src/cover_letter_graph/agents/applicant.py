from langchain_core.messages import HumanMessage, SystemMessage

from ..prompts import APPLICANT_SYSTEM, APPLICANT_USER
from ..schemas import ApplicantReview
from ..state import CoverLetterState
from ..utils import invoke_structured, to_text


def make_applicant_node(llm):
    reviewer = llm.with_structured_output(ApplicantReview, method="json_schema")

    def applicant_node(state: CoverLetterState) -> dict:
        review: ApplicantReview = invoke_structured(
            reviewer,
            [
                SystemMessage(APPLICANT_SYSTEM),
                HumanMessage(
                    APPLICANT_USER.format(
                        cv=to_text(state["cv"]),
                        vacancy=to_text(state["vacancy"]),
                        attempt=state["attempt"],
                        draft=state["draft"],
                    )
                ),
            ]
        )
        entry = {
            "attempt": state["attempt"],
            "score": review.score,
            "draft": state["draft"],
            "review": review.model_dump(),
        }
        update = {
            "history": [*state.get("history", []), entry],
            "feedback": review.feedback,
        }
        # keep the best draft, so that if all attempts fail HR still sees the strongest one
        if review.score >= state.get("best_score", 0):
            update["best_score"] = review.score
            update["best_letter"] = state["draft"]
        return update

    return applicant_node
