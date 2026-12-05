from langchain_core.messages import HumanMessage, SystemMessage

from ..prompts import HR_SYSTEM, HR_USER
from ..schemas import HRReview
from ..state import CoverLetterState
from ..utils import invoke_structured, to_text


def make_hr_node(llm):
    reviewer = llm.with_structured_output(HRReview, method="json_schema")

    def hr_node(state: CoverLetterState) -> dict:
        messages = [
            SystemMessage(HR_SYSTEM),
            HumanMessage(
                HR_USER.format(
                    vacancy=to_text(state["vacancy"]),
                    cv=to_text(state["cv"]),
                    letter=state["best_letter"],
                )
            ),
        ]
        try:
            review: HRReview = invoke_structured(reviewer, messages, retries=2)
            return {"hr_review": review.model_dump()}
        except Exception as exc:  # the letter is already finished; do not lose it because HR failed
            return {"hr_review": {"error": str(exc)}}

    return hr_node
