"""Structured outputs returned by the two reviewing agents."""
from typing import Literal

from pydantic import BaseModel, Field


class ApplicantReview(BaseModel):
    score: int = Field(ge=1, le=10, description="Overall quality from the applicant's point of view, 1-10.")
    strengths: list[str] = Field(description="What works well.")
    weaknesses: list[str] = Field(description="Concrete problems: clichés, vagueness, untrue claims, wrong tone, length.")
    feedback: str = Field(description="Actionable rewrite instructions for the writer. Specific, not generic.")


class HRReview(BaseModel):
    overall_score: int = Field(ge=1, le=10, description="Fit for the vacancy as shown by the letter, 1-10.")
    recommendation: Literal["invite_to_interview", "maybe", "reject"]
    must_have_checks: list[str] = Field(
        description="One line per must-have requirement: '<requirement> | met / partially met / not addressed | <short evidence>'. Max 25 words per line.")
    nice_to_have_checks: list[str] = Field(description="Same format, for nice-to-have requirements.")
    red_flags: list[str] = Field(description="Unsupported claims, mismatches with the CV, missing mandatory info. Empty if none.")
    strengths: list[str]
    gaps: list[str]
    summary: str = Field(description="3-5 sentence verdict for the hiring manager.")
