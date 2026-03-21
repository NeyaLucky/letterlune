"""DraftState — typed state for the LangGraph pipeline."""

from typing import TypedDict


class DraftState(TypedDict):
    """State passed between graph nodes."""

    company: str
    role: str
    pain_point: str
    research: str
    draft_subject: str
    draft_body: str
    final_subject: str
    final_body: str
    score: int
    score_reasoning: str
