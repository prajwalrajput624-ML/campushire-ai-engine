from typing import TypedDict, List, Dict, Literal
from pydantic import BaseModel, Field

class DimensionEvaluation(BaseModel):
    dimension: Literal[
        "Technical knowledge",
        "Problem solving",
        "Communication",
        "Behavioral responses",
        "Role readiness"
    ]
    score: int = Field(ge = 0, le = 4, description = "Strict score from 0 to 4 based on the rubric")
    category: Literal["Practise more", "Developing", "Demonstrated in this session"] = Field(
        description = "0-1: Practise more, 2: Developing, 3-4: Demonstrated in this session"
    )
    evidence: str = Field(description = "Exact quote or observable proof from the student's answer")
    improvement_hint: str = Field(description = "Actionable tip to improve without judging personality")

class AnswerEvaluation(BaseModel):
    evaluations: List[DimensionEvaluation]

class RoadmapTask(BaseModel):
    time_block: str = Field(description="e.g., 'Day 1 - Morning' or 'First 60 mins'")
    priority_topic: str = Field(description="Skill gap being addressed")
    action_item: str = Field(description="Specific practice task")
    reason: str = Field(description="Evidence from the interview")

class StudentReadinessRoadmap(BaseModel):
    overall_summary: str = Field(description = "Readiness summary. All scores are out of 4 (e.g., 3/4 or 4/4). NEVER predict hiring or IQ.")
    top_strengths: List[str]
    top_gaps: List[str]
    roadmap_tasks: List[RoadmapTask]
    disclaimer: str = Field(
        default="Note: This is a practice readiness aid, not an IQ diagnosis or hiring prediction."
    )

class CampusHireState(TypedDict):
    company_name: str
    role_name: str
    time_remaining: str
    available_hours_per_day: int
    questions: List[Dict]
    current_index: int
    user_answer: str
    all_evaluations: List[Dict]
    final_roadmap: Dict
