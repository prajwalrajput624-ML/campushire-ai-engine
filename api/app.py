import json
import uuid
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langgraph.types import Command
from src.graph import campushire_graph

app = FastAPI(
    title="CampusHire AI - Assessment & Roadmap Engine",
    description="API for conducting rubric-based mock interviews and generating time-aware preparation roadmaps.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("data/role_pack.json", "r", encoding="utf-8") as f:
    ROLE_PACK_QUESTIONS = json.load(f)


class StartInterviewRequest(BaseModel):
    company_name: str = Field(default="Google", example="Google")
    role_name: str = Field(default="Software Engineering Intern", example="Software Engineering Intern")
    time_remaining: str = Field(default="5 days", example="24 hours")
    available_hours_per_day: int = Field(default=4, ge=1, le=16, example=4)
    num_questions: int = Field(default=3, ge=1, le=10, example=3)

class SubmitAnswerRequest(BaseModel):
    session_id: str = Field(..., description="Unique thread_id returned from /start-interview")
    answer: str = Field(..., description="Student's answer text (or 'skip' to skip)")


@app.get("/")
def health_check():
    return {"status": "online", "service": "CampusHire AI Engine v1.1"}

@app.post("/start-interview")
def start_interview(req: StartInterviewRequest):
    session_id = f"session_{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": session_id}}

    selected_questions = ROLE_PACK_QUESTIONS[:req.num_questions]

    initial_state = {
        "company_name": req.company_name,
        "role_name": req.role_name,
        "time_remaining": req.time_remaining,
        "available_hours_per_day": req.available_hours_per_day,
        "questions": selected_questions,
        "current_index": 0,
        "user_answer": "",
        "all_evaluations": [],
        "final_roadmap": {}
    }

    first_question = ""
    for event in campushire_graph.stream(initial_state, config):
        if "__interrupt__" in event:
            first_question = event["__interrupt__"][0].value

    return {
        "session_id": session_id,
        "status": "in_progress",
        "total_questions": len(selected_questions),
        "current_question": first_question
    }

@app.post("/submit-answer")
def submit_answer(req: SubmitAnswerRequest):
    config = {"configurable": {"thread_id": req.session_id}}
    
    state_snapshot = campushire_graph.get_state(config)
    if not state_snapshot.values:
        raise HTTPException(status_code=404, detail="Session ID not found.")
    if not state_snapshot.next:
        return {
            "session_id": req.session_id,
            "status": "completed",
            "message": "Interview is already completed.",
            "final_roadmap": state_snapshot.values.get("final_roadmap", {})
        }

    latest_evaluation = None
    next_question = None

    for event in campushire_graph.stream(Command(resume=req.answer), config):
        if "evaluate_response" in event:
            latest_evaluation = event["evaluate_response"]["all_evaluations"][-1]
        if "__interrupt__" in event:
            next_question = event["__interrupt__"][0].value

    updated_state = campushire_graph.get_state(config).values

    if next_question is None:
        return {
            "session_id": req.session_id,
            "status": "completed",
            "latest_evaluation": latest_evaluation,
            "all_evaluations": updated_state.get("all_evaluations", []),
            "final_roadmap": updated_state.get("final_roadmap", {})
        }

    return {
        "session_id": req.session_id,
        "status": "in_progress",
        "latest_evaluation": latest_evaluation,
        "next_question": next_question
    }
