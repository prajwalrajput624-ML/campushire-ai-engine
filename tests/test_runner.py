import json
from langgraph.types import Command
from src.graph import campushire_graph

if __name__ == "__main__":
    with open("data/role_pack.json", "r", encoding="utf-8") as f:
        all_questions = json.load(f)

    initial_state = {
        "company_name": "Google",
        "role_name": "Software Engineering Intern",
        "time_remaining": "5 days",
        "available_hours_per_day": 4,
        "questions": all_questions[:3],
        "current_index": 0,
        "user_answer": "",
        "all_evaluations": [],
        "final_roadmap": {}
    }

    config = {"configurable": {"thread_id": "modular_test_1"}}

    # 1. पहला सवाल प्रिंट करें
    for event in campushire_graph.stream(initial_state, config):
        if "__interrupt__" in event:
            print("\n" + event["__interrupt__"][0].value)

    # 2. जब तक इंटरव्यू खत्म न हो, जवाब लें -> स्कोर दिखाएं -> अगला सवाल पूछें
    while campushire_graph.get_state(config).next:
        user_input = input("\nYour Answer: ")
        
        for event in campushire_graph.stream(Command(resume=user_input), config):
            # जैसे ही Evaluation पूरा हो, तुरंत स्कोर दिखाएं
            if "evaluate_response" in event:
                latest_eval = event["evaluate_response"]["all_evaluations"][-1]
                print("\n--- Score & Feedback ---")
                for s in latest_eval["scores"]:
                    print(f"• {s['dimension']}: {s['score']}/4 ({s['category']})")
                    print(f"  Evidence: {s['evidence']}")
                    print(f"  Hint: {s['improvement_hint']}")
            
            # उसके बाद अगला सवाल दिखाएं
            if "__interrupt__" in event:
                print("\n==========================================")
                print(event["__interrupt__"][0].value)

    # 3. अंत में पूरा Readiness Report & Roadmap दिखाएं
    print("\n==========================================")
    print("FINAL ROADMAP:")
    print("==========================================")
    print(json.dumps(campushire_graph.get_state(config).values["final_roadmap"], indent=2))
