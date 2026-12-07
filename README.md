# 🎓 CampusHire AI — Assessment & Time-Aware Roadmap Engine (v1.1)

**CampusHire AI** is a stateful, agentic AI system built with **LangGraph**, **OpenAI Structured Outputs**, **FastAPI**, and **Streamlit**. It conducts role-specific mock interviews, evaluates student responses against a transparent **0–4 rubric**, and generates a personalized, time-bound preparation roadmap based on remaining days before a campus recruitment drive.

> **Product Promise:** CampusHire AI is a practice readiness aid designed to help students identify skill gaps and structure their preparation. It does **not** measure IQ, infer personality from biometrics, or predict hiring decisions.

---

## Key Features

- **Stateful Agentic Workflow (`LangGraph`):** Orchestrates multi-turn interviews using `StateGraph`, `MemorySaver`, and `interrupt()` for human-in-the-loop interaction.
- **0–4 Multi-Dimension Rubric Evaluation:** Scores responses across *Technical knowledge*, *Problem solving*, *Communication*, *Behavioral responses*, and *Role readiness* with written evidence and actionable hints.
- **Ethical & Neutral Categorization:** Maps scores to neutral progress labels (`Practise more`, `Developing`, `Demonstrated in this session`) without biased labels.
- **Time-Aware Roadmap Engine (v1.1):** Dynamically adapts study schedules based on the student's available hours and time left before the company visit (`24 hours`, `3–5 days`, `2 weeks`, etc.).
- **Dual Interface:**
  - **REST API (`FastAPI`):** Ready for React/Next.js frontend and backend integration (`/start-interview`, `/submit-answer`).
  - **Interactive Demo UI (`Streamlit`):** Standalone web interface for live demonstrations and testing.

---

## System Architecture

```text
  [START]
     │
     ▼
┌──────────────────┐
│  ask_question    │ ◄── Pauses via interrupt() for student response
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│evaluate_response │ ◄── Scores 0–4 using Pydantic Structured Output
└────────┬─────────┘
         │
    (route_next)
     ├─── Questions remaining ──► Loops back to [ask_question]
     │
     └─── All questions done ───► [generate_roadmap] ──► [END]
```

---

## Project Structure

```text
campus_ai/
│
├── data/
│   └── role_pack.json          # Reviewed 10-question role pack with 0–4 rubrics
│
├── src/
│   ├── __init__.py
│   ├── schemas.py              # Pydantic models & LangGraph TypedDict state
│   ├── prompts.py              # System prompts enforcing rubric & ethical rules
│   ├── nodes.py                # Graph nodes (ask, evaluate, generate_roadmap)
│   └── graph.py                # Compiled StateGraph with MemorySaver checkpointer
│
├── api/
│   └── app.py                  # FastAPI application with CORS & Swagger docs
│
├── tests/
│   └── test_runner.py          # CLI test runner for end-to-end verification
│
├── streamlit_app.py            # Standalone Streamlit demo web app
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (API keys - excluded from Git)
├── .gitignore                  # Git ignore rules
└── README.md                   # Project documentation
```

---

## etup & Installation

### 1. Clone the Repository & Create Virtual Environment
```bash
git clone <your-repo-url>
cd campus_ai

python -m venv myenv
# On Windows (PowerShell):
./myenv/Scripts/Activate
# On macOS/Linux:
source myenv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Ensure `requirements.txt` includes: `langgraph`, `langchain-openai`, `pydantic`, `python-dotenv`, `fastapi`, `uvicorn`, `streamlit`)*

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your OpenAI API key:
```env
OPENAI_API_KEY=sk-proj-your-api-key-here
```

---

## How to Run

### Option 1: Run the Interactive Streamlit Demo App
```bash
streamlit run streamlit_app.py
```
Opens the interactive UI in your browser at `http://localhost:8501`.

### Option 2: Run the FastAPI Backend Server
```bash
uvicorn api.app:app --reload
```
- **API Base URL:** `http://127.0.0.1:8000`
- **Interactive Swagger UI:** `http://127.0.0`

### Option 3: Run CLI Verification Test
```bash
python -m tests.test_runner
```

---

## API Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health check endpoint |
| `POST` | `/start-interview` | Initializes a new session (`session_id`) and returns the first question |
| `POST` | `/submit-answer` | Evaluates the answer (`0–4` rubric) and returns the next question or final roadmap |

---

## Guardrails & Responsible AI Compliance
- **No Hiring Predictions:** Reports explicitly state they are preparation aids, not selection forecasts.
- **Evidence-Backed Scoring:** Every score includes direct quotes or observable evidence from the student's response.
- **Skip Handling:** Gracefully handles skipped or blank responses with a `0/4` baseline and prioritizes those topics in the study roadmap.
