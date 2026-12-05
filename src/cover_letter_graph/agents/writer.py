from langchain_core.messages import HumanMessage, SystemMessage

from ..prompts import WRITER_FIRST, WRITER_REVISE, WRITER_SYSTEM
from ..state import CoverLetterState
from ..utils import text_of, to_text


def make_writer_node(llm):
    def writer_node(state: CoverLetterState) -> dict:
        attempt = state.get("attempt", 0) + 1
        cv, vacancy = to_text(state["cv"]), to_text(state["vacancy"])

        if attempt == 1:
            prompt = WRITER_FIRST.format(cv=cv, vacancy=vacancy)
        else:
            last = state["history"][-1]
            prompt = WRITER_REVISE.format(
                cv=cv,
                vacancy=vacancy,
                previous_attempt=last["attempt"],
                draft=last["draft"],
                score=last["score"],
                feedback=state["feedback"],
            )

        response = llm.invoke([SystemMessage(WRITER_SYSTEM), HumanMessage(prompt)])
        return {"attempt": attempt, "draft": text_of(response)}

    return writer_node
