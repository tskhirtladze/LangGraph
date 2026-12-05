"""LangGraph wiring:

    START -> writer -> applicant --(score >= pass_score OR attempts exhausted)--> hr -> END
                ^          |
                +----------+  (score too low and attempts left)
"""
from langgraph.graph import END, START, StateGraph

from .agents.applicant import make_applicant_node
from .agents.hr import make_hr_node
from .agents.writer import make_writer_node
from .config import settings
from .llm import get_llm
from .state import CoverLetterState


def build_graph(
    writer_llm=None,
    reviewer_llm=None,
    pass_score: int | None = None,
    max_attempts: int | None = None,
):
    pass_score = settings.pass_score if pass_score is None else pass_score
    max_attempts = settings.max_attempts if max_attempts is None else max_attempts
    writer_llm = writer_llm or get_llm(settings.writer_temperature)
    reviewer_llm = reviewer_llm or get_llm(settings.reviewer_temperature)

    def route_after_applicant(state: CoverLetterState) -> str:
        last = state["history"][-1]
        if last["score"] >= pass_score or state["attempt"] >= max_attempts:
            return "hr"
        return "writer"

    graph = StateGraph(CoverLetterState)
    graph.add_node("writer", make_writer_node(writer_llm))
    graph.add_node("applicant", make_applicant_node(reviewer_llm))
    graph.add_node("hr", make_hr_node(reviewer_llm))

    graph.add_edge(START, "writer")
    graph.add_edge("writer", "applicant")
    graph.add_conditional_edges("applicant", route_after_applicant, {"writer": "writer", "hr": "hr"})
    graph.add_edge("hr", END)
    return graph.compile()
