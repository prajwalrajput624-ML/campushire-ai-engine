from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from src.schemas import CampusHireState
from src.nodes import ask_question_node, evaluate_response_node, generate_roadmap_node

def route_next(state: CampusHireState) -> Literal["ask_question", "generate_roadmap"]:
    if state["current_index"] < len(state["questions"]):
        return "ask_question"
    return "generate_roadmap"

def build_campushire_graph():
    builder = StateGraph(CampusHireState)

    builder.add_node("ask_question", ask_question_node)
    builder.add_node("evaluate_response", evaluate_response_node)
    builder.add_node("generate_roadmap", generate_roadmap_node)

    builder.add_edge(START, "ask_question")
    builder.add_edge("ask_question", "evaluate_response")
    builder.add_conditional_edges(
        "evaluate_response",
        route_next,
        {
            "ask_question": "ask_question",
            "generate_roadmap": "generate_roadmap"
        }
    )
    builder.add_edge("generate_roadmap", END)

    memory = MemorySaver()
    return builder.compile(checkpointer = memory)

campushire_graph = build_campushire_graph()
