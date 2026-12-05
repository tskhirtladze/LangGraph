"""Offline tests: a fake LLM replaces the real model, so no API key is needed."""
from types import SimpleNamespace

from cover_letter_graph.graph import build_graph
from cover_letter_graph.schemas import ApplicantReview, HRReview
from cover_letter_graph.utils import load_json, to_text


class FakeLLM:
    def __init__(self, scores):
        self.scores = list(scores)
        self.writes = 0

    def invoke(self, messages):
        self.writes += 1
        return SimpleNamespace(content=f"Letter v{self.writes}")

    def with_structured_output(self, schema, **kwargs):
        outer = self

        class Structured:
            def invoke(self, messages):
                if schema is ApplicantReview:
                    return ApplicantReview(score=outer.scores.pop(0), strengths=["s"], weaknesses=["w"], feedback="fix it")
                return HRReview(overall_score=7, recommendation="maybe", must_have_checks=[], nice_to_have_checks=[],
                                red_flags=[], strengths=[], gaps=[], summary="ok")

        return Structured()


def run(scores):
    llm = FakeLLM(scores)
    app = build_graph(writer_llm=llm, reviewer_llm=llm, pass_score=8, max_attempts=3)
    return app.invoke({"cv": {"name": "A"}, "vacancy": {"job_title": "B"}, "attempt": 0, "history": []})


def test_passes_first_time():
    assert run([9])["attempt"] == 1


def test_rewrites_until_good_enough():
    out = run([5, 6, 9])
    assert out["attempt"] == 3 and out["best_score"] == 9


def test_stops_after_three_attempts_and_keeps_best():
    out = run([5, 7, 6])
    assert out["attempt"] == 3
    assert out["best_letter"] == "Letter v2"   # highest scoring draft goes to HR
    assert "hr_review" in out


def test_templates_are_generic():
    cv = load_json("data/cv.json")
    cv["summary"] = "Changed summary"
    cv["technical_skills"]["Databases"] = ["Redis"]
    text = to_text(cv)
    assert "Changed summary" in text and "Redis" in text
    assert "Publications" not in text            # empty sections are skipped
    assert "_instructions" not in to_text(load_json("data/vacancy_template.json"))


def test_hr_failure_does_not_lose_the_letter():
    class BrokenHR(FakeLLM):
        def with_structured_output(self, schema, **kwargs):
            if schema is HRReview:
                class Boom:
                    def invoke(self, messages):
                        raise ValueError("bad json")
                return Boom()
            return super().with_structured_output(schema, **kwargs)

    llm = BrokenHR([9])
    app = build_graph(writer_llm=llm, reviewer_llm=llm, pass_score=8, max_attempts=3)
    out = app.invoke({"cv": {"name": "A"}, "vacancy": {"job_title": "B"}, "attempt": 0, "history": []})
    assert out["best_letter"] == "Letter v1" and "error" in out["hr_review"]
