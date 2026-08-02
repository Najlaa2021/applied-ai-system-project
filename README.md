# PawPal AI Planner

## Original project
This project is an extension of the Module 2 project **PawPal+**, a pet-care planner designed to help owners manage daily pet tasks. The original app let users add pets, track care tasks, generate a schedule, and detect conflicts in the plan.

## Summary
PawPal AI Planner expands that base project with a retrieval-augmented AI assistant. The system now includes:
- pet and task scheduling logic
- a Streamlit UI for owner and task management
- a lightweight AI helper that uses current pets, tasks, and availability as context before answering questions
- logging, error handling, and unit tests to improve reliability

## Architecture Overview
The system consists of:
- **Streamlit UI**: collects owner input, adds pets/tasks, and shows schedules
- **Scheduler**: orders tasks by priority and fits them into available time
- **Retriever**: builds AI context from current owner, pet, and task data
- **AI helper**: sends a prompt to OpenAI and returns a retrieved answer
- **Data persistence**: saves pet and task state in `data.json`

The architecture diagram is in `diagrams/architecture.mmd`.

## Setup Instructions
1. Clone this repository.
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="your_key_here"
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Sample Interactions
### Generate a schedule
Input:
```text
Add pet: Mochi, dog, age 3
Add task: Feeding, 10 min, high, once
Add task: Morning walk, 30 min, medium, once
Generate schedule
```
Output:
```text
Schedule generated. Pending tasks were ordered by priority and time.
08:00 — Feeding (10 min) [priority: high]
08:10 — Morning walk (30 min) [priority: medium]
```

### Ask the AI helper
Input:
```text
Ask PawPal: "Which task should I do first for Mochi today?"
```
Output:
```text
PawPal says: Based on the current schedule, "Feeding" is the first task because it has the highest priority and fits at 08:00. Morning walk is next at 08:10.
```

## Design Decisions
- I chose **RAG** so the AI helper remains grounded in the actual pet and task data.
- The AI assistant does not change the schedule automatically; it provides support and explanation.
- Logging and guardrails were added so AI requests fail safely and can be audited in `pawpal_ai.log`.

## Reliability and Evaluation
- Run the automated test suite with:
  ```bash
  pytest
  ```
- Run the evaluation harness with:
  ```bash
  python scripts/evaluate_pawpal.py
  ```
- The system includes checks for schedule ordering, conflict detection, RAG context retrieval, and AI guardrails.
- Guardrail behavior:
  - If `OPENAI_API_KEY` is not set, the AI helper shows a warning and does not attempt a request.
  - If the user submits an empty question, the AI helper returns a safe validation error.

## Reflection
This project taught me how to integrate a simple AI workflow into an existing Python system without letting the model dominate the logic. It also reinforced the importance of using current application data as retrieval context and adding guardrails so AI answers stay relevant.
