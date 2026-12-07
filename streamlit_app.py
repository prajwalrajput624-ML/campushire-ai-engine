import json
import uuid
import streamlit as st
from langgraph.types import Command
from src.graph import campushire_graph


st.set_page_config(page_title="CampusHire AI", page_icon="🎓", layout="wide")


@st.cache_data
def load_questions():
    with open("data/role_pack.json", "r", encoding="utf-8") as f:
        return json.load(f)

ALL_QUESTIONS = load_questions()


if "session_id" not in st.session_state:
    st.session_state.session_id = None
    st.session_state.status = "setup" 
    st.session_state.current_question = ""
    st.session_state.evaluations = []
    st.session_state.final_roadmap = {}


with st.sidebar:
    st.title("🎓 CampusHire AI")
    st.caption("AI-Powered Placement Readiness & Roadmap Engine")
    st.divider()

    company = st.text_input("Company Name", value="Google")
    role = st.text_input("Target Role", value="Software Engineering Intern")
    time_left = st.selectbox("Time Left Before Visit", ["24 hours", "3 days", "5 days", "2 weeks"], index=2)
    study_hours = st.slider("Available Study Hours / Day", min_value=1, max_value=12, value=4)
    num_q = st.slider("Number of Questions", min_value=1, max_value=len(ALL_QUESTIONS), value=3)

    if st.button("Start New Interview", use_container_width=True, type="primary"):
        session_id = f"st_session_{uuid.uuid4().hex[:8]}"
        config = {"configurable": {"thread_id": session_id}}

        initial_state = {
            "company_name": company,
            "role_name": role,
            "time_remaining": time_left,
            "available_hours_per_day": study_hours,
            "questions": ALL_QUESTIONS[:num_q],
            "current_index": 0,
            "user_answer": "",
            "all_evaluations": [],
            "final_roadmap": {}
        }

        first_q = ""
        for event in campushire_graph.stream(initial_state, config):
            if "__interrupt__" in event:
                first_q = event["__interrupt__"][0].value

        st.session_state.session_id = session_id
        st.session_state.status = "in_progress"
        st.session_state.current_question = first_q
        st.session_state.evaluations = []
        st.session_state.final_roadmap = {}
        st.rerun()


if st.session_state.status == "setup":
    st.header("Welcome to CampusHire AI")
    st.info("Select the company, role, and remaining time from the sidebar, then click **Start New Interview**.")

elif st.session_state.status == "in_progress":
    st.subheader(f"Mock Interview: {role} @ {company}")
    
    # Display current question
    st.markdown(f"###{st.session_state.current_question}")

    # Answer submission form
    with st.form("answer_form", clear_on_submit=True):
        user_ans = st.text_area("Write your answer below:", height = 160, placeholder = "Type your detailed answer here...")
        col1, col2 = st.columns([1, 1])
        submit_btn = col1.form_submit_button("✅ Submit Answer", type="primary", use_container_width=True)
        skip_btn = col2.form_submit_button("⏭️ Skip Question", use_container_width=True)

    if submit_btn or skip_btn:
        final_input = "skip" if skip_btn or not user_ans.strip() else user_ans
        config = {"configurable": {"thread_id": st.session_state.session_id}}

        with st.spinner("Evaluating your response against the 0–4 rubric..."):
            next_q = None
            for event in campushire_graph.stream(Command(resume = final_input), config):
                if "evaluate_response" in event:
                    st.session_state.evaluations = event["evaluate_response"]["all_evaluations"]
                if "__interrupt__" in event:
                    next_q = event["__interrupt__"][0].value

            if next_q:
                st.session_state.current_question = next_q
            else:
                state_vals = campushire_graph.get_state(config).values
                st.session_state.final_roadmap = state_vals.get("final_roadmap", {})
                st.session_state.status = "completed"

        st.rerun()


    if st.session_state.evaluations:
        st.divider()
        st.subheader("Previous Question Feedback")
        latest = st.session_state.evaluations[-1]
        st.write(f"**Question:** {latest['question']}")
        for s in latest["scores"]:
            with st.expander(f"{s['dimension']} — Score: {s['score']}/4 ({s['category']})", expanded=True):
                st.write(f"**Evidence:** {s['evidence']}")
                st.write(f"**Hint:** {s['improvement_hint']}")

elif st.session_state.status == "completed":
    st.success("Interview Completed! Your Readiness Report and Study Roadmap are ready.")
    report = st.session_state.final_roadmap

    st.header("Readiness Summary")
    st.write(report.get("overall_summary", ""))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top Strengths")
        for item in report.get("top_strengths", []):
            st.write(f"✅ {item}")
    with col2:
        st.subheader("Gaps to Focus")
        for item in report.get("top_gaps", []):
            st.write(f"{item}")

    st.divider()
    st.header(f"Time-Aware Study Roadmap ({time_left})")
    for task in report.get("roadmap_tasks", []):
        with st.container(border=True):
            st.markdown(f"**[{task['time_block']}] {task['priority_topic']}**")
            st.write(f"**Action:** {task['action_item']}")
            st.caption(f"Why: {task['reason']}")

    st.divider()
    with st.expander("View Detailed Question-by-Question Scores"):
        for idx, ev in enumerate(st.session_state.evaluations, 1):
            st.markdown(f"**Q{idx}: {ev['question']}**")
            st.write(f"*Your Answer:* {ev['answer']}")
            for s in ev["scores"]:
                st.write(f"- **{s['dimension']}:** `{s['score']}/4` ({s['category']}) — {s['improvement_hint']}")

    st.warning(report.get("disclaimer", ""))
