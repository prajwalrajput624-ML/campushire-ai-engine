from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.types import interrupt
from src.schemas import CampusHireState, AnswerEvaluation, StudentReadinessRoadmap
from src.prompts import EVALUATOR_SYSTEM_PROMPT, ROADMAP_SYSTEM_PROMPT

load_dotenv()

llm = ChatGroq(model = "openai/gpt-oss-120b", temperature = 0,max_retries = 20,timeout = 120)
evaluator_llm = llm.with_structured_output(AnswerEvaluation)
roadmap_llm = llm.with_structured_output(StudentReadinessRoadmap)

def ask_question_node(state: CampusHireState):
    idx = state["current_index"]
    q_obj = state["questions"][idx]
    
    prompt_text = f"Question {idx + 1}/{len(state['questions'])} [{q_obj['type']}]: {q_obj['question']}"
    student_reply = interrupt(prompt_text)
    return {"user_answer": student_reply}

def evaluate_response_node(state: CampusHireState):
    idx = state["current_index"]
    q_obj = state["questions"][idx]
    ans = state["user_answer"]

    if not ans or not ans.strip() or ans.strip().lower() == "skip":
        record = {
            "question": q_obj["question"],
            "answer": "Skipped",
            "scores": [
                {
                    "dimension": d,
                    "score": 0,
                    "category": "Practise more",
                    "evidence": "No answer provided",
                    "improvement_hint": "Attempt the question with basic concepts."
                }
                for d in q_obj["dimensions"]
            ]
        }
        return {"all_evaluations": state["all_evaluations"] + [record], "current_index": idx + 1}

    user_prompt = f"""
    Role: {state['role_name']} at {state['company_name']}
    Question: {q_obj['question']}
    Target Dimensions: {', '.join(q_obj['dimensions'])}
    Rubric: {q_obj['rubric']}
    Student Answer: {ans}
    """

    result: AnswerEvaluation = evaluator_llm.invoke([
        {"role": "system", "content": EVALUATOR_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ])

    record = {
        "question": q_obj["question"],
        "answer": ans,
        "scores": [ev.model_dump() for ev in result.evaluations]
    }

    return {
        "all_evaluations": state["all_evaluations"] + [record],
        "current_index": idx + 1
    }

def generate_roadmap_node(state: CampusHireState):
    user_prompt = f"""
    Company: {state['company_name']} | Role: {state['role_name']}
    Time Left: {state['time_remaining']}
    Study Hours Available/Day: {state['available_hours_per_day']}
    Assessment Data: {state['all_evaluations']}
    """

    roadmap: StudentReadinessRoadmap = roadmap_llm.invoke([
        {"role": "system", "content": ROADMAP_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ])

    return {"final_roadmap": roadmap.model_dump()}
